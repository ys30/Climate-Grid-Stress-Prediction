#!/usr/bin/env python3
"""Independent audit of genuine E2 BA-local episode bootstrap and fixed-pair LOO.

Consumes the *actual* archived statistical CSV files from the source-locked
real-data CI; never invents simulated observation results or silently drops
scenarios. Explicitly distinguishes point estimates by day versus episode.
"""
import argparse,csv,hashlib,json,math
from collections import Counter,defaultdict
from pathlib import Path

BAS={"CISO":(17,5),"AZPS":(13,4),"BPAT":(18,4)}
MONTHS=("same_month","adjacent_month")
CALS=(2,4,6)
MASKS=("A","B","C")

def rows(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def scalar(value):
    x=float(value)
    if not math.isfinite(x):raise ValueError("nonfinite original statistical output")
    return x

def review(bootstrap,loo,source_meta,reps=3000):
    if source_meta.get("fixed_historical_control_matching") is not True or source_meta.get("matching_selection_uncertainty_included") is not False:
        raise ValueError("unapproved statistical bootstrap admission")
    expected={(b,m,c,p) for b in BAS for m in MONTHS for c in CALS for p in MASKS}
    bdict={}
    for r in bootstrap:
        k=(r["ba"],r["month_window"],int(r["temp_caliper_c"]),r["proxy"])
        if k not in expected or k in bdict:raise ValueError("duplicate/unknown original bootstrap scenario")
        if int(r["source_local_event_days"])!=BAS[k[0]][0] or int(r["source_local_episodes"])!=BAS[k[0]][1]:
            raise ValueError("original local event/episode cohort changed")
        if int(r["bootstrap_requested_draws"])!=reps:raise ValueError("wrong original bootstrap repetitions")
        if int(r["matched_days"])<0 or int(r["matched_days"])>BAS[k[0]][0]:raise ValueError("wrong match count")
        if int(r["episodes_with_matches"])>BAS[k[0]][1]:raise ValueError("episode participation impossible")
        bdict[k]=r
    if set(bdict)!=expected or len(bootstrap)!=54:raise ValueError("54 real source scenarios absent")
    grouped=defaultdict(list);seen=set()
    for r in loo:
        k=(r["ba"],r["month_window"],int(r["temp_caliper_c"]),r["proxy"])
        e=r["excluded_local_episode"]
        if k not in expected or not e or (k,e) in seen:raise ValueError("invalid repeated original local episode")
        seen.add((k,e));grouped[k].append(r)
        if r["original_pairs_reoptimized"]!="False":raise ValueError("unexpected reoptimized historical matched pairs")
        if int(r["matched_days_original"])!=int(bdict[k]["matched_days"]):
            raise ValueError("original selected pair count not reproduced in LOO")
        if int(r["matched_days_remaining"])+int(r["matched_days_removed"])!=int(r["matched_days_original"]):
            raise ValueError("leave-one-out pair accounting error")
        full=r["full_day_mean_APE_contrast_pp"]
        parent=bdict[k]["day_weighted_APE_contrast_pp"]
        if full and parent and abs(scalar(full)-scalar(parent))>1e-8:
            raise ValueError("bootstrap and LOO original APE estimate mismatch")
        revised=r["leave_episode_out_day_mean_APE_contrast_pp"]
        expected_flip=(scalar(full)*scalar(revised)<0) if full and revised else False
        if (r["sign_flip_relative_to_full"]=="True")!=expected_flip:
            raise ValueError("LOO sign-flip label not reproducible")
    if len(loo)!=234 or any(len(grouped[k])!=BAS[k[0]][1] for k in expected):
        raise ValueError("13 real episode LOO coverage per 18 matching scenarios incomplete")
    conditional=0;includes_zero=0;positive=negative=0;withheld=0
    for k,r in bdict.items():
        if r["interval_status"]=="EXPLORATORY_CONDITIONAL":
            lo=scalar(r["bootstrap_95pct_lower_pp"]);hi=scalar(r["bootstrap_95pct_upper_pp"])
            if lo>hi or int(r["bootstrap_valid_draws"])>reps:raise ValueError("invalid empirical bootstrap bounds")
            conditional+=1
            includes_zero+=lo<=0<=hi
            positive+=lo>0
            negative+=hi<0
        else:
            if r["bootstrap_95pct_lower_pp"] or r["bootstrap_95pct_upper_pp"]:
                raise ValueError("withheld interval must not have numeric bounds")
            withheld+=1
    sensitivity=[]
    for ba in BAS:
        for proxy in MASKS:
            k=(ba,"adjacent_month",2,proxy)
            r=bdict[k]
            kept=grouped[k]
            signflips=sum(x["sign_flip_relative_to_full"]=="True" for x in kept)
            sensitivity.append({"ba":ba,"proxy":proxy,"matched_days":int(r["matched_days"]),
                "episodes_with_matches":int(r["episodes_with_matches"]),
                "day_weighted_APE_pp":scalar(r["day_weighted_APE_contrast_pp"]),
                "episode_equal_APE_pp":scalar(r["episode_equal_APE_contrast_pp"]),
                "bootstrap_low_pp":scalar(r["bootstrap_95pct_lower_pp"]) if r["bootstrap_95pct_lower_pp"] else None,
                "bootstrap_high_pp":scalar(r["bootstrap_95pct_upper_pp"]) if r["bootstrap_95pct_upper_pp"] else None,
                "leave_one_episode_out_sign_flips":signflips,
                "local_event_episodes":BAS[ba][1]})
    return {"status":"REPRODUCED_ORIGINAL_EMPIRICAL_LOCAL_EPISODE_SUMMARY_NOT_CAUSAL",
        "real_bootstrap_scenarios":len(bootstrap),"real_fixed_pair_episode_LOO_scenarios":len(loo),
        "valid_conditional_interval_scenarios":conditional,
        "intervals_containing_zero":includes_zero,
        "intervals_strictly_positive":positive,"intervals_strictly_negative":negative,
        "withheld_intervals":withheld,
        "sensitivity_adjacent_month_2C":sensitivity,
        "historical_pairs_reoptimized_after_episode_removal":False,
        "comparison_to_UTC_original_same_estimand":False,
        "confidence_intervals_include_matching_uncertainty":False,
        "historical_BA_geography_approved":False,
        "first_issued_DF_approved":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("bootstrap","loo","manifest","output"):p.add_argument("--"+k,required=True)
    args=p.parse_args()
    out=Path(args.output)
    if out.exists():p.error("refuse overwrite")
    meta=json.loads(Path(args.manifest).read_text())
    result=review(rows(args.bootstrap),rows(args.loo),meta)
    result["original_bootstrap_csv_sha256"]=hashlib.sha256(Path(args.bootstrap).read_bytes()).hexdigest()
    result["original_LOO_csv_sha256"]=hashlib.sha256(Path(args.loo).read_bytes()).hexdigest()
    result["original_scientific_manifest_sha256"]=hashlib.sha256(Path(args.manifest).read_bytes()).hexdigest()
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=="__main__":main()
