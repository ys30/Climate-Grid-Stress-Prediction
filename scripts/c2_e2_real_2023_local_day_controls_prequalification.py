#!/usr/bin/env python3
"""Source-pinned 2023 EIA-930 hourly UTC vs BA reporting-day control-POOL audit.

This reconstructs *candidate* 2023 local-day D/DF rows from original 2023
source bytes; it does not admit controls under the 2024 event P95 threshold.
Such threshold must be recalculated from an independently verified 2024
local-day observed-demand cohort before matching.
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

from scripts.c2_e2_export_real_2023_controls import SHA23, zipped_csv
from scripts.c2_eia930_day_ahead_benchmark import parse_hour
from scripts.c2_e2_real_2024_reporting_day_sensitivity import ZONES

TYPES=("D","DF")
UTC=dt.timezone.utc

def load_source(original_zip):
    rows=zipped_csv(original_zip,SHA23,"source/eia930_D_DF_hourly.csv")
    records=defaultdict(dict)
    for row in rows:
        ba=row["respondent"]
        if ba not in ZONES:
            continue
        kind=row["type"]
        if kind not in TYPES:
            raise ValueError("unexpected source series")
        utc_end=parse_hour(row["period"])
        key=(ba,utc_end)
        if kind in records[key]:
            raise ValueError("duplicate source BA, hour-ending instant and D/DF")
        raw=(row["value"] or "").strip()
        number=float(raw) if raw else None
        if number is not None and not math.isfinite(number):
            raise ValueError("nonfinite historical EIA D/DF value")
        records[key][kind]=number
    if not records:
        raise ValueError("empty source")
    return records

def expected_hours(day,zone):
    beginning=dt.datetime.combine(day,dt.time(),tzinfo=zone)
    ending=dt.datetime.combine(day+dt.timedelta(days=1),dt.time(),tzinfo=zone)
    count=int((ending.astimezone(UTC)-beginning.astimezone(UTC)).total_seconds()/3600)
    if count not in (23,24,25):
        raise AssertionError("unexpected day length")
    return count

def make_days(records,year=2023):
    if year not in (2023,2024):
        raise ValueError("only explicitly versioned historical years")
    dates=defaultdict(list)
    crossing=defaultdict(lambda:{"hours":0,"date":0,"weekday":0,"month":0})
    for (ba,utc_end),values in records.items():
        if ba not in ZONES:
            raise ValueError("unapproved BA")
        zone=ZoneInfo(ZONES[ba])
        # [hour-ending - 1h, hour-ending) is the actual reporting interval.
        midpoint=utc_end-dt.timedelta(minutes=30)
        day_utc=midpoint.date()
        day_local=midpoint.astimezone(zone).date()
        crossing[ba]["hours"]+=1
        crossing[ba]["date"]+=day_utc!=day_local
        crossing[ba]["weekday"]+=day_utc.weekday()!=day_local.weekday()
        crossing[ba]["month"]+=day_utc.month!=day_local.month
        for mode,day in (("utc",day_utc),("reporting_local",day_local)):
            if day.year==year:
                dates[(ba,mode,day)].append((utc_end,values))
    complete_dates={dt.date(year,1,1)+dt.timedelta(days=i)
                    for i in range((dt.date(year+1,1,1)-dt.date(year,1,1)).days)}
    days=[]
    for ba in ZONES:
        for mode in ("utc","reporting_local"):
            for day in sorted(complete_dates):
                hours=dates.get((ba,mode,day),[])
                count=expected_hours(day,ZoneInfo(ZONES[ba])) if mode=="reporting_local" else 24
                instants=[x[0] for x in hours]
                if len(set(instants))!=len(instants):
                    raise AssertionError("duplicate interval in day")
                positive=[v for _,v in hours if set(v)==set(TYPES) and all(
                    v[k] is not None and v[k]>0 for k in TYPES)]
                complete=len(hours)==count and len(positive)==count
                good_ratio=bool(complete and all(0.5<=v["DF"]/v["D"]<=2 for v in positive))
                valid=[v for v in positive] if complete else []
                actual=max(v["D"] for v in valid) if valid else None
                forecast=max(v["DF"] for v in valid) if valid else None
                days.append({"ba":ba,"mode":mode,"date":day.isoformat(),
                    "expected_hours":count,"observed_hours":len(hours),
                    "positive_paired_hours":len(positive),
                    "complete_positive_D_DF":complete,
                    "all_hourly_DF_over_D_ratio_0_5_to_2":good_ratio,
                    "candidate_2023_quality_pass_before_2024_P95":bool(good_ratio),
                    "actual_peak_mw":actual if actual is not None else "",
                    "archived_DF_peak_mw":forecast if forecast is not None else "",
                    "archive_peak_ape_pct":100*abs(forecast-actual)/actual if actual is not None else ""})
    index={(r["ba"],r["mode"],r["date"]):r for r in days}
    comparison=[]
    summary=[]
    for ba in ZONES:
        utc=[r for r in days if r["ba"]==ba and r["mode"]=="utc"]
        local=[r for r in days if r["ba"]==ba and r["mode"]=="reporting_local"]
        both=changed=0
        for day in sorted(complete_dates):
            key=day.isoformat()
            u=index[(ba,"utc",key)]
            l=index[(ba,"reporting_local",key)]
            paired=bool(u["complete_positive_D_DF"] and l["complete_positive_D_DF"])
            difference=bool(paired and abs(u["actual_peak_mw"]-l["actual_peak_mw"])>1e-9)
            both+=paired
            changed+=difference
            comparison.append({"ba":ba,"same_calendar_label":key,
                "utc_complete":u["complete_positive_D_DF"],
                "local_complete":l["complete_positive_D_DF"],
                "both_complete":paired,
                "different_actual_peak_mw":difference,
                "UTC_actual_peak_mw":u["actual_peak_mw"],
                "local_actual_peak_mw":l["actual_peak_mw"],
                "UTC_quality_pass_before_P95":u["candidate_2023_quality_pass_before_2024_P95"],
                "local_quality_pass_before_P95":l["candidate_2023_quality_pass_before_2024_P95"]})
        summary.append({"ba":ba,"timezone_secondary_source":ZONES[ba],
          "2023_UTC_complete_days":sum(r["complete_positive_D_DF"] for r in utc),
          "2023_local_complete_days":sum(r["complete_positive_D_DF"] for r in local),
          "2023_UTC_quality_pass_before_P95":sum(r["candidate_2023_quality_pass_before_2024_P95"] for r in utc),
          "2023_local_quality_pass_before_P95":sum(r["candidate_2023_quality_pass_before_2024_P95"] for r in local),
          "same_label_both_complete_days":both,
          "same_label_actual_peak_changes":changed,
          "UTC_local_hour_date_mismatch":crossing[ba]["date"],
          "UTC_local_hour_weekday_mismatch":crossing[ba]["weekday"],
          "UTC_local_hour_month_mismatch":crossing[ba]["month"],
          "source_hour_ending_keys":crossing[ba]["hours"],
          "historical_BA_zone_changes_independently_verified":False,
          "2024_local_P95_qualification_applied":False,
          "first_issued_DF_verified":False})
    return days,comparison,summary

def write_csv(path,rows):
    if not rows:
        raise ValueError("no source-backed rows")
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-2023",required=True)
    parser.add_argument("--out",required=True)
    args=parser.parse_args()
    target=Path(args.out)
    if target.exists():
        parser.error("refusing overwrite")
    records=load_source(args.source_2023)
    daily,comparison,summary=make_days(records,2023)
    target.mkdir(parents=True)
    write_csv(target/"2023_UTC_and_reporting_local_D_DF_days.csv",daily)
    write_csv(target/"2023_same_date_label_UTC_local_comparison.csv",comparison)
    write_csv(target/"2023_pre_P95_control_quality_summary.csv",summary)
    manifest={
      "status":"2023_SOURCE_LOCKED_LOCAL_DAY_CONTROL_POOL_PREQUALIFICATION_ONLY",
      "source_2023_zip_SHA256":hashlib.sha256(Path(args.source_2023).read_bytes()).hexdigest(),
      "original_2023_zip_expected_SHA256":SHA23,
      "2024_local_day_P95_threshold_qualified":False,
      "original_2024_event_cohort_reclassified":False,
      "candidate_ERA5_local_day_exposures_reaggregated":False,
      "first_issued_DF_vintage_verified":False,
      "BA_reporting_zone_2023_official_change_log_verified":False,
      "reporting_zone_source":"PUDL BA metadata secondary source",
      "hour_semantics":"EIA UTC hour-ending; operating day from interval midpoint",
      "no_source_imputation":True,
      "model_training_admission":False}
    (target/"scientific_admission.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    print("ba,zone,UTC_complete,local_complete,UTC_quality,local_quality,both,peak_change")
    for x in summary:
        print(",".join(str(x[k]) for k in ("ba","timezone_secondary_source",
                "2023_UTC_complete_days","2023_local_complete_days",
                "2023_UTC_quality_pass_before_P95",
                "2023_local_quality_pass_before_P95",
                "same_label_both_complete_days",
                "same_label_actual_peak_changes")))

if __name__=="__main__":
    main()
