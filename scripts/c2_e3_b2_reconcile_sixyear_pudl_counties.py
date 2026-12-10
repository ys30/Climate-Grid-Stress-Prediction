#!/usr/bin/env python3
"""Reconcile actual six-year PUDL EIA-861 BA/county evidence, without polygon/model claims.

Each year is a distinct retrieved source snapshot from mutable PUDL nightly.
Verifies each recorded source CSV SHA, year, EIA BA crosswalk, FIPS membership
and overlaps; computes actual year-to-year sets, not just annual row totals.
"""
import argparse,csv,hashlib,json
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path

YEARS=tuple(range(2020,2026))
BAS=("AZPS","BPAT","CISO","SRP")
CSV_TEMPLATE="PUDL_EIA861_{year}_BA_COUNTY_CANDIDATE_ONLY.csv"

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def inspect_year(base,year):
    folder=Path(base)/str(year)
    src=folder/CSV_TEMPLATE.format(year=year)
    manifestfile=folder/"SOURCE_AUDIT.json"
    statusfile=folder/"ACQUISITION_STATUS.json"
    meta=json.loads(manifestfile.read_text(encoding="utf-8"))
    stat=json.loads(statusfile.read_text(encoding="utf-8"))
    if (meta.get("status")!="REAL_PUDL_EIA861_ANNUAL_BA_COUNTY_SOURCE_CANDIDATE_NOT_GEOMETRY"
        or meta.get("year")!=year or stat.get("source_outcome")!="success"
        or meta.get("model_training_authorized") is not False
        or stat.get("BA_geometry_approved") is not False
        or meta.get("candidate_csv_sha256")!=digest(src)):
        raise ValueError(f"{year}: source provenance/status or hash invalid")
    codes=meta.get("BA_code_to_EIA861_numeric_ID",{})
    if set(codes)!=set(BAS) or len(set(codes.values()))!=4:
        raise ValueError(f"{year}: missing or nonunique BA source ID")
    with src.open(newline="",encoding="utf-8-sig") as f:
        records=list(csv.DictReader(f))
    if not records or len(records)!=meta.get("candidate_source_county_rows"):
        raise ValueError(f"{year}: row count mismatch")
    grouped={b:set() for b in BAS}
    for row in records:
        ba=row["ba_eia930_code_candidate"]
        fips=row["county_id_fips"]
        if ba not in grouped or row["year"]!=str(year) or len(fips)!=5 or not fips.isdigit():
            raise ValueError(f"{year}: invalid BA/year/county FIPS")
        if int(row["balancing_authority_id_eia"])!=int(codes[ba]) or fips in grouped[ba]:
            raise ValueError(f"{year}: inconsistent BA numeric ID or repeated FIPS")
        grouped[ba].add(fips)
    counts={b:len(grouped[b]) for b in BAS}
    if counts!=meta.get("BA_county_counts") or counts!=stat.get("BA_county_counts"):
        raise ValueError(f"{year}: BA county count audit mismatch")
    overlaps=Counter(fips for ba in BAS for fips in grouped[ba])
    shared=sorted(fips for fips,c in overlaps.items() if c>1)
    if len(shared)!=meta.get("overlapping_FIPS_count") or shared!=meta.get("overlapping_FIPS_example"):
        raise ValueError(f"{year}: source overlap audit mismatch")
    return {"year":year,
            "source_retrieval_timestamp_UTC":meta["retrieval_timestamp_UTC"],
            "candidate_csv_sha256":digest(src),
            "candidate_rows":len(records),
            "unique_county_FIPS":len(overlaps),
            "BA_EIA861_numeric_ID":codes,
            "BA_county_counts":counts,
            "shared_counties":shared,
            "membership":grouped}

def reconcile(base,out):
    result={y:inspect_year(base,y) for y in YEARS}
    def comparison(a,b):
        left=result[a]["membership"]
        right=result[b]["membership"]
        return {"from_year":a,"to_year":b,
                "by_BA":{ba:{
                    "removed_counties":sorted(left[ba]-right[ba]),
                    "added_counties":sorted(right[ba]-left[ba]),
                    "membership_equal":left[ba]==right[ba]}
                    for ba in BAS},
                "all_BA_county_FIPS_memberships_equal":all(left[ba]==right[ba] for ba in BAS)}
    adjacent=[comparison(a,b) for a,b in zip(YEARS,YEARS[1:])]
    baseline=[comparison(2024,y) for y in YEARS if y!=2024]
    outcome={
        "status":"SIX_YEAR_SOURCE_HASH_AND_FIPS_MEMBERSHIP_RECONCILED_NOT_BA_GEOGRAPHY",
        "years":list(YEARS),"BA_codes":list(BAS),
        "years_verified":len(YEARS),
        "annual_source_summaries":[{
            k:v for k,v in result[y].items() if k!="membership"
            } for y in YEARS],
        "adjacent_year_FIPS_changes":adjacent,
        "2024_reference_FIPS_changes":baseline,
        "adjacent_year_county_memberships_identical":all(x["all_BA_county_FIPS_memberships_equal"] for x in adjacent),
        "year_specific_ERA5_2024_Census_geometry_approved":False,
        "county_memberships_prove_BA_control_area_unchanged":False,
        "original_PUDL_nightly_source_objects_immutable":False,
        "independent_BA_geography_review_approved":False,
        "HIFLD_overlap_independently_reconciled":False,
        "ERA5_model_exposure_authorized":False,
        "B2_Ridge_Huber_training_authorized":False,
        "source_vs_science_boundary":"County FIPS membership continuity is NOT proof of geographic control-area continuity."
    }
    out=Path(out)
    if out.exists():raise FileExistsError("Refuse overwrite six-year reconciliation")
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(outcome,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in outcome.items() if k not in ("annual_source_summaries","adjacent_year_FIPS_changes","2024_reference_FIPS_changes")},indent=2))
    for change in adjacent:
        print("YEAR_PAIR",json.dumps(change,sort_keys=True))
    return outcome

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-root",required=True)
    parser.add_argument("--out",required=True)
    args=parser.parse_args()
    reconcile(args.input_root,args.out)
if __name__=="__main__":main()
