#!/usr/bin/env python3
"""Search LOCAL folders for original C2 E3 ZIPs without extracting or altering them.

A matching filename is not proof of authenticity: only SHA-256 matching one
of the previously frozen digests counts as a verified candidate. The script
does not retrieve archives from remote storage or claim model-data admission.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
from scripts.c2_e3_original_prediction_archive_intake import EXPECTED

DEFAULT_MAX_FILES = 20000
DEFAULT_MAX_BYTES = 2_000_000_000

def file_sha256(path):
    digest=hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def search(roots, *, expected=None, max_files=DEFAULT_MAX_FILES,
           max_bytes=DEFAULT_MAX_BYTES):
    """Return filename candidates and content-identical original archives.

    `expected` is a frozen-name -> SHA mapping; override only in unit tests.
    Symbolic links and unlisted non-ZIP files are never followed or hashed.
    """
    expected=EXPECTED if expected is None else expected
    expected_digests={sha:name for name,sha in expected.items()}
    seen_paths=set()
    checked=0
    skipped_large=0
    hits=[]
    missing_roots=[]
    for raw_root in roots:
        root=Path(raw_root).expanduser()
        if not root.is_dir():
            missing_roots.append(str(root))
            continue
        for base,dirs,files in os.walk(root,followlinks=False):
            dirs[:]=[d for d in dirs if not (Path(base)/d).is_symlink()]
            for filename in files:
                path=Path(base)/filename
                if path.suffix.lower()!=".zip" or path.is_symlink():
                    continue
                resolved=str(path.resolve())
                if resolved in seen_paths:
                    continue
                seen_paths.add(resolved)
                checked+=1
                if checked>max_files:
                    raise ValueError("Local ZIP file scan limit exceeded")
                try:
                    size=path.stat().st_size
                    if size>max_bytes:
                        skipped_large+=1
                        continue
                    digest=file_sha256(path)
                except (OSError,PermissionError):
                    hits.append({"path":str(path),"read_error":True,
                                 "archive_verified":False})
                    continue
                original=expected_digests.get(digest)
                filename_match=path.name in expected
                if original or filename_match:
                    hits.append({
                        "path":str(path),"bytes":size,"sha256":digest,
                        "frozen_filename_match":filename_match,
                        "sha256_match":original is not None,
                        "matched_original_archive":original,
                        "archive_verified":original is not None,
                        "original_prediction_rows_verified":False})
    return {
        "scan":"local_files_only",
        "total_zip_files_inspected":checked,
        "large_zip_files_skipped":skipped_large,
        "missing_roots":missing_roots,
        "matches":hits,
        "verified_original_archives":sum(h.get("sha256_match",False) for h in hits),
        "original_rows_independently_verified":False,
        "model_or_operational_admission":False,
    }

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots",nargs="+",help="Local directories to scan")
    parser.add_argument("--out",type=Path,help="Optional new JSON inventory path")
    parser.add_argument("--max-files",type=int,default=DEFAULT_MAX_FILES)
    args=parser.parse_args()
    result=search(args.roots,max_files=args.max_files)
    serialized=json.dumps(result,indent=2)+"\n"
    if args.out:
        if args.out.exists():
            raise FileExistsError("Refuse to overwrite existing search inventory")
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(serialized,encoding="utf-8")
    print(serialized,end="")

if __name__=="__main__":
    main()
