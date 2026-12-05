#!/usr/bin/env python3
"""Frozen C2 E3 paired retrospective daily-peak evaluation.

Input is a sourced evaluation CSV, not proof of authentic EIA or ERA5.
Models must predict the same BA/date observations; the evaluator never trains.
Observed-tail subsets are retrospective diagnostics, NOT event-alert recall.
"""
import argparse
import csv
import json
import math
from collections import defaultdict
from datetime import date
from pathlib import Path

REQUIRED={"ba","date","year_block","model","regime","actual_peak_mw",
          "predicted_peak_mw","episode_id"}
ALLOWED_BLOCKS={"development_train","development_validation","previously_inspected_test"}
ALLOWED_REGIMES={"calendar_only","hindsight_oracle","issue_time_candidate"}

def parse(rows):
    observations={}
    for i,r in enumerate(rows,2):
        if not REQUIRED.issubset(r):
            raise ValueError(f"Missing required columns on row {i}")
        ba,day,model,regime=r["ba"],r["date"],r["model"],r["regime"]
        if not ba or not model or regime not in ALLOWED_REGIMES:
            raise ValueError("BA/model/regime invalid")
        d=date.fromisoformat(day)
        block=r["year_block"]
        expected=("development_train" if d.year in (2020,2021,2022) else
                  "development_validation" if d.year==2023 else
                  "previously_inspected_test" if d.year in (2024,2025) else None)
        if block not in ALLOWED_BLOCKS or block != expected:
            raise ValueError("Year-block mismatch; do not relabel inspected data blind")
        try:
            actual=float(r["actual_peak_mw"]);pred=float(r["predicted_peak_mw"])
        except (TypeError,ValueError) as exc:
            raise ValueError("Invalid peak values") from exc
        if not (math.isfinite(actual) and math.isfinite(pred) and actual>0 and pred>=0):
            raise ValueError("Invalid or nonphysical peak values")
        key=(ba,day,model,regime)
        if key in observations:raise ValueError("Duplicate model observation")
        observations[key]=dict(ba=ba,day=day,block=block,model=model,regime=regime,
                               actual=actual,pred=pred,episode=r["episode_id"])
    if not observations:raise ValueError("Empty evaluation")
    return observations

def evaluate(rows, *, reference_model, challenger_model, reference_regime="calendar_only",
             challenger_regime="hindsight_oracle", min_episodes=8):
    if min_episodes<1:raise ValueError("Invalid minimum episode threshold")
    data=parse(rows)
    grouped=defaultdict(dict)
    for r in data.values():
        key=(r["ba"],r["day"],r["block"])
        k=(r["model"],r["regime"])
        grouped[key][k]=r
    results=defaultdict(list)
    ref=(reference_model,reference_regime);chall=(challenger_model,challenger_regime)
    for key,table in grouped.items():
        if ref not in table or chall not in table:
            # Complete-case paired comparison only, never silently report
            # one model's larger nonpaired sample as the comparator.
            continue
        a,b=table[ref],table[chall]
        if a["actual"]!=b["actual"] or a["episode"]!=b["episode"]:
            raise ValueError(f"Paired target / episode mismatch at {key}")
        results[(a["ba"],a["block"])].append((a,b))
    if not results:raise ValueError("No exactly paired model observations")
    summaries=[]
    for (ba,block),pairs in sorted(results.items()):
        def mean(xs):return sum(xs)/len(xs)
        err_ref=[a["pred"]-a["actual"] for a,b in pairs]
        err_ch=[b["pred"]-b["actual"] for a,b in pairs]
        episodes={a["episode"] for a,b in pairs if a["episode"].strip()}
        # Episode labels are not assumed independent merely because distinct:
        # comparisons across calendar years must also track the year.
        independent={(a["day"][:4],a["episode"]) for a,b in pairs if a["episode"].strip()}
        def metr(errors):
            return dict(mae_mw=mean([abs(e) for e in errors]),
                        mean_signed_error_mw=mean(errors),
                        underforecast_fraction=mean([e<0 for e in errors]),
                        mean_underforecast_magnitude_mw=(
                           mean([-e for e in errors if e<0]) if any(e<0 for e in errors) else 0.0))
        baseline=metr(err_ref);candidate=metr(err_ch)
        summaries.append({
            "ba":ba,"block":block,"paired_days":len(pairs),
            "episode_count":len(independent),
            "episode_interval_admitted":False,
            "episode_interval_reason":("less_than_8_independent_episodes" if len(independent)<min_episodes
                                      else "not_computed_no_cluster_bootstrap"),
            "reference_model":reference_model,"reference_regime":reference_regime,
            "challenger_model":challenger_model,"challenger_regime":challenger_regime,
            "reference":baseline,"challenger":candidate,
            "paired_delta_mae_mw":candidate["mae_mw"]-baseline["mae_mw"],
            "paired_delta_underforecast_fraction":candidate["underforecast_fraction"]-baseline["underforecast_fraction"],
            "blind_test":False,"operational_forecast_skill_admitted":False,
            "high_demand_tail_alert_recall_estimated":False
        })
    return summaries

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input_csv",type=Path);p.add_argument("--output",required=True,type=Path)
    p.add_argument("--reference-model",required=True)
    p.add_argument("--challenger-model",required=True)
    p.add_argument("--reference-regime",default="calendar_only")
    p.add_argument("--challenger-regime",default="hindsight_oracle")
    a=p.parse_args()
    with a.input_csv.open(newline="",encoding="utf-8-sig") as f:
        rows=list(csv.DictReader(f))
    results=evaluate(rows,reference_model=a.reference_model,
                     challenger_model=a.challenger_model,
                     reference_regime=a.reference_regime,
                     challenger_regime=a.challenger_regime)
    if a.output.exists():raise FileExistsError("Refuse overwrite")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps({"status":"paired_retrospective_diagnostic_only",
       "results":results},indent=2)+"\n",encoding="utf-8")
    print(json.dumps(results,indent=2))
if __name__=="__main__":main()
