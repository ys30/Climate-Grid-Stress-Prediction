#!/usr/bin/env python3
"""Original EIA-930 BPAT 2023 D/NG/TI vs BPA source-balance decomposition.

Preserves all hourly source values including null/negative. EIA types D, NG,
TI are distinct and only joined by their verified original UTC hour-ending
labels minus one hour. BPA five-minute samples grouped by listed UTC hour
only diagnostically. No geographic/model admission.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,math,os,statistics
from collections import Counter,defaultdict
from datetime import datetime,timezone,timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from scripts.c2_eia930_he_to_utc_start import he_to_start
from scripts.c2_e3_b2_bpa_eia930_bpat_2023_hourly_contrast import BPA_SHA,sha

URL="https://api.eia.gov/v2/electricity/rto/region-data/data/"
TYPES=("D","NG","TI")
START="2023-01-01T00"
END="2024-01-01T00"

def fetch_source(key):
    rows=[]
    total=None
    while total is None or len(rows)<total:
        params=[("api_key",key),("frequency","hourly"),("data[0]","value"),
          ("facets[respondent][]","BPAT")]
        params.extend(("facets[type][]",t) for t in TYPES)
        params.extend([("start",START),("end",END),
          ("sort[0][column]","period"),("sort[0][direction]","asc"),
          ("sort[1][column]","type"),("sort[1][direction]","asc"),
          ("offset",str(len(rows))),("length","5000")])
        try:
            with urlopen(Request(URL+"?"+urlencode(params),headers={"User-Agent":"Climate-Grid-C2-D-NG-TI-original-audit/1.0"}),timeout=90) as f:
                response=json.load(f)
        except HTTPError as exc:
            raise RuntimeError("EIA HTTP status "+str(exc.code)+"; credential URL suppressed") from None
        except (URLError,TimeoutError,OSError,ValueError) as exc:
            raise RuntimeError("EIA transport/JSON error "+type(exc).__name__+"; credential URL suppressed") from None
        payload=response.get("response")
        if not isinstance(payload,dict) or not isinstance(payload.get("data"),list):raise RuntimeError("Unexpected EIA source schema")
        count=int(payload.get("total",-1))
        if total is None:total=count
        if count!=total:raise RuntimeError("EIA source pagination total changed")
        batch=payload["data"]
        if not batch:raise RuntimeError("Empty EIA source page")
        for r in batch:
            if r.get("respondent")!="BPAT" or r.get("type") not in TYPES:raise ValueError("Unexpected BA or source type")
            if not isinstance(r.get("period"),str):raise ValueError("Missing original period")
            rows.append({"source_period_utc":r["period"],"type":r["type"],
                         "source_raw_value":"" if r.get("value") is None else str(r["value"])})
        if len(rows)>total:raise RuntimeError("Original EIA result count exceeded")
    return rows

def save_source(rows,path):
    if path.exists():raise FileExistsError("Cannot replace original source CSV")
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="") as h:
        w=csv.DictWriter(h,fieldnames=["source_period_utc","type","source_raw_value"])
        w.writeheader();w.writerows(rows)
    return sha(path)

def load_source(rows):
    data=defaultdict(dict);source_counts=Counter();seen=set()
    for row in rows:
        t=he_to_start(row["source_period_utc"])
        if t.year!=2023:continue
        typ=row["type"];key=(t,typ)
        if key in seen:raise ValueError("EIA duplicate source type and UTC hour")
        seen.add(key);source_counts[typ]+=1
        raw=row["source_raw_value"]
        if raw=="":
            value=None
        else:
            try:value=float(raw)
            except ValueError:value=None
            if value is not None and not math.isfinite(value):value=None
        data[t][typ]=value
    return data,source_counts

def bpa_hour_components(workbook):
    from openpyxl import load_workbook
    if sha(workbook)!=BPA_SHA:raise ValueError("BPA authentic original SHA mismatch")
    wb=load_workbook(workbook,read_only=True,data_only=True)
    try:
        r=wb["Data"].iter_rows(values_only=True)
        next(r);headers=next(r)
        if headers[1]!="Date/Time (UTC)" or "TOTAL BPA CONTROL AREA LOAD" not in str(headers[5]) or "NET INTERCHANGE" not in str(headers[9]):
            raise ValueError("Unexpected BPA original UTC/SCADA column positions")
        grouped=defaultdict(list);n=0
        for x in r:
            n+=1
            t=datetime.strptime(x[1],"%m/%d/%y %H:%M").replace(tzinfo=timezone.utc)
            vals=[float(x[j]) for j in (4,6,7,8,12,9,5)]
            if not all(math.isfinite(v) for v in vals):raise ValueError("Nonfinite BPA source components")
            grouped[t.replace(minute=0)].append((sum(vals[:5]),vals[5],vals[6]))
        if n!=105120 or len(grouped)!=8760 or any(len(v)!=12 for v in grouped.values()):
            raise ValueError("BPA native-source completeness differs from prior SHA-pinned review")
        return {t:tuple(statistics.fmean(v[j] for v in group) for j in range(3)) for t,group in grouped.items()}
    finally:wb.close()

def mean(x):return round(statistics.fmean(x),6) if x else None
def describe(values):
    if not values:return {"n":0}
    return {"n":len(values),"mean_mw":mean(values),"median_mw":round(statistics.median(values),6),
      "rmse_mw":round(math.sqrt(statistics.fmean(v*v for v in values)),6),
      "mean_absolute_mw":mean([abs(v) for v in values])}

def audit(eia,bpa):
    series,counts=load_source(eia)
    bpa_values=bpa_hour_components(bpa)
    if counts["D"]!=8760:raise ValueError("EIA original D label count changed")
    if any(counts[typ]>8760 for typ in TYPES):raise ValueError("EIA type duplicate coverage impossible")
    types_missing={typ:sum(1 for d in series.values() if d.get(typ) is None) for typ in TYPES}
    type_labels_missing={typ:8760-counts[typ] for typ in TYPES}
    complete=[]
    native_eia=[]
    deficits=[]
    for t,d in sorted(series.items()):
        if all(d.get(x) is not None for x in TYPES):
            native_eia.append((t,d["NG"]-d["TI"]-d["D"]))
        else:
            deficits.append({"utc_start":t.isoformat(),
              "types_missing":[x for x in TYPES if d.get(x) is None],
              "BPA_present_at_listed_utc_hour":t in bpa_values})
        if t not in bpa_values or any(d.get(x) is None for x in TYPES):continue
        bg,bi,bl=bpa_values[t]
        gen_delta=bg-d["NG"]
        interchange_delta=bi-d["TI"]
        bpa_resid=bg-bi-bl
        eia_resid=d["NG"]-d["TI"]-d["D"]
        demand_delta=bl-d["D"]
        # exact decomposition: dBPA-dEIA = (gBPA-NG_EIA)-(IBPA-TI_EIA)-rBPA+rEIA
        rhs=gen_delta-interchange_delta-bpa_resid+eia_resid
        if abs(demand_delta-rhs)>1e-7:raise ArithmeticError("Component decomposition failed")
        complete.append({"ts":t,"generation_delta":gen_delta,"interchange_delta":interchange_delta,
            "BPA_balance_residual":bpa_resid,"EIA_balance_residual":eia_resid,
            "demand_delta":demand_delta})
    # If no joined three-type hours exist, preserve source coverage evidence; do not invent TI=0.
    def dstat(part):
        return {"n":len(part),
          "generation_BPA_minus_EIA":describe([r["generation_delta"] for r in part]),
          "interchange_BPA_minus_EIA":describe([r["interchange_delta"] for r in part]),
          "BPA_source_balance_residual":describe([r["BPA_balance_residual"] for r in part]),
          "EIA_source_balance_residual":describe([r["EIA_balance_residual"] for r in part]),
          "BPA_minus_EIA_reported_demand":describe([r["demand_delta"] for r in part])}
    return {"status":"EIA930_BPAT_2023_D_NG_TI_SOURCE_NATIVE_AND_BPA_COMPONENT_CONTRAST_ONLY",
       "EIA_type_hour_counts":{typ:counts[typ] for typ in TYPES},
       "EIA_type_hour_labels_absent":type_labels_missing,
       "EIA_nonfinite_or_null_counts":types_missing,
       "TI_coverage_complete":counts["TI"]==8760,
       "EIA_native_identity_NG_minus_TI_minus_D":describe([v for _,v in native_eia]),
       "EIA_absent_or_invalid_any_type_first40":deficits[:40],
       "EIA_absent_or_invalid_any_type_count":len(deficits),
       "BPA_2023_original_xlsx_sha256":BPA_SHA,
       "complete_EIA_and_BPA_joint_hour_counts":len(complete),
       "paired_component_source_differences":dstat(complete),
       "UTC_monthly_component_differences":{str(m):dstat([r for r in complete if r["ts"].month==m]) for m in range(1,13)},
       "definition":"generation and interchange source differences decomposed algebraically, not causal attribution",
       "EIA_negative_TI_allowed":True,
       "EIA_reported_source_values_unchanged":True,
       "BPA_5min_timestamp_physical_semantics_approved":False,
       "BPA_EIA_cross_publisher_meter_independence_proven":False,
       "historical_BPAT_boundary_approved":False,
       "ERA5_weights_authorized":False,"E3_B2_training_authorized":False}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--eia-out",type=Path,required=True)
    ap.add_argument("--bpa-xlsx",type=Path,required=True)
    ap.add_argument("--report-out",type=Path,required=True)
    a=ap.parse_args()
    key=os.environ.get("EIA_API_KEY","").strip()
    if not key:ap.error("Official EIA API secret required")
    rows=fetch_source(key)
    source_digest=save_source(rows,a.eia_out)
    result=audit(rows,a.bpa_xlsx)
    result["EIA_raw_three_type_csv_sha256"]=source_digest
    result["EIA_source_route"]=URL
    result["EIA_original_hour_ending_date_range"]={"start":START,"end":END}
    a.report_out.parent.mkdir(parents=True,exist_ok=True)
    if a.report_out.exists():raise FileExistsError("Refuse overwrite")
    a.report_out.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="UTC_monthly_component_differences"},indent=2))
if __name__=="__main__":main()
