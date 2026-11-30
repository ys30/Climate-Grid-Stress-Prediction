#!/usr/bin/env python3
"""Select only immutable E2 event/control BA-days from a complete 408-day A/B/C source.

This is a structural adaptation after the full 408-date source merge. Source
authenticity and historical geographic suitability remain independent gates.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from scripts.c2_e2_frozen_cohort_gate import EXPECTED_DAYS, EXPECTED_EPISODES
from scripts.c2_e2_spatial_proxy_matching_robustness import cohort

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def select(merged_dir, events_path, controls_path, out):
    merged_dir, out = Path(merged_dir), Path(out)
    if out.exists():
        raise ValueError("output exists; refuse overwrite")
    events = cohort(events_path, 2024, True)
    controls = cohort(controls_path, 2023, False)
    from collections import Counter
    if dict(Counter(x["ba"] for x in events)) != EXPECTED_DAYS:
        raise ValueError("frozen original 51 event dates changed")
    for ba, count in EXPECTED_EPISODES.items():
        if len({x["episode"] for x in events if x["ba"] == ba}) != count:
            raise ValueError("original 14 event episodes changed")
    if not all(any(x["ba"] == ba for x in controls) for ba in EXPECTED_DAYS):
        raise ValueError("missing historical BA controls")
    needed = {(x["ba"], x["day"].isoformat()) for x in events + controls}
    if len(needed) != len(events) + len(controls):
        raise ValueError("duplicate or overlapping E2 cohorts")
    audit = json.loads((merged_dir / "all_batches_source_manifest.json").read_text())
    if audit.get("n_source_days") != 408 or audit.get("all_expected_utc_dates_complete") is not True:
        raise ValueError("408-date source merge not complete")
    if audit.get("historical_ba_geography_approved") is not False or audit.get("model_training_permitted") is not False:
        raise ValueError("historical weather geography admission invalid")
    prepared = {}
    for label in "ABC":
        path = merged_dir / f"candidate_{label}_real_era5_daily.csv"
        mpath = path.with_suffix(".manifest.json")
        meta = json.loads(mpath.read_text())
        if meta.get("sha256_csv") != digest(path):
            raise ValueError("full source temperature digest mismatch")
        if meta.get("original_real_era5") is not True or meta.get("geography_approved") is not False or meta.get("model_training_eligible") is not False:
            raise ValueError("source origin/admission flags invalid")
        with path.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        picked = {}
        for row in rows:
            key = (row["ba"], row["date_utc"])
            if key in picked:
                raise ValueError("duplicate source BA/date entry")
            picked[key] = row
        if len(picked) != 408 * 4:
            raise ValueError("original BA/date coverage incomplete")
        if not needed.issubset(picked):
            raise ValueError("missing immutable E2 event/control exposure dates")
        prepared[label] = (meta, [picked[key] for key in sorted(needed)])
    out.mkdir(parents=True)
    for label, (meta, records) in prepared.items():
        path = out / f"candidate_{label}_cohort_only.csv"
        with path.open("w", newline="", encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=("ba","date_utc","temperature_mean_c"))
            w.writeheader()
            for row in records:
                w.writerow({key: row[key] for key in w.fieldnames})
        manifest=dict(meta)
        manifest["sha256_csv"]=digest(path)
        manifest["original_complete_source_sha256"]=digest(merged_dir / f"candidate_{label}_real_era5_daily.csv")
        manifest["original_cohort_event_sha256"]=digest(events_path)
        manifest["original_cohort_control_sha256"]=digest(controls_path)
        manifest["cohort_extraction_only"]=True
        path.with_suffix(".manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    (out/"cohort_selection_provenance.json").write_text(json.dumps({
        "source_merge_manifest_sha256":digest(merged_dir/"all_batches_source_manifest.json"),
        "event_source_sha256":digest(events_path),"control_source_sha256":digest(controls_path),
        "cohort_ba_day_count":len(needed),"geography_approved":False,
        "original_artifacts_independently_authenticated":False,
        "model_training_permitted":False,
        "note":"Cohort-only subset of the full 408-date source; does not independently authenticate external ERA5 sources."
    },indent=2,sort_keys=True)+"\n")
    return len(needed)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--merged",required=True)
    p.add_argument("--events",required=True)
    p.add_argument("--controls",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    print("source cohort BA-date keys:",select(a.merged,a.events,a.controls,a.out))

if __name__=="__main__":
    main()
