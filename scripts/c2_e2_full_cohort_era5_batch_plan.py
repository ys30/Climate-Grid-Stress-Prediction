#!/usr/bin/env python3
"""Prepare immutable, exact-date ARCO ERA5 acquisition manifests for C2 E2.

This is a preparation utility. It does NOT retrieve weather or authenticate
EIA cohort source archives. All input cohort files require upstream source audit.
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from scripts.c2_e2_frozen_cohort_gate import EXPECTED_DAYS, EXPECTED_EPISODES
from scripts.c2_e2_spatial_proxy_matching_robustness import cohort

def plan(events_csv, controls_csv, days_per_batch=7):
    if not 1 <= days_per_batch <= 31:
        raise ValueError("batch size must be between 1 and 31 UTC days")
    events=cohort(events_csv,2024,True)
    controls=cohort(controls_csv,2023,False)
    if dict(Counter(r["ba"] for r in events))!=EXPECTED_DAYS:
        raise ValueError("frozen 2024 original 51 event dates mismatch")
    if {ba:len({r["episode"] for r in events if r["ba"]==ba}) for ba in EXPECTED_DAYS}!=EXPECTED_EPISODES:
        raise ValueError("frozen original 14 episodes mismatch")
    if any(not any(r["ba"]==ba for r in controls) for ba in EXPECTED_DAYS):
        raise ValueError("missing 2023 source-qualified control pool for BA")
    dates=sorted({r["day"].isoformat() for r in events+controls})
    keys={(r["ba"],r["day"]) for r in events+controls}
    if len(keys)!=len(events)+len(controls):
        raise ValueError("duplicate event/control key")
    batches=[dates[i:i+days_per_batch] for i in range(0,len(dates),days_per_batch)]
    return {
        "type":"C2_E2_UNAPPROVED_SPATIAL_ERA5_DATE_ACQUISITION_PLAN",
        "event_year":2024,"control_year":2023,
        "frozen_event_day_count":len(events),"frozen_event_episode_count":14,
        "historical_control_ba_day_count":dict(Counter(r["ba"] for r in controls)),
        "unique_utc_source_dates":len(dates),
        "expected_all_ba_abc_daily_rows":len(dates)*4*3,
        "expected_all_ba_abc_hourly_rows":len(dates)*4*3*24,
        "batches":[{"index":i+1,"utc_dates":v,"days":len(v)}
                   for i,v in enumerate(batches)],
        "upstream_cohort_csv_sha256":{
            "2024_events":hashlib.sha256(Path(events_csv).read_bytes()).hexdigest(),
            "2023_controls":hashlib.sha256(Path(controls_csv).read_bytes()).hexdigest()},
        "require_exact_utc_hours":"00:00..23:00 for each BA and A/B/C proxy",
        "geography_approved":False,"model_training_permitted":False,
        "authentic_external_source_provenance_verified":False,
        "note":"Dates can be shared across BAs; counts are source dates, not BA-date observations. This is not an ERA5 retrieval or full-coverage finding."
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--events",required=True)
    p.add_argument("--controls",required=True)
    p.add_argument("--out",required=True)
    p.add_argument("--days-per-batch",type=int,default=7)
    args=p.parse_args()
    output=Path(args.out)
    if output.exists():p.error("output already exists; do not overwrite provenance")
    result=plan(args.events,args.controls,args.days_per_batch)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")

if __name__=="__main__":
    main()
