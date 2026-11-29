#!/usr/bin/env python3
"""Read-only SHA-pinned inventory for archived E2 EIA/ERA5 GitHub Actions ZIPs.

This only verifies archive identity and shows candidate input schemas; it does
not admit hourly records or automatically choose event/control CSVs.
"""
import argparse
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

SOURCES = {
    "e1_2020_2025": "bc226839dbd4ababedfe2b4079cb79f06c3b0dd9d9971f3c98b3d27256eaa504",
    "e2_2023": "bbcb4f280ccbf9ff1ee59b8ede39ecf6d73ecb7bbde259cd3244a2a6bcbeaf03",
    "e2_ciso_2024": "bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b",
    "e2_other_2024": "e38e2a0ea98b30f7f4da755d13b8ffb4b5dc8754bad71e7197143457172bf0a5",
}
MAX_HEADER_BYTES = 16384

def inspect_archive(label, filename):
    if label not in SOURCES:
        raise ValueError("unknown pinned archive label")
    filename = Path(filename)
    actual = hashlib.sha256(filename.read_bytes()).hexdigest()
    if actual != SOURCES[label]:
        raise ValueError(f"{label}: immutable Actions ZIP SHA256 mismatch")
    inventory = []
    with zipfile.ZipFile(filename) as archive:
        if archive.testzip() is not None:
            raise ValueError(f"{label}: original ZIP CRC failure")
        for member in archive.infolist():
            p = Path(member.filename.replace("\\\\", "/"))
            if p.is_absolute() or ".." in p.parts:
                raise ValueError(f"{label}: unsafe ZIP member")
            if member.is_dir():
                continue
            record = {
                "path": member.filename,
                "size_bytes": member.file_size,
                "crc32": f"{member.CRC:08x}",
                "is_csv": member.filename.lower().endswith((".csv",".csv.gz")),
            }
            if record["is_csv"] and member.file_size <= 100_000_000:
                import gzip
                with archive.open(member) as stream:
                    if member.filename.lower().endswith(".gz"):
                        with gzip.GzipFile(fileobj=stream) as decoded:
                            header = decoded.readline(MAX_HEADER_BYTES + 1)
                    else:
                        header = stream.readline(MAX_HEADER_BYTES + 1)
                if len(header) > MAX_HEADER_BYTES:
                    raise ValueError(f"{label}: oversized CSV header")
                record["columns"] = next(csv.reader(io.StringIO(header.decode("utf-8-sig"))))
            inventory.append(record)
    return {
        "label": label,
        "archive_zip_sha256": actual,
        "origin_type": "pinned_original_GitHub_Actions_artifact",
        "files": inventory,
    }

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", action="append", required=True,
                   help="LABEL:PATH; requires all four pinned source archives")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    if a.out.exists():
        p.error("output already exists")
    files = {}
    for entry in a.archive:
        label, sep, path = entry.partition(":")
        if not sep or label in files or label not in SOURCES or not path:
            p.error("invalid or duplicate LABEL:PATH")
        files[label] = path
    if set(files) != set(SOURCES):
        p.error("all four original source archives required")
    report = {
        "status": "SOURCE_ARCHIVE_INVENTORY_ONLY",
        "model_training_permitted": False,
        "spatial_geometry_approved": False,
        "full_2023_2024_event_control_cohorts_exported": False,
        "archives": [inspect_archive(label, files[label]) for label in SOURCES]
    }
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(report, indent=2) + "\n")

if __name__ == "__main__":
    main()
