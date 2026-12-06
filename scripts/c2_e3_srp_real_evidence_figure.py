#!/usr/bin/env python3
"""Render original committed SRP annual/persistent weather-minus-calendar MAE figures.

Descriptive retrospective evidence only. All numeric values must trace to
versioned CSV files; no synthetic series, fitted model, or inferential intervals.
Uses stdlib SVG to avoid plotting dependencies in GitHub CI.
"""
import argparse
import csv
import hashlib
import html
import json
import math
from pathlib import Path

ANNUAL="results/source_only/C2_2026_11_26_HUBER_VS_RIDGE_SOURCE_IMMUTABLE_DAILY_PEAK_RETROSPECTIVE.csv"
EVENT="results/source_only/C2_2026_11_26_SRP_PERSISTENT_PEAK_HUBER_RIDGE.csv"
EVENT_NAMES={"cold":"Cold persistent","warm":"Warm persistent","high_load":"High-load persistent"}
FIELDS=["All test days (year-MAE mean)","Cold persistent","Warm persistent","High-load persistent"]

def load(root):
    def read(p):
        f=root/p
        with f.open(newline="",encoding="utf-8-sig") as fp:
            records=list(csv.DictReader(fp))
        return records,hashlib.sha256(f.read_bytes()).hexdigest()
    annual,hash_a=read(ANNUAL); event,hash_b=read(EVENT)
    if len(annual)!=16 or len(event)!=6:raise ValueError("Unexpected source table lengths")
    out={}
    def calc(r,old,new,delta):
        a,b,d=map(lambda key:float(r[key]),(old,new,delta))
        if not all(math.isfinite(z) and z>=0 for z in (a,b)) or not math.isfinite(d):
            raise ValueError("Invalid historical MAE")
        if abs((b-a)-d)>0.00001:raise ValueError("Source MAE identity failed")
        return d
    for estimator in ("ridge","huber"):
        selected=[r for r in annual if r["ba"]=="SRP" and r["estimator"]==estimator and r["training_variant"]=="original"]
        if len(selected)!=1:raise ValueError("Nonunique SRP annual estimator")
        r=selected[0]
        if r["blind_validation"].lower()!="false" or r["weather_mask_approved"].lower()!="false":
            raise ValueError("False historical model admission")
        out[("All test days (year-MAE mean)",estimator)]=calc(r,"calendar_peak_MAE_MW","weather_peak_MAE_MW","weather_minus_calendar_MAE_MW")
        for event_name,label in EVENT_NAMES.items():
            rows=[x for x in event if x["ba"]=="SRP" and x["target"]=="peak" and x["estimator"]==estimator and x["event"]==event_name]
            if len(rows)!=1:raise ValueError("Nonunique SRP event type")
            x=rows[0]
            if int(x["pooled_persistent_days"])<=0 or int(x["episodes"])<=0:
                raise ValueError("Missing event denominator")
            out[(label,estimator)]=calc(x,"calendar_MAE_MW","observed_weather_MAE_MW","weather_minus_calendar_MAE_MW")
    for e in EVENT_NAMES.values():
        entries=[r for r in event if EVENT_NAMES.get(r["event"])==e]
        if entries[0]["pooled_persistent_days"]!=entries[1]["pooled_persistent_days"] or entries[0]["episodes"]!=entries[1]["episodes"]:
            raise ValueError("Nonpaired event denominator")
    return out,{"annual_csv":ANNUAL,"annual_sha256":hash_a,
                "event_csv":EVENT,"event_sha256":hash_b}

def svg(out):
    width,height=990,560
    left=320
    xscale=1.05
    zero=635
    peak=max(abs(v) for v in out.values())
    if peak>350:raise ValueError("Rendering scale would clip evidence; adjust figure layout")
    elements=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="SRP Ridge and Huber delta MAE, realized ERA5 weather minus calendar baseline">',
        '<rect width="990" height="560" fill="#ffffff"/>',
        '<text x="42" y="46" font-family="Arial" font-size="22" font-weight="bold">SRP: adding realized ERA5 has contrasting effects</text>',
        '<text x="42" y="70" font-family="Arial" font-size="13" fill="#555">Weather minus same-estimator calendar MAE (MW); negative = lower error</text>',
        f'<line x1="{zero}" y1="108" x2="{zero}" y2="455" stroke="#555" stroke-width="1.5"/>']
    for tick in (-250,-200,-150,-100,-50,0,50,100,150,200,250):
        x=zero+xscale*tick
        elements.append(f'<line x1="{x:.1f}" y1="108" x2="{x:.1f}" y2="455" stroke="#eeeeee" stroke-width="1"/>')
        elements.append(f'<text x="{x:.1f}" y="477" text-anchor="middle" font-family="Arial" font-size="11" fill="#555">{tick:+d}</text>')
    for i,label in enumerate(FIELDS):
        y=132+i*87
        elements.append(f'<text x="42" y="{y+19}" font-family="Arial" font-size="15">{html.escape(label)}</text>')
        for j,est in enumerate(("ridge","huber")):
            delta=out[(label,est)]
            top=y-3+j*31
            end=zero+xscale*delta
            x=min(zero,end)
            wd=abs(end-zero)
            fill="#b15b39" if est=="ridge" else "#2a6e8c"
            elements.append(f'<rect x="{x:.1f}" y="{top}" width="{wd:.2f}" height="20" fill="{fill}"/>')
            tx=end+(7 if delta>=0 else -7)
            anch="start" if delta>=0 else "end"
            elements.append(f'<text x="{tx:.1f}" y="{top+15}" text-anchor="{anch}" font-family="Arial" font-size="12" fill="#222">{delta:+.1f}</text>')
    elements += [
      '<rect x="45" y="503" width="13" height="13" fill="#b15b39"/><text x="65" y="514" font-family="Arial" font-size="13">Ridge</text>',
      '<rect x="138" y="503" width="13" height="13" fill="#2a6e8c"/><text x="158" y="514" font-family="Arial" font-size="13">Huber</text>',
      '<text x="45" y="540" font-family="Arial" font-size="11" fill="#555">Previously inspected, nonblind 2023–2025. Realized weather; proxy geography not approved.</text>',
      '</svg>'
    ]
    return "\n".join(elements)+"\n"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",type=Path,default=Path("."))
    ap.add_argument("--out",type=Path,required=True)
    a=ap.parse_args()
    out,provenance=load(a.root)
    if a.out.exists():raise FileExistsError("Refuse overwrite")
    a.out.mkdir(parents=True)
    (a.out/"C2_E3_SRP_Ridge_Huber_original_retrospective_deltaMAE.svg").write_text(svg(out),encoding="utf-8")
    (a.out/"source_manifest.json").write_text(json.dumps({"status":"real_committed_source_only_descriptive",
      "values":[{"cohort":cohort,"estimator":est,"delta_mae_mw":v} for (cohort,est),v in out.items()],
      **provenance,"blind_test":False,"forecast_weather_available_at_issue":False,
      "causal_attribution":False},indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"bars":len(out),"provenance":provenance},indent=2))
if __name__=="__main__":main()
