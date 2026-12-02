#!/usr/bin/env python3
"""Real 2024 EIA-930 D/DF hour-ending UTC-day vs reporting-local-day audit.

Uses existing pinned original 2024 API artifact ZIP hashes; never silently
rewrites the 51-day original UTC event cohort or claims DF first-issued vintage.
BA reporting zones supplied with PUDL provenance; independent historical
confirmation remains a separate admission gate.
"""
import argparse,csv,datetime as dt,hashlib,json,math,statistics
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo
from scripts.c2_e2_e1_era5_to_real_df_source_bridge import open_archive
from scripts.c2_eia930_day_ahead_benchmark import parse_hour

ZONES={"CISO":"America/Los_Angeles","AZPS":"America/Phoenix",
       "BPAT":"America/Los_Angeles"}
ZONE_META="https://docs.catalyst.coop/pudl/en/v2025.12.1/data_dictionaries/codes_and_labels.html"

def original_hours(ciso,other):
    records=defaultdict(dict)
    for label,archive in (("ciso",open_archive(ciso,"ciso")),
                          ("other",open_archive(other,"other"))):
        with archive.open("source/eia930_D_DF_hourly.csv") as byte_stream:
            import io
            with io.TextIOWrapper(byte_stream,encoding="utf-8-sig") as stream:
                for row in csv.DictReader(stream):
                    ba=row["respondent"]
                    if ba not in ZONES:continue
                    kind=row["type"]
                    if kind not in ("D","DF"):raise ValueError("invalid D/DF type")
                    utc_end=parse_hour(row["period"])
                    key=ba,utc_end
                    if kind in records[key]:
                        raise ValueError("duplicate source BA/hour/type")
                    val=row["value"].strip()
                    mw=float(val) if val else None
                    if mw is not None and not math.isfinite(mw):
                        raise ValueError("non-finite real source D/DF")
                    records[key][kind]=mw
    if not records:raise ValueError("no original D/DF hours")
    return records

def audit(records):
    groups=defaultdict(list)
    crossing=defaultdict(lambda:{"date":0,"weekday":0,"month":0,"hours":0})
    for (ba,utc_end),types in records.items():
        # Hour-ending record refers to [end-1h, end), and its midpoint is
        # unambiguous even when local midnight or DST changes occur.
        midpoint=utc_end-dt.timedelta(minutes=30)
        utc_day=midpoint.date()
        local_day=midpoint.astimezone(ZoneInfo(ZONES[ba])).date()
        crossing[ba]["hours"]+=1
        crossing[ba]["date"]+=utc_day!=local_day
        crossing[ba]["weekday"]+=utc_day.weekday()!=local_day.weekday()
        crossing[ba]["month"]+=utc_day.month!=local_day.month
        for mode,day in (("utc",utc_day),("reporting_local",local_day)):
            if day.year!=2024:continue
            groups[(ba,mode,day)].append((utc_end,types))
    days=[]
    for (ba,mode,day),hours in sorted(groups.items()):
        begin=dt.datetime.combine(day,dt.time(),tzinfo=ZoneInfo(ZONES[ba]))
        end=dt.datetime.combine(day+dt.timedelta(days=1),dt.time(),tzinfo=ZoneInfo(ZONES[ba]))
        expected=24 if mode=="utc" else int((end.astimezone(dt.timezone.utc)-begin.astimezone(dt.timezone.utc)).total_seconds()/3600)
        if expected not in (23,24,25):raise AssertionError("invalid expected hour count")
        times=[t for t,v in hours]
        if len(times)!=len(set(times)):raise AssertionError("duplicate hour-ending in day")
        valid=[(t,v) for t,v in hours if all(v.get(k) is not None and v[k]>0 for k in ("D","DF"))]
        complete=len(hours)==expected and len(valid)==expected
        vals=[v for _,v in valid] if complete else []
        days.append({"ba":ba,"mode":mode,"date":day.isoformat(),
          "expected_hours":expected,"observed_unique_hours":len(hours),
          "valid_D_DF_pairs":len(valid),"complete":complete,
          "actual_peak_mw":max(v["D"] for v in vals) if vals else "",
          "archived_DF_peak_mw":max(v["DF"] for v in vals) if vals else "",
          "peak_absolute_percentage_difference":100*abs(max(v["DF"] for v in vals)-max(v["D"] for v in vals))/max(v["D"] for v in vals) if vals else ""})
    index={(r["ba"],r["mode"],r["date"]):r for r in days}
    paired=[];summary=[]
    for ba in ZONES:
        local_days=[r for r in days if r["ba"]==ba and r["mode"]=="reporting_local"]
        utc_days=[r for r in days if r["ba"]==ba and r["mode"]=="utc"]
        ncomplete=0;npeak_change=0
        for n in range(366):
            date=(dt.date(2024,1,1)+dt.timedelta(days=n)).isoformat()
            u=index.get((ba,"utc",date));l=index.get((ba,"reporting_local",date))
            both=bool(u and l and u["complete"] and l["complete"])
            changed=bool(both and abs(float(u["actual_peak_mw"])-float(l["actual_peak_mw"]))>1e-9)
            if both:ncomplete+=1
            if changed:npeak_change+=1
            paired.append({"ba":ba,"date_label":date,
                "utc_day_complete":bool(u and u["complete"]),
                "reporting_local_day_complete":bool(l and l["complete"]),
                "both_day_definitions_complete":both,
                "peak_mw_changes_when_same_calendar_label_reassigned":changed,
                "utc_peak_mw":u["actual_peak_mw"] if u else "",
                "local_peak_mw":l["actual_peak_mw"] if l else "",
                "utc_archive_peak_ape_pct":u["peak_absolute_percentage_difference"] if u else "",
                "local_archive_peak_ape_pct":l["peak_absolute_percentage_difference"] if l else "",
                "local_expected_hours":l["expected_hours"] if l else ""})
        summary.append({"ba":ba,"reporting_zone_pudl":ZONES[ba],
          "2024_complete_UTC_days":sum(r["complete"] for r in utc_days),
          "2024_complete_reporting_local_days":sum(r["complete"] for r in local_days),
          "same_label_both_complete_days":ncomplete,
          "same_label_actual_peak_changes":npeak_change,
          "UTC_hourly_interval_to_local_date_mismatches":crossing[ba]["date"],
          "UTC_hourly_interval_to_local_weekday_mismatches":crossing[ba]["weekday"],
          "UTC_hourly_interval_to_local_month_mismatches":crossing[ba]["month"],
          "hourly_source_records":crossing[ba]["hours"],
          "first_issued_DF_verified":False,
          "original_event_cohort_reclassified":False,
          "historical_2023_controls_recomputed":False})
    return days,paired,summary

def write(path,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ciso",required=True)
    p.add_argument("--other",required=True)
    p.add_argument("--out",required=True)
    args=p.parse_args()
    out=Path(args.out)
    if out.exists():p.error("refuse overwrite")
    records=original_hours(args.ciso,args.other)
    days,paired,summary=audit(records)
    out.mkdir(parents=True)
    write(out/"2024_utc_vs_reporting_local_day_full_audit.csv",days)
    write(out/"2024_same_date_label_comparison.csv",paired)
    write(out/"2024_real_source_reporting_day_summary.csv",summary)
    manifest={"status":"REAL_2024_EIA930_HOUR_ENDING_DAY_BOUNDARY_SENSITIVITY",
      "BA_reporting_zone_source":ZONE_META,
      "BA_reporting_zones_independently_verified_2024":False,
      "original_source_artifacts_sha256":{key:hashlib.sha256(Path(getattr(args,key)).read_bytes()).hexdigest()
           for key in ("ciso","other")},
      "original_51_event_day_cohort_recomputed":False,
      "2023_historical_controls_recomputed":False,
      "first_issued_DF_verified":False,
      "UTC_weather_reaggregated_to_local_day":False,
      "same_date_label_comparison_is_not_same_event_instant_comparison":True}
    (out/"scientific_admission.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
