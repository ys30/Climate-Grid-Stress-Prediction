#!/usr/bin/env python3
"""Fetch REAL ARCO ERA5 ABC hourly 2m temperatures for one immutable 7-date batch.

This is a source acquisition batch; not yet a local-day exposure analysis.
Frozen weights must match original hashes; each requested UTC date returns
exactly 24 unique hours for each of 4 BAs × 3 provisional spatial proxies.
"""
import argparse,csv,hashlib,json,math
from collections import defaultdict
from datetime import datetime,timedelta,timezone
from pathlib import Path
from scripts.c2_e2_real_abc_event_pair_pilot import assert_weights,BAS
from src.c2_era5_24h_exploratory import calculate_24
from src.c2_era5_full_grid_one_hour import load_exploratory_weights
from src.c2_era5_public_probe import STORE

def batch_run(plan_path,index,weights,c_manifest,out):
    path=Path(plan_path);plan=json.loads(path.read_text())
    if plan.get("status")!="LOCAL_E2_ERA5_ABC_ORIGINAL_HOURLY_ACQUISITION_PLAN_ONLY" or plan.get("ERA5_original_hourly_data_retrieved") is not False:
        raise ValueError("not the original local-hourly source plan")
    batches=plan.get("batch_UTC_dates")
    if not isinstance(batches,list) or len(batches)!=plan.get("batch_count"):
        raise ValueError("missing immutable source-date batch list")
    all_dates=[d for group in batches for d in group]
    if len(all_dates)!=plan.get("unique_UTC_source_dates") or len(set(all_dates))!=len(all_dates) or sorted(all_dates)!=all_dates:
        raise ValueError("inconsistent complete source-day schedule")
    if index<1 or index>len(batches):raise ValueError("batch outside plan")
    dates=batches[index-1]
    if not 1<=len(dates)<=7:raise ValueError("invalid source batch size")
    for day in dates:
        if datetime.fromisoformat(day).strftime("%Y-%m-%d")!=day:raise ValueError("invalid source date")
    weight_sha=assert_weights(weights)
    cmeta=json.loads(Path(c_manifest).read_text())
    if cmeta.get("weight_csv_sha256")!=weight_sha["C"] or cmeta.get("model_training_permitted") is not False or cmeta.get("actual_customers_or_load_distribution_observed") is not False:
        raise ValueError("original population spatial-weight provenance mismatch")
    groups={}
    for tag,wp in zip("ABC",weights):
        groups.update({f"{tag}_{ba}":cells for ba,cells in load_exploratory_weights(wp).items()})
    import xarray as xr
    ds=xr.open_zarr(STORE,chunks=None,storage_options={"token":"anon"})
    output=Path(out)
    if output.exists():raise ValueError("refuse overwrite")
    output.mkdir(parents=True)
    daily=[]
    all_source=[]
    for day in dates:
        raw,meta=calculate_24(ds,groups,day+"T00:00:00Z")
        if meta.get("contiguous_UTC_hours_verified") is not True or meta.get("row_count")!=288 or len(raw)!=288:
            raise ValueError("incomplete genuine ARCO ERA5 source day")
        expected={(tag,ba,h) for tag in "ABC" for ba in BAS for h in range(24)}
        found=set();rows=[]
        for item in raw:
            tag,sep,ba=item["ba"].partition("_")
            if sep!="_" or tag not in "ABC" or ba not in BAS:
                raise ValueError("unexpected source BA or treatment")
            if item.get("historical_weather_exposure_approved") is not False:
                raise ValueError("source incorrectly claims geography approval")
            stamp=datetime.fromisoformat(item["timestamp_utc_start"].replace("Z","+00:00"))
            if stamp.utcoffset()!=timedelta(0) or stamp.date().isoformat()!=day or stamp.minute or stamp.second or stamp.microsecond:
                raise ValueError("wrong original UTC source-hour timestamp")
            key=(tag,ba,stamp.hour)
            if key in found:raise ValueError("duplicate original source BA/proxy/hour")
            found.add(key)
            temp=float(item["weighted_temperature_celsius"])
            if not math.isfinite(temp) or not -100<temp<70:
                raise ValueError("nonphysical genuine ERA5 source temperature")
            rows.append({"spatial_proxy":tag,"ba":ba,
                         "timestamp_utc_start":stamp.isoformat(),
                         "weighted_temperature_c":temp,
                         "source_is_original_ARCO_ERA5":True,
                         "historical_BA_geography_approved":False})
        if found!=expected:raise ValueError("missing genuine original BA/proxy/source hours")
        rows.sort(key=lambda r:(r["spatial_proxy"],r["ba"],r["timestamp_utc_start"]))
        path_day=output/f"real_ERA5_ABC_hourly_{day}.csv"
        with path_day.open("w",newline="",encoding="utf-8") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader();writer.writerows(rows)
        digest=hashlib.sha256(path_day.read_bytes()).hexdigest()
        daily.append({"UTC_date":day,"source_hourly_CSV_filename":path_day.name,
            "source_hourly_CSV_sha256":digest,"observed_UTC_hour_rows":len(rows),
            "source_grid_cells_per_hour":meta["source_grid_cells_per_hour"]})
        all_source.extend(rows)
    joint=output/f"local_day_real_ERA5_ABC_batch_{index:03d}_HOURLY.csv"
    with joint.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(all_source[0]))
        writer.writeheader();writer.writerows(all_source)
    manifest={"status":"REAL_ORIGINAL_ARCO_ERA5_HOURLY_BATCH_UNAPPROVED",
      "source_plan_sha256":hashlib.sha256(Path(plan_path).read_bytes()).hexdigest(),
      "batch_index":index,"expected_source_dates":dates,"date_sources":daily,
      "original_weight_sha256":weight_sha,"real_ARCO_ERA5_source":STORE,
      "hourly_joint_csv_filename":joint.name,
      "hourly_joint_csv_sha256":hashlib.sha256(joint.read_bytes()).hexdigest(),
      "source_BA_proxy_hour_rows":len(all_source),
      "original_hourly_temperature_retrieved":True,
      "all_60_batches_completed":False,
      "2023_2024_BA_reporting_timezone_authoritative_verified":False,
      "candidate_BA_geography_approved":False,
      "first_issued_EIA_DF_verified":False,
      "local_weather_matched_APE_computed":False}
    (output/"source_hourly_batch_manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"batch_index":index,"dates":dates,"source_BA_proxy_hour_rows":len(all_source),
      "original_weight_sha256":weight_sha,"source_plan_sha256":manifest["source_plan_sha256"],
      "hourly_joint_csv_sha256":manifest["hourly_joint_csv_sha256"]},indent=2))
    return manifest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan",required=True)
    p.add_argument("--batch-index",type=int,required=True)
    for name in ("a","b","c","c-manifest","out"):p.add_argument("--"+name,required=True)
    a=p.parse_args()
    batch_run(a.plan,a.batch_index,(a.a,a.b,a.c),a.c_manifest,a.out)
if __name__=="__main__":main()
