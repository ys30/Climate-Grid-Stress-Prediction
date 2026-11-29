#!/usr/bin/env python3
"""Measure original 2020–2025 E1 ERA5 candidate-region BA temperature dependence.

Strictly observational source QA, never approved BA geographic exposure.
"""
import argparse,csv,gzip,hashlib,io,json,math,zipfile
from collections import defaultdict
from itertools import combinations
from pathlib import Path
ZIP_SHA="bc226839dbd4ababedfe2b4079cb79f06c3b0dd9d9971f3c98b3d27256eaa504"
MEMBER="C2_REAL_ERA5_EIA930_2020_2025_ALL_HOURS_GEOGRAPHY_UNAPPROVED.csv.gz"
MEM_SHA="88551b144acfaafb1be1e1a4691cd263101241a3b6def4429c3f099a006419ac"
BAS=("AZPS","SRP","CISO","BPAT")

def read_source(src):
    raw=Path(src).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=ZIP_SHA:raise ValueError("original E1 Actions ZIP SHA mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:gz=archive.read(MEMBER)
    if hashlib.sha256(gz).hexdigest()!=MEM_SHA:raise ValueError("original hourly gzip SHA mismatch")
    panel=defaultdict(dict)
    for row in csv.DictReader(gzip.open(io.BytesIO(gz),"rt")):
        if row["geometry_historically_approved"]!="False" or row["model_training_eligible"]!="False":
            raise ValueError("unapproved geographic source cannot be promoted to model input")
        year=int(row["year"])
        if year not in range(2020,2026):raise ValueError("unexpected source year")
        k=(year,row["timestamp_utc_start"]);ba=row["ba"]
        if ba not in BAS or ba in panel[k]:raise ValueError("duplicate/unexpected BA hour")
        t=float(row["ERA5_2m_candidate_area_temperature_c"])
        if not math.isfinite(t) or not -100<t<70:raise ValueError("temperature out of range")
        panel[k][ba]=t
    if len(panel)!=52608 or any(set(x)!=set(BAS) for x in panel.values()):
        raise ValueError("incomplete source grid; expected 52608 hours x 4 BA")
    return panel

def pair_stats(pairs):
    n=len(pairs)
    if n<2:raise ValueError("insufficient paired hours")
    a=sum(x for x,y in pairs)/n
    b=sum(y for x,y in pairs)/n
    v1=sum((x-a)**2 for x,y in pairs)
    v2=sum((y-b)**2 for x,y in pairs)
    if v1<=0 or v2<=0:raise ValueError("zero temperature variance")
    rho=sum((x-a)*(y-b) for x,y in pairs)/(v1*v2)**.5
    signed=[x-y for x,y in pairs]
    absolute=sorted(abs(x) for x in signed)
    return {"matched_hours":n,"pearson_r":round(rho,8),
            "mean_abs_t_difference_c":round(sum(absolute)/n,5),
            "mean_signed_a_minus_b_c":round(sum(signed)/n,5),
            "p95_abs_t_difference_c":round(absolute[math.ceil(.95*n)-1],5),
            "share_abs_delta_lt_0p5c":round(sum(x<.5 for x in absolute)/n,6),
            "share_abs_delta_lt_2c":round(sum(x<2 for x in absolute)/n,6)}

def analyze(panel):
    rows=[]
    for year in (*range(2020,2026),"ALL"):
        pts=[p for (y,_),p in panel.items() if year=="ALL" or y==year]
        expected=52608 if year=="ALL" else 8784 if year in (2020,2024) else 8760
        if len(pts)!=expected:raise ValueError("calendar-period completeness failure")
        for a,b in combinations(BAS,2):
            rows.append({"year":year,"ba_a":a,"ba_b":b,
                         **pair_stats([(r[a],r[b]) for r in pts])})
    return rows

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_actions_zip",type=Path);p.add_argument("output_dir",type=Path)
    args=p.parse_args()
    if args.output_dir.exists():p.error("output already exists")
    rows=analyze(read_source(args.source_actions_zip))
    args.output_dir.mkdir(parents=True)
    with (args.output_dir/"pairwise_era5_candidate_temperature_dependence.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (args.output_dir/"provenance.json").write_text(json.dumps({
       "source_actions_sha256":ZIP_SHA,"hourly_gzip_sha256":MEM_SHA,
       "source_hours_per_ba":52608,"source_geography_approved":False,
       "model_training_eligible":False,
       "interpretation":"Unapproved BA-area ERA5 candidate proxies, not real BA demand-weighted temperature or independently valid service boundaries."
    },indent=2)+"\n")
    print(json.dumps([x for x in rows if x["year"]=="ALL"],indent=2))
if __name__=="__main__":main()
