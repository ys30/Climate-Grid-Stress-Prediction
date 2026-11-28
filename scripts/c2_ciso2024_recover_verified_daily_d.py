#!/usr/bin/env python3
"""Recover daily observed CISO D from pinned, previously verified 2024 Actions artifact.

Never infer source hours or fill missing observations. Read exact 2024 interval-start
hourly CSV, validate original SHA-256, calendar continuity and D value invariants.
"""
import argparse
import calendar
import csv
import datetime as dt
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA256="375403e3fd278280bf8eb4140661f6dc7ab9102fa7111f2489a05c44f3051d9c"
COLUMNS=("ba","date_utc","daily_peak_mw","hours")

def produce(input_csv,output_dir):
    src=Path(input_csv)
    sha=hashlib.sha256(src.read_bytes()).hexdigest()
    if sha!=EXPECTED_SHA256:
        raise ValueError("archived CISO 2024 D hourly CSV SHA-256 mismatch")
    by_day=defaultdict(dict)
    with src.open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        required={"ba","timestamp_utc","demand_mw","original_source_he_utc"}
        if not reader.fieldnames or required-set(reader.fieldnames):
            raise ValueError("archived EIA source schema mismatch")
        for row in reader:
            if row["ba"]!="CISO":raise ValueError("unexpected BA in archived D")
            stamp=dt.datetime.strptime(row["timestamp_utc"],"%Y-%m-%dT%H:%M:%SZ")
            if stamp.year!=2024:raise ValueError("UTC interval outside archived 2024")
            if row["original_source_he_utc"]!=(stamp+dt.timedelta(hours=1)).strftime("%Y-%m-%dT%H"):
                raise ValueError("hour-ending conversion mismatch")
            val=float(row["demand_mw"])
            if not math.isfinite(val) or val<0:raise ValueError("invalid observed MW")
            day=stamp.date().isoformat()
            if stamp.hour in by_day[day]:raise ValueError("duplicate UTC start hour")
            by_day[day][stamp.hour]=val
    expected=366 if calendar.isleap(2024) else 365
    dates=[(dt.date(2024,1,1)+dt.timedelta(days=i)).isoformat() for i in range(expected)]
    if set(by_day)!=set(dates):raise ValueError("missing calendar dates in archived D")
    if any(set(by_day[d])!=set(range(24)) for d in dates):
        raise ValueError("incomplete or incorrect hourly UTC calendar coverage")
    rows=[{"ba":"CISO","date_utc":day,"daily_peak_mw":max(by_day[day].values()),"hours":24}
          for day in dates]
    folder=Path(output_dir)
    if folder.exists():raise ValueError("output dir exists")
    folder.mkdir(parents=True)
    with (folder/"daily_peak_2024.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=COLUMNS);writer.writeheader();writer.writerows(rows)
    meta={"ba":"CISO","year":2024,"source_sha256":sha,
          "complete_days":len(rows),"unique_hourly_observations":sum(map(len,by_day.values())),
          "source_class":"actual EIA-930 D only, previously archived GitHub Actions artifact",
          "forecast_available":False}
    (folder/"verification.json").write_text(json.dumps(meta,indent=2)+"\\n")
    return meta

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archived_interval_start_d_csv",type=Path)
    p.add_argument("output_dir",type=Path)
    a=p.parse_args()
    print(json.dumps(produce(a.archived_interval_start_d_csv,a.output_dir),indent=2))
if __name__=="__main__":
    main()
