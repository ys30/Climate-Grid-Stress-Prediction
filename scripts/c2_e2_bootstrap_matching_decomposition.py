#!/usr/bin/env python3
"""Decompose original E2 bootstrap refit-minus-fixed APE by pseudo-occurrence.

Ordered exact decomposition: F -> H -> R. H retains the FIXED matched
pseudo-occurrence set but replaces 2023 controls on occurrences that are
also selected by the refitted algorithm. Thus H-F is control substitution
on common occurrences, and R-H is the remaining matchability/composition
and denominator component. This ordering is a convention, not causal
attribution or an identified unique decomposition.
"""
import argparse,csv,hashlib,json,random,statistics,math
from pathlib import Path
from collections import defaultdict
from scripts.c2_e2_episode_bootstrap_rematching_pilot import (
    original_inputs, BAS, MASKS, WINDOW, CALIPER, ORIGINAL_DAYS,
    ORIGINAL_EPISODES, percentile
)
from scripts.c2_e2_era5_weather_common_support import matching

def source_csv(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def one_draw(event_pool,control_pool,draw,weather,original_map):
    grouped=defaultdict(list)
    for e in event_pool: grouped[e["episode"]].append(e)
    pseudo=[]
    for occurrence,episode in enumerate(draw):
        if episode not in grouped: raise ValueError("unknown original episode")
        for e in sorted(grouped[episode],key=lambda x:x["day"]):
            pseudo.append({**e,"t":weather[(e["ba"],e["day"])],
                           "bootstrap_episode_occurrence":occurrence})
    controls=[{**c,"t":weather[(c["ba"],c["day"])]} for c in control_pool]
    control_date={c["day"].isoformat():c for c in control_pool}
    original={i:original_map[e["day"].isoformat()] for i,e in enumerate(pseudo)
              if e["day"].isoformat() in original_map}
    _,assignment=matching(pseudo,controls,WINDOW,CALIPER,"t")
    if len(set(assignment.values()))!=len(assignment):
        raise ValueError("reused historical control within refit replicate")
    refit={i:controls[j]["day"].isoformat() for i,j in assignment.items()}
    common=set(original)&set(refit)
    lost=set(original)-set(refit)
    gained=set(refit)-set(original)
    f={i:pseudo[i]["ape"]-control_date[control]["ape"] for i,control in original.items()}
    r={i:pseudo[i]["ape"]-control_date[control]["ape"] for i,control in refit.items()}
    h={i:(pseudo[i]["ape"]-control_date[refit[i]]["ape"] if i in common else f[i])
       for i in original}
    if not f or not r:
        return {"matched_fixed":len(f),"matched_refit":len(r),"common":len(common),
                "lost":len(lost),"gained":len(gained),
                "changed_controls_on_common":sum(original[i]!=refit[i] for i in common),
                "matched_both":False,
                "duplicate_original_event_dates":len(pseudo)-len({e["day"] for e in pseudo})}
    fixed=statistics.mean(f.values())
    intermediate=statistics.mean(h.values())
    rematched=statistics.mean(r.values())
    direct=rematched-fixed
    substitution=intermediate-fixed
    composition=rematched-intermediate
    if not math.isclose(direct,substitution+composition,abs_tol=1e-10):
        raise AssertionError("decomposition does not sum to total")
    return {"matched_fixed":len(f),"matched_refit":len(r),"common":len(common),
            "lost":len(lost),"gained":len(gained),
            "changed_controls_on_common":sum(original[i]!=refit[i] for i in common),
            "matched_both":True,
            "fixed_pp":fixed,"intermediate_pp":intermediate,"rematched_pp":rematched,
            "total_pp":direct,"common_assignment_substitution_pp":substitution,
            "coverage_composition_residual_pp":composition,
            "common_only_mean_change_pp":statistics.mean(r[i]-f[i] for i in common) if common else None,
            "duplicate_original_event_dates":len(pseudo)-len({e["day"] for e in pseudo})}

def analyze(events_csv,controls_csv,mask_paths,pairs_csv,summary_csv,pilot_csv,
            repetitions=600,seed=20261201):
    events,controls,roster,temps,maps=original_inputs(
        events_csv,controls_csv,mask_paths,pairs_csv,summary_csv)
    previous={(row["ba"],row["proxy"]):row for row in source_csv(pilot_csv)}
    if len(previous)!=9: raise ValueError("original nine-scenario pilot audit is incomplete")
    rows=[];summaries=[]
    for bi,ba in enumerate(BAS):
        ev=[r for r in events if r["ba"]==ba]
        co=[r for r in controls if r["ba"]==ba]
        episode_ids=roster[ba]
        rng=random.Random(seed+bi*10009)
        draws=[tuple(episode_ids[rng.randrange(len(episode_ids))]
                     for _ in episode_ids) for i in range(repetitions)]
        for mask in MASKS:
            source=previous[(ba,mask)]
            if int(source["bootstrap_draws_requested"])!=repetitions:
                raise ValueError("not comparing identical original bootstrap repetitions")
            draws_data=[]
            for k,draw in enumerate(draws):
                result=one_draw(ev,co,draw,temps[mask],maps[(ba,mask)])
                result.update(ba=ba,proxy=mask,replicate=k,
                              episode_draw=";".join(draw))
                rows.append(result);draws_data.append(result)
            valid=[r for r in draws_data if r["matched_both"]]
            if len(valid)!=int(source["valid_paired_draws"]):
                raise ValueError("original valid paired draw total not reproduced")
            if sum(r["matched_refit"]>r["matched_fixed"] for r in draws_data)!=int(source["draws_with_more_refit_matches"]):
                raise ValueError("original increase in matched pseudo-events not reproduced")
            if sum(r["matched_refit"]<r["matched_fixed"] for r in draws_data)!=int(source["draws_with_fewer_refit_matches"]):
                raise ValueError("original decrease in matched pseudo-events not reproduced")
            if sum(r.get("duplicate_original_event_dates",0)>0 for r in draws_data)!=int(source["draws_with_duplicated_original_dates"]):
                # For an empty pair, duplicate event occurrences still exist.
                raise ValueError("original duplicated-pseudo-date count not reproduced")
            def average(field):
                vals=[r[field] for r in valid]
                return statistics.mean(vals) if vals else None
            for field,source_field in (("fixed_pp","fixed_mean"),
                      ("rematched_pp","refit_mean"),("total_pp","paired_difference_mean")):
                # Fixed/refitted means are conditional on their respective nonempty
                # sets, while valid paired means omit empty draws. The observed
                # pilot has identical valid counts for fixed/refit per scenario.
                mean=average(field)
                if mean is None or abs(mean-float(source[source_field]))>2e-6:
                    raise ValueError(f"original pilot {ba}/{mask} {field} not reproduced")
            summaries.append({
                "ba":ba,"proxy":mask,"draws":repetitions,
                "valid_paired_draws":len(valid),
                "mean_total_refit_minus_fixed_pp":f"{average('total_pp'):.8f}",
                "mean_common_assignment_substitution_pp":f"{average('common_assignment_substitution_pp'):.8f}",
                "mean_coverage_composition_residual_pp":f"{average('coverage_composition_residual_pp'):.8f}",
                "mean_common_only_change_pp":f"{statistics.mean([r['common_only_mean_change_pp'] for r in valid if r['common_only_mean_change_pp'] is not None]):.8f}" if any(r["common_only_mean_change_pp"] is not None for r in valid) else "",
                "draws_with_changed_common_controls":sum(r["changed_controls_on_common"]>0 for r in draws_data),
                "draws_with_gained_occurrences":sum(r["gained"]>0 for r in draws_data),
                "draws_with_lost_occurrences":sum(r["lost"]>0 for r in draws_data),
                "draws_without_common_occurrences":sum(r["common"]==0 for r in draws_data),
                "causal_attribution":False,
                "order_dependent_decomposition":True
            })
    if len(summaries)!=9 or len(rows)!=9*repetitions:
        raise ValueError("pilot resample decomposition incomplete")
    return summaries,rows

def write(path,data):
    with path.open("w",newline="",encoding="utf-8") as f:
        fields=sorted(set().union(*(r.keys() for r in data)))
        writer=csv.DictWriter(f,fieldnames=fields)
        writer.writeheader();writer.writerows(data)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("events","controls","a","b","c","pairs","summary","pilot","out"):
        p.add_argument("--"+name,required=True)
    p.add_argument("--repetitions",type=int,default=600)
    p.add_argument("--seed",type=int,default=20261201)
    a=p.parse_args()
    dest=Path(a.out)
    if dest.exists():p.error("refuse to overwrite")
    summaries,rows=analyze(a.events,a.controls,{"A":a.a,"B":a.b,"C":a.c},
                           a.pairs,a.summary,a.pilot,a.repetitions,a.seed)
    dest.mkdir(parents=True)
    write(dest/"bootstrap_common_assignment_vs_coverage_summary.csv",summaries)
    write(dest/"bootstrap_decomposition_replicate_audit.csv",rows)
    metadata={"status":"RETROSPECTIVE_ORDER_DEPENDENT_MATCHED_SET_DECOMPOSITION",
      "original_event_days":51,"original_episodes":14,
      "pilot_seed":a.seed,"pilot_draws_per_ba_proxy":a.repetitions,
      "decomposition_identity":"R-F=(H-F)+(R-H)",
      "H":"Original fixed event-occurrence set, replacing historical controls on the intersection with refitted matches",
      "order_dependent":True,"selection_bias_corrected":False,
      "geography_approved":False,"original_DF_first_issue_vintage_verified":False,
      "causal_attribution":False,"forecast_skill_claim":False,
      "source_sha256":{name:hashlib.sha256(Path(path).read_bytes()).hexdigest()
         for name,path in (("events",a.events),("controls",a.controls),
          ("A",a.a),("B",a.b),("C",a.c),("pairs",a.pairs),
          ("summary",a.summary),("pilot",a.pilot))}}
    (dest/"scientific_admission.json").write_text(json.dumps(metadata,indent=2,sort_keys=True)+"\n")
    print(json.dumps(summaries,indent=2))

if __name__=="__main__":main()
