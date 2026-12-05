#!/usr/bin/env python3
"""Same BA/calendar-label overlap of *different* original UTC vs BA-local E2 events.

This compares source-verified 2024 BA-date LABELS only, not identical physical
24-hour windows or the same actual high-load episode. Never infer a pure time-
boundary effect or claim causal attribution. Original cohorts remain frozen.
"""
import argparse,csv,hashlib,json,math,statistics
from collections import Counter
from pathlib import Path

EXPECTED_UTC={"CISO":17,"AZPS":16,"BPAT":18}
EXPECTED_LOCAL={"CISO":17,"AZPS":13,"BPAT":18}
EXPECTED_UTC_EP={"CISO":5,"AZPS":5,"BPAT":4}
EXPECTED_LOCAL_EP={"CISO":5,"AZPS":4,"BPAT":4}

def read(path,required):
    with Path(path).open(newline="",encoding="utf-8-sig") as stream:
        reader=csv.DictReader(stream)
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError("missing source event roster columns")
        return list(reader)

def cohort(rows,mode):
    if mode=="utc": date_key,peak_key,ape_key,expected,episodes=(
        "date_utc","peak_mw","ape_pct",EXPECTED_UTC,EXPECTED_UTC_EP)
    else: date_key,peak_key,ape_key,expected,episodes=(
        "local_date","actual_peak_mw","archived_peak_APE_pct",EXPECTED_LOCAL,EXPECTED_LOCAL_EP)
    out={}
    for row in rows:
        ba=row["ba"];date=row[date_key];ep=row["episode_id"]
        if ba not in expected or not date.startswith("2024-") or not ep:
            raise ValueError("unverified source event year/BA/episode")
        key=(ba,date)
        if key in out:raise ValueError("duplicate original source event BA-day")
        peak=float(row[peak_key]);ape=float(row[ape_key])
        if not (math.isfinite(peak) and peak>0 and math.isfinite(ape) and ape>=0):
            raise ValueError("nonfinite archived source load/APE")
        out[key]={"peak_mw":peak,"APE_pct":ape,"episode":ep}
    count=Counter(k[0] for k in out)
    if dict(count)!=expected or {
        ba:len({v["episode"] for (b,_),v in out.items() if b==ba})
        for ba in expected
    }!=episodes:raise ValueError("frozen original event/episode counts changed")
    return out

def compare(utc,local):
    result=[];paired=[]
    for ba in EXPECTED_UTC:
        u={day:r for (b,day),r in utc.items() if b==ba}
        l={day:r for (b,day),r in local.items() if b==ba}
        common=sorted(set(u)&set(l));uon=sorted(set(u)-set(l));lon=sorted(set(l)-set(u))
        if len(common)+len(uon)!=EXPECTED_UTC[ba] or len(common)+len(lon)!=EXPECTED_LOCAL[ba]:
            raise AssertionError("source roster conservation")
        for date in common:
            paired.append({"ba":ba,"same_calendar_label":date,
                "utc_peak_mw":u[date]["peak_mw"],
                "local_peak_mw":l[date]["peak_mw"],
                "local_minus_utc_peak_mw":l[date]["peak_mw"]-u[date]["peak_mw"],
                "utc_archived_peak_APE_pct":u[date]["APE_pct"],
                "local_archived_peak_APE_pct":l[date]["APE_pct"],
                "local_minus_utc_archived_APE_pp":l[date]["APE_pct"]-u[date]["APE_pct"],
                "utc_episode_id":u[date]["episode"],
                "local_episode_id":l[date]["episode"],
                "same_physical_daily_interval":False})
        diffs=[l[d]["APE_pct"]-u[d]["APE_pct"] for d in common]
        result.append({"ba":ba,"utc_event_BA_days":len(u),"local_event_BA_days":len(l),
            "same_BA_calendar_date_labels_in_both":len(common),
            "utc_only_event_date_labels":len(uon),
            "local_only_event_date_labels":len(lon),
            "jaccard_date_label_overlap":len(common)/len(set(u)|set(l)),
            "mean_local_minus_utc_archived_APE_pp_same_label":statistics.mean(diffs) if diffs else "",
            "median_local_minus_utc_archived_APE_pp_same_label":statistics.median(diffs) if diffs else "",
            "comparison_same_physical_day":False})
    return result,paired

def write(path,rows,columns=None):
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=columns or list(rows[0]))
        w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("utc-events","local-events","out"):p.add_argument("--"+arg,required=True)
    a=p.parse_args();out=Path(a.out)
    if out.exists():p.error("refuse overwrite")
    utc=cohort(read(a.utc_events,("ba","date_utc","episode_id","peak_mw","ape_pct")),"utc")
    local=cohort(read(a.local_events,("ba","local_date","episode_id","actual_peak_mw","archived_peak_APE_pct")),"local")
    groups,paired=compare(utc,local)
    out.mkdir(parents=True)
    write(out/"UTC_vs_local_frozen_event_date_label_overlap.csv",groups)
    write(out/"common_BA_calendar_label_archived_APE_comparison.csv",paired,[
        "ba","same_calendar_label","utc_peak_mw","local_peak_mw","local_minus_utc_peak_mw",
        "utc_archived_peak_APE_pct","local_archived_peak_APE_pct",
        "local_minus_utc_archived_APE_pp","utc_episode_id","local_episode_id",
        "same_physical_daily_interval"])
    (out/"scientific_admission.json").write_text(json.dumps({
        "status":"SOURCE_VERIFIED_DIFFERENT_DATE_INTERVALS_COMMON_CALENDAR_LABELS_ONLY",
        "utc_original_event_BA_days":51,"utc_original_episodes":14,
        "BA_local_event_BA_days":48,"BA_local_episodes":13,
        "common_label_count":len(paired),
        "same_label_means_same_daily_physical_interval":False,
        "identical_event_episode_asserted":False,
        "cohort_changing_and_daily_time_aggregation_separated_causally":False,
        "first_issued_DF_verified":False,
        "official_historical_BA_timezone_independently_verified":False,
        "source_file_SHA256":{
           "original_UTC":hashlib.sha256(Path(a.utc_events).read_bytes()).hexdigest(),
           "original_local":hashlib.sha256(Path(a.local_events).read_bytes()).hexdigest()},
        "interpretation":"BA/calendar-date label overlap; different UTC and local hour windows; not a same-instant event comparison or causal estimate."
    },indent=2,sort_keys=True)+"\n")
    print(json.dumps({"common_BA_date_labels":len(paired),"BA_summary":groups},indent=2))
if __name__=="__main__":main()
