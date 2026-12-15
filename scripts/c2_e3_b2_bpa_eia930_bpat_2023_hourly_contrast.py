#!/usr/bin/env python3
"""Source-only, real BPA 5-min vs EIA-930 BPAT 2023 demand contrast.

BPA is recorded at listed UTC five-minute timestamps, EIA-930 hourly demand at
hour-ending converted to UTC interval-start. BPA timestamps are NOT independently
certified as start/end/instantaneous, so 5-minute arithmetic mean and +-3 hour
lag contrasts remain diagnostic, never measurement equivalence/model admission.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import statistics
from datetime import datetime, timezone, timedelta
from pathlib import Path

BPA_SHA="f24f2bfa3cf6e778e6bc3455c6139ffec687b5f8d6dd4b374c0c4c10cbddfb30"
EIA_SOURCE="derived_from_official_EIA_930_API"
YEAR=2023

def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def bpa_hourly(xlsx):
    from openpyxl import load_workbook
    if sha(xlsx)!=BPA_SHA:raise ValueError("Original BPA XLSX hash changed")
    book=load_workbook(xlsx,read_only=True,data_only=True)
    try:
        if "Data" not in book.sheetnames:raise ValueError("Missing BPA Data worksheet")
        sh=book["Data"]
        rows=sh.iter_rows(values_only=True)
        title=next(rows)
        header=next(rows)
        if "BPA CONTROL AREA" not in str(title[0]) or header[1]!="Date/Time (UTC)" or "TOTAL BPA CONTROL AREA LOAD" not in str(header[5]):
            raise ValueError("BPA control area UTC or MW header missing")
        bins=collections.defaultdict(list)
        seen=set()
        first=None
        last=None
        prev=None
        total=0
        for record in rows:
            total+=1
            ts=datetime.strptime(str(record[1]),"%m/%d/%y %H:%M").replace(tzinfo=timezone.utc)
            if first is None:first=ts
            last=ts
            if ts in seen or (prev is not None and ts-prev!=timedelta(minutes=5)):
                raise ValueError("BPA missing/duplicate/nonsequential five-minute timestamps")
            seen.add(ts)
            prev=ts
            load=float(record[5])
            if not math.isfinite(load) or load<0:
                raise ValueError("Invalid original BPA control-area load; no imputation")
            bins[ts.replace(minute=0) ].append(load)
        if total!=105120 or len(bins)!=8760 or any(len(a)!=12 for a in bins.values()):
            raise ValueError("BPA observed full original five-minute series no longer matches audited counts")
        return ({k:statistics.fmean(v) for k,v in bins.items()},
                {"count_5min":total,"count_hour_bins":len(bins),
                 "source_first_utc":first.isoformat(),"source_last_utc":last.isoformat(),
                 "total_hours_with_12_samples":sum(len(v)==12 for v in bins.values()),
                 "aggregation":"arithmetic_mean_of_12_5minute_MW_samples_by_listed_UTC_hour_DIAGNOSTIC_ONLY"})
    finally:
        book.close()

def eia_hourly(csv_file):
    source=Path(csv_file)
    manifest=source.with_suffix(".manifest.json")
    if not manifest.exists():raise ValueError("EIA derived CSV SHA manifest required")
    meta=json.loads(manifest.read_text())
    if sha(source)!=meta.get("sha256_csv") or meta.get("source_kind")!=EIA_SOURCE or meta.get("target_year")!=YEAR or meta.get("clock_conversion")!="UTC_hour_ending_minus_one_hour":
        raise ValueError("EIA actual source lineage, SHA or UTC hour-ending transformation cannot be verified")
    result={}
    invalid=[]
    with source.open(newline="",encoding="utf-8") as f:
        rows=csv.DictReader(f)
        if not {"ba","timestamp_utc","demand_mw","original_source_he_utc"}.issubset(set(rows.fieldnames or [])):
            raise ValueError("EIA converted CSV columns missing")
        from scripts.c2_eia930_he_to_utc_start import he_to_start
        for row in rows:
            if row["ba"]!="BPAT":raise ValueError("Wrong EIA BA code")
            t=datetime.fromisoformat(row["timestamp_utc"].replace("Z","+00:00"))
            if t.year!=YEAR or t in result: raise ValueError("Duplicate or outside-year EIA timestamp")
            if he_to_start(row["original_source_he_utc"])!=t:raise ValueError("Original EIA hour-ending clock mismatch")
            raw=row["demand_mw"]
            if raw is None or raw.strip()=="":
                value=None
                invalid.append({"utc_start":t.isoformat(),"original":None})
            else:
                try:value=float(raw)
                except (TypeError,ValueError):value=None
                if value is None or not math.isfinite(value) or value<0:
                    invalid.append({"utc_start":t.isoformat(),"original":raw})
                    value=None
            result[t]=value
    if len(result)!=8760:raise ValueError("Expected complete BPAT 2023 EIA UTC hour labels")
    return result,{"observed_hourly_rows":len(result),"missing_or_invalid_demand":len(invalid),"invalid_max20":invalid[:20],"original_converted_csv_sha256":sha(source)}

def metrics(pairs):
    if len(pairs)<100:raise ValueError("Too few paired source observations")
    a=[v[1] for v in pairs]
    b=[v[2] for v in pairs]
    # x=EIA hourly; y=BPA five-minute hourly mean; report BPA minus EIA.\n    errors=[y-x for x,y in zip(a,b)]
    mean_a=statistics.fmean(a)
    mean_b=statistics.fmean(b)
    sxx=sum((x-mean_a)**2 for x in a)
    syy=sum((y-mean_b)**2 for y in b)
    corr=sum((x-mean_a)*(y-mean_b) for x,y in zip(a,b))/math.sqrt(sxx*syy) if sxx and syy else None
    pct=[(y-x)/x*100 for x,y in zip(a,b) if x>0]
    return {"n_paired_hours":len(pairs),
        "bpa_hourly_mean_mw":round(mean_b,5),
        "eia_hourly_mean_mw":round(mean_a,5),
        "bpa_minus_eia_mean_mw":round(statistics.fmean(errors),5),
        "bpa_minus_eia_median_mw":round(statistics.median(errors),5),
        "mean_absolute_difference_mw":round(statistics.fmean(abs(v) for v in errors),5),
        "root_mean_square_difference_mw":round(math.sqrt(statistics.fmean(v*v for v in errors)),5),
        "mean_relative_difference_percent_denominator_eia":round(statistics.fmean(pct),5) if pct else None,
        "pearson_correlation":round(corr,8) if corr is not None else None}

def run(bpa_xlsx,eia_csv):
    bpa,bpa_meta=bpa_hourly(bpa_xlsx)
    eia,eia_meta=eia_hourly(eia_csv)
    # 'shift' is EIA timestamp relative to BPA clock hour, not assumed actual correction.
    scenarios={}
    monthly={}
    baseline=[]
    for shift in range(-3,4):
        pairs=[]
        for t,v in bpa.items():
            # EIA 2023 UTC year is distinct from BPA local-calendar 2023
            # no synthetic padding outside directly observed time overlap.
            other=eia.get(t+timedelta(hours=shift))
            if other is None:continue
            pairs.append((t,other,v))
        scenarios[str(shift)]=metrics(pairs)
        if shift==0:
            baseline=pairs
    for month in range(1,13):
        p=[r for r in baseline if r[0].month==month]
        monthly[str(month)]=metrics(p) if len(p)>=100 else {"n_paired_hours":len(p)}
    return {"status":"BPAT_2023_INDEPENDENT_BPA_EIA930_DEMAND_SOURCE_DIAGNOSTIC_NO_MODEL_ADMISSION",
      "BPA_xlsx_sha256":BPA_SHA,
      "BPA_source":bpa_meta,
      "EIA_source":eia_meta,
      "EIA_hour_semantics":"original_EIA_hour_ending_minus_1hr_UTC_interval_start",
      "BPA_5min_semantics":"listed_UTC_source_instant; interval_start_end_NOT_verified",
      "paired_baseline_UTC_hours":len(baseline),
      "diagnostic_shift_scenarios_EIA_timestamp_minus_BPA_hour":scenarios,
      "baseline_shift_zero_months":monthly,
      "reported_measurement_units_MW":True,
      "BPA_and_EIA_measurement_equivalence_verified":False,
      "BPA_5minute_sample_integration_interpretation_verified":False,
      "historical_BPAT_operational_polygon_admitted":False,
      "ERA5_spatial_weights_authorized":False,
      "E3_B2_model_training_authorized":False}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--bpa-xlsx",required=True)
    p.add_argument("--eia-csv",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    dest=Path(a.out)
    if dest.exists():raise FileExistsError("Refuse overwriting independent source evidence")
    result=run(a.bpa_xlsx,a.eia_csv)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__": main()
