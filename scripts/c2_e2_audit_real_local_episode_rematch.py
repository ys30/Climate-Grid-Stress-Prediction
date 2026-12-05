#!/usr/bin/env python3
"""Independent real-source integrity audit of 234 BA-local episode-rematch outputs.

Reconciles every scenario's original/fixed/rematched event counts, unique
reassigned historical controls, changed assignments, recovered and lost days,
and sign flip labels from actual per-event records. No scientific effect tests.
"""
import argparse,csv,hashlib,json,math
from collections import defaultdict
from pathlib import Path

EXPECTED={"CISO":5,"AZPS":4,"BPAT":4}
def load(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def numeric(value):
    f=float(value)
    if not math.isfinite(f):raise ValueError("nonfinite recorded APE comparison")
    return f

def audit(summary,pairs,meta):
    if meta.get("historical_matching_reoptimized_after_episode_removal") is not True or meta.get("scenario_rows")!=234:
        raise ValueError("missing empirical real rematching admission")
    s={};by=defaultdict(list)
    for r in summary:
        key=r["ba"],r["proxy"],r["month_window"],int(r["temperature_caliper_c"]),r["excluded_local_episode"]
        if key in s or r["ba"] not in EXPECTED or r["proxy"] not in "ABC" or r["month_window"] not in ("same_month","adjacent_month") or key[3] not in (2,4,6):
            raise ValueError("duplicate/unknown source rematch scenario")
        s[key]=r
    for r in pairs:
        key=r["ba"],r["proxy"],r["month_window"],int(r["temperature_caliper_c"]),r["excluded_local_episode"]
        if key not in s:raise ValueError("source rematched detail outside original scenario")
        by[key].append(r)
    if len(s)!=234 or len({k[4] for k in s if k[0]=="CISO"})!=5:
        raise ValueError("incomplete 234-scenario original-source Hungarian rematch")
    if {ba:len({k[4] for k in s if k[0]==ba}) for ba in EXPECTED}!=EXPECTED:
        raise ValueError("incomplete original 13-episode roster")
    changed=0;new=0;flip=0;counts=defaultdict(int)
    for k,r in s.items():
        rows=by[k];n=int(r["remaining_eligible_event_days"])
        if len(rows)!=n or len({x["event_day"] for x in rows})!=n:
            raise ValueError("missing/duplicate original remaining source event days")
        selected=[x for x in rows if x["rematched"]=="True"]
        if any(x["rematched"] not in ("True","False") for x in rows):
            raise ValueError("nonboolean original Hungarian rematched indicator")
        if len(selected)!=int(r["reoptimized_matched_days"]):
            raise ValueError("reoptimized selected-day count differs from original detail")
        control=[x["reoptimized_control_day"] for x in selected]
        if len(set(control))!=len(control) or any(x[:4]!="2023" for x in control):
            raise ValueError("reoptimized historical control duplicated or future year")
        diffs=[numeric(x["APE_difference_pp"]) for x in selected]
        mean=sum(diffs)/len(diffs) if diffs else None
        declared=r["reoptimized_leave_episode_out_APE_pp"]
        if (mean is None)!= (declared=="") or (mean is not None and abs(mean-numeric(declared))>1e-9):
            raise ValueError("reoptimized source APE contrast does not reproduce detailed real pair rows")
        fixed={x["event_day"]:x["original_control_day"] for x in rows if x["original_control_day"]}
        chosen={x["event_day"]:x["reoptimized_control_day"] for x in selected}
        shared=set(fixed)&set(chosen)
        moved=sum(fixed[d]!=chosen[d] for d in shared)
        recovered=len(set(chosen)-set(fixed))
        lost=len(set(fixed)-set(chosen))
        if moved!=int(r["shared_event_days_with_changed_controls"]) or recovered!=int(r["newly_matched_event_days_after_rematch"]) or lost!=int(r["formerly_matched_event_days_lost"]):
            raise ValueError("source control reassignment/new/lost counts not reproducible")
        original=r["original_day_mean_APE_pp"]
        isflip=bool(numeric(original)*mean<0) if original and mean is not None else False
        if (r["original_vs_reoptimized_sign_flip"]=="True")!=isflip:
            raise ValueError("source reoptimized sign flip mislabeled")
        if moved:changed+=1
        if recovered:new+=1
        if isflip:flip+=1
        if k[2]=="adjacent_month" and k[3]==2 and isflip:counts[(k[0],k[1])]+=1
    return {"status":"INDEPENDENTLY_AUDITED_REAL_234_LOCAL_EPISODE_HUNGARIAN_REMATCH",
       "verified_rematch_scenarios":len(s),
       "reoptimized_sign_flip_episode_scenarios":flip,
       "scenarios_with_reassigned_original_historical_controls":changed,
       "scenarios_with_newly_matched_event_days":new,
       "illustrative_adjacent_month_2C_sign_flip_counts":[{"ba":ba,"proxy":proxy,"sign_flips":counts[(ba,proxy)],"episodes":EXPECTED[ba]} for ba in EXPECTED for proxy in "ABC"],
       "fixed_pairs_not_used_for_reassignment":True,
       "historical_2023_controls_not_reused_within_any_matching_scenario":True,
       "candidate_BA_geography_approved":False,
       "historic_first_issued_DF_vintage_approved":False,
       "causal_interpretation_permitted":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("summary","pairs","manifest","out"):p.add_argument("--"+key,required=True)
    a=p.parse_args()
    dest=Path(a.out)
    if dest.exists():p.error("refuse overwrite")
    manifest=json.loads(Path(a.manifest).read_text())
    result=audit(load(a.summary),load(a.pairs),manifest)
    result["original_real_rematch_summary_SHA256"]=hashlib.sha256(Path(a.summary).read_bytes()).hexdigest()
    result["original_real_rematch_pairs_SHA256"]=hashlib.sha256(Path(a.pairs).read_bytes()).hexdigest()
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=="__main__":main()
