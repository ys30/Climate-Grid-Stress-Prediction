#!/usr/bin/env python3
"""Normalize an authenticated E3 *already paired* source CSV with explicit columns.

This is not a heuristic pairing/reconstruction utility: every source CSV row
must already represent one Ridge-or-Huber calendar/weather matched episode day.
Original parent ZIP and extracted member are rechecked during every invocation.
No source row is dropped, imputed or silently reclassified.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from scripts.c2_e3_original_episode_day_signed_error import (
    COLUMNS, EXPECTED_ORIGINAL_ROWS, evaluate,
)
from scripts.c2_e3_extract_verified_original_member import verify_exported_csv
from scripts.c2_e3_extract_verified_nested_csv import verify_export as verify_nested_export

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def normalize(archive, source_csv, mapping_path, out,
              *, expected_rows=EXPECTED_ORIGINAL_ROWS):
    archive,source_csv,mapping_path,out=map(Path,(
        archive,source_csv,mapping_path,out))
    sidecar=Path(str(out)+".lineage.json")
    if out.exists() or sidecar.exists():
        raise FileExistsError("Refuse to overwrite normalized CSV or lineage")
    nested=Path(str(source_csv)+".nested-source.json")
    direct=Path(str(source_csv)+".source.json")
    if nested.is_file() and direct.is_file():
        raise ValueError("Ambiguous source export manifests")
    if nested.is_file():
        source_proof=verify_nested_export(archive,source_csv)
        source_type="authenticated_nested_original_member"
    elif direct.is_file():
        source_proof=verify_exported_csv(archive,source_csv)
        source_type="authenticated_direct_original_member"
    else:
        raise FileNotFoundError("Source must have original ZIP-backed export manifest")
    config=json.loads(mapping_path.read_text(encoding="utf-8"))
    if set(config)!={"mapping_version","source_columns","reviewed_one_row_per_within_estimator_pair"}:
        raise ValueError("Mapping must contain only explicit schema mapping contract")
    if config["mapping_version"]!=1 or config["reviewed_one_row_per_within_estimator_pair"] is not True:
        raise ValueError("Reviewer must assert original rows are within-estimator pairs")
    mapping=config["source_columns"]
    if set(mapping)!=set(COLUMNS) or not all(isinstance(x,str) and x for x in mapping.values()):
        raise ValueError("Every normalized column must map to one original column")
    if len(set(mapping.values()))!=len(COLUMNS):
        raise ValueError("Source mapping cannot reuse a column or invent values")
    with source_csv.open("r",newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        columns=reader.fieldnames
        if not columns or len(set(columns))!=len(columns):
            raise ValueError("Source CSV headers must be unique")
        if set(mapping.values())-set(columns):
            raise ValueError("Source CSV missing required explicit mapping column")
        original=list(reader)
    if len(original)!=expected_rows:
        raise ValueError(f"Source is not the expected within-estimator paired ledger: {len(original)} != {expected_rows}")
    converted=[{col:r[mapping[col]] for col in COLUMNS} for r in original]
    # Fail on conflicting physical day observations, noncontiguous episodes,
    # invalid event labels and nonfinite values rather than altering rows.
    evaluate(converted,expected_rows=expected_rows,require_both_estimators=False)
    stream=io.StringIO(newline="")
    writer=csv.DictWriter(stream,fieldnames=COLUMNS,lineterminator="\n")
    writer.writeheader()
    writer.writerows(converted)
    normalized=stream.getvalue().encode("utf-8")
    lineage={
        "status":"normalized_original_member_rows_source_verified",
        "source_provenance_type":source_type,
        "source_original_archive_sha256":source_proof["source_archive_sha256"] if source_type.startswith("authenticated_direct") else source_proof["outer_archive_sha256"],
        "source_member_sha256":sha(source_csv),
        "mapping_contract_sha256":sha(mapping_path),
        "normalized_sha256":hashlib.sha256(normalized).hexdigest(),
        "source_rows":len(original),
        "normalized_rows":len(converted),
        "source_columns":mapping,
        "row_order_preserved":True,
        "source_rows_dropped":0,
        "within_estimator_pair_data_validated":True,
        "original_member_bytes_reverified_against_frozen_archive":True,
        "historical_model_training_reproduced":False,
        "blind_or_operational_prediction_verified":False,
    }
    out.parent.mkdir(parents=True,exist_ok=True)
    created_out=False
    created_sidecar=False
    try:
        with out.open("xb") as f:
            created_out=True
            f.write(normalized)
        with sidecar.open("x",encoding="utf-8") as f:
            created_sidecar=True
            json.dump(lineage,f,indent=2)
            f.write("\n")
    except BaseException:
        if created_out and out.exists():out.unlink()
        if created_sidecar and sidecar.exists():sidecar.unlink()
        raise
    return lineage

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",required=True)
    p.add_argument("--source-csv",required=True)
    p.add_argument("--mapping",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    print(json.dumps(normalize(a.archive,a.source_csv,a.mapping,a.out),indent=2))

if __name__=="__main__":
    main()
