#!/usr/bin/env python3
"""Build fail-closed manuscript Table 1 from actual archived C2 E2 outputs.

No fabricated data, causal climate claims, first-issue forecast claims or
geographic model approval. Results are retrospective descriptions only.
"""
import argparse,csv,hashlib,json
from pathlib import Path

BAS=("CISO","AZPS","BPAT")
PROXIES=("A","B","C")
N={"CISO":17,"AZPS":16,"BPAT":18}
EPISODES={"CISO":5,"AZPS":5,"BPAT":4}

def read(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))

def indexed(rows,mask_field):
    result={}
    for r in rows:
        key=(r["ba"],r["month_window"],int(r["temp_caliper_c"]),r[mask_field])
        if key in result:
            raise ValueError(f"duplicate scenario {key}")
        result[key]=r
    expected={(ba,w,t,p) for ba in BAS for w in ("same_month","adjacent_month")
              for t in (2,4,6) for p in PROXIES}
    if set(result)!=expected or len(rows)!=54:
        raise ValueError(f"expected all 54 original scenarios, got {len(result)}")
    return result

def generate(matching,ape,bootstrap,loo, output):
    refs=indexed(read(matching),"proxy_label")
    contrasts=indexed(read(ape),"proxy")
    intervals=indexed(read(bootstrap),"proxy")
    flags=json.loads(Path(loo).read_text())
    if flags.get("loo_episode_exclusion_checks")!=252 or flags.get("loo_sign_flips")!=58:
        raise ValueError("source LOO original episode totals mismatch")
    for ba,expected in (("CISO",(90,16)),("AZPS",(90,21)),("BPAT",(72,21))):
        actual=flags.get("by_ba",{}).get(ba,{})
        if (actual.get("checks"),actual.get("flips"))!=expected:
            raise ValueError(f"{ba} original LOO region counts mismatch")
    lines=[
        "# C2 E2 — Main Table: historical source-locked event matching sensitivity",
        "",
        "**Primary descriptive scenario:** adjacent-month window, same weekday,",
        "observed peak load within 10%, 2 °C daily mean A/B/C candidate ERA5",
        "temperature caliper, one-to-one 2023 historical controls.",
        "All geographic proxies remain **UNAPPROVED**; EIA original DF",
        "first-issue vintages and causal climate effects are **UNVERIFIED**.",
        "",
        "| BA | Candidate spatial proxy | Matched original event BA-days |",
        " Day-weighted event−control APE (pp) | Episode-equal APE contrast (pp) |",
        " Exploratory conditional 95% episode bootstrap interval (pp) |",
        " LOO sign flips / original episodes |",
        "|---|---|---:|---:|---:|---|---:|"
    ]
    def fmt(value,empty="—"):
        if value is None or value=="":return empty
        return f"{float(value):+.3f}"
    for ba in BAS:
        for p in PROXIES:
            key=(ba,"adjacent_month",2,p)
            match=refs[key];effect=contrasts[key];boot=intervals[key]
            count=int(match["matched_days"])
            if int(match["original_event_days"])!=N[ba] or count!=int(effect["matched_days"]) or count!=int(boot["matched_days"]):
                raise ValueError(f"{key}: immutable original matched count changed")
            if int(boot["original_episodes"])!=EPISODES[ba]:
                raise ValueError(f"{key}: original episode count mismatch")
            mask=flags["primary_adjacent_month_2C"][ba][p]
            if mask["matched_days"]!=count:
                raise ValueError("source LOO primary match count changed")
            low=boot["episode_bootstrap_95pct_low_pp"];high=boot["episode_bootstrap_95pct_high_pp"]
            ci=(f"[{fmt(low)}, {fmt(high)}]" if low and high else "withheld")
            lines.append(f"| {ba} | {p} | {count}/{N[ba]} | "
                f"{fmt(effect['mean_selected_event_minus_control_ape_pp'])} | "
                f"{fmt(boot['episode_equal_mean_ape_contrast_pp'])} | {ci} | "
                f"{mask['sign_flips_out_of_original_episodes']}/{EPISODES[ba]} |")
    lines+=["","## Reproducibility and inference limits","",
        "All table values are recalculated from existing successful GitHub Actions artifacts,",
        "with original day counts, original episode counts, matched-pair counts, 54-scenario",
        "completeness, and 252 LOO checks verified before any manuscript table is written.",
        "Mean APE differences are **retrospective source-recorded D/DF contrasts**,",
        "not prospective skill, climate attribution, or validated operating-area weather.",
        "Cluster-bootstrap intervals **hold matching fixed**, rely on 4–5 events per BA,",
        "and omit matching selection and EIA first-issued forecast-vintage uncertainty.",
        "LOO sign reversals are correlated deletion checks, not independent tests.",
        "",
        "Data provenance: frozen 51-event source; complete 408-date A/B/C source merge",
        " (run 46560989145); original matching (46562467526); matched contrasts",
        " (46567644472); episode bootstrap (46569462291); LOO summary (46713085449).",
        ""]
    out=Path(output)
    if out.exists():raise ValueError("refuse to overwrite table")
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text("\n".join(lines),encoding="utf-8")
    manifest={name:hashlib.sha256(Path(path).read_bytes()).hexdigest()
              for name,path in (("matching",matching),("ape",ape),("bootstrap",bootstrap),("loo",loo))}
    out.with_suffix(".manifest.json").write_text(json.dumps({
       "source_csv_sha256":manifest,"table_rows":9,
       "original_event_ba_days":51,"original_episodes":14,
       "spatial_geography_approved":False,"causal_climate_attribution_allowed":False,
       "model_training_allowed":False,"original_EIA_DF_first_issue_verified":False
    },indent=2,sort_keys=True)+"\n")
    print(out.read_text())

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("matching","ape","bootstrap","loo","out"):
        p.add_argument("--"+name,required=True)
    a=p.parse_args()
    generate(a.matching,a.ape,a.bootstrap,a.loo,a.out)

if __name__=="__main__":
    main()
