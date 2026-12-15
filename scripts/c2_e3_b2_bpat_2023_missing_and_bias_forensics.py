#!/usr/bin/env python3
"""Forensic diagnostics of BPAT 2023 source bias and missing EIA hours.

Source-only BPA five-minute control-area load vs EIA-930 BPAT demand.
All EIA nulls stay null; BPA at null EIA timestamps is context, NOT fill.
"""
from __future__ import annotations
import argparse, collections, hashlib, json, math, statistics
from datetime import datetime, timedelta, timezone
from pathlib import Path
from scripts.c2_e3_b2_bpa_eia930_bpat_2023_hourly_contrast import (
    BPA_SHA, bpa_hourly, eia_hourly, metrics, sha,
)

def brief(pairs):
    if len(pairs)<10: return {"n":len(pairs)}
    differences=[b-e for _,e,b in pairs]
    evalues=[e for _,e,_ in pairs]
    avg_e=statistics.fmean(evalues)
    avg_d=statistics.fmean(differences)
    sxx=sum((v-avg_e)**2 for v in evalues)
    slope=sum((e-avg_e)*(d-avg_d) for e,d in zip(evalues,differences))/sxx if sxx>0 else None
    return {"n":len(pairs),
        "mean_BPA_minus_EIA_mw":round(avg_d,5),
        "median_BPA_minus_EIA_mw":round(statistics.median(differences),5),
        "std_BPA_minus_EIA_mw":round(statistics.stdev(differences),5),
        "mean_BPA_minus_EIA_percent_EIA":round(statistics.fmean(100*(b-e)/e for _,e,b in pairs if e>0),5),
        "slope_of_difference_vs_EIA_load":round(slope,8) if slope is not None else None}

def missing_runs(eia,bpa):
    missing=sorted(t for t,v in eia.items() if v is None)
    groups=[]
    for t in missing:
        if not groups or t-groups[-1][-1]!=timedelta(hours=1):groups.append([t])
        else:groups[-1].append(t)
    return [{"first_EIA_UTC_start":group[0].isoformat(),
             "last_EIA_UTC_start":group[-1].isoformat(),
             "n_consecutive_missing_EIA_hours":len(group),
             "BPA_listed_UTC_hour_present_count":sum(t in bpa for t in group),
             "BPA_hourly_mean_at_missing_EIA_hours_MW_DIAGNOSTIC_ONLY":[
                 {"utc":t.isoformat(),"BPA_mean_MW":round(bpa[t],5)} for t in group if t in bpa],
             "EIA_source_values_left_missing":True} for group in groups]

def run(bpa_file,eia_file):
    bpa,bmeta=bpa_hourly(bpa_file)
    eia,emeta=eia_hourly(eia_file)
    pairs=sorted([(t,eia[t],b) for t,b in bpa.items() if t in eia and eia[t] is not None])
    if len(pairs)!=8728 or sum(v is None for v in eia.values())!=24:
        raise ValueError("BPAT 2023 source snapshot changed: manual evidence review required")
    deltas=[b-e for _,e,b in pairs]
    diagnostics={}
    diagnostics["overall"]=brief(pairs)
    diagnostics["by_month_UTC"]={str(m):brief([v for v in pairs if v[0].month==m]) for m in range(1,13)}
    diagnostics["by_UTC_hour"]={str(h):brief([v for v in pairs if v[0].hour==h]) for h in range(24)}
    rank=sorted(pairs,key=lambda x:x[1])
    groups={}
    for q in range(5):
        a=len(rank)*q//5
        b=len(rank)*(q+1)//5
        segment=rank[a:b]
        groups[str(q+1)]={"EIA_load_min_MW":round(segment[0][1],5),
                          "EIA_load_max_MW":round(segment[-1][1],5),
                          **brief(segment)}
    diagnostics["by_EIA_load_quintile"]=groups
    delta_sorted=sorted(deltas)
    diagnostics["absolute_source_discrepancy_quantiles_mw"]={
        "p05":round(delta_sorted[int(0.05*(len(delta_sorted)-1))],5),
        "p50":round(statistics.median(delta_sorted),5),
        "p95":round(delta_sorted[int(0.95*(len(delta_sorted)-1))],5)}
    missing=missing_runs(eia,bpa)
    if sum(x["n_consecutive_missing_EIA_hours"] for x in missing)!=24:
        raise ValueError("Missing-hour groups do not reconcile")
    return {"status":"BPAT_2023_BPA_EIA_MISSING_HOUR_AND_BIAS_FORENSIC_NO_MODEL_ADMISSION",
        "source_BPA_original_sha256":BPA_SHA,
        "source_EIA_converted_sha256":sha(eia_file),
        "EIA_source_invalid_or_missing":emeta["missing_or_invalid_demand"],
        "paired_hour_count":len(pairs),
        "BPA_source_UTC_first":bmeta["source_first_utc"],
        "BPA_source_UTC_last":bmeta["source_last_utc"],
        "missing_EIA_runs":missing,
        "diagnostics":diagnostics,
        "BPA_value_inserted_into_EIA_source":False,
        "BPA_EIA_measurement_equivalence_approved":False,
        "BA_operational_geography_admitted":False,
        "ERA5_weights_authorized":False,
        "E3_B2_training_authorized":False}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--bpa-xlsx",required=True)
    p.add_argument("--eia-csv",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    dst=Path(a.out)
    if dst.exists():raise FileExistsError("Refuse overwrite")
    result=run(a.bpa_xlsx,a.eia_csv)
    dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({"status":result["status"],"paired_hours":result["paired_hour_count"],
        "missing_EIA_runs":result["missing_EIA_runs"],
        "overall":result["diagnostics"]["overall"],
        "by_EIA_load_quintile":result["diagnostics"]["by_EIA_load_quintile"],
        "by_UTC_hour":result["diagnostics"]["by_UTC_hour"]},indent=2))

if __name__=="__main__":main()
