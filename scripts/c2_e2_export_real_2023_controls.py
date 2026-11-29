#!/usr/bin/env python3
"""Export source-verified 2023 historical D/DF controls, not forecasts.

All original ZIPs are immutable SHA-pinned. Strict 24 distinct UTC interval
start hours with positive D/DF and 0.5<=DF/D<=2. For each BA require the
original 2024 observed-D sample-internal P95 and strictly below that threshold.
No 2024 date is a historical control. Excluded records remain in source ZIPs.
"""
import argparse,csv,hashlib,io,json,math,zipfile
from collections import Counter,defaultdict
from datetime import date,datetime,timedelta
from pathlib import Path
from scripts.c2_eia930_day_ahead_benchmark import parse_hour
from scripts.c2_e2_export_real_2024_event_cohort import SHA as SHA24

SHA23="bbcb4f280ccbf9ff1ee59b8ede39ecf6d73ecb7bbde259cd3244a2a6bcbeaf03"
BAS=("CISO","AZPS","BPAT")

def zipped_csv(path,sha,member):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=sha:raise ValueError("original Actions ZIP SHA mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if z.testzip() is not None:raise ValueError("original source ZIP CRC mismatch")
        return list(csv.DictReader(io.StringIO(z.read(member).decode("utf-8-sig"))))

def p95(values):
    values=sorted(values)
    if len(values)!=366 or any(not math.isfinite(v) or v<=0 for v in values):
        raise ValueError("requires all 366 complete positive 2024 observed-D days")
    return values[math.ceil(.95*366)-1]

def thresholds(ciso_zip,other_zip):
    ciso=zipped_csv(ciso_zip,SHA24["ciso"],"archived_daily/daily_peak_2024.csv")
    other=zipped_csv(other_zip,SHA24["others"],"daily/eia930_df_daily.csv")
    result={}
    for ba,rows,val_key,hours_key in (
        ("CISO",ciso,"daily_peak_mw","hours"),
        ("AZPS",other,"actual_daily_peak_mw","paired_hours"),
        ("BPAT",other,"actual_daily_peak_mw","paired_hours")):
        daily={}
        for r in rows:
            if r["ba"]!=ba:continue
            d=date.fromisoformat(r["date_utc"])
            if d.year!=2024 or d in daily or int(r[hours_key])!=24:
                raise ValueError(f"{ba} invalid or incomplete original 2024 day")
            daily[d]=float(r[val_key])
        expected={date(2024,1,1)+timedelta(days=i) for i in range(366)}
        if set(daily)!=expected:raise ValueError(f"{ba} original full-year observed-D missing dates")
        result[ba]=p95(list(daily.values()))
    return result

def controls(zip2023,threshold):
    raw=zipped_csv(zip2023,SHA23,"source/eia930_D_DF_hourly.csv")
    scored=zipped_csv(zip2023,SHA23,"score/eia930_df_daily.csv")
    indexed={}
    for r in scored:
        if r["ba"] not in BAS:continue
        d=date.fromisoformat(r["date_utc"])
        if d.year!=2023 or (r["ba"],d) in indexed:
            raise ValueError("2023 score BA/date malformed or duplicated")
        indexed[(r["ba"],d)]=r
    hours=defaultdict(dict)
    for row in raw:
        ba=row["respondent"]
        if ba not in BAS:continue
        kind=row["type"]
        if kind not in ("D","DF"):raise ValueError("unexpected original measurement type")
        stamp=parse_hour(row["period"])-timedelta(hours=1)
        if stamp.year!=2023:continue
        key=(ba,stamp.date())
        slot=hours[key].setdefault(stamp.hour,{})
        if kind in slot:raise ValueError("duplicate original BA/type/hour")
        v=row["value"]
        slot[kind]=float(v) if v is not None and str(v).strip() else None
    output=[];waterfall=Counter()
    for (ba,d),by_hour in sorted(hours.items()):
        if len(by_hour)!=24 or any(set(by_hour.get(h,{}))!={"D","DF"} for h in range(24)):
            waterfall[(ba,"missing_hour")]+=1
            continue
        values=[by_hour[h] for h in range(24)]
        if any(not all(isinstance(v,(float,int)) and math.isfinite(v) and v>0 for v in hour.values())
               for hour in values):
            waterfall[(ba,"missing_or_nonpositive")]+=1
            continue
        actual=[hour["D"] for hour in values]
        forecast=[hour["DF"] for hour in values]
        original=indexed.get((ba,d))
        if not original or int(original["paired_hours"])!=24:
            raise ValueError(f"{ba} {d} positive raw 24h day missing from original E2 scorer")
        if abs(max(actual)-float(original["actual_daily_peak_mw"]))>1e-5:
            raise ValueError("original D daily peak does not reproduce")
        if abs(max(forecast)-float(original["forecast_daily_peak_mw"]))>1e-5:
            raise ValueError("original DF daily peak does not reproduce")
        if any(not (0.5<=f/a<=2.0) for a,f in zip(actual,forecast)):
            waterfall[(ba,"gross_ratio_outside_0.5_2")]+=1
            continue
        if max(actual)>=threshold[ba]:
            waterfall[(ba,"not_below_2024_P95")]+=1
            continue
        output.append({"ba":ba,"date_utc":d.isoformat(),
                       "peak_mw":f"{max(actual):.6f}",
                       "ape_pct":f"{abs(max(forecast)-max(actual))/max(actual)*100:.8f}"})
        waterfall[(ba,"qualified_control")]+=1
    if any(not any(r["ba"]==ba for r in output) for ba in BAS):
        raise ValueError("missing eligible original 2023 historical controls")
    return output,{ba:{key:waterfall[(ba,key)] for key in
         ("qualified_control","missing_hour","missing_or_nonpositive",
          "gross_ratio_outside_0.5_2","not_below_2024_P95")} for ba in BAS}

def run(e23,c24,o24,out):
    if out.exists():raise ValueError("refuse overwrite")
    th=thresholds(c24,o24)
    data,waterfall=controls(e23,th)
    out.mkdir(parents=True)
    csv_path=out/"qualified_2023_historical_controls.csv"
    with csv_path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["ba","date_utc","peak_mw","ape_pct"])
        w.writeheader();w.writerows(data)
    (out/"2023_historical_control_manifest.json").write_text(json.dumps({
        "original_zip_sha256":{"2023":SHA23,"CISO_2024":SHA24["ciso"],"others_2024":SHA24["others"]},
        "2024_descriptive_p95_mw":th,"source_quality_waterfall":waterfall,
        "qualified_2023_controls":dict(Counter(r["ba"] for r in data)),
        "controls_sha256":hashlib.sha256(csv_path.read_bytes()).hexdigest(),
        "ratio_quality_sensitivity":"all 24 hours satisfy 0.5<=DF/D<=2; exclude entire day otherwise",
        "2023_only":True,"historical_weather_geography_approved":False,
        "operator_df_original_first_issue_vintage_verified":False,
        "model_training_permitted":False,
    },indent=2)+"\n")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-2023",required=True)
    p.add_argument("--ciso-2024",required=True)
    p.add_argument("--other-2024",required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    run(a.source_2023,a.ciso_2024,a.other_2024,a.out)
if __name__=="__main__":main()
