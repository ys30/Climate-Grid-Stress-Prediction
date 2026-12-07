#!/usr/bin/env python3
"""Reconcile 12 authentic EIA-930 four-BA 2024 month snapshots.

Input directories are *extracted original GitHub Actions artifacts*, not model
predictions. A mismatched byte, duplicate/missing UTC BA-hour, missing original
API JSON, or wrong source scope aborts the annual packaging.
"""
import argparse
import calendar
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

BAS=("AZPS","BPAT","CISO","SRP")
COLS=("ba","eia_hour_ending_utc","utc_hour_start","original_reported_demand_value",
      "original_value_missing","original_value_nonpositive","original_type")

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def verify_month(root,year,month):
    root=Path(root)
    manifest_path=root/"MANIFEST.json"
    m=json.loads(manifest_path.read_text(encoding="utf-8"))
    if m.get("status")!="real_eia930_monthly_original_source_only":
        raise ValueError("Wrong source status")
    if (m.get("year"),m.get("month"))!=(year,month):
        raise ValueError("Month provenance mismatch")
    if m.get("four_bas")!=list(BAS) or m.get("model_training_authorized") is not False:
        raise ValueError("Invalid BA/source-only admission")
    expected=24*calendar.monthrange(year,month)[1]
    if m.get("expected_total_ba_hours")!=4*expected:
        raise ValueError("Invalid source month expected count")
    source_csv=root/f"EIA930_REAL_FOUR_BA_{year}-{month:02d}.csv"
    if digest(source_csv)!=m.get("source_csv_sha256"):
        raise ValueError("Original source CSV hash mismatch")
    source_info=m.get("source_raw_response_checks",[])
    if len(source_info)!=4 or {x["ba"] for x in source_info}!=set(BAS):
        raise ValueError("Raw response BA provenance mismatch")
    raw=[]
    for ba in BAS:
        name=f"EIA930_RAW_{ba}_{year}-{month:02d}.json"
        p=root/name
        meta=next(x for x in source_info if x["ba"]==ba)
        if digest(p)!=meta["source_raw_api_response_sha256"]:
            raise ValueError("Original API response hash mismatch")
        if meta.get("actual_raw_hour_count")!=expected:
            raise ValueError("Original API hourly source count mismatch")
        raw.append({"ba":ba,"file":name,"sha256":digest(p)})
    with source_csv.open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if tuple(reader.fieldnames or ())!=COLS:
            raise ValueError("Unexpected original source columns")
        rows=list(reader)
    if len(rows)!=4*expected or m.get("actual_total_ba_hours")!=len(rows):
        raise ValueError("Missing annual constituent source hours")
    actual_counts=Counter(r["ba"] for r in rows)
    if actual_counts!={ba:expected for ba in BAS}:
        raise ValueError("Incomplete source BA")
    unique=set()
    miss=0;nonpositive=0
    from datetime import datetime,timedelta
    for row in rows:
        ba=row["ba"]
        if row["original_type"]!="D":
            raise ValueError("Wrong reported source series")
        key=(ba,row["utc_hour_start"])
        if key in unique:
            raise ValueError("Duplicate BA UTC interval")
        unique.add(key)
        start=datetime.strptime(row["utc_hour_start"],"%Y-%m-%dT%H")
        end=datetime.strptime(row["eia_hour_ending_utc"],"%Y-%m-%dT%H")
        if end-start!=timedelta(hours=1) or (start.year,start.month)!=(year,month):
            raise ValueError("Incorrect hour-ending to start offset")
        missing=row["original_value_missing"]=="True"
        nonpos=row["original_value_nonpositive"]=="True"
        if row["original_value_missing"] not in ("True","False") or row["original_value_nonpositive"] not in ("True","False"):
            raise ValueError("Invalid source anomaly flags")
        v=row["original_reported_demand_value"]
        if missing != (v==""):
            raise ValueError("Inconsistent missing-source marker")
        if v:
            import math
            x=float(v)
            if not math.isfinite(x) or nonpos!=(x<=0):
                raise ValueError("Inconsistent nonpositive-source marker")
        elif nonpos:
            raise ValueError("Missing source incorrectly nonpositive")
        miss+=missing;nonpositive+=nonpos
    if miss!=sum(x["missing_source_values"] for x in source_info):
        raise ValueError("Missing-source counter drift")
    if nonpositive!=sum(x["nonpositive_source_values"] for x in source_info):
        raise ValueError("Nonpositive-source counter drift")
    return {"year":year,"month":month,"source_csv":source_csv.name,
            "source_csv_sha256":digest(source_csv),"BA_hours":len(rows),
            "missing_original_values":miss,"nonpositive_original_values":nonpositive,
            "raw_api_sources":raw,"monthly_manifest_sha256":digest(manifest_path)}

def reconcile(base,out,year=2024):
    base=Path(base)
    out=Path(out)
    if out.exists():
        raise FileExistsError("Annual evidence path exists")
    checks=[]
    for month in range(1,13):
        candidate=base/f"{year}-{month:02d}"
        checks.append(verify_month(candidate,year,month))
    total=sum(x["BA_hours"] for x in checks)
    days=366 if calendar.isleap(year) else 365
    if total!=4*days*24:
        raise ValueError("Annual four-BA source count mismatch")
    artifact={"status":"original_EIA930_reported_D_source_year_reconciled",
              "year":year,"BA_codes":list(BAS),"BA_hours":total,
              "months_verified":12,"months":checks,
              "original_publication_time_vintage_verified":False,
              "historical_BA_geography_approved":False,
              "ERA5_hourly_join_verified":False,"model_training_authorized":False,
              "original_Nov26_model_reproduced":False,
              "blind_operational_forecast_verified":False}
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("x",encoding="utf-8") as f:
        json.dump(artifact,f,indent=2)
        f.write("\n")
    return artifact

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--in-dir",required=True)
    p.add_argument("--out",required=True)
    p.add_argument("--year",type=int,default=2024)
    a=p.parse_args()
    r=reconcile(a.in_dir,a.out,year=a.year)
    print(json.dumps({k:v for k,v in r.items() if k!="months"},indent=2))
if __name__=="__main__":
    main()
