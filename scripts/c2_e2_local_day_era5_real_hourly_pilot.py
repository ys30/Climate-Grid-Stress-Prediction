#!/usr/bin/env python3
"""First-source-day REAL ARCO ERA5 hourly A/B/C pilot for the local E2 plan.

Does not claim full cohort coverage. Reuses original immutable A/B/C weights.
Persists original hourly source values (UTC interval-start), NOT UTC daily means.
"""
import argparse,csv,hashlib,json,math
from collections import Counter
from datetime import datetime,timedelta,timezone
from pathlib import Path
from scripts.c2_e2_real_abc_event_pair_pilot import assert_weights,BAS
from src.c2_era5_24h_exploratory import calculate_24
from src.c2_era5_full_grid_one_hour import load_exploratory_weights
from src.c2_era5_public_probe import STORE

def pilot(plan_path,weights,source_c_manifest,out):
    manifest=json.loads(Path(plan_path).read_text())
    if manifest.get("status")!="LOCAL_E2_ERA5_ABC_ORIGINAL_HOURLY_ACQUISITION_PLAN_ONLY" or manifest.get("ERA5_original_hourly_data_retrieved") is not False:
        raise ValueError("unexpected local-day hourly source plan")
    days=[d for batch in manifest["batch_UTC_dates"] for d in batch]
    if len(days)!=manifest["unique_UTC_source_dates"] or len(set(days))!=len(days):
        raise ValueError("source dates duplicate or incomplete")
    day=days[0]  # explicitly only ONE real UTC source day for pilot
    weight_sha=assert_weights(weights)
    cmeta=json.loads(Path(source_c_manifest).read_text())
    if cmeta.get("weight_csv_sha256")!=weight_sha["C"] or cmeta.get("model_training_permitted") is not False or cmeta.get("actual_customers_or_load_distribution_observed") is not False:
        raise ValueError("unapproved population proxy lineage changed")
    groups={}
    for tag,path in zip("ABC",weights):
        groups.update({f"{tag}_{ba}":cells for ba,cells in load_exploratory_weights(path).items()})
    import xarray as xr
    ds=xr.open_zarr(STORE,chunks=None,storage_options={"token":"anon"})
    hourly,meta=calculate_24(ds,groups,day+"T00:00:00Z")
    if meta.get("contiguous_UTC_hours_verified") is not True or len(hourly)!=24*12:
        raise ValueError("real source incomplete")
    seen=set();clean=[]
    for row in hourly:
        tag,separator,ba=row["ba"].partition("_")
        if tag not in "ABC" or separator!="_" or ba not in BAS:
            raise ValueError("invalid BA or proxy label")
        if row["historical_weather_exposure_approved"] is not False:
            raise ValueError("unapproved geography unexpectedly admitted")
        stamp=datetime.fromisoformat(row["timestamp_utc_start"].replace("Z","+00:00"))
        if stamp.tzinfo is None or stamp.utcoffset()!=timedelta(0) or stamp.date().isoformat()!=day or stamp.minute or stamp.second:
            raise ValueError("source timestamp not a verified UTC hourly start")
        key=(tag,ba,stamp)
        if key in seen:raise ValueError("duplicate hourly proxy source")
        seen.add(key)
        value=float(row["weighted_temperature_celsius"])
        if not math.isfinite(value) or not -100<value<70:
            raise ValueError("invalid real ERA5 candidate temperature")
        clean.append({"spatial_proxy":tag,"ba":ba,
            "timestamp_utc_start":stamp.isoformat(),
            "weighted_temperature_c":value,
            "original_source_ERA5":True,
            "historical_BA_geography_approved":False})
    expected={(tag,ba,datetime.fromisoformat(day+"T00:00:00+00:00")+timedelta(hours=h))
              for tag in "ABC" for ba in BAS for h in range(24)}
    if seen!=expected:raise ValueError("missing BA proxy hour")
    out=Path(out)
    if out.exists():raise ValueError("refusing overwrite")
    out.mkdir(parents=True)
    csvpath=out/"first_original_UTC_day_REAL_ERA5_ABC_HOURLY_UNAPPROVED.csv"
    with csvpath.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(clean[0]))
        w.writeheader();w.writerows(sorted(clean,key=lambda r:(r["spatial_proxy"],r["ba"],r["timestamp_utc_start"])))
    evidence={"status":"REAL_HOURLY_ERA5_FIRST_UTC_DAY_PILOT_ONLY",
       "UTC_date":day,"original_source_store":STORE,
       "original_source_plan_sha256":hashlib.sha256(Path(plan_path).read_bytes()).hexdigest(),
       "original_weight_sha256":weight_sha,
       "source_grid_cells_per_hour":meta["source_grid_cells_per_hour"],
       "observed_UTC_hour_rows":len(clean),
       "source_hourly_CSV_sha256":hashlib.sha256(csvpath.read_bytes()).hexdigest(),
       "full_local_day_exposure_coverage":False,
       "2024_local_event_exposure_matching_performed":False,
       "BA_historical_geography_approved":False,
       "forecast_first_issuance_verified":False,
       "note":"Pilot source hourly rows are genuine, but this single UTC date DOES NOT cover the new 48-event and 1039-control local days."}
    (out/"source_hourly_pilot_manifest.json").write_text(json.dumps(evidence,indent=2,sort_keys=True)+"\n")
    print(json.dumps(evidence,indent=2))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan",required=True)
    for arg in ("a","b","c"):p.add_argument("--"+arg,required=True)
    p.add_argument("--c-manifest",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    pilot(a.plan,(a.a,a.b,a.c),a.c_manifest,a.out)
if __name__=="__main__":main()
