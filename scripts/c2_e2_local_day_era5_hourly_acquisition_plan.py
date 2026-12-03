#!/usr/bin/env python3
"""Plan only: minimum original ERA5 UTC-hour windows for new BA-local E2 cohort.

Requires source-derived 2024 events + 2023 preweather controls from the verified
local-day P95 workflow. No weather data are retrieved, generated or imputed.
This is an independent acquisition plan, not the frozen 408 UTC-day plan.
"""
import argparse,csv,datetime as dt,hashlib,json
from collections import Counter,defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo
from scripts.c2_e2_real_2024_reporting_day_sensitivity import ZONES

def read(path,year):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        required={"ba","local_date"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("missing BA/local_date source columns")
        rows=list(reader)
    seen=set()
    for row in rows:
        if row["ba"] not in ZONES:raise ValueError("unapproved BA")
        day=dt.date.fromisoformat(row["local_date"])
        if day.year!=year:raise ValueError("wrong local-day cohort year")
        key=(row["ba"],day)
        if key in seen:raise ValueError("duplicate local BA/day")
        seen.add(key)
    return rows

def utc_hours(ba,day):
    tz=ZoneInfo(ZONES[ba])
    lo=dt.datetime.combine(day,dt.time(),tzinfo=tz).astimezone(dt.timezone.utc)
    hi=dt.datetime.combine(day+dt.timedelta(days=1),dt.time(),tzinfo=tz).astimezone(dt.timezone.utc)
    hours=int((hi-lo).total_seconds()/3600)
    if hours not in (23,24,25):raise ValueError("bad source local-day duration")
    values=[lo+dt.timedelta(hours=i) for i in range(hours)]
    if any((t+dt.timedelta(minutes=30)).astimezone(tz).date()!=day for t in values):
        raise AssertionError("source ERA5 hourly midpoint does not match requested local day")
    return values

def plan(events_path,controls_path):
    ev=read(events_path,2024)
    co=read(controls_path,2023)
    if len(ev)!=48 or len(co)!=1039:
        raise ValueError("expected exactly 48 event days / 1039 preweather 2023 controls from verified E2 run")
    if Counter(r["ba"] for r in ev)!=Counter({"CISO":17,"AZPS":13,"BPAT":18}):
        raise ValueError("frozen local candidate event counts changed")
    if Counter(r["ba"] for r in co)!=Counter({"CISO":352,"AZPS":340,"BPAT":347}):
        raise ValueError("frozen candidate control counts changed")
    hours=defaultdict(set)
    demands=[]
    for role,rows in (("event",ev),("preweather_control",co)):
        for row in rows:
            ba=row["ba"];day=dt.date.fromisoformat(row["local_date"])
            series=utc_hours(ba,day)
            hours[ba].update(series)
            demands.append({"role":role,"ba":ba,"local_date":day.isoformat(),
                 "expected_hour_count":len(series),
                 "utc_first_interval_start":series[0].isoformat(),
                 "utc_last_interval_start":series[-1].isoformat()})
    # All candidate BA×proxy exposure data must cover every requested *hour*,
    # not merely overlapping calendar-day means. Unique UTC dates may be
    # shared by BAs and proxies; they do not imply full 24h demand on each.
    dates=sorted({t.date().isoformat() for s in hours.values() for t in s})
    chunks=[dates[i:i+7] for i in range(0,len(dates),7)]
    counts={ba:len(hours[ba]) for ba in ZONES}
    manifest={"status":"LOCAL_E2_ERA5_ABC_ORIGINAL_HOURLY_ACQUISITION_PLAN_ONLY",
        "original_event_file_sha256":hashlib.sha256(Path(events_path).read_bytes()).hexdigest(),
        "original_controls_file_sha256":hashlib.sha256(Path(controls_path).read_bytes()).hexdigest(),
        "source_local_event_BA_days":len(ev),"source_local_control_BA_days":len(co),
        "expected_BA_hourly_request_counts":counts,
        "unique_UTC_source_dates":len(dates),
        "unique_UTC_source_hour_starts":len({x for s in hours.values() for x in s}),
        "batch_count":len(chunks),"batch_UTC_dates":chunks,
        "required_spatial_proxies":["A","B","C"],
        "reuse_original_spatial_weight_SHA_required":True,
        "ERA5_original_hourly_data_retrieved":False,
        "BA_reporting_timezone_official_historical_verified":False,
        "historical_BA_geography_approved":False,"model_training_permitted":False,
        "original_UTC_main_table_replaced":False,
        "note":"New local-day source-hour plan; do not use original 408 daily aggregate rows as local-hour measurements."}
    return demands,dates,manifest

def write_csv(path,rows):
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--events",required=True)
    p.add_argument("--controls",required=True)
    p.add_argument("--out",required=True)
    args=p.parse_args()
    dest=Path(args.out)
    if dest.exists():p.error("refuse overwriting source-backed plan")
    demands,dates,manifest=plan(args.events,args.controls)
    dest.mkdir(parents=True)
    write_csv(dest/"local_day_required_ERA5_hourly_windows.csv",demands)
    write_csv(dest/"unique_UTC_source_dates.csv",[{"date_utc":d} for d in dates])
    (dest/"local_day_ABC_hourly_ERA5_acquisition_manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:manifest[k] for k in ("source_local_event_BA_days","source_local_control_BA_days",
       "expected_BA_hourly_request_counts","unique_UTC_source_dates","unique_UTC_source_hour_starts","batch_count")},indent=2))
if __name__=="__main__":main()
