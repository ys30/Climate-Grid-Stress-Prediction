#!/usr/bin/env python3
"""Reproducible descriptive summary for original-source C2 E2 A/B/C matching.

Never call mask A/B/C approved geographies, identify climate-change attribution,
or interpret historical EIA DF errors as true day-ahead issue-time forecasts.
"""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

EVENT_COUNTS={"CISO":17,"AZPS":16,"BPAT":18}
EPISODE_COUNTS={"CISO":5,"AZPS":5,"BPAT":4}
WINDOWS=("same_month","adjacent_month")
CALIPERS=(2,4,6)
MASKS=("A","B","C")

def load(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def summarize(comparison_csv, disagreements_csv):
    data=load(comparison_csv)
    changed=load(disagreements_csv)
    expected={(ba,window,t,mask) for ba in EVENT_COUNTS for window in WINDOWS
              for t in CALIPERS for mask in MASKS}
    found=set()
    report={}
    for row in data:
        try:
            key=(row["ba"],row["month_window"],int(row["temp_caliper_c"]),row["proxy_label"])
            n=int(row["original_event_days"])
            matched=int(row["matched_days"])
            no_candidate=int(row["no_candidate_days"])
            competing=int(row["unique_control_competition_days"])
            episodes=int(row["fully_matched_original_episodes"])
        except (ValueError,KeyError) as exc:
            raise ValueError("invalid source comparison columns") from exc
        if key not in expected or key in found:
            raise ValueError(f"unexpected or duplicate matching summary key: {key}")
        found.add(key)
        ba,window,t,mask=key
        if (n!=EVENT_COUNTS[ba] or min(matched,no_candidate,competing,episodes)<0
            or matched+no_candidate+competing!=n
            or episodes>EPISODE_COUNTS[ba]):
            raise ValueError(f"comparison counts invalid for {key}")
        report[key]=dict(matched=matched,no_candidate=no_candidate,
                         competition=competing,episodes=episodes,events=n)
    if found!=expected:
        raise ValueError(f"missing full-sample matching summary: {len(expected-found)}")
    diffs=Counter()
    distinct_keys=set()
    for x in changed:
        try:
            ba=x["ba"];window=x["window"];t=int(x["temp_caliper_c"])
            day=x["event_date"]
            v1=x["different_matching_eligibility"].lower()=="true"
            v2=x["different_selected_control"].lower()=="true"
        except (KeyError,ValueError) as exc:
            raise ValueError("invalid changed-event entry") from exc
        if ba not in EVENT_COUNTS or window not in WINDOWS or t not in CALIPERS:
            raise ValueError("invalid mismatch window, caliper or BA")
        from datetime import date
        if date.fromisoformat(day).year!=2024:
            raise ValueError("not a 2024 event")
        key=(ba,window,t,day)
        if key in distinct_keys or not (v1 or v2):
            raise ValueError("duplicate or non-disagreeing event change")
        distinct_keys.add(key)
        diffs[(ba,window,t,"eligibility")]+=int(v1)
        diffs[(ba,window,t,"control")]+=int(v2)
    return report,diffs

def render(report,diffs):
    lines=[
        "# C2 E2: real ARCO ERA5 A/B/C full historical cohort matching",
        "",
        "## Scope and validity",
        "",
        "Original EIA 2024 retrospective observed-demand P95 persistent events:"
        " CISO 17 (5 episodes), AZPS 16 (5), BPAT 18 (4); 51 event"
        " BA-days, 14 episodes. Historical 2023 controls are source-qualified,"
        " using complete UTC D/DF days and 0.5–2 hourly DF/D ratio QC.",
        " Three unapproved candidate ERA5 proxy masks are compared on exactly"
        " the same original event/control BA-dates. Same weekday, observed"
        " demand peak within 10%, and Hungarian one-to-one assignment are"
        " held fixed. Month window and daily-mean temperature tolerance vary.",
        "",
        "**This is a retrospective descriptive matching sensitivity analysis,"
        " not causal climate attribution, operational forecasts, proof of"
        " historical BA service territory, or permission for model training.**",
        "",
        "## Matched original event days by BA and spatial proxy",
        "",
        "| BA | Month window | Temp caliper | A | B | C | Event days |"
        " Any A/B/C eligibility disagreement | Different selected controls |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for ba in EVENT_COUNTS:
        for window in WINDOWS:
            for t in CALIPERS:
                counts=[report[(ba,window,t,mask)]["matched"] for mask in MASKS]
                lines.append(f"| {ba} | {window} | ±{t}°C | "+" | ".join(str(x) for x in counts)+
                    f" | {EVENT_COUNTS[ba]} | {diffs[(ba,window,t,'eligibility')]} | {diffs[(ba,window,t,'control')]} |")
    lines.extend(["","## Combined day-level matching totals (BA-days, not independent episodes)","","| Month window | Caliper | Proxy A | Proxy B | Proxy C | Denominator |",
        "|---|---:|---:|---:|---:|---:|"])
    for window in WINDOWS:
        for t in CALIPERS:
            sums=[sum(report[(ba,window,t,m)]["matched"] for ba in EVENT_COUNTS) for m in MASKS]
            lines.append(f"| {window} | ±{t}°C | "+" | ".join(f"{v} ({100*v/51:.1f}%)" for v in sums)+" | 51 |")
    lines.extend(["","## Matched whole episodes", "",
      "These counts require **every original day within an episode** to be assigned"
      " a distinct eligible historical control. They are descriptive, not uncertainty estimates.",
      "",
      "| BA | Month window | Caliper | A | B | C | Original episodes |",
      "|---|---|---:|---:|---:|---:|---:|"])
    for ba in EVENT_COUNTS:
        for window in WINDOWS:
            for t in CALIPERS:
                n=[report[(ba,window,t,m)]["episodes"] for m in MASKS]
                lines.append(f"| {ba} | {window} | ±{t}°C | "+" | ".join(map(str,n))+f" | {EPISODE_COUNTS[ba]} |")
    lines.extend(["","## Scientific interpretation and remaining gates","",
      "- Matchability differs from performance: no forecast-error improvement, causal estimate,"
      " or correlation effect is established by matched-day counts.",
      "- A/B/C are alternative *unapproved* proxy geometries; their agreement does not"
      " establish BA-wide load-weighted temperatures.",
      "- 2024 event P95 is retrospective and must not be described as a"
      " threshold trained exclusively on prior years.",
      "- The underlying reported EIA DF first-issue vintage remains unverified.",
      "- A proper paper analysis must inspect event/control selection changes,"
      " compare matched-pair outcomes only as exploratory quantities,"
      " and consider episode clustering plus selection bias.",
      "",
      "Source: original real 408-day, 59-archive ARCO ERA5 A/B/C merge,"
      " frozen 2024 and 2023 EIA cohort artifacts, and deterministic E2"
      " A/B/C matched-event output. See GitHub Actions run 46562467526.",
      ""])
    return "\n".join(lines)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--comparison",required=True)
    p.add_argument("--changes",required=True)
    p.add_argument("--output",required=True)
    a=p.parse_args()
    destination=Path(a.output)
    if destination.exists():
        p.error("refuse overwrite")
    data,diffs=summarize(a.comparison,a.changes)
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(render(data,diffs),encoding="utf-8")
    print("wrote",destination)

if __name__=="__main__":
    main()
