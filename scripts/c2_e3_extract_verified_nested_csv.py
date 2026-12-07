#!/usr/bin/env python3
"""Byte-preserving extraction / re-verification of CSV inside SHA-pinned outer ZIP.

The nested ZIP itself has no independently recorded historical SHA. Its bytes
are trusted only as a member of a verified, frozen outer ZIP. The extracted CSV
is NOT a normalized 7,626-row scoring ledger until source mapping is reviewed.
"""
import argparse
import hashlib
import io
import json
import zipfile
from pathlib import Path
from scripts.c2_e3_inventory_frozen_nested_archive import inventory_nested
from scripts.c2_e3_original_prediction_archive_intake import verify

def _source(outer,inner_member,csv_member):
    inv=inventory_nested(outer,inner_member)  # verify parent hash, size, CRC, safety
    candidates={x["member"]:x for x in inv["inner_csv_candidates"]}
    if csv_member not in candidates:
        raise ValueError("Requested nested CSV absent from authenticated inventory")
    meta=candidates[csv_member]
    with zipfile.ZipFile(outer) as z:
        inner_bytes=z.read(inner_member)
    with zipfile.ZipFile(io.BytesIO(inner_bytes)) as z:
        raw=z.read(csv_member)
    if hashlib.sha256(raw).hexdigest()!=meta["sha256"]:
        raise ValueError("Nested source CSV byte digest changed")
    return inv,meta,raw

def extract(outer,inner_member,csv_member,out):
    dest=Path(out)
    manifest=dest.with_name(dest.name+".nested-source.json")
    if dest.exists() or manifest.exists():
        raise FileExistsError("Refusing to overwrite source CSV or companion manifest")
    inv,meta,raw=_source(outer,inner_member,csv_member)
    data={
        "status":"verified_frozen_outer_nested_csv_bytes_only",
        "outer_frozen_original_archive":inv["outer_original_archive"],
        "outer_archive_sha256":inv["outer_archive_sha256"],
        "outer_member":inner_member,
        "inner_zip_sha256":inv["inner_zip_sha256_chained_to_frozen_outer"],
        "source_csv_member":csv_member,
        "source_csv_sha256":meta["sha256"],
        "source_csv_rows":meta["rows"],
        "source_csv_columns":meta["columns"],
        "source_csv_bytes":len(raw),
        "original_to_normalized_mapping_verified":False,
        "original_prediction_ledger_admitted":False,
        "daily_model_results_recomputed":False,
    }
    dest.parent.mkdir(parents=True,exist_ok=True)
    wrote_csv=False
    wrote_manifest=False
    try:
        with dest.open("xb") as f:
            wrote_csv=True
            f.write(raw)
        with manifest.open("x",encoding="utf-8") as f:
            wrote_manifest=True
            json.dump(data,f,indent=2)
            f.write("\n")
    except BaseException:
        if wrote_csv and dest.exists():dest.unlink()
        if wrote_manifest and manifest.exists():manifest.unlink()
        raise
    return data

def verify_export(outer,csv_path):
    csv_path=Path(csv_path)
    sidecar=csv_path.with_name(csv_path.name+".nested-source.json")
    if not csv_path.is_file() or not sidecar.is_file():
        raise FileNotFoundError("Original exported CSV and manifest required")
    m=json.loads(sidecar.read_text(encoding="utf-8"))
    if m.get("status")!="verified_frozen_outer_nested_csv_bytes_only":
        raise ValueError("Wrong nested source provenance status")
    inv,meta,raw=_source(outer,m["outer_member"],m["source_csv_member"])
    identity={
        "outer_frozen_original_archive":inv["outer_original_archive"],
        "outer_archive_sha256":inv["outer_archive_sha256"],
        "inner_zip_sha256":inv["inner_zip_sha256_chained_to_frozen_outer"],
        "source_csv_sha256":meta["sha256"],
        "source_csv_rows":meta["rows"],
        "source_csv_columns":meta["columns"],
        "source_csv_bytes":len(raw),
    }
    if any(m.get(k)!=v for k,v in identity.items()):
        raise ValueError("Nested source manifest conflicts with frozen parent")
    if hashlib.sha256(csv_path.read_bytes()).hexdigest()!=meta["sha256"]:
        raise ValueError("Exported nested CSV differs from frozen parent")
    if csv_path.stat().st_size!=len(raw):
        raise ValueError("Exported nested CSV byte length mismatch")
    return {
        "status":"nested_original_csv_bytes_reverified_against_frozen_outer",
        **identity,
        "original_to_normalized_mapping_verified":False,
        "daily_model_results_recomputed":False,
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",required=True)
    p.add_argument("--inner-member")
    p.add_argument("--csv-member")
    p.add_argument("--out")
    p.add_argument("--verify-export")
    args=p.parse_args()
    if args.verify_export:
        if args.inner_member or args.csv_member or args.out:
            p.error("--verify-export cannot be mixed with extraction args")
        result=verify_export(args.archive,args.verify_export)
    else:
        if not args.inner_member or not args.csv_member or not args.out:
            p.error("Export requires --inner-member, --csv-member and --out")
        result=extract(args.archive,args.inner_member,args.csv_member,args.out)
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
