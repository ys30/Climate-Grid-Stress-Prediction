#!/usr/bin/env python3
"""Integrity-first inspection of frozen historical E3 prediction reproduction archives.

This is an intake/inventory gate, not a prediction scorer. It NEVER reconstructs
missing rows, accepts an unpinned archive, or promotes a fixture to empirical data.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

EXPECTED = {
    "C2_Four_BA_20261126_EventStratified_Ridge_Huber_RealSource_Backtest.zip":
        "c2b786d98a9f63043516aedd7144aa2600e2bac1613852597b27c2d0199f2d5e",
    "C2_20261126_Persistent_Event_Duration_Signed_Error_Repro.zip":
        "ddfd96bde7405a2ea9b28fa9df9cae4897739440614227704f0b246b34b9e0d8",
    # Third historical *outer bundle*: prior report states it includes a
    # nested event-prediction archive. Outer ZIP identity != ledger validation.
    "C2_20261126_Four_BA_Persistent_Event_Paired_Weekblock_Audit.zip":
        "e8b38e7402eab3808b9518587e01f8ec511927176671231d8a4e051d9e93dc5f",
}
# Three historically SHA-pinned ZIPs (two direct reproduction packages and\n# one outer nested-archive bundle). Identification is not empirical admission.\n# 52,392 prior test-day model rows and 7,626 exact within-estimator
# episode-day pairs are distinct ledgers, not interchangeable counts.
TARGET_ROWS = (52392, 7626)
MAX_CSV_BYTES = 100_000_000
MAX_ENTRY_BYTES = 500_000_000
MAX_ARCHIVE_EXPANDED_BYTES = 750_000_000
MAX_ZIP_MEMBERS = 3000

def safe_member(name):
    path=PurePosixPath(name.replace("\\","/"))
    if (not name or not path.parts or name.startswith(("/", "\\\\")) or
            ":" in path.parts[0] or chr(0) in name or
            path.is_absolute() or ".." in path.parts or
            not path.parts or path.parts[0] in (".","")):
        return False
    return True

def verify(archive, *, expected_sha=None, allow_fixture=False):
    archive=Path(archive)
    if not archive.is_file(): raise FileNotFoundError(archive)
    pinned=EXPECTED.get(archive.name)
    # Read in bounded chunks instead of loading an unknown local ZIP into RAM.
    digest_obj=hashlib.sha256()
    with archive.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):
            digest_obj.update(chunk)
    digest=digest_obj.hexdigest()
    if not allow_fixture:
        # A genuine original archive may have been renamed by a backup tool.
        # Content identity is authoritative; neither a matching filename
        # nor a caller-supplied digest is allowed to bypass frozen hashes.
        frozen_digest_set=set(EXPECTED.values())
        if digest not in frozen_digest_set:
            raise ValueError("Frozen archive SHA-256 mismatch; no original digest matched")
        if pinned is not None and digest!=pinned:
            raise ValueError("Frozen archive SHA-256 mismatch for original basename")
        if expected_sha is not None and expected_sha!=digest:
            raise ValueError("Supplied digest conflicts with frozen reproduction manifest")
        expected_sha=digest
    if not isinstance(expected_sha,str) or len(expected_sha)!=64:
        raise ValueError("Pinned SHA-256 required")
    if digest!=expected_sha: raise ValueError("Frozen archive SHA-256 mismatch")
    files=[]; candidates=[]
    with zipfile.ZipFile(archive) as z:
        infos=z.infolist()
        if not infos:
            raise ValueError("Empty source archive")
        if len(infos)>MAX_ZIP_MEMBERS:
            raise ValueError("Too many source archive members")
        # Reject oversized, unsafe or symlink entries BEFORE CRC decompression.
        # testzip() inflates every member, so doing it first allows ZIP bombs.
        total_bytes=0
        seen=set()
        for info in infos:
            if not safe_member(info.filename):
                raise ValueError("Unsafe archive member name: "+info.filename)
            if info.filename in seen:
                raise ValueError("Duplicate ZIP member: "+info.filename)
            seen.add(info.filename)
            if info.file_size>MAX_ENTRY_BYTES:
                raise ValueError("Excessive archive member size")
            total_bytes+=info.file_size
            if total_bytes>MAX_ARCHIVE_EXPANDED_BYTES:
                raise ValueError("Excessive total expanded archive size")
            unix_mode=(info.external_attr>>16)
            if (unix_mode & 0o170000)==0o120000:
                raise ValueError("Symbolic-link ZIP entry is not permitted")
            if info.flag_bits & 1:
                raise ValueError("Encrypted ZIP entry is not permitted")
        if z.testzip() is not None:
            raise ValueError("CRC failure in original source archive")
        seen=set()
        for info in infos:
            name=info.filename
            if not safe_member(name):
                raise ValueError("Unsafe archive member name: "+name)
            if name in seen:
                raise ValueError("Duplicate ZIP member: "+name)
            seen.add(name)
            if info.file_size>MAX_ENTRY_BYTES:
                raise ValueError("Excessive archive member size")
            if info.is_dir(): continue
            entry={"path":name,"bytes":info.file_size,"crc":info.CRC}
            files.append(entry)
            if name.lower().endswith(".csv") and info.file_size<=MAX_CSV_BYTES:
                raw=z.read(info)
                try:
                    reader=csv.reader(io.StringIO(raw.decode("utf-8-sig")))
                    head=next(reader,None)
                    count=sum(1 for _ in reader)
                except (UnicodeError,csv.Error) as exc:
                    raise ValueError("Malformed text CSV: "+name) from exc
                if not head or len(head)!=len(set(head)):
                    raise ValueError("CSV has missing or repeated column names: "+name)
                candidates.append({"path":name,"sha256":hashlib.sha256(raw).hexdigest(),
                                   "rows":count,"columns":head,
                                   "matches_known_ledger_row_count":count in TARGET_ROWS})
    return {"archive_name":archive.name,"sha256":digest,
            "frozen_original_archive":(
                next((name for name,sha in EXPECTED.items() if sha==digest),None)
                if not allow_fixture else None),
            "status":"original_archive_integrity_verified_inventory_only" if not allow_fixture else "synthetic_fixture_inventory_only",
            "crc_all_members_verified":True,"zip_entries":len(files),
            "members":files,"csv_candidates":candidates,
            "matched_ledger_csvs":[r["path"] for r in candidates if r["matches_known_ledger_row_count"]],
            "all_52392_predictions_independently_verified":False,
            "all_7626_pairs_independently_verified":False,
            "historical_BA_geography_approved":False,
            "operational_weather_forecast_verified":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    result=verify(a.archive)
    if a.out.exists():raise FileExistsError("Refuse overwrite inventory")
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({key:result[key] for key in ("archive_name","status","zip_entries","matched_ledger_csvs")},indent=2))
if __name__=="__main__":
    main()
