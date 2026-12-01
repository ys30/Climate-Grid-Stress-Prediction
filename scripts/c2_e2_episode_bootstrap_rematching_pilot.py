#!/usr/bin/env python3
"""Source-locked *pilot* episode-cluster resampling with control rematching.

For each sampled original episode, carry ALL constituent 2024 event days as a
pseudo-observation with occurrence index. Repeated episode draws duplicate
pseudo-observations (not new real event dates); an optimizer assigns each
occurrence a DISTINCT original 2023 control. Compare to applying the ORIGINAL
2024 event-to-control assignment independently to repeated draws (which may
repeat the same historical control). Consequently, these two algorithms use
different control reuse semantics in the bootstrap; results diagnose assignment
dependence, not calibrated confidence intervals, causality or forecast skill.
"""
import argparse
import csv
import hashlib
import json
import math
import random
import statistics
from collections import Counter,defaultdict
from pathlib import Path

from scripts.c2_e2_spatial_proxy_matching_robustness import BAS,cohort,exposure
from scripts.c2_e2_era5_weather_common_support import matching

ORIGINAL_DAYS={"CISO":17,"AZPS":16,"BPAT":18}
ORIGINAL_EPISODES={"CISO":5,"AZPS":5,"BPAT":4}
MASKS=("A","B","C")
WINDOW="adjacent_month"
CALIPER=2

def read(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))

def percentile(values,p):
    a=sorted(values)
    k=(len(a)-1)*p
    lo=math.floor(k);hi=math.ceil(k)
    return a[lo]+(k-lo)*(a[hi]-a[lo])

def original_inputs(events_csv,controls_csv,mask_paths,pairs_csv,summary_csv):
    events=cohort(events_csv,2024,True)
    controls=cohort(controls_csv,2023,False)
    if dict(Counter(e["ba"] for e in events))!=ORIGINAL_DAYS:
        raise ValueError("frozen 51 source events changed")
    episodes={ba:sorted({e["episode"] for e in events if e["ba"]==ba}) for ba in BAS}
    if {ba:len(eps) for ba,eps in episodes.items()}!=ORIGINAL_EPISODES:
        raise ValueError("frozen 14 episodes changed")
    keys={(r["ba"],r["day"]) for r in events+controls}
    if len(keys)!=len(events)+len(controls):
        raise ValueError("duplicate original BA/UTC-date keys")
    if set(mask_paths)!=set(MASKS):
        raise ValueError("require all three genuine original proxy artifacts")
    temperatures={}
    for mask,path in mask_paths.items():
        t,meta=exposure(path)
        if meta["spatial_method"]!=mask or set(t)!=keys:
            raise ValueError("original source candidate geography and BA-date coverage differ")
        temperatures[mask]=t
    scenario={}
    for row in read(summary_csv):
        if row["month_window"]==WINDOW and int(row["temp_caliper_c"])==CALIPER:
            key=(row["ba"],row["proxy"])
            if key in scenario:raise ValueError("duplicate original primary matching summary")
            scenario[key]=int(row["matched_days"])
    if len(scenario)!=9:raise ValueError("missing original 9 primary matching scenarios")
    archive=defaultdict(dict)
    for row in read(pairs_csv):
        if row["month_window"]!=WINDOW or int(row["temp_caliper_c"])!=CALIPER:continue
        key=(row["ba"],row["proxy"])
        if key not in scenario or row["event_date"] in archive[key]:
            raise ValueError("duplicated selected primary episode event")
        archive[key][row["event_date"]]=row["control_date"]
    for ba in BAS:
        for mask in MASKS:
            if len(archive[(ba,mask)])!=scenario[(ba,mask)]:
                raise ValueError("frozen primary source pair count changed")
            e=sorted((dict(r,t=temperatures[mask][(ba,r["day"])])
                for r in events if r["ba"]==ba),key=lambda r:r["day"])
            c=sorted((dict(r,t=temperatures[mask][(ba,r["day"])])
                for r in controls if r["ba"]==ba),key=lambda r:r["day"])
            _,selected=matching(e,c,WINDOW,CALIPER,"t")
            reproduced={e[i]["day"].isoformat():c[j]["day"].isoformat()
                        for i,j in selected.items()}
            if reproduced!=archive[(ba,mask)]:
                raise ValueError("real historical baseline assignment not reproducible")
    return events,controls,episodes,temperatures,archive

def resample_once(event_pool,controls,drawn_episodes,weather,original_map):
    """Return (fixed mean, refit mean, fixed N, refit N, repeated event N)."""
    groups=defaultdict(list)
    for e in event_pool:groups[e["episode"]].append(e)
    pseudo=[]
    for occurrence,episode in enumerate(drawn_episodes):
        for e in sorted(groups[episode],key=lambda r:r["day"]):
            pseudo.append({**e,"t":weather[(e["ba"],e["day"])],
                           "bootstrap_episode_occurrence":occurrence})
    if not pseudo:raise AssertionError("empty episode pseudo-population")
    control_lookup={c["day"].isoformat():c for c in controls}
    fixed=[]
    for event in pseudo:
        key=event["day"].isoformat()
        if key in original_map:
            fixed.append(event["ape"]-control_lookup[original_map[key]]["ape"])
    c=[{**r,"t":weather[(r["ba"],r["day"])]} for r in controls]
    _,selected=matching(pseudo,c,WINDOW,CALIPER,"t")
    if len(set(selected.values()))!=len(selected):
        raise AssertionError("reused historical control within pseudo-replicate")
    refit=[pseudo[i]["ape"]-c[j]["ape"] for i,j in selected.items()]
    return (statistics.mean(fixed) if fixed else None,
            statistics.mean(refit) if refit else None,
            len(fixed),len(refit),
            len(pseudo)-len({e["day"] for e in pseudo}))

def run(events_csv,controls_csv,mask_paths,pairs_csv,summary_csv,repetitions=600,seed=20261201):
    if repetitions<100:raise ValueError("at least 100 pilot resampling replicates")
    events,controls,episode_roster,temperatures,baseline=original_inputs(
        events_csv,controls_csv,mask_paths,pairs_csv,summary_csv)
    result=[];draw_rows=[]
    for ba in BAS:
        ev=[r for r in events if r["ba"]==ba]
        co=[r for r in controls if r["ba"]==ba]
        episodes=episode_roster[ba]
        randomizer=random.Random(seed+BAS.index(ba)*10009)
        # Paired sequence of episode draws is identical for A/B/C, ensuring
        # only geography/control assignment changes across masks.
        draws=[tuple(episodes[randomizer.randrange(len(episodes))]
                     for _ in episodes) for _ in range(repetitions)]
        for mask in MASKS:
            original_map=baseline[(ba,mask)]
            fixed=[];refitted=[];paired=[];missing_fixed=0;missing_refit=0
            repeated=0;new_match=0;fewer_match=0
            for i,draw in enumerate(draws):
                x,y,nx,ny,duplicated=resample_once(ev,co,draw,
                    temperatures[mask],original_map)
                repeated+=duplicated>0
                new_match+=ny>nx
                fewer_match+=ny<nx
                if x is None:missing_fixed+=1
                else:fixed.append(x)
                if y is None:missing_refit+=1
                else:refitted.append(y)
                if x is not None and y is not None:paired.append(y-x)
                draw_rows.append({
                    "ba":ba,"proxy":mask,"replicate":i,
                    "original_episode_draws":";".join(draw),
                    "repeated_original_event_date_occurrences":duplicated,
                    "fixed_original_pairs_matched_occurrences":nx,
                    "rematched_distinct_historical_controls":ny,
                    "fixed_mean_ape_contrast_pp":f"{x:.8f}" if x is not None else "",
                    "rematch_mean_ape_contrast_pp":f"{y:.8f}" if y is not None else "",
                    "rematch_minus_fixed_mean_pp":f"{y-x:.8f}" if x is not None and y is not None else ""
                })
            def metric(v):
                return {"mean":f"{statistics.mean(v):.8f}" if v else "",
                        "p025":f"{percentile(v,.025):.8f}" if v else "",
                        "p975":f"{percentile(v,.975):.8f}" if v else ""}
            result.append({
                "ba":ba,"proxy":mask,
                "original_event_days":ORIGINAL_DAYS[ba],
                "original_episodes":ORIGINAL_EPISODES[ba],
                "original_full_matched_event_days":len(original_map),
                "bootstrap_draws_requested":repetitions,
                "valid_fixed_draws":len(fixed),
                "valid_refit_draws":len(refitted),
                "valid_paired_draws":len(paired),
                "empty_fixed_draws":missing_fixed,
                "empty_refit_draws":missing_refit,
                "draws_with_duplicated_original_dates":repeated,
                "draws_with_more_refit_matches":new_match,
                "draws_with_fewer_refit_matches":fewer_match,
                **{f"fixed_{k}":v for k,v in metric(fixed).items()},
                **{f"refit_{k}":v for k,v in metric(refitted).items()},
                **{f"paired_difference_{k}":v for k,v in metric(paired).items()},
                "pilot_percentile_intervals_not_calibrated":True
            })
    if len(result)!=9 or len(draw_rows)!=repetitions*9:
        raise ValueError("incomplete original nine-region-mask pilot resampling")
    return result,draw_rows

def save_rows(path,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("events","controls","a","b","c","pairs","summary","out"):
        p.add_argument("--"+name,required=True)
    p.add_argument("--repetitions",type=int,default=600)
    p.add_argument("--seed",type=int,default=20261201)
    a=p.parse_args()
    if Path(a.out).exists():p.error("refuse to overwrite result directory")
    result,draws=run(a.events,a.controls,
        {"A":a.a,"B":a.b,"C":a.c},a.pairs,a.summary,a.repetitions,a.seed)
    out=Path(a.out);out.mkdir(parents=True)
    save_rows(out/"original_cluster_bootstrap_refitted_vs_fixed.csv",result)
    save_rows(out/"original_cluster_bootstrap_replicate_audit.csv",draws)
    metadata={
       "status":"RETROSPECTIVE_EPISODE_BOOTSTRAP_REMATCHING_PILOT",
       "source_frozen_original_event_days":51,
       "source_original_episode_ids":14,
       "geography_approved":False,
       "original_EIA_DF_issue_time_vintage_verified":False,
       "climate_causal_claim_permitted":False,
       "prospective_skill_claim_permitted":False,
       "model_training_admission":False,
       "pilot_percentile_intervals_are_not_formal_CIs":True,
       "bootstrap_duplicates_pseudo_events":True,
       "fixed_match_controls_can_repeat_in_bootstrap":True,
       "refitted_match_controls_unique_per_replicate":True,
       "sampled_episode_count_equals_original_episode_count":True,
       "matched_only_estimand_changes_with_assignment":True,
       "draws_requested_per_region_proxy":a.repetitions,
       "source_sha256":{name:hashlib.sha256(Path(val).read_bytes()).hexdigest()
          for name,val in (("events",a.events),("controls",a.controls),
             ("A",a.a),("B",a.b),("C",a.c),("pairs",a.pairs),("summary",a.summary))}
    }
    (out/"scientific_admission.json").write_text(json.dumps(metadata,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
