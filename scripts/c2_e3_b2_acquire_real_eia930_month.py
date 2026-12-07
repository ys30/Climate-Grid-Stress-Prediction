#!/usr/bin/env python3
"""Acquire a REAL EIA-930 BA reported-D month, retaining source anomalies.

Each BA/month fits under the EIA v2 5,000-row API limit. The raw JSON response
bytes are retained separately with their digest; no weather join or model fit.
Dates are UTC interval-start days; EIA periods identify hour-END timestamps.
"""
import argparse
import calendar
import csv
import hashlib
import json
import math
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from src.c2_eia930_probe import BASE, BAS, build_url

def expected_labels(year,month):
    if not 2020<=year<=2026 or not 1<=month<=12:
        raise ValueError("Invalid EIA month")
    days=calendar.monthrange(year,month)[1]
    first=datetime(year,month,1,tzinfo=timezone.utc)+timedelta(hours=1)
    return [first+timedelta(hours=h) for h in range(days*24)]

def parse_month_response(raw,ba,year,month):
    doc=json.loads(raw)
    if doc.get("error"):
        raise ValueError("EIA responded with an error")
    response=doc.get("response",{})
    records=response.get("data",[])
    if not isinstance(records,list) or int(response.get("total",-1))!=len(records):
        raise ValueError("Missing API pagination or data")
    expected=expected_labels(year,month)
    wanted={x.strftime("%Y-%m-%dT%H") for x in expected}
    indexed={}
    for row in records:
        if row.get("respondent")!=ba or row.get("type")!="D":
            raise ValueError("Wrong BA/type in EIA original response")
        period=str(row.get("period",""))
        if period not in wanted or period in indexed:
            raise ValueError("Duplicate/out-of-month EIA UTC hour-ending label")
        indexed[period]=row
    if set(indexed)!=wanted:
        raise ValueError("EIA monthly source missing UTC hour-ending labels")
    result=[]
    counts={"missing_source_values":0,"nonpositive_source_values":0}
    for h in expected:
        label=h.strftime("%Y-%m-%dT%H")
        source=indexed[label]
        raw_value=source.get("value")
        missing=raw_value is None or str(raw_value).strip()==""
        nonpositive=False
        if missing:
            counts["missing_source_values"]+=1
            value=""
        else:
            try:
                val=float(raw_value)
            except (TypeError,ValueError) as exc:
                raise ValueError("Non-numeric EIA source value") from exc
            if not math.isfinite(val):
                raise ValueError("Nonfinite EIA source value")
            nonpositive=val<=0
            counts["nonpositive_source_values"]+=int(nonpositive)
            value=str(raw_value)
        result.append({
            "ba":ba,"eia_hour_ending_utc":label,
            "utc_hour_start":(h-timedelta(hours=1)).strftime("%Y-%m-%dT%H"),
            "original_reported_demand_value":value,
            "original_value_missing":str(missing),
            "original_value_nonpositive":str(nonpositive),
            "original_type":"D",
        })
    return result,counts

def acquire(year,month,out):
    out=Path(out)
    if out.exists():
        raise FileExistsError("Use a new output folder for every live API snapshot")
    out.mkdir(parents=True)
    labels=expected_labels(year,month)
    start=labels[0].strftime("%Y-%m-%dT%H")
    end=labels[-1].strftime("%Y-%m-%dT%H")
    all_rows=[]
    report=[]
    for ba in BAS:
        url=build_url(start,end,ba,os.getenv("EIA_API_KEY"))
        with urlopen(Request(url,headers={
            "User-Agent":"ClimateGridStressC2-E3-B2-real-month/1.0",
            "Accept":"application/json"}),timeout=90) as conn:
            raw=conn.read()
        rows,anomalies=parse_month_response(raw,ba,year,month)
        raw_path=out/("EIA930_RAW_"+ba+"_"+f"{year}-{month:02d}"+".json")
        raw_path.write_bytes(raw)
        all_rows.extend(rows)
        report.append({
            "ba":ba,"source_raw_api_response_sha256":hashlib.sha256(raw).hexdigest(),
            "actual_raw_hour_count":len(rows),**anomalies,
        })
    csv_path=out/("EIA930_REAL_FOUR_BA_"+f"{year}-{month:02d}"+".csv")
    with csv_path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(all_rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(all_rows)
    manifest={
        "status":"real_eia930_monthly_original_source_only",
        "source_endpoint":BASE,
        "year":year,"month":month,
        "hour_ending_first":start,"hour_ending_last":end,
        "source_snapshot_not_original_historical_publication_vintage":True,
        "hour_ending_to_interval_start_subtract_hours":1,
        "four_bas":list(BAS),
        "expected_total_ba_hours":len(labels)*len(BAS),
        "actual_total_ba_hours":len(all_rows),
        "source_csv_sha256":hashlib.sha256(csv_path.read_bytes()).hexdigest(),
        "source_raw_response_checks":report,
        "source_missing_or_nonpositive_values_retained_not_imputed":True,
        "BA_geometry_historically_approved":False,
        "real_ERA5_join_verified":False,
        "model_training_authorized":False,
        "original_Nov26_prediction_ZIP_reproduced":False,
        "blind_heldout_study":False,
    }
    (out/"MANIFEST.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    return manifest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--year",type=int,required=True)
    p.add_argument("--month",type=int,required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    print(json.dumps(acquire(a.year,a.month,a.out),indent=2))
if __name__=="__main__":
    main()
