#!/usr/bin/env python3
"""Leave-one-original-episode-out E2 A/B/C selected-pair sensitivity.

Original EIA events and matched control assignments are fixed; this diagnostic
does NOT refit matches or estimate climate effects, issue-time forecast skill,
or confidence intervals. No missing episode is dropped from coverage reports.
"""
import argparse
import csv
import hashlib
import json
import math
import statistics
from collections import defaultdict, Counter
from pathlib import Path
from scripts.c2_e2_spatial_proxy_matching_robustness import cohort, BAS, WINDOWS, CALIPERS

EXPECTED={"CISO":(17,5),"AZPS":(16,5),"BPAT":(18,4)}

def read(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def compute(events_csv, pairs_csv, original_summary_csv):
    events=cohort(events_csv,2024,True)
    controls=read(original_summary_csv)
    counts=Counter(x["ba"] for x in events)
    episodes={ba:sorted({x["episode"] for x in events if x["ba"]==ba}) for ba in BAS}
    if any(counts[b]!=EXPECTED[b][0] or len(episodes[b])!=EXPECTED[b][1] for b in BAS):
        raise ValueError("original frozen event/episode cohort mismatch")
    original={(r["ba"],r["month_window"],int(r["temp_caliper_c"]),r["proxy"]):int(r["matched_days"]) for r in controls}
    if len(controls)!=54 or len(original)!=54:
        raise ValueError("original 54 A/B/C scenarios missing or duplicated")
    event_by_key={(x["ba"],x["day"].isoformat()):x for x in events}
    selected=defaultdict(list)
    seen=set()
    for r in read(pairs_csv):
        try:
            ba=r["ba"];window=r["month_window"];cal=int(r["temp_caliper_c"]);proxy=r["proxy"]
            day=r["event_date"];ep=r["original_episode"];delta=float(r["event_minus_control_ape_pp"])
        except (KeyError,ValueError) as exc:
            raise ValueError("invalid original selected-pair row") from exc
        key=(ba,window,cal,proxy)
        if ba not in BAS or window not in WINDOWS or cal not in CALIPERS or proxy not in "ABC" or key not in original:
            raise ValueError("unexpected matching scenario")
        if (ba,day) not in event_by_key or event_by_key[(ba,day)]["episode"]!=ep or not math.isfinite(delta):
            raise ValueError("selected event not in frozen original episode")
        if (key,day) in seen:
            raise ValueError("duplicate original matched event BA-day")
        seen.add((key,day));selected[key].append((ep,delta))
    output=[]
    for ba in BAS:
        for window in WINDOWS:
            for cal in CALIPERS:
                for proxy in "ABC":
                    key=(ba,window,cal,proxy)
                    rows=selected[key]
                    if len(rows)!=original[key]:
                        raise ValueError("original frozen matched-day count not reproduced")
                    full=statistics.mean(x[1] for x in rows) if rows else None
                    for ep in episodes[ba]:
                        kept=[v for label,v in rows if label!=ep]
                        removed=len(rows)-len(kept)
                        reduced=statistics.mean(kept) if kept else None
                        output.append({
                            "ba":ba,"month_window":window,"temp_caliper_c":cal,"proxy":proxy,
                            "excluded_original_episode":ep,
                            "original_matched_days":len(rows),
                            "matched_days_from_excluded_episode":removed,
                            "remaining_matched_days":len(kept),
                            "full_selected_day_mean_ape_contrast_pp":f"{full:.8f}" if full is not None else "",
                            "leave_episode_out_mean_ape_contrast_pp":f"{reduced:.8f}" if reduced is not None else "",
                            "change_from_full_selected_day_mean_pp":f"{reduced-full:.8f}" if reduced is not None and full is not None else "",
                            "sign_flip_relative_to_full":bool(reduced*full<0) if reduced is not None and full is not None else False,
                            "fixed_original_pairs":True,
                            "insufficient_remaining_matches":not bool(kept)})
    if len(output)!=sum(EXPECTED[b][1] for b in BAS)*len(WINDOWS)*len(CALIPERS)*3:
        raise ValueError("incomplete leave-one-original-episode-out scenarios")
    return output

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--events",required=True);p.add_argument("--pairs",required=True)
    p.add_argument("--original-summary",required=True);p.add_argument("--out",required=True)
    a=p.parse_args()
    rows=compute(a.events,a.pairs,a.original_summary)
    out=Path(a.out)
    if out.exists():p.error("refuse overwrite")
    out.mkdir(parents=True)
    with (out/"original_episode_leave_one_out_ape_sensitivity.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (out/"scientific_admission.json").write_text(json.dumps({
        "status":"EXPLORATORY_LEAVE_ONE_ORIGINAL_EPISODE_OUT_FIXED_MATCHES",
        "original_event_days":51,"original_episodes":14,
        "comparison_rows":len(rows),"matching_reoptimized_after_episode_removal":False,
        "geography_approved":False,"DF_first_issue_time_verified":False,
        "causal_inference_permitted":False,"operational_forecast_skill_claim_permitted":False,
        "source_event_sha256":hashlib.sha256(Path(a.events).read_bytes()).hexdigest(),
        "source_pairs_sha256":hashlib.sha256(Path(a.pairs).read_bytes()).hexdigest()
    },indent=2,sort_keys=True)+"\n")
    print("LOO scenario rows:",len(rows),"sign flips:",sum(r["sign_flip_relative_to_full"] for r in rows))
if __name__=="__main__":
    main()
