#!/usr/bin/env python3
"""Gate 59 original C2 E2 ERA5 artifacts before creating 408-day candidate weather.

No data retrieval, infilling, geographic approval or forecasting is performed.
"""
import argparse
import json
from pathlib import Path
from scripts.c2_e2_audit_partial_real_abc_batches import verify
from scripts.c2_e2_merge_full_era5_abc_batches import merge

def reconcile(plan_path, archives_root, output):
    root=Path(archives_root)
    directories=[]
    for i in range(1,60):
        folder=root/f"batch{i}"
        if not folder.is_dir():
            raise ValueError(f"missing original source archive batch {i}")
        matches=list(folder.rglob("source_provenance.json"))
        if len(matches)!=1:
            raise ValueError(f"expected one provenance file for batch {i}, found {len(matches)}")
        directories.append(matches[0].parent)
    audit=verify(plan_path,directories,list(range(1,60)))
    if audit["verified_source_dates"]!=408 or audit["verified_daily_ba_proxy_rows"]!=4896:
        raise ValueError("full original ERA5 date/proxy source count invalid")
    dest=Path(output)
    if dest.exists():
        raise ValueError("report directory already exists; no overwrite")
    # Merge revalidates the complete source plan and daily hashes.
    merge(plan_path,directories,dest)
    (dest/"original_59_batch_archive_audit.json").write_text(
        json.dumps(audit,indent=2,sort_keys=True)+"\n")
    return audit

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan",required=True)
    p.add_argument("--archives",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    r=reconcile(a.plan,a.archives,a.out)
    print(json.dumps({"verified_source_dates":r["verified_source_dates"],
                      "verified_daily_ba_proxy_rows":r["verified_daily_ba_proxy_rows"],
                      "historical_ba_geography_approved":False,
                      "model_training_permitted":False},indent=2))

if __name__=="__main__":
    main()
