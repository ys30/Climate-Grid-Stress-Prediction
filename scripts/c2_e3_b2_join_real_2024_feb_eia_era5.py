#!/usr/bin/env python3
"""Join authentic 2024 February EIA source-only Release CSV with fresh ARCO ERA5.

Single CISO BA demand vs ONE Sacramento-area weather GRID CELL, NOT validated
historical CISO weather exposure, not a forecasting test or model training.
Reject duplicate/missing UTC hours, invalid original source values and hash drift.
"""
import argparse,csv,hashlib,json,math
from datetime import datetime,timedelta,timezone
from pathlib import Path

YEAR,MONTH=2024,2
N=696

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def join(eia_csv,eia_manifest,weather_csv,weather_manifest,out):
    eia_csv,eia_manifest,weather_csv,weather_manifest,out=map(Path,(eia_csv,eia_manifest,weather_csv,weather_manifest,out))
    if out.exists() or out.with_suffix(".manifest.json").exists():
        raise FileExistsError("Refuse overwrite")
    e=json.loads(eia_manifest.read_text())
    w=json.loads(weather_manifest.read_text())
    if not (e.get("status")=="real_eia930_monthly_original_source_only"
            and e.get("year")==2024 and e.get("month")==2
            and e.get("model_training_authorized") is False
            and e.get("source_csv_sha256")==sha(eia_csv)):
        raise ValueError("EIA original source-only provenance or SHA mismatch")
    if not (w.get("source_kind")=="public_ARCO_ERA5_Zarr_single_gridcell_month"
            and w.get("n_unique_hours")==N
            and w.get("sha256_csv")==sha(weather_csv)
            and w.get("is_CISO_BA_weather_exposure") is False
            and w.get("eia_join_executed") is False
            and w.get("requested_year")==YEAR and w.get("requested_month")==MONTH):
        raise ValueError("ERA5 grid-cell source provenance or SHA mismatch")
    if w.get("clock")!="UTC_instantaneous_valid_time_not_EIA_hour_ending":
        raise ValueError("ERA5 instantaneous UTC definition missing")
    expected=[datetime(YEAR,MONTH,1,tzinfo=timezone.utc)+timedelta(hours=i) for i in range(N)]
    stamps=[x.strftime("%Y-%m-%dT%H:%M:%SZ") for x in expected]
    load={}
    with eia_csv.open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        for row in reader:
            if row["ba"]!="CISO":
                continue
            ts=row["utc_hour_start"]
            if ts in load:raise ValueError("Duplicate original EIA UTC hour")
            he=datetime.strptime(row["eia_hour_ending_utc"],"%Y-%m-%dT%H").replace(tzinfo=timezone.utc)
            start=datetime.strptime(ts,"%Y-%m-%dT%H").replace(tzinfo=timezone.utc)
            if he-start!=timedelta(hours=1):raise ValueError("EIA hour-ending clock misalignment")
            if row["original_type"]!="D" or row["original_value_missing"]!="False" or row["original_value_nonpositive"]!="False":
                raise ValueError("Not a complete valid CISO demand sample; no imputation")
            value=float(row["original_reported_demand_value"])
            if not math.isfinite(value) or value<=0:raise ValueError("Nonpositive/nonfinite source load")
            load[ts]={"eia_hour_ending_utc":row["eia_hour_ending_utc"],"demand":value}
    if set(load)!={x.strftime("%Y-%m-%dT%H") for x in expected}:
        raise ValueError("CISO original February source UTC hours incomplete")
    with weather_csv.open(newline="",encoding="utf-8-sig") as f:
        weather=list(csv.DictReader(f))
    if [row["timestamp_utc"] for row in weather]!=stamps:raise ValueError("ERA5 original grid-hour sequence incomplete")
    paired=[]
    for stamp,row in zip(stamps,weather):
        start=stamp[:13]
        value=float(row["temperature_c"])
        if not math.isfinite(value) or not -100<value<70:raise ValueError("Invalid real ERA5 grid temperature")
        paired.append({"timestamp_utc":stamp,"CISO_EIA930_actual_D_mw":f"{load[start]['demand']:.6f}",
                       "ARCO_ERA5_single_gridcell_t2m_C":row["temperature_c"],
                       "EIA_original_hour_ending_UTC":load[start]["eia_hour_ending_utc"]})
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("x",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(paired[0]),lineterminator="\n")
        writer.writeheader();writer.writerows(paired)
    meta={"status":"REAL_EIA930_ERA5_SINGLE_GRID_CELL_FEB2024_UTC_SOURCE_JOIN_ONLY",
          "paired_hours":len(paired),"eia_original_month_csv_sha256":sha(eia_csv),
          "era5_original_gridcell_csv_sha256":sha(weather_csv),
          "paired_source_csv_sha256":sha(out),"year":YEAR,"month":MONTH,
          "ERA5_location":{"latitude":w["selected_latitude"],"longitude_0_360":w["selected_longitude_0_360"]},
          "BA_weather_spatial_exposure_approved":False,
          "model_training_authorized":False,"forecast_validation_executed":False,
          "original_Nov26_predictions_reproduced":False,
          "blind_test":False,"causal_climate_claim":False}
    out.with_suffix(".manifest.json").write_text(json.dumps(meta,indent=2)+"\n")
    return meta

def main():
    p=argparse.ArgumentParser()
    for x in ("eia_csv","eia_manifest","weather_csv","weather_manifest","out"):p.add_argument(x)
    a=p.parse_args()
    print(json.dumps(join(a.eia_csv,a.eia_manifest,a.weather_csv,a.weather_manifest,a.out),indent=2))
if __name__=="__main__":main()
