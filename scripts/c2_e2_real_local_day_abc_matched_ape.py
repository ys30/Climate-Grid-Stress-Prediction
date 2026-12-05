#!/usr/bin/env python3
"""E2 NEW local-day real-ERA5 retrospective Hungarian match, NOT UTC baseline.

Exactly 48 2024 high-load event BA-local days, 1039 2023 past-only controls,
and 3261 fully source-verified real A/B/C BA-local-day exposure rows required.
The EIA DF is historical archive vintage (not confirmed first issue).
"""
import argparse,csv,hashlib,json,math,statistics,datetime as dt
from collections import Counter,defaultdict
from pathlib import Path
from scripts.c2_e2_era5_weather_common_support import matching

BAS=("CISO","AZPS","BPAT")
EVENTS={"CISO":17,"AZPS":13,"BPAT":18}
CONTROLS={"CISO":352,"AZPS":340,"BPAT":347}
EPISODES={"CISO":5,"AZPS":4,"BPAT":4}
CALIPERS=(2,4,6)
MONTHS=("same_month","adjacent_month")
FIELDS=["ba","proxy","month_window","temperature_caliper_c","event_day","episode",
        "control_day","candidate_count","event_peak_mw","control_peak_mw",
        "event_temperature_mean_c","control_temperature_mean_c",
        "event_APE_pct","control_APE_pct","event_minus_control_APE_pp",
        "absolute_temperature_gap_c","absolute_peak_gap_pct"]

def csvread(path,needed):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        rr=csv.DictReader(f)
        if not set(needed).issubset(rr.fieldnames or []):raise ValueError(f"missing source columns {path}")
        return list(rr)

def positive(value):
    x=float(value)
    if not math.isfinite(x) or x<=0:raise ValueError("nonfinite/nonpositive original load")
    return x

def ape(value):
    x=float(value)
    if not math.isfinite(x) or x<0:raise ValueError("invalid original archived APE")
    return x

def load_cohort(events_path,controls_path):
    def ingest(path,year,is_event):
        out=[];seen=set()
        needed=["ba","local_date","actual_peak_mw","archived_peak_APE_pct"]
        if is_event:needed+=["episode_id","has_complete_positive_D_DF"]
        for row in csvread(path,needed):
            ba=row["ba"];day=dt.date.fromisoformat(row["local_date"])
            if ba not in BAS or day.year!=year or (ba,day) in seen:
                raise ValueError("wrong source BA/year or duplicated BA/date")
            seen.add((ba,day))
            if is_event and row["has_complete_positive_D_DF"]!="True":
                raise ValueError("source load event without paired EIA D/DF cannot enter APE match")
            if is_event and not row["episode_id"]:raise ValueError("empty local-day episode ID")
            out.append({"ba":ba,"day":day,"load":positive(row["actual_peak_mw"]),
                        "ape":ape(row["archived_peak_APE_pct"]),
                        "episode":row["episode_id"] if is_event else ""})
        return out
    ev=ingest(events_path,2024,True)
    co=ingest(controls_path,2023,False)
    if dict(Counter(x["ba"] for x in ev))!=EVENTS or dict(Counter(x["ba"] for x in co))!=CONTROLS:
        raise ValueError("source-verified local-day original event/control counts changed")
    if {ba:len({r["episode"] for r in ev if r["ba"]==ba}) for ba in BAS}!=EPISODES:
        raise ValueError("original local event episode counts changed")
    return ev,co

def load_weather(path,manifest_path,events,controls):
    m=json.loads(Path(manifest_path).read_text())
    if m.get("required_BA_proxy_hour_keys")!=78264 or m.get("observed_BA_proxy_hour_keys")!=78264 or m.get("daily_BA_proxy_rows")!=3261 or m.get("local_BA_days")!=1087:
        raise ValueError("source-verified full local-hourly coverage prerequisite not satisfied")
    if m.get("daily_output_sha256")!=hashlib.sha256(Path(path).read_bytes()).hexdigest():
        raise ValueError("original local-day weather source SHA mismatch")
    if m.get("spatial_proxy_approved") is not False or m.get("matched_APE_computed") is not False:
        raise ValueError("weather origin manifest unexpectedly has scientific admission")
    keys={(r["ba"],r["day"]) for r in events+controls}
    if len(keys)!=len(events)+len(controls):raise ValueError("event/control cohort overlap")
    weather={}
    for r in csvread(path,["role","ba","local_date","spatial_proxy","expected_hour_count","observed_hour_count","temperature_mean_c","source_is_real_hourly_ERA5"]):
        ba=r["ba"];date=dt.date.fromisoformat(r["local_date"]);proxy=r["spatial_proxy"]
        key=(ba,date,proxy)
        if (ba,date) not in keys or proxy not in "ABC" or key in weather:
            raise ValueError("unexpected/duplicate weather cohort key")
        role="event" if date.year==2024 else "preweather_control"
        if r["role"]!=role or r["source_is_real_hourly_ERA5"]!="True":
            raise ValueError("weather cohort/source status mismatch")
        n=int(r["expected_hour_count"])
        if n not in (23,24,25) or int(r["observed_hour_count"])!=n:
            raise ValueError("source-local-hour coverage missing")
        temp=float(r["temperature_mean_c"])
        if not math.isfinite(temp) or not -100<temp<70:raise ValueError("invalid genuine ERA5 temperature")
        weather[key]=temp
    if set(weather)!={(ba,d,p) for ba,d in keys for p in "ABC"}:
        raise ValueError("incomplete full source ERA5 A/B/C BA-local-day cohort")
    return weather,m

def analyze(events,controls,weather):
    details=[];summary=[];common=[]
    by_pair={}
    for ba in BAS:
        ev=sorted((x for x in events if x["ba"]==ba),key=lambda x:x["day"])
        co=sorted((x for x in controls if x["ba"]==ba),key=lambda x:x["day"])
        for window in MONTHS:
            for caliper in CALIPERS:
                for proxy in "ABC":
                    evw=[{**x,"t":weather[(ba,x["day"],proxy)]} for x in ev]
                    cow=[{**x,"t":weather[(ba,x["day"],proxy)]} for x in co]
                    candidates,chosen=matching(evw,cow,window,caliper,"t")
                    by_pair[(ba,window,caliper,proxy)]={evw[i]["day"]:cow[j]["day"] for i,j in chosen.items()}
                    if len(set(chosen.values()))!=len(chosen):raise AssertionError("reused matched historical control")
                    contrasts=[];episodes=defaultdict(list)
                    for i,event in enumerate(evw):
                        j=chosen.get(i);episodes[event["episode"]].append(j is not None)
                        if j is None:continue
                        ctrl=cow[j];delta=event["ape"]-ctrl["ape"];contrasts.append(delta)
                        details.append(dict(zip(FIELDS,[ba,proxy,window,caliper,event["day"].isoformat(),event["episode"],
                            ctrl["day"].isoformat(),candidates[i],event["load"],ctrl["load"],
                            event["t"],ctrl["t"],event["ape"],ctrl["ape"],delta,
                            abs(event["t"]-ctrl["t"]),100*abs(ctrl["load"]/event["load"]-1)])))
                    summary.append({"ba":ba,"proxy":proxy,"month_window":window,"temperature_caliper_c":caliper,
                      "event_days":len(evw),"matched_days":len(chosen),
                      "no_candidate_days":sum(v==0 for v in candidates),
                      "competition_unmatched_days":sum(i not in chosen and candidates[i]>0 for i in range(len(evw))),
                      "fully_matched_episodes":sum(all(z) for z in episodes.values()),
                      "selected_day_mean_APE_contrast_pp":statistics.mean(contrasts) if contrasts else "",
                      "selected_day_median_APE_contrast_pp":statistics.median(contrasts) if contrasts else ""})
                selections={p:by_pair[(ba,window,caliper,p)] for p in "ABC"}
                shared=set.intersection(*(set(selections[p]) for p in "ABC"))
                er={x["day"]:x for x in ev};cr={x["day"]:x for x in co}
                row={"ba":ba,"month_window":window,"temperature_caliper_c":caliper,
                     "common_selected_event_days":len(shared),
                     "different_historical_controls":sum(len({selections[p][d] for p in "ABC"})>1 for d in shared)}
                for p in "ABC":
                    diffs=[er[d]["ape"]-cr[selections[p][d]]["ape"] for d in shared]
                    row[f"{p}_common_event_mean_APE_contrast_pp"]=statistics.mean(diffs) if diffs else ""
                common.append(row)
    if len(summary)!=54 or len(common)!=18:raise AssertionError("incomplete original matched sensitivity design")
    return details,summary,common

def write(path,rows,fields=None):
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields or list(rows[0]))
        w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("events","controls","weather","weather-manifest","out"):p.add_argument("--"+arg,required=True)
    a=p.parse_args()
    out=Path(a.out)
    if out.exists():p.error("refuse overwrite")
    events,controls=load_cohort(a.events,a.controls)
    weather,meta=load_weather(a.weather,a.weather_manifest,events,controls)
    details,summary,common=analyze(events,controls,weather)
    out.mkdir(parents=True)
    write(out/"local_real_ERA5_ABC_matched_pairs.csv",details,FIELDS)
    write(out/"local_real_ERA5_ABC_matched_APE_summary.csv",summary)
    write(out/"local_real_ERA5_ABC_common_event_proxy_sensitivity.csv",common)
    (out/"scientific_admission.json").write_text(json.dumps({
      "status":"EXPLORATORY_NEW_LOCAL_DAY_ERA5_ABC_MATCHED_DESCRIPTIVE_ONLY",
      "source_local_event_days":48,"source_local_event_episodes":13,
      "source_2023_preweather_control_days":1039,
      "genuine_local_ERA5_ABC_exposures":3261,
      "weather_source_sha256":hashlib.sha256(Path(a.weather).read_bytes()).hexdigest(),
      "EIA_events_sha256":hashlib.sha256(Path(a.events).read_bytes()).hexdigest(),
      "EIA_controls_sha256":hashlib.sha256(Path(a.controls).read_bytes()).hexdigest(),
      "original_UTC_51_event_cohort_reclassified":False,
      "candidate_geographies_approved":False,
      "historical_BA_reporting_zones_independently_verified":False,
      "archived_DF_first_issued_vintage_verified":False,
      "prospective_forecast_skill_established":False,
      "causal_climate_attribution_established":False,
      "uncertainty_estimated":False,
      "interpretation":"Selected matched event-minus-control archived APE percentage points; competing control selection and changed event membership limit comparability."
    },indent=2,sort_keys=True)+"\n")
    print("ba,proxy,month_window,temp_caliper_c,matched_days,mean_selected_event_minus_control_APE_pp")
    for row in summary:
        if row["month_window"]=="adjacent_month" and row["temperature_caliper_c"]==2:
            print(",".join(map(str,(row["ba"],row["proxy"],row["month_window"],
                row["temperature_caliper_c"],row["matched_days"],row["selected_day_mean_APE_contrast_pp"]))))
if __name__=="__main__":main()
