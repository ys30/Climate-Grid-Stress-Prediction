#!/usr/bin/env python3
"""Fail-closed join of original 408-date C2 ERA5 ABC batch artifacts.

Requires the original audited plan and all batches; never imputes source data,
never represents geography or future forecast inputs as approved.
"""
import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def merge(plan_path, batch_dirs, output):
    plan_path = Path(plan_path)
    plan = json.loads(plan_path.read_text())
    if plan.get("type") != "C2_E2_UNAPPROVED_SPATIAL_ERA5_DATE_ACQUISITION_PLAN":
        raise ValueError("wrong acquisition plan")
    if plan.get("geography_approved") is not False or plan.get("model_training_permitted") is not False:
        raise ValueError("scientific admission unexpectedly granted")
    batches = plan["batches"]
    planned_dates = [date for batch in batches for date in batch["utc_dates"]]
    if len(planned_dates) != 408 or len(set(planned_dates)) != 408:
        raise ValueError("expected 408 distinct source dates in original plan")
    if len(batch_dirs) != len(batches):
        raise ValueError("all original planned source batches required; no partial analysis")
    expected_weights = None
    records = {}
    provenance = []
    for folder in batch_dirs:
        folder = Path(folder)
        meta = json.loads((folder / "source_provenance.json").read_text())
        index = meta["batch_index"]
        if not isinstance(index, int) or not 1 <= index <= len(batches):
            raise ValueError("batch index outside original plan")
        batch = batches[index - 1]
        if meta.get("planned_utc_dates") != batch["utc_dates"]:
            raise ValueError("batch source dates differ from original plan")
        if meta.get("original_full_plan_sha256") != sha(plan_path):
            raise ValueError("original acquisition plan SHA mismatch")
        if meta.get("original_2024_events_sha256") != plan["upstream_cohort_csv_sha256"]["2024_events"] or meta.get("original_2023_controls_sha256") != plan["upstream_cohort_csv_sha256"]["2023_controls"]:
            raise ValueError("original EIA event/control archive digest mismatch")
        if meta.get("geography_approved") is not False or meta.get("model_training_permitted") is not False:
            raise ValueError("unexpected geography or model admission")
        weights = meta.get("original_spatial_weight_sha256")
        if not isinstance(weights, dict) or set(weights) != {"A","B","C"} or any(len(str(x)) != 64 for x in weights.values()):
            raise ValueError("missing A/B/C source weight fingerprints")
        if expected_weights is None:
            expected_weights = weights
        elif weights != expected_weights:
            raise ValueError("original spatial weights changed across source batches")
        csv_file = folder / f"real_era5_abc_batch_{index:03d}_daily.csv"
        if sha(csv_file) != meta.get("original_daily_csv_sha256"):
            raise ValueError("batch CSV digest mismatch")
        with csv_file.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        if len(rows) != len(batch["utc_dates"]) * 12 or len(rows) != meta.get("n_daily_BA_proxy_rows"):
            raise ValueError("batch daily rows incomplete")
        expected = {(day, ba, proxy) for day in batch["utc_dates"]
                    for ba in ("CISO", "AZPS", "BPAT", "SRP") for proxy in "ABC"}
        found = set()
        for row in rows:
            key = (row["date_utc"], row["ba"], row["spatial_proxy"])
            if key in found or key not in expected or key in records:
                raise ValueError("duplicate, extraneous or overlapping BA/proxy/day")
            found.add(key)
            if int(row["observed_hour_count"]) != 24:
                raise ValueError("incomplete hourly source day")
            for column in ("temperature_mean_c", "temperature_max_c"):
                from math import isfinite
                v = float(row[column])
                if not isfinite(v) or not -100 < v < 70:
                    raise ValueError("invalid original temperature value")
            records[key] = row
        if found != expected:
            raise ValueError("missing BA/proxy/day source record")
        provenance.append({"batch_index":index, "source_sha256":sha(csv_file),
                           "source_dates":batch["utc_dates"]})
    if {x["batch_index"] for x in provenance} != set(range(1, len(batches)+1)):
        raise ValueError("missing or duplicate batch indexes")
    if len(records) != len(planned_dates) * 12:
        raise ValueError("global ERA5 date/proxy coverage incomplete")
    output = Path(output)
    if output.exists():
        raise ValueError("output already exists; no overwrite")
    output.mkdir(parents=True)
    for proxy in "ABC":
        path = output / f"candidate_{proxy}_real_era5_daily.csv"
        with path.open("w",newline="",encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=("ba","date_utc","temperature_mean_c"))
            writer.writeheader()
            for day in planned_dates:
                for ba in ("CISO","AZPS","BPAT","SRP"):
                    writer.writerow({k: records[(day,ba,proxy)][k] for k in ("ba","date_utc","temperature_mean_c")})
        manifest = {"sha256_csv":sha(path),
                    "source_dataset":"ARCO ERA5 public original gridded hourly 2m temperature",
                    "spatial_method":proxy,
                    "source_geometry_sha256":expected_weights[proxy],
                    "original_real_era5":True,
                    "geography_approved":False,
                    "model_training_eligible":False,
                    "source_provenance":"See all_batches_source_manifest.json; original archived artifacts independently verify before model admission"}
        path.with_suffix(".manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    (output/"all_batches_source_manifest.json").write_text(json.dumps({
        "original_plan_sha256":sha(plan_path),"n_source_days":408,
        "n_ba_proxy_days":len(records),"all_expected_utc_dates_complete":True,
        "independently_authenticated_original_artifacts":False,
        "historical_ba_geography_approved":False,
        "model_training_permitted":False,
        "source_batches":sorted(provenance,key=lambda p:p["batch_index"])
    },indent=2)+"\n")
    return output

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan",required=True)
    p.add_argument("--batch-dir",action="append",required=True)
    p.add_argument("--out",required=True)
    args=p.parse_args()
    merge(args.plan,args.batch_dir,args.out)

if __name__=="__main__":
    main()
