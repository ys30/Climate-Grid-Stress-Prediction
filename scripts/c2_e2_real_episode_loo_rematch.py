#!/usr/bin/env python3
"""Reoptimize original E2 one-to-one historical controls after each episode deletion.

This is a retrospective robustness diagnostic, NOT a bootstrap uncertainty
interval, prospective forecast-skill test, validated BA operating geography,
or climate-change attribution. All original source cohorts remain immutable.
"""
import argparse
import csv
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from scripts.c2_e2_spatial_proxy_matching_robustness import (
    BAS, WINDOWS, CALIPERS, cohort, exposure
)
from scripts.c2_e2_era5_weather_common_support import matching

EXPECTED_DAYS={"CISO":17,"AZPS":16,"BPAT":18}
EXPECTED_EPISODES={"CISO":5,"AZPS":5,"BPAT":4}
PROXIES=("A","B","C")

def read(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))

def mean(values):
    return statistics.mean(values) if values else None

def match_selected(events,controls,window,caliper):
    counts,selected=matching(events,controls,window,caliper,"t")
    if len(set(selected.values()))!=len(selected):
        raise AssertionError("historical control reused within matching")
    return {events[i]["day"].isoformat():controls[j]["day"].isoformat()
            for i,j in selected.items()}

def compute(events_csv,controls_csv,weather_paths,baseline_pair_csv,baseline_summary_csv):
    events=cohort(events_csv,2024,True)
    controls=cohort(controls_csv,2023,False)
    if dict(Counter(x["ba"] for x in events))!=EXPECTED_DAYS:
        raise ValueError("original 51-day frozen event roster changed")
    episode_ids={ba:sorted({e["episode"] for e in events if e["ba"]==ba}) for ba in BAS}
    if {ba:len(v) for ba,v in episode_ids.items()}!=EXPECTED_EPISODES:
        raise ValueError("original 14 frozen episodes changed")
    keys={(x["ba"],x["day"]) for x in events+controls}
    if len(keys)!=len(events)+len(controls):
        raise ValueError("original event/control BA/date collision")
    if set(weather_paths)!=set(PROXIES):
        raise ValueError("must use all three original A/B/C candidate weather masks")
    exposures={}
    for label,path in weather_paths.items():
        t,metadata=exposure(path)
        if metadata.get("spatial_method")!=label or set(t)!=keys:
            raise ValueError("original A/B/C spatial candidate mask/coverage mismatch")
        exposures[label]=t

    baseline=defaultdict(dict)
    reference={}
    for row in read(baseline_summary_csv):
        key=(row["ba"],row["month_window"],int(row["temp_caliper_c"]),row["proxy"])
        if key in reference:
            raise ValueError("duplicate frozen A/B/C baseline scenario")
        reference[key]=int(row["matched_days"])
    expected={(ba,w,c,p) for ba in BAS for w in WINDOWS for c in CALIPERS for p in PROXIES}
    if set(reference)!=expected:
        raise ValueError("original 54 baseline matching scenarios not complete")
    for row in read(baseline_pair_csv):
        key=(row["ba"],row["month_window"],int(row["temp_caliper_c"]),row["proxy"])
        event_day=row["event_date"];control_day=row["control_date"]
        if key not in expected or event_day in baseline[key] or control_day in baseline[key].values():
            raise ValueError("duplicate or malformed original frozen baseline pair")
        baseline[key][event_day]=control_day

    original_events={(x["ba"],x["day"].isoformat()):x for x in events}
    original_controls={(x["ba"],x["day"].isoformat()):x for x in controls}
    output=[]
    for ba in BAS:
        ba_events=sorted((e for e in events if e["ba"]==ba),key=lambda x:x["day"])
        ba_controls=sorted((c for c in controls if c["ba"]==ba),key=lambda x:x["day"])
        for window in WINDOWS:
            for caliper in CALIPERS:
                for proxy in PROXIES:
                    key=(ba,window,caliper,proxy)
                    t=exposures[proxy]
                    e=[{**x,"t":t[(ba,x["day"])]} for x in ba_events]
                    c=[{**x,"t":t[(ba,x["day"])]} for x in ba_controls]
                    recomputed=match_selected(e,c,window,caliper)
                    if recomputed!=baseline[key] or len(recomputed)!=reference[key]:
                        raise ValueError(f"original source-locked full-cohort pair assignment not reproduced: {key}")
                    def contrasts(pairs):
                        return [original_events[(ba,day)]["ape"]-
                                original_controls[(ba,ctrl)]["ape"]
                                for day,ctrl in pairs.items()]
                    original_mean=mean(contrasts(recomputed))
                    for episode in episode_ids[ba]:
                        retained=[x for x in e if x["episode"]!=episode]
                        retained_days={x["day"].isoformat() for x in retained}
                        fixed={d:ctrl for d,ctrl in recomputed.items() if d in retained_days}
                        refitted=match_selected(retained,c,window,caliper)
                        if not set(refitted).issubset(retained_days):
                            raise AssertionError("reoptimized matching includes excluded episode")
                        overlap=set(fixed)&set(refitted)
                        changed=sum(fixed[d]!=refitted[d] for d in overlap)
                        dropped=set(fixed)-set(refitted)
                        added=set(refitted)-set(fixed)
                        fixed_mean=mean(contrasts(fixed))
                        refit_mean=mean(contrasts(refitted))
                        if len(fixed)+len(added)-len(dropped)!=len(refitted):
                            raise AssertionError("fixed/refit match count accounting mismatch")
                        output.append({
                            "ba":ba,"month_window":window,"temp_caliper_c":caliper,
                            "proxy":proxy,"excluded_original_episode":episode,
                            "original_full_matched_days":len(recomputed),
                            "remaining_original_event_days":len(retained),
                            "fixed_survivor_matched_days":len(fixed),
                            "refitted_matched_days":len(refitted),
                            "newly_matched_event_days":len(added),
                            "previously_matched_now_unmatched_days":len(dropped),
                            "shared_event_days":len(overlap),
                            "shared_events_with_changed_controls":changed,
                            "original_full_day_weighted_ape_pp":f"{original_mean:.8f}" if original_mean is not None else "",
                            "fixed_leave_out_day_weighted_ape_pp":f"{fixed_mean:.8f}" if fixed_mean is not None else "",
                            "refitted_leave_out_day_weighted_ape_pp":f"{refit_mean:.8f}" if refit_mean is not None else "",
                            "refit_minus_fixed_ape_pp":f"{(refit_mean-fixed_mean):.8f}" if fixed_mean is not None and refit_mean is not None else "",
                            "fixed_sign_flip_vs_full":bool(original_mean*fixed_mean<0) if original_mean is not None and fixed_mean is not None else False,
                            "refit_sign_flip_vs_full":bool(original_mean*refit_mean<0) if original_mean is not None and refit_mean is not None else False,
                            "fixed_vs_refitted_sign_disagreement":bool(fixed_mean*refit_mean<0) if fixed_mean is not None and refit_mean is not None else False
                        })
    if len(output)!=252:
        raise ValueError("original 252 episode deletion scenarios not reproduced")
    return output

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("events","controls","a","b","c","baseline-pairs","baseline-summary","out"):
        parser.add_argument("--"+field,required=True)
    a=parser.parse_args()
    out=Path(a.out)
    if out.exists():
        parser.error("refuse existing output")
    rows=compute(a.events,a.controls,{"A":a.a,"B":a.b,"C":a.c},a.baseline_pairs,a.baseline_summary)
    out.mkdir(parents=True)
    with (out/"episode_loo_reoptimized_matching.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
    stats={"original_episode_deletions":252,
           "reoptimized_scenarios_with_newly_matched_events":sum(x["newly_matched_event_days"]>0 for x in rows),
           "reoptimized_scenarios_with_changed_controls":sum(x["shared_events_with_changed_controls"]>0 for x in rows),
           "fixed_sign_flips":sum(x["fixed_sign_flip_vs_full"] for x in rows),
           "refitted_sign_flips":sum(x["refit_sign_flip_vs_full"] for x in rows),
           "fixed_refitted_sign_disagreements":sum(x["fixed_vs_refitted_sign_disagreement"] for x in rows),
           "original_source_baseline_pairs_reproduced":True,
           "retrospective_only":True,"geography_approved":False,
           "original_DF_first_issue_vintage_verified":False,
           "causal_attribution_permitted":False,
           "model_training_permitted":False,
           "fixed_original_control_pool_2023":True,
           "reoptimization_is_not_uncertainty_interval":True,
           "source_sha256":{name:hashlib.sha256(Path(path).read_bytes()).hexdigest()
                            for name,path in (("events",a.events),("controls",a.controls),
                                              ("A",a.a),("B",a.b),("C",a.c),
                                              ("baseline_pairs",a.baseline_pairs),
                                              ("baseline_summary",a.baseline_summary))}}
    stats["by_ba"]={ba:{
        "original_episode_deletions":sum(x["ba"]==ba for x in rows),
        "fixed_sign_flips":sum(x["fixed_sign_flip_vs_full"] for x in rows if x["ba"]==ba),
        "refitted_sign_flips":sum(x["refit_sign_flip_vs_full"] for x in rows if x["ba"]==ba),
        "changed_historical_control_checks":sum(x["shared_events_with_changed_controls"]>0 for x in rows if x["ba"]==ba),
        "newly_matched_event_checks":sum(x["newly_matched_event_days"]>0 for x in rows if x["ba"]==ba)
    } for ba in BAS}
    stats["primary_adjacent_month_2c"]={ba:{proxy:{
        "original_episode_exclusions":len([x for x in rows if x["ba"]==ba and x["month_window"]=="adjacent_month" and x["temp_caliper_c"]==2 and x["proxy"]==proxy]),
        "fixed_sign_flips":sum(x["fixed_sign_flip_vs_full"] for x in rows if x["ba"]==ba and x["month_window"]=="adjacent_month" and x["temp_caliper_c"]==2 and x["proxy"]==proxy),
        "refitted_sign_flips":sum(x["refit_sign_flip_vs_full"] for x in rows if x["ba"]==ba and x["month_window"]=="adjacent_month" and x["temp_caliper_c"]==2 and x["proxy"]==proxy),
        "changes_to_historical_controls":sum(x["shared_events_with_changed_controls"] for x in rows if x["ba"]==ba and x["month_window"]=="adjacent_month" and x["temp_caliper_c"]==2 and x["proxy"]==proxy)
    } for proxy in PROXIES} for ba in BAS}
    if stats["fixed_sign_flips"]!=58:
        raise ValueError("original fixed-matching 58/252 LOO sign reversal check not reproduced")
    (out/"episode_loo_reoptimization_summary.json").write_text(json.dumps(stats,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in stats.items() if k!="source_sha256"},indent=2,sort_keys=True))

if __name__=="__main__":
    main()
