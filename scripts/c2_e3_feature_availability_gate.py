#!/usr/bin/env python3
"""C2 E3 time-of-availability and year-block audit for forecast features.

Synthetic/manifest-level contract. No EIA-930, ERA5 or NWP forecast data are
downloaded, and passing this audit does not verify an operational forecast.
"""
import argparse
import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ALLOWED_BAS = {"CISO", "AZPS", "BPAT", "SRP"}
YEAR_BLOCKS = {
    2020: "development_train", 2021: "development_train",
    2022: "development_train", 2023: "development_validation",
    2024: "previously_inspected_test", 2025: "previously_inspected_test",
}
FIELDS = (
    "ba", "target_utc", "issue_utc", "weather_valid_utc",
    "weather_available_utc", "weather_kind", "claimed_regime",
)
KINDS = {"era5_reanalysis", "nwp_forecast"}
REGIMES = {"hindsight_oracle", "issue_time_candidate"}

def parse_utc(s):
    if not isinstance(s,str) or not (s.endswith("Z") or s.endswith("+00:00")):
        raise ValueError("Explicit UTC timezone required")
    t = datetime.fromisoformat(s.replace("Z","+00:00"))
    if t.utcoffset().total_seconds() != 0:
        raise ValueError("Non-UTC timestamp")
    return t.astimezone(timezone.utc)

def audit(rows):
    seen=set()
    out=[]
    for i,r in enumerate(rows,2):
        try:
            missing=[k for k in FIELDS if k not in r or r[k] in (None,"")]
            if missing:
                raise ValueError("Missing fields: "+",".join(missing))
            ba=r["ba"]
            if ba not in ALLOWED_BAS:
                raise ValueError("Unregistered BA")
            target,issue,valid,available = (parse_utc(r[k]) for k in (
                "target_utc","issue_utc","weather_valid_utc","weather_available_utc"))
            if target.year not in YEAR_BLOCKS:
                raise ValueError("Outside frozen 2020-2025 cohorts")
            if not issue < target:
                raise ValueError("Issue time must precede target")
            if valid != target:
                raise ValueError("Weather valid timestamp must match target")
            if available < valid and r["weather_kind"] == "era5_reanalysis":
                raise ValueError("ERA5 availability before validity is implausible")
            if r["weather_kind"] not in KINDS or r["claimed_regime"] not in REGIMES:
                raise ValueError("Unknown input regime")
            key=(ba,target,issue)
            if key in seen:
                raise ValueError("Duplicate BA/target/issue")
            seen.add(key)
            asof_valid = (
                r["weather_kind"] == "nwp_forecast"
                and available <= issue
                and valid > issue
            )
            if r["claimed_regime"] == "issue_time_candidate" and not asof_valid:
                raise ValueError("Non-as-of weather cannot enter issue-time forecasting")
            out.append({
                "ba":ba,"year":target.year,"year_block":YEAR_BLOCKS[target.year],
                "weather_kind":r["weather_kind"],
                "claimed_regime":r["claimed_regime"],
                "feature_asof_eligible":asof_valid,
                "forecast_issue_provenance_independently_verified":False,
                "blind_test":False,
                "operational_forecast_skill_admitted":False,
                "climate_causal_attribution_admitted":False,
            })
        except (KeyError,ValueError,TypeError,AttributeError) as exc:
            raise ValueError(f"Row {i}: {exc}") from exc
    if not out:
        raise ValueError("No forecast feature records")
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv",type=Path)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    with args.input_csv.open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if not set(FIELDS).issubset(reader.fieldnames or ()):
            raise ValueError("Missing columns")
        rows=audit(list(reader))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    if args.output.exists():
        raise FileExistsError("Refuse overwrite")
    with args.output.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({"rows":len(rows),"regimes":dict(Counter(r["claimed_regime"] for r in rows)),
        "candidate_asof_rows":sum(r["feature_asof_eligible"] for r in rows),
        "independently_verified_operational_forecast_rows":0,
        "note":"candidate as-of check is necessary, not sufficient for forecast provenance"},
        indent=2))
if __name__=="__main__":
    main()
