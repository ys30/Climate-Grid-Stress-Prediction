#!/usr/bin/env python3
"""Compare historical-event matching under multiple real, unapproved ERA5 geographic proxies.

Inputs:
  E2 verified 2024 event CSV: ba,date_utc,episode_id,peak_mw,ape_pct
  E2 verified 2023 control CSV: ba,date_utc,peak_mw,ape_pct
  Two or more --exposure LABEL:CSV daily sources:
      ba,date_utc,temperature_mean_c
  Each exposure CSV must have a neighboring .manifest.json containing:
      sha256_csv, source_dataset, spatial_method, source_geometry_sha256,
      geography_approved:false, original_real_era5:true, model_training_eligible:false
No weather data are invented, imputed or synthesized.
"""
import argparse,csv,hashlib,json,math
from collections import defaultdict
from datetime import date
from pathlib import Path
from scripts.c2_e2_era5_weather_common_support import matching

BAS=("CISO","AZPS","BPAT")
CALIPERS=(2,4,6)
WINDOWS=("same_month","adjacent_month")

def _rows(p,required):
    with Path(p).open(newline="",encoding="utf-8-sig") as f:
        r=csv.DictReader(f)
        if not set(required).issubset(r.fieldnames or []):
            raise ValueError("missing required columns in "+str(p))
        return list(r)

def cohort(path,year,event):
    rows=_rows(path,("ba","date_utc","peak_mw","ape_pct")+ (("episode_id",) if event else ()))
    seen=set();out=[]
    for x in rows:
        ba=x["ba"];d=date.fromisoformat(x["date_utc"]);key=(ba,d)
        if ba not in BAS or d.year!=year or key in seen:
            raise ValueError("wrong year, BA or duplicate cohort day")
        seen.add(key)
        peak=float(x["peak_mw"]);ape=float(x["ape_pct"])
        if not math.isfinite(peak) or peak<=0 or not math.isfinite(ape) or ape<0:
            raise ValueError("invalid real EIA D/DF peak or APE")
        ep=x.get("episode_id","")
        if event and not ep:raise ValueError("missing frozen original episode ID")
        out.append({"ba":ba,"day":d,"episode":ep,"load":peak,"ape":ape})
    return out

def exposure(path):
    path=Path(path)
    manifest=path.with_suffix(".manifest.json")
    if not manifest.is_file():raise ValueError("exposure manifest required")
    m=json.loads(manifest.read_text())
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    if digest!=m.get("sha256_csv"):raise ValueError("exposure CSV SHA mismatch")
    if m.get("geography_approved") is not False or m.get("model_training_eligible") is not False:
        raise ValueError("expected explicitly unapproved geography")
    if m.get("original_real_era5") is not True:
        raise ValueError("real ERA5 source evidence is required")
    if not all(isinstance(m.get(k),str) and m[k].strip()
               for k in ("source_dataset","spatial_method","source_geometry_sha256")):
        raise ValueError("missing mandatory exposure provenance")
    if len(m["source_geometry_sha256"])!=64:
        raise ValueError("geometry digest malformed")
    if not all(c in "0123456789abcdef" for c in m["source_geometry_sha256"].lower()):
        raise ValueError("geometry digest malformed")
    rows=_rows(path,("ba","date_utc","temperature_mean_c"))
    out={}
    for x in rows:
        key=(x["ba"],date.fromisoformat(x["date_utc"]))
        if key[0] not in BAS or key[1].year not in (2023,2024) or key in out:
            raise ValueError("invalid BA, year or duplicate exposure day")
        value=float(x["temperature_mean_c"])
        if not math.isfinite(value) or not -100<value<70:
            raise ValueError("invalid ERA5 candidate temperature")
        out[key]=value
    if not out:raise ValueError("empty weather exposure")
    return out,m

def compare(events,controls,proxies):
    # Critical scientific identification gate: same exact event/control cohort
    # and weather-complete daily dates under all spatial exposure candidates.
    needed={(x["ba"],x["day"]) for x in events+controls}
    if len(needed)!=len(events)+len(controls):
        raise ValueError("duplicated or overlapping original cohorts")
    if len(proxies)<2:raise ValueError("at least two geographic methods required")
    proxy_meta={}
    for label,(t,metadata) in proxies.items():
        if set(t)!=needed:
            absent=len(needed-set(t));extras=len(set(t)-needed)
            raise ValueError(f"{label}: weather cohort coverage differs (missing={absent}, extra={extras}); never impute or change denominators")
        proxy_meta[label]=metadata
    by_proxy={}
    for label,(t,_) in proxies.items():
        output=[]
        for ba in BAS:
            ev=sorted(({**x,"t":t[(x["ba"],x["day"])],"tmax":t[(x["ba"],x["day"])]}
                       for x in events if x["ba"]==ba),key=lambda x:x["day"])
            co=sorted(({**x,"t":t[(x["ba"],x["day"])],"tmax":t[(x["ba"],x["day"])]}
                       for x in controls if x["ba"]==ba),key=lambda x:x["day"])
            if not ev or not co:raise ValueError("BA has no eligible event/control days")
            for window in WINDOWS:
                for caliper in CALIPERS:
                    candidates,matches=matching(ev,co,window,caliper,"t")
                    for i,e in enumerate(ev):
                        c=co[matches[i]] if i in matches else None
                        output.append({"ba":ba,"window":window,"temp_caliper_c":caliper,
                                       "event_date":e["day"].isoformat(),"episode":e["episode"],
                                       "matched":c is not None,"control_date":c["day"].isoformat() if c else "",
                                       "candidate_count":candidates[i]})
        by_proxy[label]=output
    labels=list(proxies)
    reference=by_proxy[labels[0]]
    disagreements=[]
    for i,a in enumerate(reference):
        matched={label:by_proxy[label][i]["matched"] for label in labels}
        dates={label:by_proxy[label][i]["control_date"] for label in labels}
        if len(set(matched.values()))>1 or len(set(dates.values()))>1:
            disagreements.append({"ba":a["ba"],"window":a["window"],"temp_caliper_c":a["temp_caliper_c"],
                "event_date":a["event_date"],"different_matching_eligibility":len(set(matched.values()))>1,
                "different_selected_control":len(set(dates.values()))>1,
                **{f"{label}_control_date":dates[label] for label in labels}})
    summary=[]
    for ba in BAS:
        for window in WINDOWS:
            for caliper in CALIPERS:
                for label in labels:
                    rows=[x for x in by_proxy[label] if x["ba"]==ba and x["window"]==window and x["temp_caliper_c"]==caliper]
                    episodes=defaultdict(list)
                    for x in rows:episodes[x["episode"]].append(x["matched"])
                    summary.append({"ba":ba,"month_window":window,"temp_caliper_c":caliper,
                        "proxy_label":label,"original_event_days":len(rows),
                        "matched_days":sum(x["matched"] for x in rows),
                        "no_candidate_days":sum(x["candidate_count"]==0 for x in rows),
                        "unique_control_competition_days":sum(not x["matched"] and x["candidate_count"]>0 for x in rows),
                        "fully_matched_original_episodes":sum(all(a) for a in episodes.values())})
    return summary,disagreements,proxy_meta

def writecsv(path,rows,fields=None):
    if not rows and fields is None:raise ValueError("explicit fields required for empty CSV")
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--events",required=True)
    a.add_argument("--controls",required=True)
    a.add_argument("--exposure",action="append",required=True,help="LABEL:CSV; repeat for two or more real sources")
    a.add_argument("--output",type=Path,required=True)
    args=a.parse_args()
    if args.output.exists():a.error("output exists; no silent overwrite")
    proxies={}
    for item in args.exposure:
        label,sep,path=item.partition(":")
        if not sep or not label or not path or label in proxies or not label.replace("_","").isalnum():
            a.error("exposure must be a unique alphanumeric LABEL:CSV")
        proxies[label]=exposure(path)
    results,changes,provenance=compare(cohort(args.events,2024,True),cohort(args.controls,2023,False),proxies)
    args.output.mkdir(parents=True)
    writecsv(args.output/"spatial_proxy_comparison.csv",results)
    writecsv(args.output/"changed_event_control_pairs.csv",changes,
             fields=["ba","window","temp_caliper_c","event_date","different_matching_eligibility",
                     "different_selected_control",*[f"{label}_control_date" for label in proxies]])
    (args.output/"admission.json").write_text(json.dumps({
       "geography_model_approved":False,"model_training_permitted":False,
       "comparison_is_descriptive_only":True,"exposure_manifests":provenance,
       "required_input":"independently sourced original ERA5 daily A/B/C temperature for identical original E2 event and historical control dates",
       "warning":"This cannot certify BA operating geography, causal weather effects or EIA forecast issue-time vintage."
    },indent=2)+"\n")
if __name__=="__main__":main()
