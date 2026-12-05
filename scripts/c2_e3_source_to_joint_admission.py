#!/usr/bin/env python3
"""C2 E3 evidence waterfall: independent source / hourly join / prediction gates.

This module NEVER upgrades an EIA source-only year to a validated EIA×ERA5
training year. Joined data require separate genuine lineage and geography QA.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from scripts.c2_eia930_wave_status_matrix import reconcile, BAS, YEARS

DOCS = (
    "docs/E2_WAVE1_VERIFIED_STATUS.json",
    "docs/E2_WAVE2_VERIFIED_STATUS.json",
    "docs/E2_WAVE3_VERIFIED_STATUS.json",
)
STANDALONE = "docs/E2_CISO2024_STANDALONE_SOURCE_STATUS.json"
DIAGNOSTIC = "docs/E2_AZPS2023_DIAGNOSTIC_STATUS.json"

def load(root):
    def read(path):
        return json.loads((Path(root) / path).read_text(encoding="utf-8"))
    return reconcile([read(p) for p in DOCS], [read(STANDALONE)], read(DIAGNOSTIC))

def joint_observations(folder):
    """Inspect local manifest+CSV candidates without representing them as genuine verified joins."""
    found = {}
    if folder is None:
        return found
    folder = Path(folder)
    if not folder.is_dir():
        raise ValueError("Joint data directory does not exist")
    for manifest_file in sorted(folder.glob("*.manifest.json")):
        m = json.loads(manifest_file.read_text(encoding="utf-8"))
        if m.get("source_kind") != "EIA930_ERA5_BA_proxy_joint":
            continue
        ba,year = m.get("ba"),m.get("year")
        if ba not in BAS or type(year) is not int or year not in YEARS:
            raise ValueError("Invalid BA/year joint candidate")
        key = (ba,year)
        if key in found:
            raise ValueError("Duplicate BA-year joint candidate")
        # Python with_suffix would not remove '.manifest.json' correctly.
        if not manifest_file.name.endswith(".manifest.json"):
            raise ValueError("Expected a CSV-associated manifest")
        csvfile = manifest_file.with_name(manifest_file.name[:-len(".manifest.json")] + ".csv")
        if not csvfile.is_file():
            raise ValueError("Joint CSV absent: " + str(csvfile))
        digest = hashlib.sha256(csvfile.read_bytes()).hexdigest()
        if digest != m.get("sha256_csv"):
            raise ValueError("Joint CSV hash mismatch: " + str(csvfile))
        from scripts.c2_e2_joint_coverage_gate import utc_hour, expected_hours
        stamps=set()
        with csvfile.open(newline="",encoding="utf-8-sig") as fp:
            reader=csv.DictReader(fp)
            if not {"ba","timestamp_utc","demand_mw","temperature_c"}.issubset(reader.fieldnames or []):
                raise ValueError("Joint schema mismatch")
            for row in reader:
                t=utc_hour(row["timestamp_utc"])
                if row["ba"] != ba or t.year != year or t in stamps:
                    raise ValueError("Joint BA/hour duplicate or mismatch")
                import math
                demand=float(row["demand_mw"])
                weather=float(row["temperature_c"])
                if not math.isfinite(demand) or demand < 0 or not math.isfinite(weather):
                    raise ValueError("Invalid joint source values")
                stamps.add(t)
        if len(stamps) != int(m.get("shared_hours",-1)):
            raise ValueError("Joint row count disagrees with manifest")
        if not m.get("eia_sha256") or not m.get("weather_sha256"):
            raise ValueError("Missing paired input hashes")
        found[key]={"candidate_joint_bytes_verified":True,
                    "candidate_joint_hours":len(stamps),
                    "candidate_joint_coverage":round(len(stamps)/expected_hours(year),6)}
    return found

def build(root, candidate_folder=None):
    source=load(root)
    candidates=joint_observations(candidate_folder)
    rows=[]
    for r in source:
        key=(r["ba"],r["year"])
        q=candidates.get(key,{})
        if q and not r["source_verified"]:
            raise ValueError(f"Joint candidate is based on a source-blocked BA-year: {key}")
        rows.append({
            "ba":r["ba"],"year":r["year"],"eia_source_verified":r["source_verified"],
            "eia_source_status":r["source_status"],
            "candidate_joint_bytes_verified":q.get("candidate_joint_bytes_verified",False),
            "candidate_joint_hours":q.get("candidate_joint_hours"),
            "candidate_joint_coverage":q.get("candidate_joint_coverage"),
            "independent_eia_joint_lineage_verified":False,
            "ba_geography_validated":False,
            "era5_joint_scientific_admission":False,
            "retrospective_training_admitted":False,
            "prospective_forecast_admitted":False,
            "cmip6_pypsa_prediction_admitted":False
        })
    return rows

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--repo-root",default=".")
    ap.add_argument("--joint-dir",default=None)
    ap.add_argument("--output",required=True)
    a=ap.parse_args()
    rows=build(a.repo_root,a.joint_dir)
    dest=Path(a.output);dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("w",newline="",encoding="utf-8") as fp:
        writer=csv.DictWriter(fp,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
    print(json.dumps({"ba_years":len(rows),
       "eia_source_verified":sum(r["eia_source_verified"] for r in rows),
       "independent_hourly_joint_admitted":sum(r["era5_joint_scientific_admission"] for r in rows),
       "retrospective_training_admitted":sum(r["retrospective_training_admitted"] for r in rows),
       "forecast_admitted":sum(r["prospective_forecast_admitted"] for r in rows),
       "status":"source_only_waterfall_no_model_admission"},indent=2))
if __name__=="__main__":main()
