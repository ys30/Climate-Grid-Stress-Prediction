#!/usr/bin/env python3
"""Freeze BA-specific P95 on 2023 observed D, evaluate 2024 events with reported DF.

Fail closed per BA if 2023 or 2024 observed D has even one incomplete UTC day.
2023 DF is never used for threshold fitting. 2024 reported DF never defines
event dates. All source measurements retain EIA UTC hour-ending convention.
"""
import argparse,calendar,csv,datetime as dt,hashlib,json,math
from collections import defaultdict
from pathlib import Path
BAS=("CISO","SRP","AZPS","BPAT")

def read_hourly(path,year):
    by=defaultdict(lambda:defaultdict(dict));seen=set()
    sha=hashlib.sha256(Path(path).read_bytes()).hexdigest()
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        r=csv.DictReader(f)
        if {"period","respondent","type","value"}-set(r.fieldnames or []):
            raise ValueError("EIA hourly source schema mismatch")
        for x in r:
            ba,kind=x["respondent"],x["type"]
            if ba not in BAS or kind not in ("D","DF"):raise ValueError("unexpected BA/type")
            start=dt.datetime.strptime(x["period"],"%Y-%m-%dT%H")-dt.timedelta(hours=1)
            if start.year!=year:raise ValueError("out-of-year UTC hour")
            key=(ba,start,kind)
            if key in seen:raise ValueError("duplicate source key")
            seen.add(key)
            if not x["value"] or not x["value"].strip():continue
            val=float(x["value"])
            if not math.isfinite(val) or val<0:raise ValueError("invalid MW")
            by[ba][start][kind]=val
    return by,sha

def actual_daily(records,year):
    n=366 if calendar.isleap(year) else 365
    days=[dt.date(year,1,1)+dt.timedelta(days=i) for i in range(n)]
    hourly=defaultdict(dict)
    for hour,r in records.items():
        if r.get("D",0)>0:hourly[hour.date()][hour.hour]=r["D"]
    valid={day:max(hourly[day].values()) for day in days
           if set(hourly[day])==set(range(24))}
    return valid,[day.isoformat() for day in days if day not in valid]

def analyze(source_2023,source_2024,bas=BAS):
    train,h23=read_hourly(source_2023,2023);evaluate,h24=read_hourly(source_2024,2024)
    summary=[];episodes=[];event_days=[]
    for ba in bas:
        d23,bad23=actual_daily(train.get(ba,{}),2023)
        d24,bad24=actual_daily(evaluate.get(ba,{}),2024)
        base={"ba":ba,"complete_2023_D_days":len(d23),"complete_2024_D_days":len(d24),
              "incomplete_2023_D_dates":";".join(bad23),"incomplete_2024_D_dates":";".join(bad24)}
        if bad23 or bad24:
            summary.append({**base,"status":"REJECT_INCOMPLETE_OBSERVED_D","frozen_2023_p95_mw":"",
                            "persistent_2024_episodes":"","event_days":"","matched_df_days":"","event_mae_mw":""})
            continue
        vals=sorted(d23.values())
        p95=vals[math.ceil(.95*len(vals))-1]
        exceed=sorted(x for x,v in d24.items() if v>=p95)
        runs=[];one=[]
        for day in exceed:
            if one and (day-one[-1]).days>1:
                if len(one)>=2:runs.append(one)
                one=[]
            one.append(day)
        if len(one)>=2:runs.append(one)
        matched=[]
        for i,days in enumerate(runs,1):
            episode_id=f"{ba}_2024_P95trained2023_{i:02d}"
            complete=0
            for day in days:
                hours=[evaluate[ba].get(dt.datetime.combine(day,dt.time(h)),{})
                       for h in range(24)]
                paired=all(r.get("D",0)>0 and r.get("DF",0)>0 for r in hours)
                err=(max(r["DF"] for r in hours)-d24[day]) if paired else None
                if paired:
                    complete+=1;matched.append(err)
                event_days.append({"ba":ba,"episode_id":episode_id,"date_utc":day.isoformat(),
                                   "observed_peak_mw":d24[day],"frozen_p95_mw":p95,
                                   "paired_24h":paired,"daily_max_error_mw":err})
            episodes.append({"ba":ba,"episode_id":episode_id,"start_utc":days[0].isoformat(),
                             "end_utc":days[-1].isoformat(),"duration_days":len(days),
                             "admissible_df_days":complete,"complete_episode":complete==len(days)})
        summary.append({**base,"status":"ADMITTED_FULL_OBSERVED_D","frozen_2023_p95_mw":p95,
                        "persistent_2024_episodes":len(runs),
                        "event_days":sum(map(len,runs)),"matched_df_days":len(matched),
                        "event_mae_mw":sum(abs(x) for x in matched)/len(matched) if matched else ""})
    return {"source_sha256":{"2023":h23,"2024":h24},"summary":summary,"episodes":episodes,"event_days":event_days,
            "scientific_limit":"One training year is a pilot, not final climate-normal threshold; no weather cause or confirmed DF issue-time vintage."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("official_2023_hourly_csv",type=Path)
    p.add_argument("official_2024_hourly_csv",type=Path)
    p.add_argument("output_dir",type=Path)
    a=p.parse_args()
    if a.output_dir.exists():p.error("output folder exists")
    result=analyze(a.official_2023_hourly_csv,a.official_2024_hourly_csv)
    a.output_dir.mkdir(parents=True)
    for key,file in (("summary","summary.csv"),("episodes","episodes.csv"),
                     ("event_days","event_days.csv")):
        rows=result[key]
        if rows:
            with (a.output_dir/file).open("w",newline="") as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (a.output_dir/"provenance.json").write_text(
        json.dumps({"source_sha256":result["source_sha256"],"scientific_limit":result["scientific_limit"]},indent=2)+"\n")
    print(json.dumps(result["summary"],indent=2))
if __name__=="__main__":main()
