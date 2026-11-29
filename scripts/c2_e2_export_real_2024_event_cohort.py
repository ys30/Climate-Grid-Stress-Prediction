#!/usr/bin/env python3
"""Source-locked 2024 E2 original event roster reconstruction (not weather modeling).

CISO uses its archived 2024 observed-D P95 persistent episode registry;
AZPS and BPAT use the original 2024 EIA API daily D series, never synthetic
days or interpolated peaks. Every archive must match the known SHA.
"""
import argparse,csv,hashlib,io,json,math,zipfile
from collections import Counter
from datetime import date,timedelta
from pathlib import Path

SHA={
"ciso":"bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b",
"others":"e38e2a0ea98b30f7f4da755d13b8ffb4b5dc8754bad71e7197143457172bf0a5",
}
EXPECTED_DAYS={"CISO":17,"AZPS":16,"BPAT":18}
EXPECTED_EPISODES={"CISO":5,"AZPS":5,"BPAT":4}

def read_member(zip_path,tag,member):
    data=Path(zip_path).read_bytes()
    if hashlib.sha256(data).hexdigest()!=SHA[tag]:
        raise ValueError(f"{tag} pinned source ZIP SHA mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.testzip() is not None:raise ValueError("ZIP member CRC failed")
        content=z.read(member).decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(content)))

def daily_2024(rows,ba,actual_key,forecast_key,paired_key):
    found={}
    for r in rows:
        if r["ba"]!=ba:continue
        d=date.fromisoformat(r["date_utc"])
        if d.year!=2024 or d in found:raise ValueError(f"{ba} invalid or duplicate 2024 day")
        a=float(r[actual_key]);f=float(r[forecast_key])
        if not all(map(math.isfinite,(a,f))) or a<=0 or f<=0 or int(r[paired_key])!=24:
            raise ValueError(f"{ba} incomplete or invalid D/DF day")
        found[d]=(a,abs(f-a)/a*100)
    expected={date(2024,1,1)+timedelta(days=i) for i in range(366)}
    if set(found)!=expected:raise ValueError(f"{ba} not all 366 original complete 2024 days")
    return found

def episodes_from_daily(ba,days):
    ordered=sorted(days.values(),key=lambda r:r[0])
    threshold=ordered[math.ceil(.95*len(ordered))-1][0]
    high=sorted(d for d,(a,_) in days.items() if a>=threshold)
    chains=[];current=[]
    for d in high:
        if current and (d-current[-1]).days!=1:
            if len(current)>=2:chains.append(current)
            current=[]
        current.append(d)
    if len(current)>=2:chains.append(current)
    result=[]
    for index,days_in_episode in enumerate(chains,1):
        for d in days_in_episode:
            peak,ape=days[d]
            result.append(dict(ba=ba,date_utc=d.isoformat(),
                episode_id=f"{ba}_2024_observed_P95_{index:02d}",
                peak_mw=f"{peak:.6f}",ape_pct=f"{ape:.8f}"))
    return result,threshold

def export(ciso_zip,others_zip):
    ciso_events=read_member(ciso_zip,"ciso","events/observed_p95_episode_df_days.csv")
    ciso_df=read_member(ciso_zip,"ciso","score/eia930_df_daily.csv")
    others_df=read_member(others_zip,"others","daily/eia930_df_daily.csv")
    score={}
    for r in ciso_df:
        if r["ba"]!="CISO":continue
        day=date.fromisoformat(r["date_utc"])
        if day in score:raise ValueError("CISO duplicate operator D/DF day")
        if int(r["paired_hours"])==24:
            d=float(r["actual_daily_peak_mw"]);f=float(r["forecast_daily_peak_mw"])
            if d<=0 or not all(map(math.isfinite,(d,f))):raise ValueError("CISO invalid paired source")
            score[day]=(d,abs(f-d)/d*100)
    rows=[]
    for r in ciso_events:
        d=date.fromisoformat(r["date_utc"])
        if d not in score or r["matched_full_DF_day"]!="True" or r["revisions_within_tolerance"]!="True":
            raise ValueError("CISO original archived event does not have verified D/DF paired day")
        original=float(r["archived_actual_peak_mw"])
        revised,ape=score[d]
        if abs(original-revised)>1:raise ValueError("CISO source vintage D mismatch")
        rows.append(dict(ba="CISO",date_utc=d.isoformat(),episode_id="CISO_"+r["episode_id"],
                         peak_mw=f"{original:.6f}",ape_pct=f"{ape:.8f}"))
    thresholds={}
    for ba in ("AZPS","BPAT"):
        original=daily_2024(others_df,ba,"actual_daily_peak_mw","forecast_daily_peak_mw","paired_hours")
        events,threshold=episodes_from_daily(ba,original)
        rows.extend(events);thresholds[ba]=threshold
    if dict(Counter(r["ba"] for r in rows))!=EXPECTED_DAYS:
        raise ValueError(f"full frozen event-day cohort differs from published totals: {Counter(r['ba'] for r in rows)}")
    epis={ba:len({r["episode_id"] for r in rows if r["ba"]==ba}) for ba in EXPECTED_DAYS}
    if epis!=EXPECTED_EPISODES:
        raise ValueError(f"full frozen episode count differs from published totals: {epis}")
    keys=[(r["ba"],r["date_utc"]) for r in rows]
    if len(set(keys))!=len(rows):raise ValueError("duplicate event BA/date")
    return sorted(rows,key=lambda x:(x["ba"],x["date_utc"])),thresholds

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ciso-2024",required=True)
    p.add_argument("--other-2024",required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    if a.out.exists():p.error("destination exists")
    rows,thresholds=export(a.ciso_2024,a.other_2024)
    a.out.mkdir(parents=True)
    path=a.out/"frozen_events_2024.csv"
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["ba","date_utc","episode_id","peak_mw","ape_pct"])
        w.writeheader();w.writerows(rows)
    (a.out/"frozen_events_manifest.json").write_text(json.dumps({
        "original_zip_sha256":SHA,
        "events_csv_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
        "event_days":dict(Counter(r["ba"] for r in rows)),
        "original_episode_counts":EXPECTED_EPISODES,
        "original_2024_threshold_method":"observed-demand retrospective sample-internal P95, not 2023 frozen threshold",
        "AZPS_BPAT_nearest_rank_p95_mw":thresholds,
        "CISO_source":"archive's previously frozen observed-D event registry; strict paired original API D/DF",
        "operator_df_first_issue_vintage_verified":False,
        "geography_approved":False,
        "model_training_permitted":False,
    },indent=2)+"\n")
if __name__=="__main__":main()
