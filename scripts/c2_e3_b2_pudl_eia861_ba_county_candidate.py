#!/usr/bin/env python3
"""Retrieve genuine PUDL annual EIA-861 BA/county evidence: candidate ONLY.

Two public PUDL parquet tables: BA code→numeric-ID annual crosswalk and
BA numeric-ID→county-FIPS annual service-territory rows.
No fabricated geometry, no coordinates, no ERA5 weights, no model admission.
"""
import argparse,csv,hashlib,json
from collections import Counter
from datetime import date,datetime,timezone
from pathlib import Path

BAS=("AZPS","BPAT","CISO","SRP")
ROOT="s3://pudl.catalyst.coop/nightly/"
TABLES={
 "annual_BA_code_ID":"core_eia861__yearly_balancing_authority.parquet",
 "annual_BA_counties":"out_eia861__yearly_balancing_authority_service_territory.parquet"}
STORAGE={"aws_region":"us-west-2","aws_skip_signature":"True"}

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def run(year,out):
    if year not in range(2020,2026):raise ValueError("outside preregistered 2020–25")
    out=Path(out)
    if out.exists():raise FileExistsError("Refuse source evidence overwrite")
    out.mkdir(parents=True)
    import polars as pl
    # Annual membership and IDs MUST be drawn from the same-year actual BA register.
    register=pl.scan_parquet(ROOT+TABLES["annual_BA_code_ID"],storage_options=STORAGE)
    reg=register.filter(
        (pl.col("report_date").dt.year()==year) &
        pl.col("balancing_authority_code_eia").is_in(BAS)
    ).select(["report_date","balancing_authority_id_eia",
              "balancing_authority_code_eia","balancing_authority_name_eia"]).collect()
    regrows=reg.to_dicts()
    grouped={}
    for x in regrows:
        ba=x["balancing_authority_code_eia"]
        grouped.setdefault(ba,[]).append(x)
    missing=sorted(set(BAS)-set(grouped))
    duplicates={ba:len(xs) for ba,xs in grouped.items() if len(xs)!=1}
    if missing or duplicates:
        audit={"year":year,"status":"CANDIDATE_BA_CODE_ID_CROSSWALK_FAILED",
               "missing_EIA861_BAs":missing,"duplicated_codes":duplicates,
               "discovered_BA_codes":sorted(grouped),
               "model_training_authorized":False}
        (out/"SOURCE_AUDIT.json").write_text(json.dumps(audit,indent=2,default=str)+"\n")
        raise ValueError("EIA861 same-year BA crosswalk incomplete; audit saved")
    ids=[int(grouped[ba][0]["balancing_authority_id_eia"]) for ba in BAS]
    if len(set(ids))!=4:raise ValueError("Nonunique EIA BA IDs")
    counties=pl.scan_parquet(ROOT+TABLES["annual_BA_counties"],storage_options=STORAGE)
    selected=counties.filter(
        (pl.col("report_date").dt.year()==year) &
        pl.col("balancing_authority_id_eia").is_in(ids)
    ).select(["report_date","balancing_authority_id_eia","county_id_fips","county",
              "state","state_id_fips","area_km2","population"]).collect()
    rows=selected.to_dicts()
    codes={int(grouped[b][0]["balancing_authority_id_eia"]):b for b in BAS}
    records=[]
    for x in rows:
        ba=codes[int(x["balancing_authority_id_eia"])]
        countyid=str(x["county_id_fips"])
        if not countyid.strip():
            raise ValueError("Missing original county FIPS")
        records.append({
            "year":year,"ba_eia930_code_candidate":ba,
            "balancing_authority_id_eia":int(x["balancing_authority_id_eia"]),
            "county_id_fips":countyid,
            "county_name_eia861":x["county"],
            "state":x["state"],"source_area_km2":x["area_km2"],
            "source_population":x["population"]})
    records.sort(key=lambda x:(x["ba_eia930_code_candidate"],x["county_id_fips"]))
    counts=Counter(x["ba_eia930_code_candidate"] for x in records)
    duplicate_count=len(records)-len(set((x["ba_eia930_code_candidate"],x["county_id_fips"]) for x in records))
    if not records or duplicate_count:
        raise ValueError("Source county inventory empty or contains duplicate BA×FIPS")
    outfile=out/f"PUDL_EIA861_{year}_BA_COUNTY_CANDIDATE_ONLY.csv"
    with outfile.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator="\n")
        writer.writeheader();writer.writerows(records)
    overlap=Counter((x["county_id_fips"] for x in records))
    manifest={
      "status":"REAL_PUDL_EIA861_ANNUAL_BA_COUNTY_SOURCE_CANDIDATE_NOT_GEOMETRY",
      "year":year,
      "PUDL_source_files":{k:ROOT+v for k,v in TABLES.items()},
      "PUDL_source_release_type":"nightly_MUTABLE_NOT_PINNED_UPSTREAM",
      "retrieval_timestamp_UTC":datetime.now(timezone.utc).isoformat(),
      "BA_code_to_EIA861_numeric_ID":{
          ba:int(grouped[ba][0]["balancing_authority_id_eia"]) for ba in BAS},
      "BA_county_counts":dict(counts),
      "overlapping_FIPS_count":sum(v>1 for v in overlap.values()),
      "overlapping_FIPS_example":sorted(k for k,v in overlap.items() if v>1)[:20],
      "candidate_csv_sha256":sha(outfile),
      "candidate_source_county_rows":len(records),
      "county_polygons_downloaded":False,
      "BA_boundary_geojson_created":False,
      "county_based_service_area_is_exact_control_area":False,
      "2020_2025_historical_geometry_independently_approved":False,
      "HIFLD_spatial_crosscheck_passed":False,
      "ERA5_spatial_weights_built":False,
      "model_training_authorized":False
    }
    (out/"SOURCE_AUDIT.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(json.dumps(manifest,indent=2))
    return manifest

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--year",type=int,default=2024)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    run(a.year,a.out)
if __name__=="__main__":main()
