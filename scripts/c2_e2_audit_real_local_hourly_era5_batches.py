#!/usr/bin/env python3
"""Independently audit REAL hourly ARCO ERA5 A/B/C batches against frozen plan.

Reads original GitHub Actions extracted artifact files, never synthesizes or
imputes weather. Every claimed date/source file and combined CSV must match
SHA-256 and 24 UTC hours x four BAs x three proxy masks.
"""
import argparse,csv,datetime as dt,hashlib,json,math
from pathlib import Path
from scripts.c2_e2_real_abc_event_pair_pilot import BAS
from scripts.c2_e2_real_2024_reporting_day_sensitivity import ZONES

FROZEN_WEIGHTS={
 "A":"e4e0990cd47e8517d01731231eb4ed3da06649840c99c5e87baadeee7c5b8cb3",
 "B":"6526de6271ead635293f9d3d7165ea15c3e750a725788eb9b4d5a3d5eb5db0c8",
 "C":"741d9e1b1101b6a018311803dee6e42fda8b5dacf26ccf40e876171383335361"}
UTC=dt.timezone.utc
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def source_rows(path,dates):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        required={"spatial_proxy","ba","timestamp_utc_start","weighted_temperature_c"}
        if not required.issubset(reader.fieldnames or []):raise ValueError("bad original hourly source schema")
        rows=list(reader)
    expected={(day,p,ba,h) for day in dates for p in "ABC" for ba in BAS for h in range(24)}
    found=set()
    for r in rows:
        t=dt.datetime.fromisoformat(r["timestamp_utc_start"].replace("Z","+00:00"))
        if t.tzinfo is None or t.utcoffset()!=dt.timedelta(0) or t.minute or t.second or t.microsecond:
            raise ValueError("hour must be exact UTC source interval start")
        key=(t.date().isoformat(),r["spatial_proxy"],r["ba"],t.hour)
        if key not in expected or key in found:raise ValueError("duplicate/unexpected BA proxy source hour")
        found.add(key)
        val=float(r["weighted_temperature_c"])
        if not math.isfinite(val) or not -100<val<70:raise ValueError("bad true ERA5 temperature")
    if found!=expected:raise ValueError(f"missing original source hour keys {len(expected-found)}")
    return len(rows)

def audit(planpath,folders,indices):
    plan=json.loads(Path(planpath).read_text())
    if plan.get("status")!="LOCAL_E2_ERA5_ABC_ORIGINAL_HOURLY_ACQUISITION_PLAN_ONLY":
        raise ValueError("wrong source acquisition plan")
    if len(set(indices))!=len(indices) or not indices or min(indices)<1 or max(indices)>len(plan["batch_UTC_dates"]):
        raise ValueError("bad independently verified batch indices")
    if len(folders)!=len(indices):raise ValueError("not all expected original source batches supplied")
    expected_sha=sha(planpath);checked=[];dates_seen=set()
    for n,folder in zip(indices,folders):
        folder=Path(folder)
        matches=list(folder.rglob("source_hourly_batch_manifest.json"))
        if len(matches)!=1:raise ValueError(f"batch {n} missing/ambiguous original manifest")
        meta_path=matches[0];parent=meta_path.parent
        meta=json.loads(meta_path.read_text())
        dates=plan["batch_UTC_dates"][n-1]
        if meta.get("status")!="REAL_ORIGINAL_ARCO_ERA5_HOURLY_BATCH_UNAPPROVED" or meta.get("batch_index")!=n:
            raise ValueError("incorrect real hourly batch identity")
        if meta.get("source_plan_sha256")!=expected_sha or meta.get("expected_source_dates")!=dates:
            raise ValueError("source plan/date mutation")
        if meta.get("original_weight_sha256")!=FROZEN_WEIGHTS:
            raise ValueError("original weights not the audited A/B/C hashes")
        if meta.get("candidate_BA_geography_approved") is not False or meta.get("all_60_batches_completed") is not False:
            raise ValueError("incorrect source admission flag")
        members=meta.get("date_sources")
        if not isinstance(members,list) or len(members)!=len(dates):
            raise ValueError("missing per-date original source manifest")
        for date,item in zip(dates,members):
            if item.get("UTC_date")!=date or item.get("observed_UTC_hour_rows")!=288:
                raise ValueError("unexpected source date/count")
            member=parent/item["source_hourly_CSV_filename"]
            if sha(member)!=item["source_hourly_CSV_sha256"]:
                raise ValueError("original hourly date source SHA mismatch")
            if source_rows(member,[date])!=288:raise AssertionError("date source row count")
        joint=parent/meta["hourly_joint_csv_filename"]
        if sha(joint)!=meta.get("hourly_joint_csv_sha256"):
            raise ValueError("combined source hourly SHA mismatch")
        count=source_rows(joint,dates)
        if count!=len(dates)*288 or count!=meta.get("source_BA_proxy_hour_rows"):
            raise ValueError("original hourly joint row count disagreement")
        if dates_seen.intersection(dates):raise ValueError("overlapping source UTC dates")
        dates_seen.update(dates)
        checked.append({"batch_index":n,"dates":dates,"source_hourly_rows":count,
              "combined_CSV_sha256":sha(joint)})
    return {"status":"SOURCE_VERIFIED_HOURLY_ERA5_BATCHES_AUDITED_NOT_FULL_COHORT",
        "original_plan_sha256":expected_sha,
        "verified_batch_indices":sorted(indices),"verified_source_UTC_dates":len(dates_seen),
        "verified_source_BA_proxy_hour_rows":sum(r["source_hourly_rows"] for r in checked),
        "batch_evidence":sorted(checked,key=lambda x:x["batch_index"]),
        "full_60_batches_covered":len(indices)==len(plan["batch_UTC_dates"]),
        "historical_BA_geography_approved":False,
        "matched_APE_performed":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan",required=True)
    p.add_argument("--batch",action="append",required=True,help="index:original extracted artifact directory")
    p.add_argument("--out",required=True)
    args=p.parse_args()
    indices=[];folders=[]
    for value in args.batch:
        n,sep,folder=value.partition(":")
        if not sep or not n.isdigit() or not folder:p.error("batch format: index:folder")
        indices.append(int(n));folders.append(folder)
    out=Path(args.out)
    if out.exists():p.error("refuse overwrite")
    report=audit(args.plan,folders,indices)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:report[k] for k in ("verified_batch_indices","verified_source_UTC_dates","verified_source_BA_proxy_hour_rows","full_60_batches_covered")},indent=2))
if __name__=="__main__":main()
