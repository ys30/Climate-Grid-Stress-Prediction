#!/usr/bin/env python3
"""Recompute exploratory event-minus-control DF APE under each real ERA5 proxy.

The historical EIA DF issuance vintage is NOT independently established.
Results are retrospective selected-pair descriptions, not skill or causal effects.
"""
import argparse, csv, json, math, statistics
from collections import defaultdict, Counter
from pathlib import Path
from scripts.c2_e2_spatial_proxy_matching_robustness import cohort, exposure, BAS, CALIPERS, WINDOWS
from scripts.c2_e2_era5_weather_common_support import matching

def write_csv(path, rows, fields):
    with Path(path).open("w", newline="", encoding="utf-8") as stream:
        writer=csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

def analyze(events_path, controls_path, weather):
    events=cohort(events_path,2024,True)
    controls=cohort(controls_path,2023,False)
    expected={"CISO":17,"AZPS":16,"BPAT":18}
    if dict(Counter(x["ba"] for x in events))!=expected:
        raise ValueError("frozen 51 original event BA-days changed")
    if {ba:len({r["episode"] for r in events if r["ba"]==ba}) for ba in BAS}!={"CISO":5,"AZPS":5,"BPAT":4}:
        raise ValueError("original event episode counts changed")
    all_keys={(r["ba"],r["day"]) for r in events+controls}
    if len(all_keys)!=len(events)+len(controls):
        raise ValueError("duplicate cohort keys")
    if set(weather)!={"A","B","C"}:
        raise ValueError("require exactly three original A/B/C source proxies")
    sources={}
    for name,path in weather.items():
        temps,meta=exposure(path)
        if set(temps)!=all_keys:
            raise ValueError(f"{name} missing/extraneous original BA-date exposures")
        if meta["spatial_method"]!=name:
            raise ValueError("spatial method label mismatched original proxy")
        sources[name]=temps
    rows=[]; summaries=[]; membership={}
    for ba in BAS:
        ev=sorted((r for r in events if r["ba"]==ba),key=lambda x:x["day"])
        controls_ba=sorted((r for r in controls if r["ba"]==ba),key=lambda x:x["day"])
        if not controls_ba:
            raise ValueError("empty original history control for BA")
        for month in WINDOWS:
            for caliper in CALIPERS:
                for mask in ("A","B","C"):
                    temp=sources[mask]
                    e=[{**r,"t":temp[(ba,r["day"])]} for r in ev]
                    c=[{**r,"t":temp[(ba,r["day"])]} for r in controls_ba]
                    candidate_count,selected=matching(e,c,month,caliper,"t")
                    deltas=[]
                    chosen={}
                    for i,event in enumerate(e):
                        if i not in selected:
                            continue
                        control=c[selected[i]]
                        difference=event["ape"]-control["ape"]
                        if not math.isfinite(difference):
                            raise ValueError("nonfinite APE contrast")
                        chosen[event["day"]]=control["day"]
                        deltas.append(difference)
                        rows.append({
                            "ba":ba,"month_window":month,"temp_caliper_c":caliper,
                            "proxy":mask,"original_episode":event["episode"],
                            "event_date":event["day"].isoformat(),
                            "control_date":control["day"].isoformat(),
                            "event_ape_pct":f'{event["ape"]:.8f}',
                            "control_ape_pct":f'{control["ape"]:.8f}',
                            "event_minus_control_ape_pp":f"{difference:.8f}",
                            "abs_temperature_gap_c":f'{abs(event["t"]-control["t"]):.7f}',
                            "abs_peak_gap_pct":f'{abs(event["load"]/control["load"]-1)*100:.7f}',
                            "candidate_count":candidate_count[i]})
                    if len(set(chosen.values()))!=len(chosen):
                        raise ValueError("control reused within BA/proxy/window/caliper")
                    membership[(ba,month,caliper,mask)]=chosen
                    summaries.append({"ba":ba,"month_window":month,"temp_caliper_c":caliper,
                       "proxy":mask,"event_days":len(ev),
                       "matched_days":len(deltas),
                       "mean_selected_event_minus_control_ape_pp":f"{statistics.mean(deltas):.8f}" if deltas else "",
                       "median_selected_event_minus_control_ape_pp":f"{statistics.median(deltas):.8f}" if deltas else "",
                       "median_abs_selected_contrast_pp":f"{statistics.median(abs(v) for v in deltas):.8f}" if deltas else ""})
    common=[]
    for ba in BAS:
        for month in WINDOWS:
            for caliper in CALIPERS:
                selections={m:membership[(ba,month,caliper,m)] for m in ("A","B","C")}
                shared=set.intersection(*(set(d) for d in selections.values()))
                changes=sum(len({selections[m][day] for m in ("A","B","C")})>1 for day in shared)
                # Hold the original matched event set constant across A/B/C.
                # Event APE is identical, so any difference is selection of
                # historical controls, not an estimated forecasting skill gain.
                events_by_day={e["day"]:e for e in events if e["ba"]==ba}
                controls_by_day={c["day"]:c for c in controls if c["ba"]==ba}
                metrics={}
                for mask in ("A","B","C"):
                    diffs=[events_by_day[day]["ape"] -
                           controls_by_day[selections[mask][day]]["ape"]
                           for day in sorted(shared)]
                    metrics[f"{mask}_common_event_mean_ape_contrast_pp"]=(
                        f"{statistics.mean(diffs):.8f}" if diffs else "")
                common.append({"ba":ba,"month_window":month,"temp_caliper_c":caliper,
                               "matched_under_all_three_proxies":len(shared),
                               "common_matched_events_with_different_controls":changes,
                               **metrics})
    return rows,summaries,common

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--events",required=True)
    p.add_argument("--controls",required=True)
    for label in "ABC":p.add_argument("--"+label.lower(),required=True)
    p.add_argument("--reference-summary",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    rows,summaries,common=analyze(a.events,a.controls,{"A":a.a,"B":a.b,"C":a.c})
    with open(a.reference_summary,newline="",encoding="utf-8") as f:
        original=list(csv.DictReader(f))
    actual={(r["ba"],r["month_window"],int(r["temp_caliper_c"]),r["proxy"]):r["matched_days"] for r in summaries}
    reference={(r["ba"],r["month_window"],int(r["temp_caliper_c"]),r["proxy_label"]):int(r["matched_days"]) for r in original}
    if len(original)!=54 or set(actual)!=set(reference) or any(actual[k]!=reference[k] for k in actual):
        raise ValueError("original full source matchability reference not reproduced")
    dest=Path(a.out)
    if dest.exists():raise ValueError("refuse to overwrite exploratory results")
    dest.mkdir(parents=True)
    write_csv(dest/"matched_pair_ape_contrasts.csv",rows,list(rows[0]))
    write_csv(dest/"selected_pair_ape_summary.csv",summaries,list(summaries[0]))
    write_csv(dest/"common_event_selection_sensitivity.csv",common,list(common[0]))
    (dest/"scientific_admission.json").write_text(json.dumps({
      "source":"original 408-day / 59-batch genuine ERA5 A/B/C plus frozen EIA 2024 event/2023 control",
      "reference_matching_reproduced":True,
      "original_event_days":51,"original_episodes":14,
      "geography_approved":False,
      "operator_DF_first_issue_vintage_verified":False,
      "prospective_forecast_skill_claim_permitted":False,
      "causal_climate_attribution_claim_permitted":False,
      "selection_warning":"Each proxy can select different event and control pairs; contrasts are conditional on selected matches.",
      "uncertainty_warning":"Event days within the same 14 episodes are not independent. No significance or CI claimed."
    },indent=2)+"\n")
    print(json.dumps({"selected_pairs_rows":len(rows),"reference_comparison_reproduced":True,
       "common_event_sensitivity_rows":len(common)},indent=2))

if __name__=="__main__":
    main()
