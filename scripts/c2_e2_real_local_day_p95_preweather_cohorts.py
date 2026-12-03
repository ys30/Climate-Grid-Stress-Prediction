#!/usr/bin/env python3
"""E2 exploratory LOCAL-DAY P95 and historical control admission.

Uses SHA-pinned genuine 2024 + 2023 EIA hourly D/DF. A *new*, separately
versioned local-day cohort; never rewrites the frozen 51 BA-event UTC roster.
P95 on complete positive local-day D observations only; separately require
complete paired D/DF to score archival APE. Original CISO event registry and
ERA5 A/B/C temperature eligibility are NOT reproduced here.
"""
import argparse,csv,datetime as dt,hashlib,json,math
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

from scripts.c2_e2_real_2024_reporting_day_sensitivity import original_hours,ZONES
from scripts.c2_e2_real_2023_local_day_controls_prequalification import load_source,expected_hours

UTC=dt.timezone.utc
BAS=("CISO","AZPS","BPAT")

def build_local_days(records,year):
    groups=defaultdict(list)
    for (ba,end),pair in records.items():
        if ba not in ZONES:raise ValueError("unknown BA")
        d=(end-dt.timedelta(minutes=30)).astimezone(ZoneInfo(ZONES[ba])).date()
        if d.year==year:groups[ba,d].append((end,pair))
    results=[]
    for ba in BAS:
        for offset in range((dt.date(year+1,1,1)-dt.date(year,1,1)).days):
            day=dt.date(year,1,1)+dt.timedelta(days=offset)
            hrs=groups.get((ba,day),[])
            n=expected_hours(day,ZoneInfo(ZONES[ba]))
            stamps=[end for end,pair in hrs]
            if len(stamps)!=len(set(stamps)):raise ValueError("duplicate hourly instant")
            have_full=len(hrs)==n
            actual_ok=have_full and all(isinstance(p.get("D"),(float,int))
                and math.isfinite(p["D"]) and p["D"]>0 for _,p in hrs)
            paired_ok=actual_ok and all(isinstance(p.get("DF"),(float,int))
                and math.isfinite(p["DF"]) and p["DF"]>0 for _,p in hrs)
            ratio_ok=paired_ok and all(.5<=p["DF"]/p["D"]<=2. for _,p in hrs)
            peak_actual=max(p["D"] for _,p in hrs) if actual_ok else None
            peak_forecast=max(p["DF"] for _,p in hrs) if paired_ok else None
            results.append({"ba":ba,"date":day.isoformat(),"expected_hours":n,
                "observed_hours":len(hrs),"complete_positive_D":bool(actual_ok),
                "complete_positive_D_DF":bool(paired_ok),
                "hourly_ratio_QC_0_5_to_2":bool(ratio_ok),
                "actual_peak_mw":peak_actual,
                "archived_DF_peak_mw":peak_forecast,
                "archived_peak_APE_pct":100*abs(peak_actual-peak_forecast)/peak_actual if paired_ok else None})
    return results

def nearest_rank_p95(values):
    if len(values)<300:raise ValueError("insufficient complete observed-D local days for exploratory P95")
    if any(not isinstance(v,(float,int)) or not math.isfinite(v) or v<=0 for v in values):
        raise ValueError("invalid demand in P95")
    return sorted(values)[math.ceil(.95*len(values))-1]

def select(yr2024,yr2023):
    p95={};events=[];controls=[];summary=[]
    for ba in BAS:
        observed=[r for r in yr2024 if r["ba"]==ba and r["complete_positive_D"]]
        threshold=nearest_rank_p95([r["actual_peak_mw"] for r in observed])
        p95[ba]=threshold
        high=[r for r in yr2024 if r["ba"]==ba and r["complete_positive_D"] and r["actual_peak_mw"]>=threshold]
        high.sort(key=lambda r:r["date"])
        # Use consecutive local-calendar-day chains >=2, consistent with
        # original AZPS/BPAT episode selector, but a NEW local cohort.
        chains=[];chain=[]
        for row in high:
            day=dt.date.fromisoformat(row["date"])
            if chain and day-dt.date.fromisoformat(chain[-1]["date"])!=dt.timedelta(days=1):
                if len(chain)>=2:chains.append(chain)
                chain=[]
            chain.append(row)
        if len(chain)>=2:chains.append(chain)
        event_days=sum(len(c) for c in chains)
        for idx,chain in enumerate(chains,1):
            for row in chain:
                events.append({"ba":ba,"local_date":row["date"],
                    "episode_id":f"{ba}_LOCAL2024_P95_{idx:02d}",
                    "actual_peak_mw":row["actual_peak_mw"],
                    "archived_peak_APE_pct":row["archived_peak_APE_pct"] if row["complete_positive_D_DF"] else "",
                    "has_complete_positive_D_DF":row["complete_positive_D_DF"],
                    "is_temperature_matched":False})
        source_controls=[r for r in yr2023 if r["ba"]==ba and r["hourly_ratio_QC_0_5_to_2"]]
        admitted=[r for r in source_controls if r["actual_peak_mw"]<threshold]
        for row in admitted:
            controls.append({"ba":ba,"local_date":row["date"],"actual_peak_mw":row["actual_peak_mw"],
                "archived_peak_APE_pct":row["archived_peak_APE_pct"],
                "2024_local_demand_P95_mw":threshold,
                "temperature_qualified":False})
        summary.append({"ba":ba,"2024_complete_positive_D_local_days":len(observed),
          "2024_missing_or_invalid_D_local_days":366-len(observed),
          "2024_local_P95_nearest_rank_mw":threshold,
          "2024_above_P95_single_days":len(high),
          "2024_persistent_episodes_2plus":len(chains),
          "2024_persistent_event_local_days":event_days,
          "2024_persistent_event_days_complete_D_DF":sum(
             row["complete_positive_D_DF"] for chain in chains for row in chain),
          "2023_local_complete_ratio_QC_pre_P95":len(source_controls),
          "2023_local_controls_below_2024_local_P95":len(admitted),
          "2024_local_daily_sample_not_full_366":len(observed)!=366,
          "BA_reporting_zone_official_historical_verification":False,
          "ERA5_local_exposure_matched":False,"original_UTC_table_replaced":False})
    return events,controls,summary

def save_csv(path,rows,fields):
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-2023",required=True)
    p.add_argument("--ciso-2024",required=True)
    p.add_argument("--other-2024",required=True)
    p.add_argument("--out",required=True)
    args=p.parse_args()
    out=Path(args.out)
    if out.exists():p.error("refuse output overwrite")
    observed24=build_local_days(original_hours(args.ciso_2024,args.other_2024),2024)
    observed23=build_local_days(load_source(args.source_2023),2023)
    events,controls,summary=select(observed24,observed23)
    out.mkdir(parents=True)
    save_csv(out/"2024_all_local_days.csv",observed24,list(observed24[0]))
    save_csv(out/"2023_all_local_days.csv",observed23,list(observed23[0]))
    save_csv(out/"2024_exploratory_local_P95_persistent_events.csv",events,
       ["ba","local_date","episode_id","actual_peak_mw","archived_peak_APE_pct",
       "has_complete_positive_D_DF","is_temperature_matched"])
    save_csv(out/"2023_local_day_controls_below_2024_local_P95_before_ERA5.csv",controls,
       ["ba","local_date","actual_peak_mw","archived_peak_APE_pct",
       "2024_local_demand_P95_mw","temperature_qualified"])
    save_csv(out/"local_day_P95_and_pre_weather_qualification_summary.csv",summary,list(summary[0]))
    manifest={"status":"EXPLORATORY_LOCAL_DAY_P95_AND_PRE_WEATHER_CONTROLS",
      "original_ZIP_SHA256":{k:hashlib.sha256(Path(v).read_bytes()).hexdigest()
        for k,v in (("source2023",args.source_2023),
                    ("CISO2024",args.ciso_2024),("other2024",args.other_2024))},
      "zone_source":"PUDL secondary metadata",
      "BA_2023_2024_reporting_zone_historical_verification":False,
      "2024_P95_sample_policy":"nearest rank among complete positive-D local calendar days, omitting incomplete/invalid dates",
      "2024_366_day_full_population_P95_claim":False,
      "event_definition":"adjacent local-day P95 threshold exceedances length >= 2",
      "candidate_ERA5_geography_approved":False,
      "matched_controls_admitted":False,
      "first_issued_EIA_DF_vintage_verified":False,
      "original_51_UTC_event_days_and_14_episodes_untouched":True}
    (out/"scientific_admission.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print("ba,local_D_days,local_P95,high_days,episodes,persistent_days,DF_scored_events,pre_weather_controls")
    for s in summary:
        print(",".join(str(s[x]) for x in (
            "ba","2024_complete_positive_D_local_days","2024_local_P95_nearest_rank_mw",
            "2024_above_P95_single_days","2024_persistent_episodes_2plus",
            "2024_persistent_event_local_days","2024_persistent_event_days_complete_D_DF",
            "2023_local_controls_below_2024_local_P95")))
if __name__=="__main__":main()
