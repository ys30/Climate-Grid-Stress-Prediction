#!/usr/bin/env python3
"""Episode-clustered descriptive uncertainty for selected original E2 matched APE.

Each original 2024 event episode is a resampling unit, not each date. Matching
is frozen; this does NOT incorporate counterfactual selection uncertainty,
validate original DF issuance vintages, or support causal/prospective claims.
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

BAS=("CISO","AZPS","BPAT")
WINDOWS=("same_month","adjacent_month")
CALIPERS=(2,4,6)
MASKS=("A","B","C")
EXPECTED_EPISODES={"CISO":5,"AZPS":5,"BPAT":4}

def records(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def quantile(vals,p):
    v=sorted(vals)
    z=(len(v)-1)*p
    lo=math.floor(z)
    hi=math.ceil(z)
    return v[lo]+(v[hi]-v[lo])*(z-lo)

def episode_boot(values_by_episode, seed, reps):
    """Episode-equal mean; bootstrap original episode identifiers including unmatched.

    A replicate with zero matched episodes is omitted and counted; we refuse
    to report a 95% interval with fewer than three matched source episodes.
    """
    episodes=sorted(values_by_episode)
    observed=[statistics.mean(values_by_episode[k]) for k in episodes if values_by_episode[k]]
    point=statistics.mean(observed) if observed else None
    if len(observed)<3:
        return point,None,None,0,reps
    rng=random.Random(seed)
    draws=[];empty=0
    for _ in range(reps):
        draw=[episodes[rng.randrange(len(episodes))] for _ in episodes]
        means=[statistics.mean(values_by_episode[k]) for k in draw if values_by_episode[k]]
        if not means:
            empty+=1
            continue
        draws.append(statistics.mean(means))
    if len(draws)<int(reps*.9):
        return point,None,None,len(draws),empty
    return point,quantile(draws,.025),quantile(draws,.975),len(draws),empty

def calculate(pair_rows, all_event_rows, repetitions=3000):
    if repetitions<200:
        raise ValueError("at least 200 replicates required")
    episodes_by_ba={ba: set() for ba in BAS}
    cohort_episodes={}
    for r in all_event_rows:
        key=(r["ba"],r["date_utc"])
        if r["ba"] not in BAS or key in cohort_episodes:
            raise ValueError("duplicate / unexpected frozen event")
        ep=r["episode_id"]
        if not ep:
            raise ValueError("missing original episode")
        episodes_by_ba[r["ba"]].add(ep)
        cohort_episodes[key]=ep
    if {ba:len(x) for ba,x in episodes_by_ba.items()}!=EXPECTED_EPISODES or len(cohort_episodes)!=51:
        raise ValueError("original 51-day 14-episode event roster changed")
    data=defaultdict(list)
    seen=set()
    for r in pair_rows:
        try:
            ba=r["ba"];month=r["month_window"];cal=int(r["temp_caliper_c"]);mask=r["proxy"]
            ep=r["original_episode"];day=r["event_date"]
            control=r["control_date"]
            a=float(r["event_ape_pct"]);b=float(r["control_ape_pct"])
            delta=float(r["event_minus_control_ape_pp"])
        except (KeyError,ValueError) as exc:
            raise ValueError("invalid selected-pair original columns") from exc
        if ba not in BAS or month not in WINDOWS or cal not in CALIPERS or mask not in MASKS:
            raise ValueError("invalid original matching scenario")
        if cohort_episodes.get((ba,day))!=ep:
            raise ValueError("matched day outside original event episode")
        from datetime import date
        if date.fromisoformat(control).year!=2023:
            raise ValueError("not an original 2023 historical control")
        if not all(math.isfinite(x) and x>=0 for x in (a,b)):
            raise ValueError("nonfinite / negative original EIA APE")
        if not math.isfinite(delta) or abs(delta-(a-b))>3e-7:
            raise ValueError("event-control APE difference inconsistent")
        key=(ba,month,cal,mask,day)
        if key in seen:
            raise ValueError("duplicate original selected event in scenario")
        seen.add(key)
        data[(ba,month,cal,mask)].append((day,ep,delta,control))
    result=[]
    for ba in BAS:
        for month in WINDOWS:
            for cal in CALIPERS:
                for mask in MASKS:
                    selected=data[(ba,month,cal,mask)]
                    by_episode={ep:[] for ep in episodes_by_ba[ba]}
                    for _,ep,delta,_ in selected:
                        by_episode[ep].append(delta)
                    point,lo,hi,draws,empty=episode_boot(by_episode,
                        seed=1973+sum(ord(x) for x in ba+month+mask)+cal,
                        reps=repetitions)
                    deltas=[r[2] for r in selected]
                    result.append({
                        "ba":ba,"month_window":month,"temp_caliper_c":cal,"proxy":mask,
                        "event_days_total":sum(1 for (b,_) in cohort_episodes if b==ba),
                        "matched_days":len(selected),
                        "original_episodes":len(by_episode),
                        "episodes_with_at_least_one_match":sum(bool(v) for v in by_episode.values()),
                        "day_weighted_mean_ape_contrast_pp":f"{statistics.mean(deltas):.8f}" if deltas else "",
                        "episode_equal_mean_ape_contrast_pp":f"{point:.8f}" if point is not None else "",
                        "episode_bootstrap_95pct_low_pp":f"{lo:.8f}" if lo is not None else "",
                        "episode_bootstrap_95pct_high_pp":f"{hi:.8f}" if hi is not None else "",
                        "valid_bootstrap_replicates":draws,"no_matched_episode_bootstrap_replicates":empty,
                        "bootstrap_replicates_requested":repetitions,
                        "bootstrap_unit":"original_2024_event_episode",
                        "interval_status":"EXPLORATORY_CONDITIONAL" if lo is not None else "WITHHELD_FEWER_THAN_THREE_MATCHED_EPISODES_OR_EMPTY_DRAWS"})
    if len(result)!=54:
        raise ValueError("missing original 54 BA/window/caliper/proxy scenarios")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pairs",required=True)
    p.add_argument("--events",required=True)
    p.add_argument("--original-summary",required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--repetitions",type=int,default=3000)
    a=p.parse_args()
    rows=records(a.pairs);events=records(a.events);summary=calculate(rows,events,a.repetitions)
    original=records(a.original_summary)
    reference={(r["ba"],r["month_window"],int(r["temp_caliper_c"]),r["proxy"]):int(r["matched_days"]) for r in original}
    if len(reference)!=54 or len(original)!=54:
        raise ValueError("original matched APE summary incomplete")
    for r in summary:
        key=(r["ba"],r["month_window"],r["temp_caliper_c"],r["proxy"])
        if r["matched_days"]!=reference.get(key):
            raise ValueError("clustered summary no longer reproduces original selected matches")
    out=Path(a.output)
    if out.exists():
        p.error("refuse overwrite")
    out.mkdir(parents=True)
    with (out/"original_episode_cluster_bootstrap.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(summary[0]))
        writer.writeheader();writer.writerows(summary)
    (out/"scientific_caveats.json").write_text(json.dumps({
        "original_2024_events":51,"original_event_episodes":14,
        "uncertainty":"episode-cluster resampling of selected historical matches, conditional on original fixed matching",
        "insufficient_cluster_rule":"withhold interval when fewer than three original episodes have any selected matched event",
        "fixed_matching_before_bootstrap":True,
        "matching_selection_uncertainty_included":False,
        "spatial_proxy_geographies_approved":False,
        "EIA_DF_original_issue_time_vintage_verified":False,
        "model_training_permitted":False,
        "causal_climate_change_inference_permitted":False,
        "prospective_forecast_skill_claim_permitted":False,
        "source_pair_csv_sha256":hashlib.sha256(Path(a.pairs).read_bytes()).hexdigest(),
        "source_frozen_events_sha256":hashlib.sha256(Path(a.events).read_bytes()).hexdigest()
    },indent=2,sort_keys=True)+"\n")
    print("Original selected-pair episode bootstrap: 54 scenario rows")
    print("Intervals withheld:",sum(r["interval_status"].startswith("WITHHELD") for r in summary))

if __name__=="__main__":
    main()
