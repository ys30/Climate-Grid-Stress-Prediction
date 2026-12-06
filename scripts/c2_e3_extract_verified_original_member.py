#!/usr/bin/env python3
"""Extract ONE CSV only after verifying a frozen E3 source ZIP by content SHA.

This preserves original CSV bytes and emits a machine-readable chain-of-custody
manifest. It does not normalize original columns or authenticate new results.
"""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path
from scripts.c2_e3_original_prediction_archive_intake import verify

def extract_verified_csv(archive, member, out):
    archive=Path(archive)
    out=Path(out)
    provenance=out.with_name(out.name+".source.json")
    if out.exists() or provenance.exists():
        raise FileExistsError("Refuse to overwrite extracted CSV or provenance manifest")
    inventory=verify(archive)  # checks frozen SHA, ZIP safety, CRC and CSV structure
    candidates={c["path"]:c for c in inventory["csv_candidates"]}
    if member not in candidates:
        raise ValueError("Requested member is not a verified source CSV candidate")
    candidate=candidates[member]
    # No disk write before original ZIP, chosen member and output paths pass gates.
    out.parent.mkdir(parents=True,exist_ok=True)
    digest=hashlib.sha256()
    n=0
    created_out=False
    created_provenance=False
    try:
        with zipfile.ZipFile(archive) as z:
            with z.open(member) as src, out.open("xb") as dst:
                created_out=True
                while True:
                    chunk=src.read(1024*1024)
                    if not chunk:
                        break
                    digest.update(chunk)
                    dst.write(chunk)
                    n+=len(chunk)
        if n!=next(c["bytes"] for c in inventory["members"] if c["path"]==member):
            raise ValueError("Extracted CSV byte size differs from verified ZIP entry")
        if digest.hexdigest()!=candidate["sha256"]:
            raise ValueError("Extracted CSV hash differs from verified ZIP member")
        result={
            "status":"verified_original_zip_member_bytes_not_normalized",
            "source_archive_supplied_path":str(archive),
            "frozen_original_archive":inventory["frozen_original_archive"],
            "source_archive_sha256":inventory["sha256"],
            "source_member":member,
            "source_csv_sha256":digest.hexdigest(),
            "source_csv_bytes":n,
            "source_csv_rows":candidate["rows"],
            "source_csv_columns":candidate["columns"],
            "extracted_csv_path":str(out),
            "original_to_normalized_schema_mapping_verified":False,
            "daily_predictive_statistics_independently_recomputed":False,
            "operational_skill_admitted":False,
        }
        with provenance.open("x",encoding="utf-8") as f:
            created_provenance=True
            json.dump(result,f,indent=2)
            f.write("\n")
    except BaseException:
        # Remove only files created in this call; existing outputs are
        # protected by preflight and exclusive-create mode.
        if created_out and out.exists():
            out.unlink()
        if created_provenance and provenance.exists():
            provenance.unlink()
        raise
    return result


def verify_exported_csv(archive, csv_path):
    """Recheck frozen archive, member and extracted bytes before later mapping.

    A .source.json file is a claim, not self-authenticating provenance.
    This check repeats frozen-hash archive verification and compares the
    current exported file to the original ZIP member inventory.
    """
    csv_path=Path(csv_path)
    manifest_path=csv_path.with_name(csv_path.name+".source.json")
    if not csv_path.is_file() or not manifest_path.is_file():
        raise FileNotFoundError("Extracted CSV and companion source manifest required")
    manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    inventory=verify(archive)
    if (manifest.get("source_archive_sha256")!=inventory["sha256"] or
        manifest.get("frozen_original_archive")!=inventory["frozen_original_archive"]):
        raise ValueError("Source manifest frozen archive identity mismatch")
    member=manifest.get("source_member")
    candidates={r["path"]:r for r in inventory["csv_candidates"]}
    if member not in candidates:
        raise ValueError("Source manifest member is not a verified original CSV")
    candidate=candidates[member]
    digest=hashlib.sha256()
    actual_bytes=0
    with csv_path.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):
            digest.update(chunk)
            actual_bytes+=len(chunk)
    original_bytes=next(x["bytes"] for x in inventory["members"] if x["path"]==member)
    if (digest.hexdigest()!=candidate["sha256"] or
        actual_bytes!=original_bytes or
        manifest.get("source_csv_sha256")!=candidate["sha256"] or
        manifest.get("source_csv_bytes")!=original_bytes or
        manifest.get("source_csv_rows")!=candidate["rows"] or
        manifest.get("source_csv_columns")!=candidate["columns"]):
        raise ValueError("Extracted CSV or source manifest differs from frozen ZIP bytes")
    if manifest.get("status")!="verified_original_zip_member_bytes_not_normalized":
        raise ValueError("Source manifest status mismatch")
    return {
        "status":"frozen_original_zip_export_reverified",
        "source_archive_sha256":inventory["sha256"],
        "frozen_original_archive":inventory["frozen_original_archive"],
        "source_member":member,
        "extracted_csv_sha256":digest.hexdigest(),
        "original_to_normalized_schema_mapping_verified":False,
        "daily_predictive_statistics_independently_recomputed":False,
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",required=True)
    p.add_argument("--member",help="Exact CSV member path from verified inventory")
    p.add_argument("--out",help="New local file to contain unchanged source CSV bytes")
    p.add_argument("--verify-export",help="Recheck existing exported CSV and manifest against original ZIP")
    args=p.parse_args()
    if args.verify_export:
        if args.member or args.out:
            p.error("--verify-export cannot be combined with --member or --out")
        result=verify_exported_csv(args.archive,args.verify_export)
    else:
        if not args.member or not args.out:
            p.error("Extraction requires both --member and --out")
        result=extract_verified_csv(args.archive,args.member,args.out)
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
