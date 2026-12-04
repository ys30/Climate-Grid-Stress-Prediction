#!/usr/bin/env python3
"""C2 E2 fail-closed hourly ERA5 A/B/C -> BA-local day aggregator.

Input genuine, SHA-manifest-verified hourly source CSVs, columns:
spatial_proxy,ba,timestamp_utc_start,weighted_temperature_c
The observed source bytes must be prevalidated by the caller. This module
rejects missing/duplicated hour/proxy, incorrect BA reporting-day mapping,
and mismatched plan cohort. No interpolation, no reuse of UTC daily means.
"""
import argparse,csv,datetime as dt,hashlib,json,math
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo
from scripts.c2_e2_local_day_era5_hourly_acquisition_plan import utc_hours
from scripts.c2_e2_real_2024_reporting_day_sensitivity import ZONES

BAS=tuple(ZONES);PROXIES=("A","B","C")
def load_plan(path):
    raw=json.loads(Path(path).read_text(encoding="utf-8"))
    if raw.get("status")!="LOCAL_E2_ERA5_ABC_ORIGINAL_HOURLY_ACQUISITION_PLAN_ONLY":
        raise ValueError("wrong local-day plan status")
    if raw.get("source_local_event_BA_days")!=48 or raw.get("source_local_control_BA_days")!=1039:
        raise ValueError("cohort size differs from source-verified design")
    if raw.get("required_spatial_proxies")!=list(PROXIES):
        raise ValueError("spatial proxies changed")
    if raw.get("historical_BA_geography_approved") is not False:
        raise ValueError("candidate masks mistakenly approved")
    return raw

def load_windows(path,plan):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        r=csv.DictReader(f)
        needed={"ba","local_date","role","expected_hour_count","utc_first_interval_start","utc_last_interval_start"}
        if not needed.issubset(r.fieldnames or []):raise ValueError("missing original plan window columns")
        rows=list(r)
    if len(rows)!=plan["source_local_event_BA_days"]+plan["source_local_control_BA_days"]:
        raise ValueError("plan-day row count mismatch")
    seen=set();demand={}
    for row in rows:
        ba=row["ba"]
        if ba not in BAS or row["role"] not in ("event","preweather_control"):
            raise ValueError("unrecognized original request")
        day=dt.date.fromisoformat(row["local_date"])
        if row["role"]=="event" and day.year!=2024 or row["role"]=="preweather_control" and day.year!=2023:
            raise ValueError("wrong source date for role")
        key=(row["role"],ba,day)
        if key in seen:raise ValueError("duplicate requested local-day")
        seen.add(key)
        stamps=utc_hours(ba,day)
        if len(stamps)!=int(row["expected_hour_count"]) or stamps[0].isoformat()!=row["utc_first_interval_start"] or stamps[-1].isoformat()!=row["utc_last_interval_start"]:
            raise ValueError("window mutated from original plan")
        demand[key]=stamps
    return demand

def parse_hour(stamp):
    t=dt.datetime.fromisoformat(stamp.replace("Z","+00:00"))
    if t.tzinfo is None or t.utcoffset()!=dt.timedelta(0) or t.minute or t.second or t.microsecond:
        raise ValueError("source ERA5 must have UTC-aware whole-hour interval start")
    return t.astimezone(dt.timezone.utc)

def aggregate(plan_windows,observations):
    # observations iterable of typed dictionaries; duplicate detection global.
    required=defaultdict(set)
    for (role,ba,day),stamps in plan_windows.items():
        for stamp in stamps:
            for proxy in PROXIES:required[(ba,proxy,stamp)].add((role,ba,day))
    got={};seen=set();unused=0;ignored_extra_ba=0
    for row in observations:
        ba=row["ba"];proxy=row["spatial_proxy"]
        if ba=="SRP" and proxy in PROXIES:
            # The original public ARCO source pipeline computes four BA rows.
            # SRP is source-audited but is not one of the three E2 local cohorts.
            ignored_extra_ba+=1
            continue
        if ba not in BAS or proxy not in PROXIES:raise ValueError("unexpected BA/proxy")
        t=parse_hour(row["timestamp_utc_start"])
        key=(ba,proxy,t)
        if key in seen:raise ValueError("duplicate source hour")
        seen.add(key)
        v=float(row["weighted_temperature_c"])
        if not math.isfinite(v) or not -100<v<70:raise ValueError("nonphysical source temperature")
        if key in required:got[key]=v
        else:unused+=1
    missing=set(required)-set(got)
    if missing:raise ValueError(f"missing real ERA5 hourly observations: {len(missing)}")
    if len(got)!=len(required):raise AssertionError("hour coverage reconciliation")
    results=[]
    for (role,ba,day),stamps in sorted(plan_windows.items()):
        for proxy in PROXIES:
            vals=[got[(ba,proxy,t)] for t in stamps]
            results.append({"role":role,"ba":ba,"local_date":day.isoformat(),
              "spatial_proxy":proxy,"expected_hour_count":len(stamps),
              "observed_hour_count":len(vals),"temperature_mean_c":sum(vals)/len(vals),
              "temperature_max_c":max(vals),
              "candidate_BA_geography_approved":False,
              "source_is_real_hourly_ERA5":True})
    if len(results)!=len(plan_windows)*3:raise AssertionError("daily source reconciliation")
    return results,{"required_BA_proxy_hour_keys":len(required),
      "observed_BA_proxy_hour_keys":len(got),
      "extra_source_BA_proxy_hours_outside_needed_windows":unused,
      "ignored_source_SRP_proxy_hour_rows":ignored_extra_ba,
      "local_BA_days":len(plan_windows),"daily_BA_proxy_rows":len(results),
      "spatial_proxy_approved":False,"forecast_training_eligible":False}

def read_hourly_sources(paths,manifest_paths):
    if len(paths)!=len(manifest_paths) or not paths:raise ValueError("one manifest per real source CSV")
    rows=[]
    for path,manifest_path in zip(paths,manifest_paths):
        raw=Path(path).read_bytes()
        meta=json.loads(Path(manifest_path).read_text())
        digest=hashlib.sha256(raw).hexdigest()
        if meta.get("status")=="REAL_ORIGINAL_ARCO_ERA5_HOURLY_BATCH_UNAPPROVED":
            # Full-UTC-date batch manifest uses a SHA for its combined
            # hourly CSV. Only that exact member is accepted.
            if Path(path).name!=meta.get("hourly_joint_csv_filename"):
                raise ValueError("hourly source member differs from batch manifest")
            if meta.get("hourly_joint_csv_sha256")!=digest:
                raise ValueError("source batch joint hourly CSV SHA mismatch")
            if meta.get("candidate_BA_geography_approved") is not False or meta.get("original_hourly_temperature_retrieved") is not True:
                raise ValueError("unapproved source batch status missing")
            if meta.get("source_BA_proxy_hour_rows")!=sum(int(x["observed_UTC_hour_rows"]) for x in meta.get("date_sources",[])):
                raise ValueError("batch daily source count inconsistent")
        elif meta.get("status")=="REAL_HOURLY_ERA5_FIRST_UTC_DAY_PILOT_ONLY":
            if meta.get("source_hourly_CSV_sha256")!=digest:
                raise ValueError("pilot source hourly CSV SHA mismatch")
            if meta.get("BA_historical_geography_approved") is not False:
                raise ValueError("pilot source geography unexpectedly approved")
        else:
            raise ValueError("unrecognized source hourly manifest schema")
        with Path(path).open(newline="",encoding="utf-8-sig") as f:
            reader=csv.DictReader(f)
            expected={"spatial_proxy","ba","timestamp_utc_start","weighted_temperature_c"}
            if not expected.issubset(reader.fieldnames or []):
                raise ValueError("source hourly schema mismatch")
            rows.extend(reader)
    return rows

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan",required=True)
    p.add_argument("--windows",required=True)
    p.add_argument("--hourly",action="append",required=True)
    p.add_argument("--hourly-manifest",action="append",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    dest=Path(a.out)
    if dest.exists():p.error("no overwrite")
    plan=load_plan(a.plan)
    windows=load_windows(a.windows,plan)
    hourly=read_hourly_sources(a.hourly,a.hourly_manifest)
    results,stats=aggregate(windows,hourly)
    dest.mkdir(parents=True)
    output=dest/"local_day_real_hourly_ERA5_ABC_exposures_UNAPPROVED.csv"
    with output.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(results[0]))
        writer.writeheader();writer.writerows(results)
    stats.update({"original_plan_sha256":hashlib.sha256(Path(a.plan).read_bytes()).hexdigest(),
       "source_hourly_csv_sha256":[hashlib.sha256(Path(x).read_bytes()).hexdigest() for x in a.hourly],
       "daily_output_sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
       "real_original_source_hourly_coverage_provenance_required":True,
       "historical_BA_reporting_zone_authority_validated":False,
       "first_issued_DF_verified":False,
       "matched_APE_computed":False})
    (dest/"local_day_hourly_source_coverage_admission.json").write_text(json.dumps(stats,indent=2,sort_keys=True)+"\n")
    print(json.dumps(stats,indent=2))
if __name__=="__main__":main()
