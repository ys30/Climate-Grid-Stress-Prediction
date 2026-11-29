#!/usr/bin/env python3
"""Cross-check reported EIA DF on independently archived real 2024 CISO event dates.

Episode membership is read from a separately published observed-D event archive,
never inferred from the DF-scored subset. This is a retrospective, in-year P95
descriptive comparison, NOT an out-of-time event forecast.
"""
import argparse
import calendar
import csv
import datetime as dt
import json
import math
from pathlib import Path

def load(path, required):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError(f"missing columns {sorted(set(required)-set(reader.fieldnames or []))}")
        return list(reader)

def evaluate(archived_daily_csv, df_daily_csv, *, threshold_mw=41418.0,
             actual_tolerance_mw=1.0, ba="CISO", year=2024):
    if not math.isfinite(threshold_mw) or threshold_mw<=0:
        raise ValueError("invalid externally frozen descriptive threshold")
    if not math.isfinite(actual_tolerance_mw) or actual_tolerance_mw<0:
        raise ValueError("invalid observed revision tolerance")
    observed=load(archived_daily_csv,("ba","date_utc","daily_peak_mw","hours"))
    operator=load(df_daily_csv,("ba","date_utc","paired_hours",
                              "actual_daily_peak_mw","forecast_daily_peak_mw",
                              "signed_peak_error_mw","signed_actual_peak_hour_error_mw"))
    obs={}
    for r in observed:
        if r["ba"]!=ba:continue
        date=dt.date.fromisoformat(r["date_utc"])
        if date.year!=year:continue
        if date in obs:raise ValueError("duplicate archived D date")
        if int(r["hours"])!=24:raise ValueError("archived observation is not a complete UTC day")
        value=float(r["daily_peak_mw"])
        if not math.isfinite(value) or value<0:raise ValueError("invalid archived observed peak")
        obs[date]=value
    expected_days=366 if calendar.isleap(year) else 365
    expected_dates={dt.date(year,1,1)+dt.timedelta(days=i) for i in range(expected_days)}
    if set(obs)!=expected_dates:
        missing=sorted(expected_dates-set(obs))
        extra=sorted(set(obs)-expected_dates)
        raise ValueError(f"requires a full independently archived observed-D year: "
                         f"expected {expected_days} UTC dates; missing {len(missing)}, "
                         f"unexpected {len(extra)}")
    scored={}
    for r in operator:
        if r["ba"]!=ba:continue
        date=dt.date.fromisoformat(r["date_utc"])
        if date.year!=year:continue
        if date in scored:raise ValueError("duplicate EIA D/DF date")
        if int(r["paired_hours"])!=24:raise ValueError("incomplete scored D/DF day")
        vals=[float(r[k]) for k in ("actual_daily_peak_mw","forecast_daily_peak_mw",
                                    "signed_peak_error_mw","signed_actual_peak_hour_error_mw")]
        if not all(math.isfinite(v) for v in vals):raise ValueError("nonfinite operator metric")
        if abs(vals[1]-vals[0]-vals[2])>1e-5:raise ValueError("operator peak identity fails")
        scored[date]=vals
    days=sorted(date for date,value in obs.items() if value>=threshold_mw)
    episodes=[];part=[]
    for date in days:
        if part and (date-part[-1]).days>1:
            if len(part)>=2:episodes.append(part)
            part=[]
        part.append(date)
    if len(part)>=2:episodes.append(part)
    events=[]
    for i,ep in enumerate(episodes,1):
        for date in ep:
            record={"episode_id":f"{year}_obsP95_{i:02d}",
                    "duration_days":len(ep),"date_utc":date.isoformat(),
                    "archived_actual_peak_mw":obs[date],
                    "matched_full_DF_day":date in scored,
                    "revised_actual_peak_mw":None,
                    "observed_revision_delta_mw":None,
                    "operator_daily_peak_signed_error_mw":None,
                    "operator_at_actual_peak_hour_signed_error_mw":None,
                    "revisions_within_tolerance":None}
            if date in scored:
                actual,forecast,signed,max_hour_signed=scored[date]
                delta=actual-obs[date]
                record.update(revised_actual_peak_mw=actual,
                              observed_revision_delta_mw=delta,
                              revisions_within_tolerance=abs(delta)<=actual_tolerance_mw,
                              operator_daily_peak_signed_error_mw=signed,
                              operator_at_actual_peak_hour_signed_error_mw=max_hour_signed)
            events.append(record)
    episode_coverage=[]
    for episode in episodes:
        ep_dates={day.isoformat() for day in episode}
        ep_rows=[r for r in events if r["date_utc"] in ep_dates]
        admissible=sum(r["matched_full_DF_day"] and r["revisions_within_tolerance"] for r in ep_rows)
        episode_coverage.append({
            "episode_id":ep_rows[0]["episode_id"],
            "start_date_utc":episode[0].isoformat(),
            "end_date_utc":episode[-1].isoformat(),
            "frozen_duration_days":len(episode),
            "paired_days":sum(r["matched_full_DF_day"] for r in ep_rows),
            "source_revision_mismatch_days":sum(r["matched_full_DF_day"] and
                                                not r["revisions_within_tolerance"] for r in ep_rows),
            "admissible_days":admissible,
            "complete_event_coverage":admissible==len(episode)})
    def summary(rows):
        valid=[r for r in rows if r["matched_full_DF_day"] and r["revisions_within_tolerance"]]
        def metrics(key):
            values=[x[key] for x in valid]
            return {"n":len(values),
                    "mean_signed_mw":sum(values)/len(values) if values else None,
                    "mae_mw":sum(abs(v) for v in values)/len(values) if values else None,
                    "underforecast_fraction":sum(v<0 for v in values)/len(values) if values else None}
        return {"event_days":len(rows),
                "paired_days":sum(r["matched_full_DF_day"] for r in rows),
                "source_revision_mismatch_days":sum(r["matched_full_DF_day"] and not r["revisions_within_tolerance"] for r in rows),
                "admissible_days":len(valid),
                "daily_max_difference":metrics("operator_daily_peak_signed_error_mw"),
                "actual_peak_hour_difference":metrics("operator_at_actual_peak_hour_signed_error_mw")}
    return {"ba":ba,"year":year,"threshold_mw":threshold_mw,
            "threshold_status":"2024 full-year observed-D in-sample descriptive P95 (NOT training-year frozen threshold)",
            "source_tolerance_mw":actual_tolerance_mw,
            "archived_complete_days":len(obs),
            "persistent_episodes":len(episodes),"all_events":summary(events),
            "episode_coverage":episode_coverage,
            "complete_episodes":sum(ep["complete_event_coverage"] for ep in episode_coverage),
            "partially_covered_episodes":sum(0<ep["admissible_days"]<ep["frozen_duration_days"]
                                              for ep in episode_coverage),
            "uncovered_episodes":sum(ep["admissible_days"]==0 for ep in episode_coverage),
            "by_duration":{bucket:summary([r for r in events if
                         ("2-3d" if r["duration_days"]<=3 else "4-7d" if r["duration_days"]<=7 else "8+d")==bucket])
                         for bucket in ("2-3d","4-7d","8+d")},
            "date_records":events,
            "caution":"Reported EIA DF, not independently certified issue-time vintage. Descriptive event days selected from actual D; missing/revised days excluded from scored denominators."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archived_real_d_daily",type=Path)
    p.add_argument("new_eia_df_daily",type=Path)
    p.add_argument("output_dir",type=Path)
    p.add_argument("--threshold-mw",type=float,default=41418.0)
    p.add_argument("--actual-tolerance-mw",type=float,default=1.0)
    p.add_argument("--min-admissible-event-days",type=int,default=0)
    p.add_argument("--min-complete-episodes",type=int,default=0)
    a=p.parse_args()
    if a.output_dir.exists():p.error("output directory exists")
    if a.min_admissible_event_days<0 or a.min_complete_episodes<0:
        p.error("minimum event coverage requirements cannot be negative")
    r=evaluate(a.archived_real_d_daily,a.new_eia_df_daily,
               threshold_mw=a.threshold_mw,actual_tolerance_mw=a.actual_tolerance_mw)
    r["event_admission"]={
        "minimum_admissible_event_days":a.min_admissible_event_days,
        "minimum_complete_episodes":a.min_complete_episodes,
        "admitted":r["all_events"]["admissible_days"]>=a.min_admissible_event_days and
                   r["complete_episodes"]>=a.min_complete_episodes}
    a.output_dir.mkdir(parents=True)
    (a.output_dir/"observed_p95_episode_df_summary.json").write_text(
        json.dumps({k:v for k,v in r.items() if k!="date_records"},indent=2)+"\n")
    fields=list(r["date_records"][0]) if r["date_records"] else []
    with (a.output_dir/"observed_p95_episode_df_days.csv").open("w",newline="") as f:
        if fields:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(r["date_records"])
    print(json.dumps({k:v for k,v in r.items() if k!="date_records"},indent=2))
    if not r["event_admission"]["admitted"]:
        raise SystemExit("Insufficient complete, source-consistent extreme event coverage; evidence saved")
if __name__=="__main__":
    main()
