#!/usr/bin/env python3
"""Independent BPA source UTC-label/5-minute record audit; no EIA equivalence.

Strictly observational: original 2023 BPA workbook, UTC column, TOTAL BPA
CONTROL AREA LOAD. Never invent/extrapolate timestamps or repair source values.
"""
from __future__ import annotations
import argparse,collections,hashlib,json,math
from pathlib import Path
from datetime import datetime,timezone,timedelta
SHA="f24f2bfa3cf6e778e6bc3455c6139ffec687b5f8d6dd4b374c0c4c10cbddfb30"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--xlsx",required=True)
    p.add_argument("--out",required=True)
    args=p.parse_args()
    from openpyxl import load_workbook
    path=Path(args.xlsx)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA:
        raise ValueError("Official BPA 2023 original file SHA changed; require source review")
    book=load_workbook(path,read_only=True,data_only=True)
    if "Data" not in book.sheetnames:
        raise ValueError("Authentic workbook Data worksheet missing")
    original_worksheet_names=list(book.sheetnames)
    sheet=book["Data"]
    observations=0
    first=None
    last=None
    last_t=None
    prev=None
    dup=0
    nonfive=0
    missing=0
    negative=0
    nonnumeric=0
    nonfinite=0
    cases=[]
    hour_bins=collections.Counter()
    for i,row in enumerate(sheet.iter_rows(values_only=True),start=1):
        if i==1:
            if "BPA CONTROL AREA" not in str(row[0]):
                raise ValueError("Unexpected original source title")
            continue
        if i==2:
            if row[1]!="Date/Time (UTC)" or "TOTAL BPA CONTROL AREA LOAD" not in str(row[5]):
                raise ValueError("Original UTC timestamp or control-area load column unavailable")
            continue
        observations+=1
        utc=row[1]
        if not isinstance(utc,str):
            raise ValueError("Unexpected UTC source timestamp type at row "+str(i))
        t=datetime.strptime(utc,"%m/%d/%y %H:%M").replace(tzinfo=timezone.utc)
        if first is None:first=t
        last=t
        if prev is not None:
            if t<=prev:dup+=1
            if t-prev!=timedelta(minutes=5):
                nonfive+=1
                if len(cases)<12:cases.append({"row":i,"error":"non_five_minute_UTC_step","previous":prev.isoformat(),"current":t.isoformat()})
        prev=t
        val=row[5]
        if val is None or val=="":
            missing+=1
            if len(cases)<12:cases.append({"row":i,"error":"missing_BPA_control_area_load","utc":t.isoformat()})
        else:
            try:
                v=float(val)
            except (TypeError,ValueError):
                nonnumeric+=1
                if len(cases)<12:cases.append({"row":i,"error":"nonnumeric_BPA_control_area_load","utc":t.isoformat()})
            else:
                if not math.isfinite(v):nonfinite+=1
                if v<0:negative+=1
                if not math.isfinite(v) or v<0:
                    if len(cases)<12:cases.append({"row":i,"error":"nonfinite_or_negative_BPA_load","utc":t.isoformat(),"value":str(val)})
        hour_bins[t.replace(minute=0)]+=1
    book.close()
    report={"status":"BPA_2023_OFFICIAL_FIVE_MINUTE_UTC_SOURCE_AUDIT_NOT_EIA_CROSSWALK",
      "original_workbook_sha256":SHA,"source_data_rows":observations,"original_all_worksheet_names":original_worksheet_names,
      "first_utc":first.isoformat() if first else None,
      "last_utc":last.isoformat() if last else None,
      "timestamps_not_in_increasing_order":dup,
      "nonconsecutive_five_minute_utc_steps":nonfive,
      "unique_utc_hour_bins":len(hour_bins),
      "hours_with_exactly_12_entries":sum(n==12 for n in hour_bins.values()),
      "hours_not_exactly_12_entries":sum(n!=12 for n in hour_bins.values()),
      "missing_control_area_load_rows":missing,
      "nonnumeric_control_area_load_rows":nonnumeric,
      "nonfinite_control_area_load_rows":nonfinite,
      "negative_control_area_load_rows":negative,
      "anomaly_examples_max12":cases,
      "BPA_source_operational_definition_verified":False,
      "EIA_930_BPAt_load_equivalence_proven":False,
      "UTC_5minute_to_EIA_hour_aggregation_approved":False,
      "historical_BPAT_BAA_polygon_admitted":False,
      "ERA5_weighting_authorized":False,
      "E3_B2_model_training_authorized":False}
    dest=Path(args.out)
    if dest.exists():raise FileExistsError("No evidence overwrite")
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
