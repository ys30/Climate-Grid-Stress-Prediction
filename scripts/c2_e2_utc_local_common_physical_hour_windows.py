#!/usr/bin/env python3
"""Exact physical UTC interval intersection of original EIA-930 2024 common BA/date labels.

This reconciles the actual EIA-930 hour-ending D/DF records: each window is
built from interval midpoint [UTC hour end -30 min]. Same BA+date label
does not imply same physical 24-h source window; overlapping source hours
are compared *identically*, with a unique source timestamp. No invented hours,
no causal/forecast-issuance claim, no altered P95 event cohort.
"""
import argparse,csv,datetime as dt,hashlib,json,math,statistics
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo
from scripts.c2_e2_real_2024_reporting_day_sensitivity import ZONES,original_hours
from scripts.c2_e2_utc_local_event_label_overlap import cohort,read,compare

UTC=dt.timezone.utc

def reconstruct(records,labels):
    """Only original complete positive D and DF hourly intervals qualify."""
    by_ba=defaultdict(dict)
    for (ba,end),pair in records.items():
        if ba in ZONES:
            by_ba[ba][end-dt.timedelta(minutes=30)]=pair
    summary=[];hourly=[]
    for ba,day in sorted(labels):
        date=dt.date.fromisoformat(day)
        if ba not in ZONES:raise ValueError("unexpected BA in original common-label intersection")
        utc_start=dt.datetime.combine(date,dt.time(),tzinfo=UTC)
        local_start=dt.datetime.combine(date,dt.time(),tzinfo=ZoneInfo(ZONES[ba])).astimezone(UTC)
        local_end=dt.datetime.combine(date+dt.timedelta(days=1),dt.time(),tzinfo=ZoneInfo(ZONES[ba])).astimezone(UTC)
        def iter_hours(start,end):
            t=start
            while t<end:
                yield t
                t+=dt.timedelta(hours=1)
        U=list(iter_hours(utc_start+dt.timedelta(minutes=30),utc_start+dt.timedelta(days=1,minutes=30)))
        L=list(iter_hours(local_start+dt.timedelta(minutes=30),local_end+dt.timedelta(minutes=30)))
        if len(U)!=24 or len(L) not in (23,24,25):raise ValueError("unexpected UTC/local physical window")
        both=sorted(set(U)&set(L));uonly=sorted(set(U)-set(L));lonly=sorted(set(L)-set(U))
        if len(set(U)|set(L))!=len(both)+len(uonly)+len(lonly):raise AssertionError("hour-set accounting")
        src=by_ba[ba]
        def qualify(times):
            values=[]
            for ts in times:
                pair=src.get(ts)
                if pair is None or not all(pair.get(k) is not None and math.isfinite(pair[k]) and pair[k]>0 for k in ("D","DF")):
                    raise ValueError(f"incomplete authentic EIA D/DF BA={ba} UTC={ts.isoformat()}")
                values.append((ts,pair))
            return values
        uc=qualify(U);lc=qualify(L);bc=qualify(both)
        def stats(vals):
            demand_peak=max(float(v["D"]) for _,v in vals)
            forecast_peak=max(float(v["DF"]) for _,v in vals)
            return (demand_peak,forecast_peak,100*abs(forecast_peak-demand_peak)/demand_peak)
        pu,pfu,au=stats(uc);pl,pfl,al=stats(lc);pb,pfb,ab=stats(bc)
        utc_peak_instants={ts.isoformat() for ts,rec in uc if rec["D"]==pu}
        local_peak_instants={ts.isoformat() for ts,rec in lc if rec["D"]==pl}
        disjoint=len(utc_peak_instants&local_peak_instants)==0
        summary.append({"ba":ba,"same_BA_calendar_date_label":day,
            "UTC_source_interval_hours":len(U),"local_source_interval_hours":len(L),
            "physically_identical_source_hour_intersection":len(both),
            "UTC_only_hours":len(uonly),"local_only_hours":len(lonly),
            "overlapping_hour_fraction_of_UTC":len(both)/24,
            "overlapping_hour_fraction_of_local":len(both)/len(L),
            "UTC_peak_MW":pu,"local_peak_MW":pl,"intersection_peak_MW":pb,
            "UTC_archived_peak_APE_pct":au,"local_archived_peak_APE_pct":al,
            "intersection_archived_peak_APE_pct":ab,
            "local_minus_UTC_peak_MW":pl-pu,
            "local_minus_UTC_archived_APE_pp":al-au,
            "different_observed_peak_timestamp_sets":disjoint,
            "same_physical_24h_window":False,
            "same_physical_hour_intersection_is_identical_measurements":True})
        for label,dates in (("intersection",both),("utc_only",uonly),("local_only",lonly)):
            for stamp in dates:
                pair=src[stamp]
                hourly.append({"ba":ba,"date_label":day,"hour_partition":label,
                    "source_UTC_interval_midpoint":stamp.isoformat(),
                    "original_source_D_MW":pair["D"],"original_source_DF_MW":pair["DF"]})
    return summary,hourly

def write(path,data):
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)

def run(ciso,other,utc_events,local_events,out):
    u=cohort(read(utc_events,("ba","date_utc","episode_id","peak_mw","ape_pct")),"utc")
    l=cohort(read(local_events,("ba","local_date","episode_id","actual_peak_mw","archived_peak_APE_pct")),"local")
    base,overlap=compare(u,l)
    if len(overlap)!=39:raise ValueError("original common-label roster changed; do not silently alter this diagnostic")
    records=original_hours(ciso,other)
    bydate,hours=reconstruct(records,{(r["ba"],r["same_calendar_label"]) for r in overlap})
    # The hour-ending original D/DF source must reproduce *both* original
    # independently extracted date-label APE/peak records, not just source cardinality.
    seen={(r["ba"],r["same_BA_calendar_date_label"]):r for r in bydate}
    for r in overlap:
        original=seen[(r["ba"],r["same_calendar_label"])]
        for mode,field in (("utc","UTC"),("local","local")):
            expected_peak=float(r[f"{mode}_peak_mw"])
            expected_ape=float(r[f"{mode}_archived_peak_APE_pct"])
            if abs(original[f"{field}_peak_MW"]-expected_peak)>1e-6 or abs(original[f"{field}_archived_peak_APE_pct"]-expected_ape)>1e-7:
                raise ValueError(f"source interval peak/APE does not reproduce frozen original event {r['ba']} {r['same_calendar_label']} {mode}")
    if len(bydate)!=39:raise AssertionError("original frozen common roster not conserved")
    result=[]
    for ba in ZONES:
        cohort_rows=[r for r in bydate if r["ba"]==ba]
        if not cohort_rows:raise ValueError("BA original common dates missing")
        result.append({"ba":ba,"original_common_date_labels":len(cohort_rows),
             "mean_physical_hour_overlap_count":statistics.mean(r["physically_identical_source_hour_intersection"] for r in cohort_rows),
             "min_physical_hour_overlap_count":min(r["physically_identical_source_hour_intersection"] for r in cohort_rows),
             "max_physical_hour_overlap_count":max(r["physically_identical_source_hour_intersection"] for r in cohort_rows),
             "peak_MW_changes_under_different_source_hour_window":sum(abs(r["local_minus_UTC_peak_MW"])>1e-7 for r in cohort_rows),
             "different_peak_source_hour_sets":sum(r["different_observed_peak_timestamp_sets"] for r in cohort_rows),
             "mean_local_minus_UTC_archived_APE_pp":statistics.mean(r["local_minus_UTC_archived_APE_pp"] for r in cohort_rows),
             "same_date_means_same_24_hour_window":False})
    dest=Path(out)
    if dest.exists():raise ValueError("refuse overwrite original analysis")
    dest.mkdir(parents=True)
    write(dest/"UTC_local_common_39_events_original_hourly_window_intersection.csv",bydate)
    write(dest/"UTC_local_common_events_source_hour_partitions.csv",hours)
    write(dest/"UTC_local_common_hour_overlap_BA_summary.csv",result)
    (dest/"scientific_admission.json").write_text(json.dumps({
        "status":"REAL_ORIGINAL_EIA930_IDENTICAL_SOURCE_HOUR_WINDOW_INTERSECTION_SENSITIVITY",
        "original_UTC_event_days":51,"original_local_event_days":48,
        "same_BA_date_label_events":len(bydate),
        "physical_daily_intervals_identical":False,
        "all_hourly_D_DF_source_values_from_original_archives":True,
        "cohort_original_event_peak_and_APE_reproduced":True,
        "forecast_issuance_vintage_original_verified":False,
        "BA_timezones_official_historical_verified":False,
        "causal_attribution_permitted":False,
        "source_sha256":{name:hashlib.sha256(Path(path).read_bytes()).hexdigest()
        for name,path in (("original_CISO_D_DF",ciso),("original_other_D_DF",other),
          ("original_UTC_roster",utc_events),("original_local_roster",local_events))}
    },indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,indent=2))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for x in ("ciso","other","utc-events","local-events","out"):p.add_argument("--"+x,required=True)
    a=p.parse_args()
    run(a.ciso,a.other,a.utc_events,a.local_events,a.out)
if __name__=="__main__":main()
