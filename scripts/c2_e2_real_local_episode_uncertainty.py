#!/usr/bin/env python3
"""Source-locked episode-equal, cluster bootstrap and fixed-pair LOO for NEW local E2.

Resamples 2024 local-day event episodes after original-source hourly ERA5
A/B/C Hungarian matching. Unmatched episodes retained as empty in bootstrap
sampling. Conditional descriptive uncertainty, no causal interpretation.
"""
import argparse,csv,hashlib,json,math,random,statistics
from collections import defaultdict,Counter
from pathlib import Path

BAS=("CISO","AZPS","BPAT")
EXPECTED={"CISO":(17,5),"AZPS":(13,4),"BPAT":(18,4)}
MONTHS=("same_month","adjacent_month")
CALIPERS=(2,4,6)

def read(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:return list(csv.DictReader(f))

def quantile(a,p):
    x=sorted(a);v=(len(x)-1)*p;lo=math.floor(v);hi=math.ceil(v)
    return x[lo]+(x[hi]-x[lo])*(v-lo)

def study(events,pairs,summary,reps=3000):
    if reps<200:raise ValueError("minimum 200 episode bootstrap draws")
    membership={}; episodes=defaultdict(set)
    for x in events:
        ba=x["ba"];d=x["local_date"];ep=x["episode_id"]
        if ba not in BAS or not ep or (ba,d) in membership:
            raise ValueError("unexpected duplicate source-local event")
        membership[(ba,d)]=ep;episodes[ba].add(ep)
    if len(membership)!=48 or {b:(sum(k[0]==b for k in membership),len(episodes[b])) for b in BAS}!=EXPECTED:
        raise ValueError("unexpected 48-event/13-episode source roster")
    ref={}
    for r in summary:
        k=(r["ba"],r["month_window"],int(r["temperature_caliper_c"]),r["proxy"])
        if k in ref or k[0] not in BAS or k[1] not in MONTHS or k[2] not in CALIPERS or k[3] not in "ABC":
            raise ValueError("unexpected/duplicate source-local matched scenario")
        ref[k]=int(r["matched_days"])
    if len(ref)!=54:raise ValueError("source-local matched 54-cell design incomplete")
    matched=defaultdict(list);seen=set();controls=defaultdict(set)
    for r in pairs:
        k=(r["ba"],r["month_window"],int(r["temperature_caliper_c"]),r["proxy"])
        d=r["event_day"];ctrl=r["control_day"]
        ep=membership.get((r["ba"],d))
        delta=float(r["event_minus_control_APE_pp"])
        evape=float(r["event_APE_pct"]);coape=float(r["control_APE_pct"])
        if k not in ref or not ep or ep!=r["episode"] or (k,d) in seen:
            raise ValueError("selected source-local pair membership mismatch")
        if (ctrl[:4]!="2023" or ctrl in controls[k] or
            not all(math.isfinite(x) and x>=0 for x in (evape,coape)) or
            not math.isfinite(delta) or abs(delta-(evape-coape))>1e-7):
            raise ValueError("original history reuse, year or APE mismatch")
        seen.add((k,d));controls[k].add(ctrl)
        matched[k].append((ep,delta))
    output=[];loo=[]
    for ba in BAS:
        eplist=sorted(episodes[ba])
        for month in MONTHS:
            for cal in CALIPERS:
                for proxy in "ABC":
                    key=ba,month,cal,proxy
                    pairs_here=matched[key]
                    if len(pairs_here)!=ref[key]:raise ValueError("original selected match count changed")
                    by_ep={e:[] for e in eplist}
                    for ep,v in pairs_here:by_ep[ep].append(v)
                    deltas=[v for ep,v in pairs_here]
                    mean=statistics.mean(deltas) if deltas else None
                    active=[statistics.mean(x) for x in by_ep.values() if x]
                    epmean=statistics.mean(active) if active else None
                    valid=0;lower=upper=None
                    if len(active)>=3:
                        rng=random.Random(1969+sum(map(ord,"".join(map(str,key)))))
                        draws=[]
                        for i in range(reps):
                            sampled=[eplist[rng.randrange(len(eplist))] for _ in eplist]
                            chosen=[statistics.mean(by_ep[e]) for e in sampled if by_ep[e]]
                            if chosen:draws.append(statistics.mean(chosen))
                        valid=len(draws)
                        if valid>=int(.9*reps):
                            lower=quantile(draws,.025);upper=quantile(draws,.975)
                    output.append({"ba":ba,"month_window":month,"temp_caliper_c":cal,"proxy":proxy,
                        "source_local_event_days":EXPECTED[ba][0],"source_local_episodes":len(eplist),
                        "matched_days":len(pairs_here),
                        "episodes_with_matches":len(active),
                        "day_weighted_APE_contrast_pp":mean if mean is not None else "",
                        "episode_equal_APE_contrast_pp":epmean if epmean is not None else "",
                        "bootstrap_95pct_lower_pp":lower if lower is not None else "",
                        "bootstrap_95pct_upper_pp":upper if upper is not None else "",
                        "bootstrap_valid_draws":valid,"bootstrap_requested_draws":reps,
                        "interval_status":"EXPLORATORY_CONDITIONAL" if lower is not None else "WITHHELD_INSUFFICIENT_EPISODES_OR_DRAWS"})
                    for excluded in eplist:
                        remain=[v for ep,v in pairs_here if ep!=excluded]
                        reduced=statistics.mean(remain) if remain else None
                        loo.append({"ba":ba,"month_window":month,"temp_caliper_c":cal,"proxy":proxy,
                          "excluded_local_episode":excluded,"matched_days_original":len(deltas),
                          "matched_days_removed":len(deltas)-len(remain),"matched_days_remaining":len(remain),
                          "full_day_mean_APE_contrast_pp":mean if mean is not None else "",
                          "leave_episode_out_day_mean_APE_contrast_pp":reduced if reduced is not None else "",
                          "sign_flip_relative_to_full":bool(reduced*mean<0) if reduced is not None and mean is not None else False,
                          "original_pairs_reoptimized":False})
    if len(output)!=54 or len(loo)!=sum(v[1] for v in EXPECTED.values())*6*3:
        raise AssertionError("episode scenario coverage incomplete")
    return output,loo

def write(path,rows):
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for x in ("events","pairs","summary","out"):p.add_argument("--"+x,required=True)
    p.add_argument("--repetitions",type=int,default=3000)
    a=p.parse_args();out=Path(a.out)
    if out.exists():p.error("refuse overwrite")
    table,loo=study(read(a.events),read(a.pairs),read(a.summary),a.repetitions)
    out.mkdir(parents=True)
    write(out/"local_episode_equal_cluster_bootstrap_54cells.csv",table)
    write(out/"local_episode_leave_one_out_fixed_matches.csv",loo)
    (out/"scientific_admission.json").write_text(json.dumps({
      "status":"EXPLORATORY_LOCAL_EPISODE_BOOTSTRAP_CONDITIONAL_ON_FIXED_HISTORICAL_MATCHES",
      "source_event_csv_sha256":hashlib.sha256(Path(a.events).read_bytes()).hexdigest(),
      "source_pair_csv_sha256":hashlib.sha256(Path(a.pairs).read_bytes()).hexdigest(),
      "source_summary_csv_sha256":hashlib.sha256(Path(a.summary).read_bytes()).hexdigest(),
      "resampling_unit":"2024 source-local persistent high-load episode",
      "fixed_historical_control_matching":True,
      "matching_selection_uncertainty_included":False,
      "significance_or_causal_claim_permitted":False,"historical_BA_geographies_approved":False,
      "first_issued_EIA_DF_verified":False
    },indent=2,sort_keys=True)+"\n")
    print("BOOTSTRAP scenarios",len(table),"LOO scenarios",len(loo),
       "withheld",sum(x["interval_status"].startswith("WITHHELD") for x in table))
if __name__=="__main__":main()
