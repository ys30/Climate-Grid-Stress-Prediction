#!/usr/bin/env python3
"""Two-order matching decomposition and common-occurrence APE comparison.

For a bootstrap draw, F is frozen-pair mean on its matched occurrences; R
is the refitted-pair mean on its selected occurrences. H uses the F
occurrence set with R controls on the overlap; J uses the R occurrence
set with F controls on the overlap. Each bridge keeps the source algorithm's
control for its exclusive occurrences. Consequently:
R-F = (H-F) + (R-H) = (J-F) + (R-J).
Symmetrized, order-averaged assignment is ((H-F)+(R-J))/2, while coverage
is ((R-H)+(J-F))/2. This is symmetric accounting, not causal Shapley
attribution or an unbiased estimator. Historical control reuse constraints
still differ by method in repeated episode samples.
"""
import argparse
import csv
import hashlib
import json
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path

from scripts.c2_e2_episode_bootstrap_rematching_pilot import (
    original_inputs, BAS, MASKS, WINDOW, CALIPER
)
from scripts.c2_e2_era5_weather_common_support import matching

def read_csv(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def write_csv(path,rows):
    if not rows: raise ValueError("empty source verified rows")
    # Empty matched draws intentionally omit derived APE decomposition
    # fields. The complete union prevents first-row-dependent CSV schemas.
    fields=list(dict.fromkeys(key for row in rows for key in row))
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="raise")
        w.writeheader();w.writerows(rows)

def one_draw(events,controls,draw,weather,original_pairs):
    grouped=defaultdict(list)
    for event in events:
        grouped[event["episode"]].append(event)
    pseudo=[]
    for occ,ep in enumerate(draw):
        if ep not in grouped:
            raise ValueError("unknown frozen source episode")
        for e in sorted(grouped[ep],key=lambda v:v["day"]):
            pseudo.append({**e,"t":weather[(e["ba"],e["day"])],
                           "bootstrap_occurrence":occ})
    candidates=[{**c,"t":weather[(c["ba"],c["day"])]} for c in controls]
    by_day={c["day"].isoformat():c for c in candidates}
    fixed={i:original_pairs[e["day"].isoformat()] for i,e in enumerate(pseudo)
           if e["day"].isoformat() in original_pairs}
    _,selected=matching(pseudo,candidates,WINDOW,CALIPER,"t")
    if len(set(selected.values()))!=len(selected):
        raise AssertionError("refitted controls must be unique within a draw")
    refit={i:candidates[j]["day"].isoformat() for i,j in selected.items()}
    intersection=set(fixed)&set(refit)
    loss=set(fixed)-set(refit)
    gain=set(refit)-set(fixed)
    info={"fixed_n":len(fixed),"refit_n":len(refit),
          "common_n":len(intersection),"lost_n":len(loss),"gained_n":len(gain),
          "changed_control_common_n":sum(fixed[i]!=refit[i] for i in intersection),
          "duplicate_real_event_days":len(pseudo)-len({r["day"] for r in pseudo}),
          "valid_paired":bool(fixed and refit),
          "valid_common":bool(intersection)}
    if not info["valid_paired"]:
        return info
    def contrast(i,control_date):
        return pseudo[i]["ape"]-by_day[control_date]["ape"]
    f=statistics.mean(contrast(i,c) for i,c in fixed.items())
    r=statistics.mean(contrast(i,c) for i,c in refit.items())
    # First control substitutions, then change matched occurrence coverage
    h=statistics.mean(contrast(i,refit[i] if i in intersection else c)
                      for i,c in fixed.items())
    # Reverse: first matched occurrence coverage, then control substitutions
    j=statistics.mean(contrast(i,fixed[i] if i in intersection else c)
                      for i,c in refit.items())
    replacement_forward=h-f
    coverage_forward=r-h
    coverage_reverse=j-f
    replacement_reverse=r-j
    replacement_symmetric=(replacement_forward+replacement_reverse)/2
    coverage_symmetric=(coverage_forward+coverage_reverse)/2
    total=r-f
    if not all(math.isclose(total,a+b,rel_tol=0,abs_tol=1e-10) for a,b in (
        (replacement_forward,coverage_forward),
        (coverage_reverse,replacement_reverse),
        (replacement_symmetric,coverage_symmetric))):
        raise AssertionError("F-H-R/F-J-R accounting invariants violated")
    info.update(fixed_pp=f,refit_pp=r,
        common_f_pp=statistics.mean(contrast(i,fixed[i]) for i in intersection)
                     if intersection else None,
        common_r_pp=statistics.mean(contrast(i,refit[i]) for i in intersection)
                     if intersection else None,
        common_change_pp=statistics.mean(
            contrast(i,refit[i])-contrast(i,fixed[i]) for i in intersection
        ) if intersection else None,
        total_pp=total,
        replacement_forward_pp=replacement_forward,
        coverage_forward_pp=coverage_forward,
        coverage_reverse_pp=coverage_reverse,
        replacement_reverse_pp=replacement_reverse,
        replacement_symmetric_pp=replacement_symmetric,
        coverage_symmetric_pp=coverage_symmetric,
        path_dependence_replacement_pp=replacement_forward-replacement_reverse)
    return info

def analyze(events_csv,controls_csv,mask_paths,pairs_csv,summary_csv,
            previous_decomposition_csv,pilot_csv,reps=600,seed=20261201):
    if reps<100: raise ValueError("pilot requires >=100 event resamples")
    events,controls,episodes,weather,pair_map=original_inputs(
        events_csv,controls_csv,mask_paths,pairs_csv,summary_csv)
    old={(r["ba"],r["proxy"]):r for r in read_csv(previous_decomposition_csv)}
    pilot={(r["ba"],r["proxy"]):r for r in read_csv(pilot_csv)}
    if len(old)!=9 or len(pilot)!=9 or set(old)!=set(pilot):
        raise ValueError("all nine previous source-locked scenarios required")
    summary=[];audits=[]
    for bi,ba in enumerate(BAS):
        ev=[r for r in events if r["ba"]==ba]
        co=[r for r in controls if r["ba"]==ba]
        episode_ids=episodes[ba]
        rng=random.Random(seed+bi*10009)
        draws=[tuple(episode_ids[rng.randrange(len(episode_ids))]
                     for _ in episode_ids) for _ in range(reps)]
        for mask in MASKS:
            prior=old[(ba,mask)]
            old_pilot=pilot[(ba,mask)]
            draw_records=[]
            for i,draw in enumerate(draws):
                row=one_draw(ev,co,draw,weather[mask],pair_map[(ba,mask)])
                row.update(ba=ba,proxy=mask,replicate=i,episode_draw=";".join(draw))
                draw_records.append(row)
                audits.append(row)
            valid=[r for r in draw_records if r["valid_paired"]]
            common=[r for r in valid if r["valid_common"]]
            if len(valid)!=int(prior["valid_paired_draws"]) or len(valid)!=int(old_pilot["valid_paired_draws"]):
                raise ValueError("original pilot valid pair count not reproduced")
            if sum(r["duplicate_real_event_days"]>0 for r in draw_records)!=int(old_pilot["draws_with_duplicated_original_dates"]):
                raise ValueError("original pseudo-event duplication count not reproduced")
            if sum(r["refit_n"]>r["fixed_n"] for r in draw_records)!=int(old_pilot["draws_with_more_refit_matches"]):
                raise ValueError("original increased matching count not reproduced")
            if sum(r["refit_n"]<r["fixed_n"] for r in draw_records)!=int(old_pilot["draws_with_fewer_refit_matches"]):
                raise ValueError("original decreased matching count not reproduced")
            def avg(key,values=valid):
                return statistics.mean(row[key] for row in values) if values else None
            for field,source_field in (
                    ("total_pp","mean_total_refit_minus_fixed_pp"),
                    ("replacement_forward_pp","mean_common_assignment_substitution_pp"),
                    ("coverage_forward_pp","mean_coverage_composition_residual_pp")):
                if not math.isclose(avg(field),float(prior[source_field]),abs_tol=2e-6,rel_tol=0):
                    raise ValueError(f"original verified decomposition failed replay {ba} {mask} {field}")
            record={"ba":ba,"proxy":mask,"draws":reps,
                "valid_paired_draws":len(valid),"valid_common_draws":len(common),
                "draws_with_control_replacement":sum(r["changed_control_common_n"]>0 for r in draw_records),
                "draws_with_coverage_gain":sum(r["gained_n"]>0 for r in draw_records),
                "draws_with_coverage_loss":sum(r["lost_n"]>0 for r in draw_records),
                "total_rematched_minus_fixed_pp":round(avg("total_pp"),8),
                "forward_assignment_pp":round(avg("replacement_forward_pp"),8),
                "forward_coverage_pp":round(avg("coverage_forward_pp"),8),
                "reverse_coverage_pp":round(avg("coverage_reverse_pp"),8),
                "reverse_assignment_pp":round(avg("replacement_reverse_pp"),8),
                "symmetric_assignment_pp":round(avg("replacement_symmetric_pp"),8),
                "symmetric_coverage_pp":round(avg("coverage_symmetric_pp"),8),
                "path_dependence_assignment_pp":round(avg("path_dependence_replacement_pp"),8),
                "common_occurrence_original_control_pp":round(avg("common_f_pp",common),8) if common else "",
                "common_occurrence_refitted_control_pp":round(avg("common_r_pp",common),8) if common else "",
                "common_occurrence_control_change_pp":round(avg("common_change_pp",common),8) if common else "",
                "common_set_is_identical_for_control_comparison":True,
                "order_average_is_descriptive_not_causal":True}
            summary.append(record)
    if len(summary)!=9 or len(audits)!=reps*9:
        raise ValueError("source-locked nine-scenario episode draw audit incomplete")
    return summary,audits

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("events","controls","a","b","c","pairs","summary","previous","pilot","out"):
        p.add_argument("--"+name,required=True)
    p.add_argument("--reps",type=int,default=600)
    p.add_argument("--seed",type=int,default=20261201)
    args=p.parse_args()
    destination=Path(args.out)
    if destination.exists():p.error("refuse overwrite")
    result,audit=analyze(args.events,args.controls,
        {"A":args.a,"B":args.b,"C":args.c},args.pairs,args.summary,
        args.previous,args.pilot,args.reps,args.seed)
    destination.mkdir(parents=True)
    write_csv(destination/"bootstrap_two_order_common_set_summary.csv",result)
    write_csv(destination/"bootstrap_two_order_replicate_audit.csv",audit)
    metadata={"status":"RETROSPECTIVE_TWO_ORDER_COMMON_OCCURRENCE_DECOMPOSITION",
        "actual_original_BA_event_days":51,"actual_original_episodes":14,
        "draws_per_BA_proxy":args.reps,"seed":args.seed,
        "frozen_source_original_assignment_reproduced":True,
        "previous_600_draw_decomposition_reproduced":True,
        "two_order_accounting_validated_per_draw":True,
        "common_set_controls_comparison_validated":True,
        "symmetric_components_are_causal":False,"control_reuse_constraints_identical":False,
        "historical_DF_first_issue_verified":False,
        "actual_BA_geography_approved":False,"forecast_skill_claim_permitted":False,
        "source_sha256":{field:hashlib.sha256(Path(getattr(args,field)).read_bytes()).hexdigest()
            for field in ("events","controls","a","b","c","pairs","summary","previous","pilot")}}
    (destination/"scientific_admission.json").write_text(json.dumps(metadata,indent=2,sort_keys=True)+"\n")
    print("BA,proxy,total,forward_assignment,forward_coverage,reverse_assignment,reverse_coverage,symmetric_assignment,symmetric_coverage,common_only")
    for row in result:
        print(",".join(str(row[k]) for k in (
            "ba","proxy","total_rematched_minus_fixed_pp",
            "forward_assignment_pp","forward_coverage_pp",
            "reverse_assignment_pp","reverse_coverage_pp",
            "symmetric_assignment_pp","symmetric_coverage_pp",
            "common_occurrence_control_change_pp")))

if __name__=="__main__":
    main()
