#!/usr/bin/env python3
"""CISO 2024 audited EIA actual-D versus independent published D/DF score coverage.

This compares *counts* and source means only; the external scorecard uses EIA
Data Date and >=20 valid hours, so this cannot identify missing DF timestamps.
"""
import argparse
import calendar
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

SOURCE_SHA256 = "375403e3fd278280bf8eb4140661f6dc7ab9102fa7111f2489a05c44f3051d9c"
EXTERNAL_BLOB_SHA = "195c0a0534e4436b54c4f28bf95b6900921a1dbe"

def reconcile(actual_csv, published_monthly_csv, require_source_hash=True):
    actual_csv=Path(actual_csv)
    digest=hashlib.sha256(actual_csv.read_bytes()).hexdigest()
    if require_source_hash and digest!=SOURCE_SHA256:
        raise ValueError("EIA 2024 D source SHA-256 differs from archived verified file")
    grouped=defaultdict(list)
    with actual_csv.open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if {"ba","timestamp_utc","demand_mw"}-set(reader.fieldnames or []):
            raise ValueError("actual D CSV schema mismatch")
        seen=set()
        for row in reader:
            day=row["timestamp_utc"]
            if row["ba"]!="CISO" or not (day.startswith("2024-") and day.endswith("Z")):
                raise ValueError("actual D has unexpected BA/year/timestamp")
            if day in seen:raise ValueError("duplicate source hour")
            seen.add(day)
            grouped[day[:7]].append(float(row["demand_mw"]))
    external={}
    with Path(published_monthly_csv).open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        need={"month","scored_days","scored_hours","under_forecast_day_share","mape","bias_pct"}
        if need-set(reader.fieldnames or []):raise ValueError("external scoring schema mismatch")
        for row in reader:
            if row["month"] in external:raise ValueError("duplicate external score month")
            external[row["month"]]=row
    months=[f"2024-{i:02d}" for i in range(1,13)]
    if set(grouped)!=set(months) or set(external)!=set(months):
        raise ValueError("missing or extra source or external month")
    rows=[]
    for key in months:
        month=int(key[-2:])
        values=grouped[key]
        days=calendar.monthrange(2024,month)[1]
        if len(values)!=days*24:raise ValueError("incomplete original CISO D hours: "+key)
        other=external[key]
        scored_hours=int(other["scored_hours"]);scored_days=int(other["scored_days"])
        if not(0<=scored_hours<=len(values) and 0<=scored_days<=days):
            raise ValueError("external month scored count outside range")
        rows.append({"month":key,"real_D_hours":len(values),
                     "external_DF_scored_hours":scored_hours,
                     "unscored_hour_count_difference":len(values)-scored_hours,
                     "real_D_calendar_days":days,"external_scored_days":scored_days,
                     "unscored_day_count_difference":days-scored_days,
                     "real_D_mean_MW":round(sum(values)/len(values),6),
                     "external_peak_underforecast_fraction":float(other["under_forecast_day_share"]),
                     "external_hourly_mape":float(other["mape"]),
                     "external_hourly_bias_pct":float(other["bias_pct"])})
    return {"year":2024,"ba":"CISO","real_D_sha256":digest,
            "external_source_GitHub_blob_sha":EXTERNAL_BLOB_SHA,
            "monthly_rows":rows,
            "summary":{"real_D_hours":sum(x["real_D_hours"] for x in rows),
                       "external_scored_hours":sum(x["external_DF_scored_hours"] for x in rows),
                       "count_difference":sum(x["unscored_hour_count_difference"] for x in rows),
                       "external_scored_days":sum(x["external_scored_days"] for x in rows),
                       "complete_D_days":366},
            "caution":"Different Data Date and 20h vs 24h rules; differences are NOT identified missing DF hourly observations"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("actual_d_csv",type=Path)
    p.add_argument("external_monthly_csv",type=Path)
    p.add_argument("output_dir",type=Path)
    a=p.parse_args()
    result=reconcile(a.actual_d_csv,a.external_monthly_csv)
    a.output_dir.mkdir(parents=True,exist_ok=True)
    (a.output_dir/"reconciliation.json").write_text(
        json.dumps({k:v for k,v in result.items() if k!="monthly_rows"},indent=2)+"\n")
    with (a.output_dir/"monthly_reconciliation.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(result["monthly_rows"][0]))
        writer.writeheader();writer.writerows(result["monthly_rows"])
    print(json.dumps(result["summary"],indent=2))
if __name__=="__main__":
    main()
