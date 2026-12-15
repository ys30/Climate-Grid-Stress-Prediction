#!/usr/bin/env python3
"""BPA 2023 source-only 5-minute G - interchange - load identity audit.

Only original BPA operator data. No assumption of EIA-BPA equality, no EIA
imputation, no BA geography. Reconciles published column 4/6/7/8/12 (gen),
9 (net interchange), 5 (load). Time-bucket aggregation only diagnostic.
"""
from __future__ import annotations
import argparse,collections,hashlib,json,math,statistics
from pathlib import Path
from datetime import datetime,timezone
from scripts.c2_e3_b2_bpa_eia930_bpat_2023_hourly_contrast import BPA_SHA,sha
COLS={"wind":4,"hydro":6,"fossil_biomass":7,"nuclear":8,"solar":12,
      "load":5,"net_interchange":9}

def quantiles(values):
    sorted_values=sorted(values)
    n=len(sorted_values)
    return {"n":n,"mean_mw":round(statistics.fmean(values),6),
      "median_mw":round(statistics.median(values),6),
      "rmse_mw":round(math.sqrt(statistics.fmean(v*v for v in values)),6),
      "p01_mw":round(sorted_values[int(.01*(n-1))],6),
      "p99_mw":round(sorted_values[int(.99*(n-1))],6),
      "max_abs_mw":round(max(abs(v) for v in values),6)}

def audit(path):
    from openpyxl import load_workbook
    if sha(path)!=BPA_SHA:raise ValueError("Original BPA source hash mismatch")
    wb=load_workbook(path,read_only=True,data_only=True)
    try:
        sh=wb["Data"]
        rows=sh.iter_rows(values_only=True)
        next(rows); header=next(rows)
        for k,col in COLS.items():
            label=str(header[col]).upper()
            if k=="load" and "TOTAL BPA CONTROL AREA LOAD" not in label:raise ValueError("Load col schema mismatch")
            if k=="net_interchange" and "NET INTERCHANGE" not in label:raise ValueError("Interchange schema mismatch")
        count=0
        missing=collections.Counter()
        hourly=collections.defaultdict(list)
        example=[]
        residuals=[]
        for row in rows:
            count+=1
            t=datetime.strptime(str(row[1]),"%m/%d/%y %H:%M").replace(tzinfo=timezone.utc)
            v={}
            for name,index in COLS.items():
                raw=row[index]
                if raw is None or raw=="":
                    missing[name]+=1
                    v[name]=None
                else:
                    try: val=float(raw)
                    except (ValueError,TypeError):val=float("nan")
                    if not math.isfinite(val):
                        missing[name]+=1
                        v[name]=None
                    else:v[name]=val
            # If any published generation category is missing, no implied zero.
            if any(v[k] is None for k in COLS):
                if len(example)<12:example.append({"utc":t.isoformat(),"missing_fields":[k for k in COLS if v[k] is None]})
                continue
            generation=sum(v[k] for k in ("wind","hydro","fossil_biomass","nuclear","solar"))
            residual=generation-v["net_interchange"]-v["load"]
            residuals.append(residual)
            hourly[t.replace(minute=0)].append(residual)
        result={"status":"BPA_2023_NATIVE_GENERATION_INTERCHANGE_LOAD_IDENTITY_ONLY",
            "original_BPA_xlsx_sha256":BPA_SHA,
            "original_5min_rows":count,
            "all_components_finite_5min_rows":len(residuals),
            "component_missing_or_nonfinite_counts":dict(missing),
            "missing_component_examples_max12":example,
            "identity_definition":"wind+hydro+fossil_biomass+nuclear+solar - net_interchange - BPA_load, MW",
            "five_minute_identity_residual":quantiles(residuals) if residuals else None,
            "hourly_identity_residual":quantiles([statistics.fmean(v) for v in hourly.values()]) if hourly else None,
            "complete_hour_bins":sum(len(v)==12 for v in hourly.values()),
            "BPA_EIA_930_identity_proven":False,
            "BPA_SCADA_meter_semantics_independently_certified":False,
            "BPA_EIA_930_75MW_offset_causally_explained":False,
            "historical_BPAT_operational_polygon_admitted":False,
            "ERA5_weights_authorized":False,
            "E3_B2_training_authorized":False}
        return result
    finally:wb.close()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--xlsx",required=True)
    p.add_argument("--out",required=True)
    x=p.parse_args()
    dest=Path(x.out)
    if dest.exists():raise FileExistsError("No overwrite")
    result=audit(x.xlsx)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
