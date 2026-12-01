#!/usr/bin/env python3
"""Source-locked summary of E2 original-episode LOO fixed-pair contrasts.

Do not interpret 252 correlated leave-one-episode-out checks as independent
hypothesis tests, calibrated statistical significance or a climate causal effect.
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

BAS=("CISO","AZPS","BPAT")
PROXIES=("A","B","C")
EPISODES={"CISO":5,"AZPS":5,"BPAT":4}

def summarize(rows):
    groups={}
    for r in rows:
        try:
            ba=r["ba"]
            window=r["month_window"]
            tolerance=int(r["temp_caliper_c"])
            proxy=r["proxy"]
            excluded=r["excluded_original_episode"]
            flipped=r["sign_flip_relative_to_full"].lower()
            insufficient=r["insufficient_remaining_matches"].lower()
            matched=int(r["original_matched_days"])
            remaining=int(r["remaining_matched_days"])
            removed=int(r["matched_days_from_excluded_episode"])
        except (KeyError,ValueError) as exc:
            raise ValueError("invalid frozen LOO row") from exc
        if ba not in BAS or window not in ("same_month","adjacent_month") or tolerance not in (2,4,6) or proxy not in PROXIES:
            raise ValueError("invalid original scenario")
        if flipped not in ("true","false") or insufficient not in ("true","false"):
            raise ValueError("invalid boolean")
        if matched!=remaining+removed or min(matched,remaining,removed)<0:
            raise ValueError("matched-day accounting mismatch")
        if insufficient=="true" and (remaining>0 or flipped=="true"):
            raise ValueError("invalid empty reduced cohort")
        key=(ba,window,tolerance,proxy)
        if key not in groups:
            groups[key]=[]
        if any(t["excluded_original_episode"]==excluded for t in groups[key]):
            raise ValueError("duplicate excluded original episode")
        groups[key].append(r)
    if len(rows)!=252 or len(groups)!=54 or any(len(groups[k])!=EPISODES[k[0]] for k in groups):
        raise ValueError("original 54 scenarios, 14 episodes, 252 comparisons not reproduced")
    output=[]
    for ba in BAS:
        for window in ("same_month","adjacent_month"):
            for t in (2,4,6):
                for proxy in PROXIES:
                    key=(ba,window,t,proxy)
                    seq=groups[key]
                    flips=sum(r["sign_flip_relative_to_full"].lower()=="true" for r in seq)
                    empty=sum(r["insufficient_remaining_matches"].lower()=="true" for r in seq)
                    output.append({"ba":ba,"month_window":window,"temp_caliper_c":t,"proxy":proxy,
                        "original_episodes":EPISODES[ba],
                        "loo_sign_flips":flips,
                        "loo_empty_remaining_match_sets":empty,
                        "any_sign_flip":flips>0,
                        "original_matched_days":int(seq[0]["original_matched_days"])})
    return output

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--loo",required=True)
    p.add_argument("--output",required=True)
    a=p.parse_args()
    with open(a.loo,newline="",encoding="utf-8-sig") as f:rows=list(csv.DictReader(f))
    summary=summarize(rows)
    out=Path(a.output)
    if out.exists():raise ValueError("output already exists")
    out.mkdir(parents=True)
    with (out/"loo_flip_rates_by_original_scenario.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(summary[0]))
        writer.writeheader();writer.writerows(summary)
    flips=sum(x["loo_sign_flips"] for x in summary)
    report={
        "original_event_days":51,"original_episodes":14,
        "original_ba_proxy_window_caliper_scenarios":54,
        "loo_episode_exclusion_checks":252,"loo_sign_flips":flips,
        "sign_flip_fraction_exploratory":round(flips/252,6),
        "by_ba":{ba:{"checks":sum(EPISODES[ba] for x in summary if x["ba"]==ba),
                        "flips":sum(x["loo_sign_flips"] for x in summary if x["ba"]==ba)}
                 for ba in BAS},
        "primary_adjacent_month_2C":{ba:{
           proxy:{"matched_days":next(x["original_matched_days"] for x in summary if x["ba"]==ba and x["month_window"]=="adjacent_month" and x["temp_caliper_c"]==2 and x["proxy"]==proxy),
                   "sign_flips_out_of_original_episodes":next(x["loo_sign_flips"] for x in summary if x["ba"]==ba and x["month_window"]=="adjacent_month" and x["temp_caliper_c"]==2 and x["proxy"]==proxy)}
           for proxy in PROXIES} for ba in BAS},
        "limitations":{"fixed_original_matches":True,"matching_reoptimized_after_episode_removal":False,
          "independent_tests":False,"uncertainty_interval_computed":False,
          "causal_attribution_permitted":False,"geography_approved":False,
          "historical_DF_first_issue_verified":False}
    }
    if flips!=58:
        raise ValueError(f"original 58 LOO sign flips not reproduced: {flips}")
    (out/"original_loo_robustness_report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,indent=2,sort_keys=True))
if __name__=="__main__":
    main()
