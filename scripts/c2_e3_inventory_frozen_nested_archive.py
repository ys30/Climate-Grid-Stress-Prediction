#!/usr/bin/env python3
"""Inventory one ZIP level nested inside an authenticated original C2 E3 ZIP.

No model results are admitted. Inner ZIP is not independently SHA-frozen;
its identity is chained to a frozen parent ZIP member (path/hash/CRC).
Never extract paths to the filesystem or recurse indefinitely.
"""
import argparse
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

from scripts.c2_e3_original_prediction_archive_intake import (
    verify, safe_member, MAX_ARCHIVE_EXPANDED_BYTES, MAX_ENTRY_BYTES,
    MAX_ZIP_MEMBERS, MAX_CSV_BYTES, TARGET_ROWS,
)

# Keep in-memory decompression and internal member inspection bounded.
MAX_NESTED_ZIP_BYTES = 150_000_000
MAX_NESTED_EXPANDED_BYTES = 500_000_000


def inventory_nested(outer_zip, inner_member):
    parent = verify(outer_zip)  # frozen original SHA, CRC and all outer safety gates
    if not inner_member.lower().endswith(".zip"):
        raise ValueError("Nested member must end in .zip")
    outer_entries={row["path"]:row for row in parent["members"]}
    if inner_member not in outer_entries:
        raise ValueError("Requested ZIP is not an outer archive file member")
    if outer_entries[inner_member]["bytes"] > MAX_NESTED_ZIP_BYTES:
        raise ValueError("Nested ZIP exceeds safe read limit")
    with zipfile.ZipFile(outer_zip) as outer:
        # Parent safety verification precedes bounded decompression.
        payload=outer.read(inner_member)
    if len(payload)>MAX_NESTED_ZIP_BYTES:
        raise ValueError("Nested ZIP exceeds actual byte limit")
    inner_hash=hashlib.sha256(payload).hexdigest()
    inner_members=[]
    csv_candidates=[]
    with zipfile.ZipFile(io.BytesIO(payload)) as inner:
        infos=inner.infolist()
        if not infos or len(infos)>MAX_ZIP_MEMBERS:
            raise ValueError("Empty or excessive nested archive entries")
        total=0
        names=set()
        for i in infos:
            if not safe_member(i.filename) or i.filename in names:
                raise ValueError("Unsafe or duplicate nested member")
            names.add(i.filename)
            if i.file_size>MAX_ENTRY_BYTES:
                raise ValueError("Oversized nested member")
            total+=i.file_size
            if total>MAX_NESTED_EXPANDED_BYTES or total>MAX_ARCHIVE_EXPANDED_BYTES:
                raise ValueError("Nested expanded archive too large")
            if (i.external_attr>>16)&0o170000==0o120000:
                raise ValueError("Nested symbolic link not permitted")
            if i.flag_bits&1:
                raise ValueError("Encrypted nested member not permitted")
        if inner.testzip() is not None:
            raise ValueError("Nested CRC failure")
        for i in infos:
            if i.is_dir():
                continue
            inner_members.append({"path":i.filename,"bytes":i.file_size,"crc":i.CRC})
            if not i.filename.lower().endswith(".csv") or i.file_size>MAX_CSV_BYTES:
                continue
            blob=inner.read(i)
            try:
                rows=csv.reader(io.StringIO(blob.decode("utf-8-sig")))
                columns=next(rows,None)
                count=sum(1 for _ in rows)
            except (UnicodeError,csv.Error) as exc:
                raise ValueError("Malformed nested CSV: "+i.filename) from exc
            if not columns or len(columns)!=len(set(columns)):
                raise ValueError("Invalid nested CSV header: "+i.filename)
            csv_candidates.append({
                "member":i.filename,"sha256":hashlib.sha256(blob).hexdigest(),
                "rows":count,"columns":columns,
                "known_ledger_row_count_match":count in TARGET_ROWS,
                "is_authenticated_original_prediction_ledger":False,
            })
    return {
        "status":"frozen_outer_zip_nested_member_inventory_only",
        "outer_original_archive":parent["frozen_original_archive"],
        "outer_archive_sha256":parent["sha256"],
        "outer_member":inner_member,
        "outer_member_crc":outer_entries[inner_member]["crc"],
        "inner_zip_sha256_chained_to_frozen_outer":inner_hash,
        "inner_zip_sha256_independently_frozen":False,
        "inner_zip_crc_verified":True,
        "inner_members":inner_members,
        "inner_csv_candidates":csv_candidates,
        "original_prediction_row_lineage_verified":False,
        "independent_model_reproduction":False,
        "blind_or_operational_forecast_validation":False,
    }


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",required=True)
    parser.add_argument("--member",required=True,
                        help="Exact nested ZIP path from authenticated parent inventory")
    parser.add_argument("--out",required=True)
    a=parser.parse_args()
    result=inventory_nested(a.archive,a.member)
    dest=Path(a.out)
    if dest.exists():
        raise FileExistsError("Refuse to overwrite nested archive inventory")
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2)
        f.write("\n")
    print(json.dumps({
        "status":result["status"],
        "inner_csv_candidates":len(result["inner_csv_candidates"]),
        "candidate_row_counts":[x["rows"] for x in result["inner_csv_candidates"]],
        "original_prediction_row_lineage_verified":False,
    },indent=2))


if __name__=="__main__":
    main()
