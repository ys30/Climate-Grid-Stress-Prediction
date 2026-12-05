#!/usr/bin/env python3
"""Fail-closed, manuscript-ready summaries of the frozen 39 BA/date physical-hour audit.

Only reads source-verified CSV output from the independent original-data
reconstruction; no weather inference, retraining, or causal interpretation.
"""
import argparse
import csv
import json
import math
import statistics
from collections import Counter
from pathlib import Path

EXPECTED = {"CISO": 12, "AZPS": 10, "BPAT": 17}
NAME = "UTC_local_common_39_events_original_hourly_window_intersection.csv"


def summarize(rows):
    if len(rows) != 39:
        raise ValueError("Expected the frozen 39 common event labels")
    labels = set()
    groups = {ba: [] for ba in EXPECTED}
    for row in rows:
        ba = row.get("ba")
        key = (ba, row.get("same_BA_calendar_date_label"))
        if ba not in groups or not key[1] or key in labels:
            raise ValueError("Invalid or duplicate BA/date label")
        labels.add(key)
        def num(name):
            try:
                value = float(row[name])
            except (KeyError, ValueError, TypeError) as exc:
                raise ValueError(f"Missing or invalid {name}") from exc
            if not math.isfinite(value):
                raise ValueError(f"Nonfinite {name}")
            return value
        u, l, shared = (num(x) for x in (
            "UTC_source_interval_hours", "local_source_interval_hours",
            "physically_identical_source_hour_intersection"))
        uonly, lonly = num("UTC_only_hours"), num("local_only_hours")
        if u != 24 or l not in (23, 24, 25) or not (0 < shared < 24):
            raise ValueError("Physical window cardinality not admissible")
        if any(x != int(x) for x in (u, l, shared, uonly, lonly)):
            raise ValueError("Nonintegral source hour counts")
        if uonly != u - shared or lonly != l - shared:
            raise ValueError("Hour partition identity violation")
        if str(row.get("same_physical_24h_window", "")).lower() not in ("false", "0"):
            raise ValueError("Do not claim identical UTC/local days")
        if str(row.get("same_physical_hour_intersection_is_identical_measurements", "")).lower() not in ("true", "1"):
            raise ValueError("Unverified physical-hour measurement equality")
        peak_difference = num("local_minus_UTC_peak_MW")
        ape_difference = num("local_minus_UTC_archived_APE_pp")
        for k in ("UTC_peak_MW", "local_peak_MW", "intersection_peak_MW"):
            if num(k) <= 0:
                raise ValueError("Invalid peak MW")
        if not math.isclose(
            peak_difference, num("local_peak_MW") - num("UTC_peak_MW"), abs_tol=1e-5
        ):
            raise ValueError("Peak change not reproduced")
        if not math.isclose(
            ape_difference, num("local_archived_peak_APE_pct") - num("UTC_archived_peak_APE_pct"),
            abs_tol=1e-6
        ):
            raise ValueError("APE change not reproduced")
        groups[ba].append((shared, peak_difference, ape_difference,
                           str(row.get("different_observed_peak_timestamp_sets", "")).lower() == "true"))
    if {ba: len(vals) for ba, vals in groups.items()} != EXPECTED:
        raise ValueError("Frozen BA event distribution changed")
    output = []
    for ba, vals in groups.items():
        output.append({
            "ba": ba, "common_date_labels": len(vals),
            "mean_same_physical_hours": round(statistics.mean(v[0] for v in vals), 3),
            "min_same_physical_hours": int(min(v[0] for v in vals)),
            "max_same_physical_hours": int(max(v[0] for v in vals)),
            "different_peak_MW_count": sum(abs(v[1]) > 1e-7 for v in vals),
            "different_peak_hour_sets_count": sum(v[3] for v in vals),
            "mean_local_minus_UTC_APE_pp": round(statistics.mean(v[2] for v in vals), 6)
        })
    return output


def render(result):
    header = ("| BA | Shared BA-date labels | Mean identical source hours | Range | "
              "Peak MW changes | Disjoint peak-hour sets | Mean local−UTC archived peak APE (pp) |")
    lines = [
        "# E2 real EIA-930 UTC/local day physical-hour sensitivity",
        "",
        "**Verified source comparison; descriptive only.** The 39 common BA/date labels do not denote "
        "39 identical 24-hour periods. Values are computed from the original EIA-930 D/DF "
        "source-hour reconstruction. Archived DF first-issued forecast vintages, approved "
        "BA geographic zones and climate causal attribution are NOT verified.",
        "",
        header, "|---|---:|---:|---:|---:|---:|---:|"
    ]
    for r in result:
        lines.append(
            f'| {r["ba"]} | {r["common_date_labels"]} | '
            f'{r["mean_same_physical_hours"]:.3f} | '
            f'{r["min_same_physical_hours"]}–{r["max_same_physical_hours"]} | '
            f'{r["different_peak_MW_count"]} | {r["different_peak_hour_sets_count"]} | '
            f'{r["mean_local_minus_UTC_APE_pp"]:+.3f} |'
        )
    lines += ["", "Mean APE difference is computed over the SAME BA/date LABELS, "
              "but using distinct physical day windows; it is not a matched event-control "
              "effect, model skill estimate, or timezone causal effect.", ""]
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input-dir", required=True, type=Path)
    p.add_argument("--out-dir", required=True, type=Path)
    args = p.parse_args()
    with (args.input_dir / NAME).open(newline="", encoding="utf-8") as fp:
        result = summarize(list(csv.DictReader(fp)))
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "E2_39_common_labels_physical_hour_manuscript_table.md").write_text(
        render(result), encoding="utf-8")
    (args.out_dir / "E2_39_common_labels_physical_hour_summary.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(render(result))

if __name__ == "__main__":
    main()
