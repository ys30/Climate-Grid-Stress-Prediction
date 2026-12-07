#!/usr/bin/env python3
"""Fail closed if C2 E3 manuscript tables drift from committed source aggregates.

Only checks statements derivable from three existing aggregate CSVs. Historical
duration rows and the 142/142 underforecast claim are deliberately NOT admitted
as independently reproduced daily evidence by this check.
"""
import argparse
import json
import re
from pathlib import Path
from scripts.c2_e3_existing_retrospective_aggregate_audit import (
    ANNUAL, PEAK, PERSIST, audit, number, read,
)

MANUSCRIPT="manuscript/C2_E3_Extreme_Load_Reliability_Realized_Weather_Retrospective_DRAFT.md"

def _table_after(md, marker):
    if md.count(marker)!=1:
        raise ValueError("Expected one manuscript table marker: "+marker)
    tail=md.split(marker,1)[1]
    lines=tail.splitlines()
    rows=[]
    active=False
    for line in lines:
        if line.startswith("|"):
            active=True
            fields=[cell.strip().replace("**","") for cell in line.strip().strip("|").split("|")]
            if fields and not all(re.fullmatch(r"[-: ]+",p) for p in fields):
                rows.append(fields)
        elif active:
            break
    if len(rows)<2:
        raise ValueError("Manuscript table is missing or incomplete: "+marker)
    return rows[0],rows[1:]

def _value(x):
    return float(x.replace(",","").replace("−","-").replace("+","").replace(" MW",""))

def _near(value,expected,tolerance=0.0011):
    if abs(value-expected)>tolerance:
        raise ValueError(f"Manuscript drift: {value} vs source {expected}")

def check(root):
    root=Path(root)
    source_annual=read(root/ANNUAL)
    source_peak=read(root/PEAK)
    source_event=read(root/PERSIST)
    verification=audit(source_annual,source_peak,source_event)
    text=(root/MANUSCRIPT).read_text(encoding="utf-8")
    peak={(r["ba"],r["training_variant"],r["estimator"]):r for r in source_peak}
    events={(r["event"],r["estimator"]):r for r in source_event}
    annual={(r["ba"],r["target"]):r for r in source_annual}
    checked=0

    # Table 1: original ridge year-mean peak, displayed to one decimal place.
    _,rows=_table_after(text,"**Table 1.**")
    if len(rows)!=4: raise ValueError("Table 1 must contain four BAs")
    for r in rows:
        if len(r)!=4:raise ValueError("Table 1 column count")
        ba=r[0]
        if ba not in ("AZPS","BPAT","CISO","SRP"):raise ValueError("Unregistered Table 1 BA")
        x=annual[(ba,"peak")]
        for displayed,key in zip(r[1:],("mean_calendar_baseline_test_MAE_MW",
                                         "mean_weather_augmented_test_MAE_MW",
                                         "weather_minus_baseline_MAE_MW")):
            _near(_value(displayed),number(x,key),0.051)
            checked+=1

    # Table 2: only the full 142-day row is present in original committed
    # aggregates; duration rows are previous report-only historical evidence.
    _,rows=_table_after(text,"**Table 2.**")
    if len(rows)!=4 or len(rows[0])!=5:raise ValueError("Table 2 layout changed")
    r=rows[0]
    if "all lengths" not in r[0]:raise ValueError("Table 2 pooled row missing")
    if (int(r[1]),int(r[2]))!=(19,142):
        raise ValueError("Table 2 pooled historical cohort counts changed")
    for idx,estimator in ((3,"ridge"),(4,"huber")):
        _near(_value(r[idx]),number(events[("high_load",estimator)],
                                    "weather_minus_calendar_MAE_MW"))
        checked+=1

    # Table 3: all 6 event-model source contrasts and shared denominators.
    _,rows=_table_after(text,"**Table 3.**")
    if len(rows)!=3:raise ValueError("Table 3 must contain three event categories")
    for row,event_name in zip(rows,("cold","warm","high_load")):
        if len(row)!=5:raise ValueError("Table 3 column count")
        source=events[(event_name,"ridge")]
        if (int(row[1]),int(row[2]))!=(
            int(source["pooled_persistent_days"]),int(source["episodes"])):
            raise ValueError("Table 3 event denominator drift: "+event_name)
        for idx,est in ((3,"ridge"),(4,"huber")):
            _near(_value(row[idx]),
                  number(events[(event_name,est)],"weather_minus_calendar_MAE_MW"))
            checked+=1

    # Table 4: original/filtered within-estimator contrasts plus their shift.
    _,rows=_table_after(text,"**Table 4.**")
    if len(rows)!=8:raise ValueError("Table 4 must contain 8 BA-estimator rows")
    keys=set()
    for row in rows:
        if len(row)!=5:raise ValueError("Table 4 column count")
        ba=row[0]
        est=row[1].lower()
        if est not in ("ridge","huber") or ba not in ("AZPS","BPAT","CISO","SRP"):
            raise ValueError("Unknown Table 4 model")
        if (ba,est) in keys:raise ValueError("Duplicate Table 4 model")
        keys.add((ba,est))
        orig=number(peak[(ba,"original",est)],"weather_minus_calendar_MAE_MW")
        filt=number(peak[(ba,"exclude_source_flagged_training_sensitivity",est)],
                    "weather_minus_calendar_MAE_MW")
        for displayed,expected in zip(row[2:],(orig,filt,filt-orig)):
            _near(_value(displayed),expected)
            checked+=1

    # Check substantive provenance limits, not arbitrary exact prose
    # such as "not independently": legitimate edits may say "cannot be
    # recalculated" or "unavailable for independent reinspection".
    abstract=text.split("## Abstract (provisional, evidence-limited)",1)[-1].split(
        "\n## ",1)[0].lower()
    expected_abstract_tokens=("52,392","7,626","unavailable",
                              "cannot be recalculated","realized")
    missing=[term for term in expected_abstract_tokens if term not in abstract]
    if missing:
        raise ValueError("Abstract provenance warning missing: "+str(missing))
    lowered=text.lower()
    for warning in ("not issued-weather forecast results",
                    "not formal calibrated confidence intervals",
                    "historical report only"):
        if warning not in lowered:
            raise ValueError("Scientific limitation statement missing: "+warning)
    # Fold-win counts are explicitly present in the 12-row real source.
    # Verify the distinct 33/36 claim rather than treating it as an
    # independent 72-score reprocessing exercise.
    held_year_comparisons=sum(int(r["n_test_years"]) for r in source_annual)
    weather_winning_folds=sum(int(r["weather_model_MAE_wins"]) for r in source_annual)
    if (held_year_comparisons,weather_winning_folds)!=(36,33):
        raise ValueError("Original source annual fold-win denominator drift")
    if not re.search(r"33\s*/\s*36",text):
        raise ValueError("Manuscript missing 33/36 source-reported fold wins")

    # Check directly recorded SRP training-sensitivity win-count flip.
    srp_ridge=peak[("SRP","original","ridge")]
    srp_ridge_filtered=peak[("SRP","exclude_source_flagged_training_sensitivity","ridge")]
    srp_huber=peak[("SRP","original","huber")]
    srp_huber_filtered=peak[("SRP","exclude_source_flagged_training_sensitivity","huber")]
    sensitivity_wins=tuple(int(r["weather_wins_of_3"]) for r in (
        srp_ridge,srp_ridge_filtered,srp_huber,srp_huber_filtered))
    if sensitivity_wins!=(1,3,3,3):
        raise ValueError("SRP training-sensitivity win-count drift")
    if "1/3 winning years" not in text or "3/3 under both settings" not in text:
        raise ValueError("Manuscript SRP winning-year description changed")
    if "11 of 12" not in text or verification["annual_weather_mae_better_ba_target_groups"]!=11:
        raise ValueError("Annual aggregate summary count drift")
    return {
        "status":"passed_real_aggregate_tables_only",
        "numeric_cells_checked":checked,
        "source_reported_weather_winning_folds":weather_winning_folds,
        "total_held_year_weather_calendar_comparisons":held_year_comparisons,
        "srp_ridge_original_and_filtered_weather_win_counts":list(sensitivity_wins[:2]),
        "srp_huber_original_and_filtered_weather_win_counts":list(sensitivity_wins[2:]),
        "individual_year_MAE_values_recomputed":False,
        "tables_verified_against_source":["Table 1","Table 2 pooled row only","Table 3","Table 4"],
        "table_2_duration_rows_recomputed_from_original_predictions":False,
        "signed_underforecast_142_day_claim_recomputed":False,
        "original_prediction_archive_authenticated":False,
        "operational_skill_claimed":False,
    }

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",default=".")
    a=parser.parse_args()
    print(json.dumps(check(a.root),indent=2))

if __name__=="__main__":
    main()
