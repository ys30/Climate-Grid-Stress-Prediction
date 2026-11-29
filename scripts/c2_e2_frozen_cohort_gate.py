#!/usr/bin/env python3
"""Fail-closed preflight for the frozen 2024 E2 full-cohort spatial comparison.

This gate does not download data, authenticate a source merely from a manifest,
or authorize geographic masks for model training.
"""
import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from scripts.c2_e2_spatial_proxy_matching_robustness import cohort, exposure

EXPECTED_DAYS = {"CISO": 17, "AZPS": 16, "BPAT": 18}
EXPECTED_EPISODES = {"CISO": 5, "AZPS": 5, "BPAT": 4}

def inspect(events_csv, controls_csv, exposure_files):
    events = cohort(events_csv, 2024, True)
    controls = cohort(controls_csv, 2023, False)
    day_counts = Counter(x["ba"] for x in events)
    episode_sets = defaultdict(set)
    for x in events:
        episode_sets[x["ba"]].add(x["episode"])
    episode_counts = {ba: len(episode_sets[ba]) for ba in EXPECTED_DAYS}
    if dict(day_counts) != EXPECTED_DAYS:
        raise ValueError(f"2024 frozen event-day cohort mismatch: {dict(day_counts)}")
    if episode_counts != EXPECTED_EPISODES:
        raise ValueError(f"2024 frozen episode cohort mismatch: {episode_counts}")
    if len(exposure_files) < 2:
        raise ValueError("at least two independent candidate exposure files required")
    needed = {(x["ba"], x["day"]) for x in events + controls}
    if len(needed) != len(events) + len(controls):
        raise ValueError("event/control dates overlap or duplicate")
    exposures = {}
    for label, filename in exposure_files.items():
        if not label or not label.replace("_", "").isalnum():
            raise ValueError("invalid exposure label")
        temperatures, manifest = exposure(filename)
        if set(temperatures) != needed:
            raise ValueError(f"{label}: full-cohort weather coverage mismatch; no truncation or imputation")
        exposures[label] = {
            "csv_sha256": hashlib.sha256(Path(filename).read_bytes()).hexdigest(),
            "source_dataset": manifest["source_dataset"],
            "spatial_method": manifest["spatial_method"],
            "source_geometry_sha256": manifest["source_geometry_sha256"],
            "geography_approved": False,
        }
    return {
        "status": "STRUCTURAL_COHORT_PREFLIGHT_ONLY",
        "full_cohort_weather_complete": True,
        "real_era5_source_independently_authenticated": False,
        "historical_ba_geography_approved": False,
        "model_training_permitted": False,
        "frozen_2024_event_days": dict(day_counts),
        "frozen_2024_episodes": episode_counts,
        "historical_2023_control_dates": dict(Counter(x["ba"] for x in controls)),
        "events_csv_sha256": hashlib.sha256(Path(events_csv).read_bytes()).hexdigest(),
        "controls_csv_sha256": hashlib.sha256(Path(controls_csv).read_bytes()).hexdigest(),
        "exposures": exposures,
        "warning": "A manifest plus internal SHA checks do not independently prove external ERA5 provenance.",
    }

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--events", required=True)
    p.add_argument("--controls", required=True)
    p.add_argument("--exposure", action="append", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    sources = {}
    for item in args.exposure:
        label, sep, path = item.partition(":")
        if not sep or not label or not path or label in sources:
            p.error("each exposure requires distinct LABEL:CSV")
        sources[label] = path
    destination = Path(args.output)
    if destination.exists():
        p.error("preflight report exists; refuse overwrite")
    report = inspect(args.events, args.controls, sources)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")

if __name__ == "__main__":
    main()
