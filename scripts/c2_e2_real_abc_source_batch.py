#!/usr/bin/env python3
"""One source-locked 7-date batch of genuine ARCO ERA5 A/B/C candidate exposure.

This pilot extends the existing successful six-day workflow; no imputation,
geography approval, causal inference or model training. Source cohort plan
must be frozen and original spatial weights must match SHA-pinned archives.
"""
import argparse,csv,hashlib,json,math
from pathlib import Path
from datetime import datetime,timedelta
from scripts.c2_e2_real_abc_event_pair_pilot import assert_weights,BAS
from src.c2_era5_24h_exploratory import calculate_24
from src.c2_era5_full_grid_one_hour import load_exploratory_weights
from src.c2_era5_public_probe import STORE

FROZEN_EVENTS="daac3ba6d1e7c4258c65e55671c48dcc2d9406a359956c99670cbbd8df703ac1"
FROZEN_CONTROLS="3e36b7b16cff95932a51ff2ea8900fd89546c4b280216d163a281fdeaa313c51"
def audited_plan(path,batch_index):
    raw=json.loads(Path(path).read_text())
    if raw.get("type")!="C2_E2_UNAPPROVED_SPATIAL_ERA5_DATE_ACQUISITION_PLAN":
        raise ValueError("not a frozen authentic-cohort acquisition plan")
    if (raw.get("upstream_cohort_csv_sha256") !=
       {"2024_events":FROZEN_EVENTS,"2023_controls":FROZEN_CONTROLS}):
        raise ValueError("frozen original-source EIA event/control cohort digests mismatch")
    if raw.get("geography_approved") is not False or raw.get("model_training_permitted") is not False:
        raise ValueError("expected unapproved geography")
    if raw.get("frozen_event_day_count")!=51 or raw.get("frozen_event_episode_count")!=14:
        raise ValueError("original 2024 event cohort changed")
    dates=[d for batch in raw["batches"] for d in batch["utc_dates"]]
    if len(set(dates))!=raw["unique_utc_source_dates"] or len(dates)!=408 or sorted(dates)!=dates:
        raise ValueError("original 408 UTC date acquisition pool is not complete or sorted")
    if batch_index<1 or batch_index>len(raw["batches"]):
        raise ValueError("batch index outside frozen plan")
    b=raw["batches"][batch_index-1]
    if b["index"]!=batch_index or not 1<=len(b["utc_dates"])<=7 or len(b["utc_dates"])!=b["days"]:
        raise ValueError("batch index/days mismatch")
    for day in dates:
        if datetime.fromisoformat(day).strftime("%Y-%m-%d")!=day:
            raise ValueError("invalid UTC source date")
    return b,hashlib.sha256(Path(path).read_bytes()).hexdigest()

def parse_real_day(day,records,meta):
    if meta.get("contiguous_UTC_hours_verified") is not True or meta.get("row_count")!=288:
        raise ValueError(f"{day}: source does not cover exact 24h × 12 BA/proxy series")
    expected={day+"T"+f"{h:02d}"+":00:00" for h in range(24)}
    hourly={}
    for r in records:
        key=r["ba"]
        if len(key)<3 or key[0] not in "ABC" or key[1]!="_" or key[2:] not in BAS:
            raise ValueError("unapproved or unknown BA/proxy")
        if r.get("historical_weather_exposure_approved") is not False:
            raise ValueError("source incorrectly claims approved geography")
        stamp=datetime.fromisoformat(r["timestamp_utc_start"].replace("Z","+00:00"))
        if stamp.utcoffset()!=timedelta(0) or stamp.strftime("%Y-%m-%dT%H:%M:%S") not in expected:
            raise ValueError("invalid exact source UTC hour")
        h=stamp.hour
        if h in hourly.setdefault(key,{}):
            raise ValueError("duplicated source UTC hour")
        val=float(r["weighted_temperature_celsius"])
        if not math.isfinite(val) or not -100<val<70:
            raise ValueError("invalid original ERA5 temperature in Celsius")
        hourly[key][h]=val
    if set(hourly)!={f"{tag}_{ba}" for tag in "ABC" for ba in BAS}:
        raise ValueError("missing original BA×A/B/C series")
    if any(set(hours)!=set(range(24)) for hours in hourly.values()):
        raise ValueError("missing or repeated original ERA5 UTC hours")
    output=[]
    for key,by_hour in sorted(hourly.items()):
        vals=[by_hour[h] for h in range(24)]
        tag,ba=key.split("_")
        output.append({"ba":ba,"date_utc":day,"spatial_proxy":tag,
                       "temperature_mean_c":f"{sum(vals)/24:.8f}",
                       "temperature_max_c":f"{max(vals):.8f}",
                       "observed_hour_count":24})
    return output

def run(plan_path,index,a,b,c,c_manifest,out):
    batch,plan_sha=audited_plan(plan_path,index)
    weight_sha=assert_weights((a,b,c))
    source=json.loads(Path(c_manifest).read_text())
    if (source.get("weight_csv_sha256")!=weight_sha["C"]
        or source.get("model_training_permitted") is not False
        or source.get("actual_customers_or_load_distribution_observed") is not False):
        raise ValueError("population weights not source-verified")
    import xarray as xr
    groups={}
    for tag,path in zip("ABC",(a,b,c)):
        weights=load_exploratory_weights(path)
        groups.update({f"{tag}_{ba}":cells for ba,cells in weights.items()})
    ds=xr.open_zarr(STORE,chunks=None,storage_options={"token":"anon"})
    daily=[];source_days=[]
    for day in batch["utc_dates"]:
        rows,meta=calculate_24(ds,groups,day+"T00:00:00Z")
        daily.extend(parse_real_day(day,rows,meta))
        source_days.append({"date_utc":day,
                            "source_grid_cells_per_hour":meta["source_grid_cells_per_hour"],
                            "source_verified_contiguous_utc_hours":True})
    if len(daily)!=len(batch["utc_dates"])*12:
        raise ValueError("batch daily row total invalid")
    output=Path(out)
    if output.exists():raise ValueError("refuse overwrite")
    output.mkdir(parents=True)
    csvpath=output/f"real_era5_abc_batch_{index:03d}_daily.csv"
    with csvpath.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(daily[0]))
        w.writeheader();w.writerows(daily)
    (output/"source_provenance.json").write_text(json.dumps({
        "batch_index":index,"planned_utc_dates":batch["utc_dates"],
        "original_full_plan_sha256":plan_sha,
        "original_2024_events_sha256":FROZEN_EVENTS,
        "original_2023_controls_sha256":FROZEN_CONTROLS,
        "original_spatial_weight_sha256":weight_sha,
        "real_ARCO_ERA5_source":STORE,"source_dates":source_days,
        "original_daily_csv_sha256":hashlib.sha256(csvpath.read_bytes()).hexdigest(),
        "n_daily_BA_proxy_rows":len(daily),
        "geography_approved":False,"model_training_permitted":False,
        "not_entire_408_day_cohort":True,
        "claim":"Genuine independent single-batch A/B/C spatial weather sensitivity; not a final matched analysis",
    },indent=2)+"\n")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan",required=True)
    p.add_argument("--batch-index",type=int,required=True)
    p.add_argument("--a",required=True)
    p.add_argument("--b",required=True)
    p.add_argument("--c",required=True)
    p.add_argument("--c-manifest",required=True)
    p.add_argument("--out",required=True)
    args=p.parse_args()
    run(args.plan,args.batch_index,args.a,args.b,args.c,args.c_manifest,args.out)
if __name__=="__main__":
    main()
