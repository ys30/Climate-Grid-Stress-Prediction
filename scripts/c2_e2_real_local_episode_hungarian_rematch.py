#!/usr/bin/env python3
"""E2 BA-local event-deletion Hungarian re-matching, using authentic hourly ERA5.

For every original 2024 local extreme-load episode, remove ALL episode BA-days,
then re-run one-to-one Hungarian historical matching over the SAME 2023 pool.
Compare rematched contrasts with fixed-pair LOO, explicitly separating control
reassignment and the altered event cohort. Descriptive only, no causal claim.
"""
import argparse,csv,hashlib,json,math,statistics
from collections import defaultdict
from pathlib import Path
from scripts.c2_e2_real_local_day_abc_matched_ape import (
    BAS,EVENTS,EPISODES,CALIPERS,MONTHS,load_cohort,load_weather,analyze
)
from scripts.c2_e2_era5_weather_common_support import matching

def read_csv(path,needed):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if not set(needed).issubset(reader.fieldnames or []):
            raise ValueError("missing frozen comparison headers")
        return list(reader)

def run(events,controls,weather,source_summary=None,source_pairs=None):
    """Compare original full sample, fixed-pair delete, and genuine reoptimizing delete."""
    by_ba={b:sorted((x for x in events if x["ba"]==b),key=lambda x:x["day"]) for b in BAS}
    controls_by_ba={b:sorted((x for x in controls if x["ba"]==b),key=lambda x:x["day"]) for b in BAS}
    if any(len(by_ba[b])!=EVENTS[b] or len({e["episode"] for e in by_ba[b]})!=EPISODES[b] for b in BAS):
        raise ValueError("unverified local event/episode source counts")
    if len(events)!=48 or len(controls)!=1039 or len(weather)!=3261:
        raise ValueError("incomplete original real local EIA/ERA5 cohort")
    source_ref={}
    if source_summary is not None:
        for row in source_summary:
            k=row["ba"],row["month_window"],int(row["temperature_caliper_c"]),row["proxy"]
            if k in source_ref:raise ValueError("duplicate source reference scenario")
            source_ref[k]=row
        if len(source_ref)!=54:raise ValueError("require 54 matched original source scenarios")
    source_assign=defaultdict(dict)
    if source_pairs is not None:
        for r in source_pairs:
            k=r["ba"],r["month_window"],int(r["temperature_caliper_c"]),r["proxy"]
            day=r["event_day"];ctrl=r["control_day"]
            if day in source_assign[k]:raise ValueError("duplicate original matched event")
            source_assign[k][day]=ctrl
        if len(source_assign)!=54:raise ValueError("original source matched pairs lack scenarios")
    details=[];summary=[]
    for ba in BAS:
        ev=by_ba[ba];co=controls_by_ba[ba]
        for window in MONTHS:
            for caliper in CALIPERS:
                for proxy in "ABC":
                    k=ba,window,caliper,proxy
                    enriched_events=[{**r,"t":weather[(ba,r["day"],proxy)]} for r in ev]
                    enriched_controls=[{**r,"t":weather[(ba,r["day"],proxy)]} for r in co]
                    candidates,original=matching(enriched_events,enriched_controls,window,caliper,"t")
                    original_map={enriched_events[i]["day"].isoformat():enriched_controls[j]["day"].isoformat()
                                  for i,j in original.items()}
                    original_diffs=[enriched_events[i]["ape"]-enriched_controls[j]["ape"] for i,j in original.items()]
                    original_mean=statistics.mean(original_diffs) if original_diffs else None
                    if source_summary is not None:
                        ref=source_ref.get(k)
                        if ref is None or int(ref["matched_days"])!=len(original):
                            raise ValueError("original real 54-cell matched count not reproduced")
                        target=ref["selected_day_mean_APE_contrast_pp"]
                        if original_mean is None or not target or abs(original_mean-float(target))>1e-9:
                            raise ValueError("original real 54-cell APE contrast not reproduced")
                    if source_pairs is not None and original_map!=source_assign[k]:
                        raise ValueError("original historical control assignment not reproduced")
                    for excluded in sorted({r["episode"] for r in ev}):
                        keep=[r for r in enriched_events if r["episode"]!=excluded]
                        fixed=[(enriched_events[i],enriched_controls[j])
                               for i,j in original.items() if enriched_events[i]["episode"]!=excluded]
                        fixed_diffs=[e["ape"]-c["ape"] for e,c in fixed]
                        fixed_mean=statistics.mean(fixed_diffs) if fixed_diffs else None
                        fixed_pairs={e["day"].isoformat():c["day"].isoformat() for e,c in fixed}
                        _,rerun=matching(keep,enriched_controls,window,caliper,"t")
                        rematch_pairs={keep[i]["day"].isoformat():enriched_controls[j]["day"].isoformat()
                                       for i,j in rerun.items()}
                        if len(rematch_pairs)!=len(set(rematch_pairs.values())):
                            raise AssertionError("reoptimized control reuse")
                        rerun_diffs=[keep[i]["ape"]-enriched_controls[j]["ape"] for i,j in rerun.items()]
                        rerun_mean=statistics.mean(rerun_diffs) if rerun_diffs else None
                        joint=sorted(set(fixed_pairs)&set(rematch_pairs))
                        changed=sum(fixed_pairs[day]!=rematch_pairs[day] for day in joint)
                        recovered=len(set(rematch_pairs)-set(fixed_pairs))
                        lost=len(set(fixed_pairs)-set(rematch_pairs))
                        flip=(rerun_mean*original_mean<0
                              if rerun_mean is not None and original_mean is not None else False)
                        summary.append({
                           "ba":ba,"proxy":proxy,"month_window":window,"temperature_caliper_c":caliper,
                           "excluded_local_episode":excluded,"source_event_days":len(ev),
                           "excluded_episode_days":len(ev)-len(keep),
                           "remaining_eligible_event_days":len(keep),
                           "original_matched_days":len(original),
                           "fixed_pair_remaining_matched_days":len(fixed_pairs),
                           "reoptimized_matched_days":len(rematch_pairs),
                           "newly_matched_event_days_after_rematch":recovered,
                           "formerly_matched_event_days_lost":lost,
                           "shared_event_days_with_changed_controls":changed,
                           "original_day_mean_APE_pp":original_mean if original_mean is not None else "",
                           "fixed_pair_leave_episode_out_APE_pp":fixed_mean if fixed_mean is not None else "",
                           "reoptimized_leave_episode_out_APE_pp":rerun_mean if rerun_mean is not None else "",
                           "reoptimized_minus_fixed_leave_out_APE_pp":
                               rerun_mean-fixed_mean if rerun_mean is not None and fixed_mean is not None else "",
                           "original_vs_reoptimized_sign_flip":flip,
                           "actual_history_reoptimized":True})
                        for i,e in enumerate(keep):
                            j=rerun.get(i)
                            details.append({"ba":ba,"proxy":proxy,"month_window":window,
                                "temperature_caliper_c":caliper,"excluded_local_episode":excluded,
                                "event_day":e["day"].isoformat(),"rematched":j is not None,
                                "original_control_day":original_map.get(e["day"].isoformat(),""),
                                "reoptimized_control_day":enriched_controls[j]["day"].isoformat() if j is not None else "",
                                "APE_difference_pp":e["ape"]-enriched_controls[j]["ape"] if j is not None else ""})
    if len(summary)!=234:raise AssertionError("incomplete 13 local-episode ×18 reoptimization scenarios")
    return summary,details

def save_csv(path,rows):
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("events","controls","weather","weather-manifest","source-summary","source-pairs","out"):
        p.add_argument("--"+key,required=True)
    a=p.parse_args();dest=Path(a.out)
    if dest.exists():p.error("refuse overwrite")
    ev,co=load_cohort(a.events,a.controls)
    weather,_=load_weather(a.weather,a.weather_manifest,ev,co)
    original_summary=read_csv(a.source_summary,["ba","proxy","month_window","temperature_caliper_c",
                                                 "matched_days","selected_day_mean_APE_contrast_pp"])
    original_pairs=read_csv(a.source_pairs,["ba","proxy","month_window","temperature_caliper_c",
                                            "event_day","control_day"])
    summary,pairs=run(ev,co,weather,original_summary,original_pairs)
    dest.mkdir(parents=True)
    save_csv(dest/"local_episode_hungarian_REMATCH_234_scenarios.csv",summary)
    save_csv(dest/"local_episode_hungarian_REMATCH_original_vs_reassigned_pairs.csv",pairs)
    (dest/"scientific_admission.json").write_text(json.dumps({
       "status":"EXPLORATORY_GENUINE_2024_BA_LOCAL_EPISODE_DELETE_AND_HUNGARIAN_REMATCH",
       "source_original_real_hourly_ERA5_complete":True,"source_local_event_days":48,
       "source_local_2023_preweather_controls":1039,"source_local_event_episodes":13,
       "historical_matching_reoptimized_after_episode_removal":True,
       "source_original_matching_54_cells_reproduced":True,
       "scenario_rows":len(summary),
       "source_SHA256":{name:hashlib.sha256(Path(getattr(a,name)).read_bytes()).hexdigest()
          for name in ("events","controls","weather","source_summary","source_pairs")},
       "geography_approved":False,"forecast_original_issue_vintage_verified":False,
       "selection_uncertainty_fully_quantified":False,
       "causal_claim_permitted":False,"forecast_skill_claim_permitted":False
    },indent=2,sort_keys=True)+"\n")
    print(json.dumps({"reoptimized_episode_scenarios":len(summary),
       "reoptimized_episode_sign_flips":sum(r["original_vs_reoptimized_sign_flip"] for r in summary),
       "scenarios_with_control_reassignment":sum(r["shared_event_days_with_changed_controls"]>0 for r in summary),
       "scenarios_with_new_matched_days":sum(r["newly_matched_event_days_after_rematch"]>0 for r in summary)},indent=2))
    for r in summary:
        if r["month_window"]=="adjacent_month" and r["temperature_caliper_c"]==2:
            print(",".join(map(str,(r["ba"],r["proxy"],r["excluded_local_episode"],
                r["original_matched_days"],r["reoptimized_matched_days"],
                r["original_vs_reoptimized_sign_flip"],r["shared_event_days_with_changed_controls"]))))
if __name__=="__main__":main()
