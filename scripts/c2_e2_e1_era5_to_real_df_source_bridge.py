#!/usr/bin/env python3
"""2024 E1 candidate ERA5 vs E2 official API D/DF source-vintage bridge.

All 3 ZIPs are original GitHub Actions artifacts. Records remain unmodified.
This is a source/coverage audit, NOT a model-ready weather or forecast experiment.
"""
import argparse,csv,datetime as dt,gzip,hashlib,io,json,zipfile
from collections import defaultdict
from pathlib import Path
SHA={
    "e1":"bc226839dbd4ababedfe2b4079cb79f06c3b0dd9d9971f3c98b3d27256eaa504",
    "ciso":"bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b",
    "other":"e38e2a0ea98b30f7f4da755d13b8ffb4b5dc8754bad71e7197143457172bf0a5",
}
E1_MEMBER="C2_REAL_ERA5_EIA930_2020_2025_ALL_HOURS_GEOGRAPHY_UNAPPROVED.csv.gz"
E1_GZIP_SHA="88551b144acfaafb1be1e1a4691cd263101241a3b6def4429c3f099a006419ac"
BAS=("CISO","AZPS","BPAT","SRP")
def open_archive(path,key):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SHA[key]:
        raise ValueError("Original GitHub artifact SHA-256 mismatch: "+key)
    return zipfile.ZipFile(io.BytesIO(raw))
def build(e1_zip,ciso_zip,other_zip):
    a=open_archive(e1_zip,"e1")
    b=open_archive(ciso_zip,"ciso")
    c=open_archive(other_zip,"other")
    e1raw=a.read(E1_MEMBER)
    if hashlib.sha256(e1raw).hexdigest()!=E1_GZIP_SHA:
        raise ValueError("E1 hourly gzip source SHA mismatch")
    weather={};e1d={}
    with gzip.open(io.BytesIO(e1raw),"rt") as f:
        for row in csv.DictReader(f):
            if row["year"]!="2024":continue
            ba=row["ba"]
            t=dt.datetime.fromisoformat(row["timestamp_utc_start"]).replace(tzinfo=None)
            key=(ba,t)
            if key in weather:raise ValueError("duplicate E1 hourly BA record")
            if row["geometry_historically_approved"]!="False" or row["model_training_eligible"]!="False":
                raise ValueError("unexpected E1 geography/model admission flags")
            weather[key]=float(row["ERA5_2m_candidate_area_temperature_c"])
            e1d[key]=float(row["EIA930_original_demand_mw"]) if row["EIA930_original_demand_mw"] else None
    api={};df={}
    for archive in (b,c):
        with io.TextIOWrapper(archive.open("source/eia930_D_DF_hourly.csv"),encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                hour=dt.datetime.strptime(row["period"],"%Y-%m-%dT%H")-dt.timedelta(hours=1)
                key=(row["respondent"],hour)
                target=api if row["type"]=="D" else df if row["type"]=="DF" else None
                if target is None:raise ValueError("unexpected EIA type")
                if key in target:raise ValueError("duplicate API hour/type")
                target[key]=float(row["value"]) if row["value"] and row["value"].strip() else None
    summary=[];daily=[]
    for ba in BAS:
        keys=sorted(k for k in weather if k[0]==ba)
        if len(keys)!=8784:raise ValueError(f"ERA5 expected 8784 leap-year BA hours: {ba}")
        both=[k for k in keys if e1d[k] is not None and api.get(k) is not None]
        different=[k for k in both if abs(e1d[k]-api[k])>1e-9]
        if any(k not in weather for k in api if k[0]==ba):
            raise ValueError("API observed hour is outside E1 2024 weather hours")
        by_day=defaultdict(list)
        for k in keys:by_day[k[1].date()].append(k)
        for day,hours in sorted(by_day.items()):
            complete=len(hours)==24 and all(api.get(k) is not None and api[k]>0 for k in hours)
            paired=complete and all(df.get(k) is not None and df[k]>0 for k in hours)
            daily.append({
                "ba":ba,"date_utc":str(day),"era5_hours":len(hours),
                "e1_era5_tmean_proxy_c":sum(weather[k] for k in hours)/len(hours),
                "e1_era5_tmax_proxy_c":max(weather[k] for k in hours),
                "api_d_full_24h":complete,"api_d_df_full_24h":paired,
                "e1_api_d_mismatch_hours":sum(k in different for k in hours),
                "api_d_daily_peak_mw":max(api[k] for k in hours) if complete else "",
                "api_df_daily_peak_mw":max(df[k] for k in hours) if paired else "",
            })
        summary.append({"ba":ba,"weather_hours":len(keys),"both_actual_d_hours":len(both),
                        "e1_api_d_mismatch_hours":len(different),
                        "api_full_observed_d_days":sum(x["ba"]==ba and x["api_d_full_24h"] for x in daily),
                        "api_full_d_df_days":sum(x["ba"]==ba and x["api_d_df_full_24h"] for x in daily)})
    return summary,daily

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("e1_2020_2025_zip",type=Path)
    p.add_argument("ciso_2024_zip",type=Path)
    p.add_argument("three_ba_2024_zip",type=Path)
    p.add_argument("output_dir",type=Path)
    a=p.parse_args()
    if a.output_dir.exists():p.error("Output directory exists")
    summary,daily=build(a.e1_2020_2025_zip,a.ciso_2024_zip,a.three_ba_2024_zip)
    a.output_dir.mkdir(parents=True)
    with (a.output_dir/"daily_2024_candidate_weather_api_d_df.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(daily[0]))
        writer.writeheader();writer.writerows(daily)
    (a.output_dir/"source_vintage_audit.json").write_text(json.dumps({
        "source_zip_sha256":SHA,"e1_hourly_gzip_sha256":E1_GZIP_SHA,
        "summary":summary,
        "scientific_gate":"E1 ERA5 area is an unapproved geographic proxy; D/DF uses official API D only; original DF first-issue vintage unverified; not causal inference or model admission."
    },indent=2)+"\n")
    print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
