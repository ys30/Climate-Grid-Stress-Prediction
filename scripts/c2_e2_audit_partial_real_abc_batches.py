#!/usr/bin/env python3
"""Verify original partial C2 ERA5 A/B/C batch artifacts against the immutable plan.

Accepts only a declared batch subset; checks real archived bytes, exact dates,
all BA/proxy keys, 24 source hours, fixed weight fingerprints. Does NOT imply
complete 408-date coverage or independent external reanalysis authentication.
"""
import argparse, csv, hashlib, json, math
from pathlib import Path

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def verify(plan_path, batch_folders, expected_indices):
    plan_path=Path(plan_path)
    plan=json.loads(plan_path.read_text())
    if plan.get("type")!="C2_E2_UNAPPROVED_SPATIAL_ERA5_DATE_ACQUISITION_PLAN":
        raise ValueError("invalid immutable date plan")
    if plan.get("geography_approved") is not False or plan.get("model_training_permitted") is not False:
        raise ValueError("unapproved geography status changed")
    all_dates=[d for b in plan["batches"] for d in b["utc_dates"]]
    if len(all_dates)!=408 or len(set(all_dates))!=408:
        raise ValueError("immutable 408-date reference pool changed")
    expected=set(expected_indices)
    if len(expected)!=len(expected_indices) or not expected or min(expected)<1 or max(expected)>len(plan["batches"]):
        raise ValueError("invalid target batch indices")
    if len(batch_folders)!=len(expected):
        raise ValueError("expected exact archive folder count")
    encountered=set(); weights=None; summaries=[]
    for folder in batch_folders:
        folder=Path(folder)
        # gh run download can flatten the upload root. Reject ambiguous archives.
        manifest_path = folder / "source_provenance.json"
        if not manifest_path.is_file():
            search_root = folder if folder.exists() else folder.parents[2] if len(folder.parts) >= 3 else folder.parent
            matches = list(search_root.rglob("source_provenance.json"))
            if len(matches) != 1:
                raise ValueError(f"expected one provenance file in {folder}; found {len(matches)}")
            folder = matches[0].parent
            manifest_path = matches[0]
        meta=json.loads(manifest_path.read_text())
        i=meta.get("batch_index")
        if not isinstance(i,int) or i not in expected or i in encountered:
            raise ValueError("unexpected or duplicate batch index")
        encountered.add(i)
        batch=plan["batches"][i-1]
        if batch.get("index")!=i or meta.get("planned_utc_dates")!=batch["utc_dates"]:
            raise ValueError("original date window mismatch")
        if meta.get("original_full_plan_sha256")!=digest(plan_path):
            raise ValueError("original plan SHA mismatch")
        cohort_sha=plan["upstream_cohort_csv_sha256"]
        if meta.get("original_2024_events_sha256")!=cohort_sha["2024_events"] or meta.get("original_2023_controls_sha256")!=cohort_sha["2023_controls"]:
            raise ValueError("immutable EIA cohort SHA changed")
        if meta.get("geography_approved") is not False or meta.get("model_training_permitted") is not False:
            raise ValueError("source claims geography/model admission")
        w=meta.get("original_spatial_weight_sha256")
        if not isinstance(w,dict) or set(w)!={"A","B","C"} or any(not isinstance(v,str) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v.lower()) for v in w.values()):
            raise ValueError("invalid source pinned weight digests")
        if weights is None:
            weights=w
        elif w!=weights:
            raise ValueError("A/B/C source weight SHA changed between batches")
        source_dates=meta.get("source_dates")
        if not isinstance(source_dates,list) or [x.get("date_utc") for x in source_dates]!=batch["utc_dates"] or any(x.get("source_verified_contiguous_utc_hours") is not True or not isinstance(x.get("source_grid_cells_per_hour"),int) or x["source_grid_cells_per_hour"]<=0 for x in source_dates):
            raise ValueError("missing exact source per-date coverage evidence")
        filename=folder/f"real_era5_abc_batch_{i:03d}_daily.csv"
        if digest(filename)!=meta.get("original_daily_csv_sha256"):
            raise ValueError("original archived daily CSV digest mismatch")
        with filename.open(newline="",encoding="utf-8") as f:
            rows=list(csv.DictReader(f))
        keys={(d,ba,mask) for d in batch["utc_dates"] for ba in ("AZPS","BPAT","CISO","SRP") for mask in ("A","B","C")}
        seen=set()
        for row in rows:
            key=(row["date_utc"],row["ba"],row["spatial_proxy"])
            if key not in keys or key in seen:
                raise ValueError("extra or duplicate source row")
            seen.add(key)
            if int(row["observed_hour_count"])!=24:
                raise ValueError("not all source 24 hours present")
            for col in ("temperature_mean_c","temperature_max_c"):
                v=float(row[col])
                if not math.isfinite(v) or not -100<v<70:
                    raise ValueError("invalid source Celsius value")
        if seen!=keys or meta.get("n_daily_BA_proxy_rows")!=len(keys):
            raise ValueError("missing source BA/ABC/date rows")
        summaries.append({"index":i,"utc_dates":batch["utc_dates"],"csv_sha256":digest(filename),
                          "daily_ba_abc_rows":len(rows),"source_grid_cells_per_hour":[x["source_grid_cells_per_hour"] for x in source_dates]})
    if encountered!=expected:
        raise ValueError("expected source batch missing")
    return {"status":"ORIGINAL_GITHUB_ARCHIVE_BYTES_AUDITED",
            "verified_batch_indices":sorted(expected),
            "verified_source_dates":sum(len(x["utc_dates"]) for x in summaries),
            "verified_daily_ba_proxy_rows":sum(x["daily_ba_abc_rows"] for x in summaries),
            "original_plan_sha256":digest(plan_path),
            "original_weights_sha256":weights,
            "geography_approved":False,"model_training_permitted":False,
            "full_408_date_source_complete":False,
            "external_source_independently_authenticated":False,
            "batches":sorted(summaries,key=lambda x:x["index"])}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--plan",required=True)
    p.add_argument("--batch",action="append",required=True,help="index:folder")
    p.add_argument("--output",required=True)
    args=p.parse_args()
    output=Path(args.output)
    if output.exists():p.error("output exists")
    folders=[];indices=[]
    for item in args.batch:
        n,sep,folder=item.partition(":")
        if not sep or not n.isdecimal() or not folder:p.error("batch must be index:folder")
        indices.append(int(n));folders.append(folder)
    report=verify(args.plan,folders,indices)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":
    main()
