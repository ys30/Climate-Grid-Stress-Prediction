#!/usr/bin/env python3
"""Original E2 matchability selection diagnostic; descriptive only.

Comparing original event D/DF APE of selected vs unselected event days does not
correct selection bias or establish outcome / treatment causal effects.
"""
import argparse,csv,json,hashlib,math,statistics
from pathlib import Path
from collections import defaultdict,Counter
from scripts.c2_e2_spatial_proxy_matching_robustness import BAS,WINDOWS,CALIPERS,cohort

def read(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def diagnose(events_csv, pair_csv, source_summary_csv):
    events=cohort(events_csv,2024,True)
    if len(events)!=51 or dict(Counter(x["ba"] for x in events))!={"CISO":17,"AZPS":16,"BPAT":18}:
        raise ValueError("original frozen 51-day roster mismatch")
    episodes={ba:len({x["episode"] for x in events if x["ba"]==ba}) for ba in BAS}
    if episodes!={"CISO":5,"AZPS":5,"BPAT":4}:
        raise ValueError("original frozen episode structure mismatch")
    matched=defaultdict(set)
    controls=defaultdict(set)
    for row in read(pair_csv):
        try:
            ba=row["ba"];window=row["month_window"];cal=int(row["temp_caliper_c"]);proxy=row["proxy"]
            day=row["event_date"];control=row["control_date"];error=float(row["event_ape_pct"])
        except (ValueError,KeyError) as exc:
            raise ValueError("invalid source matched pair columns") from exc
        k=(ba,window,cal,proxy)
        if ba not in BAS or window not in WINDOWS or cal not in CALIPERS or proxy not in "ABC":
            raise ValueError("invalid original source match scenario")
        original=[x for x in events if x["ba"]==ba and x["day"].isoformat()==day]
        if len(original)!=1 or abs(error-original[0]["ape"])>1e-6:
            raise ValueError("matched event APE differs from original source")
        if day in matched[k] or control in controls[k]:
            raise ValueError("reused event or control within scenario")
        matched[k].add(day)
        controls[k].add(control)
    summary=read(source_summary_csv)
    expected={(ba,w,c,p) for ba in BAS for w in WINDOWS for c in CALIPERS for p in "ABC"}
    if len(summary)!=54:
        raise ValueError("wrong original full-cohort summary rows")
    indexed={}
    for row in summary:
        key=(row["ba"],row["month_window"],int(row["temp_caliper_c"]),row["proxy_label"])
        if key in indexed or key not in expected:raise ValueError("invalid original matched coverage summary")
        indexed[key]=int(row["matched_days"])
    if set(indexed)!=expected:
        raise ValueError("original full-cohort comparison incomplete")
    out=[];episode_rows=[]
    for ba in BAS:
        cohort_ba=[x for x in events if x["ba"]==ba]
        all_epi=sorted({x["episode"] for x in cohort_ba})
        for window in WINDOWS:
            for cal in CALIPERS:
                for proxy in "ABC":
                    key=(ba,window,cal,proxy)
                    keep=matched[key]
                    if len(keep)!=indexed[key]:
                        raise ValueError("original matched APE set differs from full source matching count")
                    inc=[x["ape"] for x in cohort_ba if x["day"].isoformat() in keep]
                    exc=[x["ape"] for x in cohort_ba if x["day"].isoformat() not in keep]
                    included_mean=statistics.mean(inc) if inc else None
                    excluded_mean=statistics.mean(exc) if exc else None
                    out.append({
                        "ba":ba,"month_window":window,"temp_caliper_c":cal,"proxy":proxy,
                        "frozen_event_days":len(cohort_ba),"matched_days":len(inc),"unmatched_days":len(exc),
                        "matched_original_event_ape_mean_pct":f"{included_mean:.8f}" if inc else "",
                        "unmatched_original_event_ape_mean_pct":f"{excluded_mean:.8f}" if exc else "",
                        "matched_minus_unmatched_original_ape_pp":(
                            f"{(included_mean-excluded_mean):.8f}" if inc and exc else ""),
                        "original_episodes":len(all_epi),
                        "episodes_with_any_matched_days":len({x["episode"] for x in cohort_ba if x["day"].isoformat() in keep}),
                        "selection_bias_corrected":False})
                    for ep in all_epi:
                        members=[x for x in cohort_ba if x["episode"]==ep]
                        chosen=[x for x in members if x["day"].isoformat() in keep]
                        episode_rows.append({
                            "ba":ba,"month_window":window,"temp_caliper_c":cal,"proxy":proxy,
                            "original_episode":ep,"episode_days":len(members),
                            "matched_episode_days":len(chosen),
                            "complete_original_episode_matched":len(chosen)==len(members),
                            "episode_original_mean_ape_pct":f"{statistics.mean(x['ape'] for x in members):.8f}"})
    return out,episode_rows

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--events",required=True);p.add_argument("--pairs",required=True)
    p.add_argument("--summary",required=True);p.add_argument("--out",required=True)
    a=p.parse_args()
    out=Path(a.out)
    if out.exists():p.error("refuse overwrite")
    rows,episodes=diagnose(a.events,a.pairs,a.summary)
    out.mkdir(parents=True)
    for name,data in (("matched_vs_unmatched_original_event_ape.csv",rows),
                      ("episode_matchability_by_proxy.csv",episodes)):
        with (out/name).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]))
            w.writeheader();w.writerows(data)
    (out/"scientific_admission.json").write_text(json.dumps({
      "status":"EXPLORATORY_RETROSPECTIVE_MATCHABILITY_SELECTION_DIAGNOSTIC",
      "frozen_event_days":51,"original_event_episodes":14,
      "event_date_denominator_fixed":True,"selection_bias_corrected":False,
      "matchability_is_not_random":True,"weather_spatial_proxies_approved":False,
      "DF_first_issue_vintage_verified":False,"causal_claim_permitted":False,
      "interpretation":"Matched vs unmatched original EIA D/DF APE compares selected event days only; it measures selection imbalance, not a corrected treatment effect.",
      "source_events_sha256":hashlib.sha256(Path(a.events).read_bytes()).hexdigest(),
      "source_matched_pair_sha256":hashlib.sha256(Path(a.pairs).read_bytes()).hexdigest()
    },indent=2,sort_keys=True)+"\n")
    print("Original full cohort matchability diagnostic rows:",len(rows),
          "episode scenario rows:",len(episodes))
if __name__=="__main__":main()
