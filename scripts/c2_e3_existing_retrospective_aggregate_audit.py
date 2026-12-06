#!/usr/bin/env python3
"""Cross-check committed, source-labelled C2 retrospective aggregate evidence.

No model refit, no pseudo daily predictions, and no prospective skill claims.
These CSVs summarize distinct cohorts; do not merge their denominators.
"""
import argparse
import csv
import json
import math
from pathlib import Path

PEAK="results/source_only/C2_2026_11_26_HUBER_VS_RIDGE_SOURCE_IMMUTABLE_DAILY_PEAK_RETROSPECTIVE.csv"
ANNUAL="results/source_only/C2_FOUR_BA_2023_2025_RETROSPECTIVE_EXPANDING_YEAR_WEATHER_VS_CALENDAR_MAE_SUMMARY.csv"
PERSIST="results/source_only/C2_2026_11_26_SRP_PERSISTENT_PEAK_HUBER_RIDGE.csv"
BAS={"AZPS","BPAT","CISO","SRP"}

def read(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))
def number(row,key):
    v=float(row[key])
    if not math.isfinite(v):
        raise ValueError("Nonfinite "+key)
    return v

def audit(annual,peak,persist):
    if len(annual)!=12 or len(peak)!=16 or len(persist)!=6:
        raise ValueError("Unexpected immutable source aggregate row counts")
    ann={}
    for r in annual:
        k=(r["ba"],r["target"])
        if r["ba"] not in BAS or r["target"] not in ("peak","p95","mean") or k in ann:
            raise ValueError("Unexpected/duplicate annual BA target")
        if r["independently_blind"].lower()!="false" or r["weather_geography_approved"].lower()!="false":
            raise ValueError("Cannot promote inspected proxy model to operational admission")
        if int(r["n_test_years"])!=3:
            raise ValueError("Expected three inspected test years")
        diff=number(r,"weather_minus_baseline_MAE_MW")
        if abs(diff-(number(r,"mean_weather_augmented_test_MAE_MW")-number(r,"mean_calendar_baseline_test_MAE_MW")))>0.11:
            raise ValueError("Annual mean MAE identity mismatch")
        ann[k]=r
    if len(ann)!=12:raise ValueError("Incomplete annual cohort")
    peakrows={}
    for r in peak:
        key=(r["ba"],r["training_variant"],r["estimator"])
        if r["ba"] not in BAS or r["training_variant"] not in (
                "original","exclude_source_flagged_training_sensitivity") or r["estimator"] not in ("ridge","huber") or key in peakrows:
            raise ValueError("Invalid peak model key")
        if r["blind_validation"].lower()!="false" or r["weather_mask_approved"].lower()!="false":
            raise ValueError("Invalid archived model claim")
        d=number(r,"weather_minus_calendar_MAE_MW")
        # Source provides a three-year win COUNT, not per-year MAE deltas.
        wins_raw=r["weather_wins_of_3"]
        if wins_raw not in ("0","1","2","3"):
            raise ValueError("Invalid held-year weather win count")
        if abs(d-(number(r,"weather_peak_MAE_MW")-number(r,"calendar_peak_MAE_MW")))>0.00001:
            raise ValueError("Immutable peak MAE identity mismatch")
        peakrows[key]=r
    if len(peakrows)!=16:raise ValueError("Incomplete peak model keys")
    for ba in sorted(BAS):
        ridge=peakrows[(ba,"original","ridge")]
        source=ann[(ba,"peak")]
        # They refer to the same historical Ridge original model aggregate,
        # but the published annual summary is rounded to one decimal.
        for k1,k2 in [("calendar_peak_MAE_MW","mean_calendar_baseline_test_MAE_MW"),
                      ("weather_peak_MAE_MW","mean_weather_augmented_test_MAE_MW"),
                      ("weather_minus_calendar_MAE_MW","weather_minus_baseline_MAE_MW")]:
            if abs(number(ridge,k1)-number(source,k2))>0.11:
                raise ValueError("Cross-file Ridge peak discrepancy: "+ba+" "+k1)
    event={}
    for r in persist:
        if r["ba"]!="SRP" or r["target"]!="peak" or r["estimator"] not in ("ridge","huber") or r["event"] not in ("cold","warm","high_load"):
            raise ValueError("Invalid SRP event summary")
        key=(r["event"],r["estimator"])
        if key in event:raise ValueError("Duplicate SRP event model")
        d=number(r,"weather_minus_calendar_MAE_MW")
        if abs(d-(number(r,"observed_weather_MAE_MW")-number(r,"calendar_MAE_MW")))>0.00001:
            raise ValueError("SRP persistent model arithmetic mismatch")
        event[key]=r
    if len(event)!=6:raise ValueError("Missing SRP event strata")
    event_sample_keys={"cold":(95,31),"warm":(130,33),"high_load":(142,19)}
    srp_event_contrasts=[]
    for evt in ("cold","warm","high_load"):
        a,b=event[(evt,"ridge")],event[(evt,"huber")]
        if any(a[x]!=b[x] for x in ("pooled_persistent_days","episodes")):
            raise ValueError("Persistent event paired denominators differ")
        day_count,episode_count=event_sample_keys[evt]
        if (int(a["pooled_persistent_days"]),int(a["episodes"]))!=(day_count,episode_count):
            raise ValueError("Original SRP persistent "+evt+" denominator changed")
        for estimator,row in (("ridge",a),("huber",b)):
            point=number(row,"weather_minus_calendar_MAE_MW")
            lower=number(row,"exploratory_weekblock_2p5")
            upper=number(row,"exploratory_weekblock_97p5")
            if lower>upper:
                raise ValueError("Inverted exploratory weekblock percentile ordering")
            srp_event_contrasts.append({
                "event":evt,"estimator":estimator,
                "selected_event_days":day_count,
                "source_episodes":episode_count,
                "calendar_mae_mw":number(row,"calendar_MAE_MW"),
                "realized_weather_mae_mw":number(row,"observed_weather_MAE_MW"),
                "weather_minus_calendar_mae_mw":point,
                "exploratory_weekblock_percentile_2p5":lower,
                "exploratory_weekblock_percentile_97p5":upper,
                "is_valid_formal_confidence_interval":False,
                "conditional_on_retrospective_event_selection":True,
                "issued_forecast_skill":False,
            })
    source_training_sensitivity=[]
    for ba in sorted(BAS):
        for estimator in ("ridge","huber"):
            original=peakrows[(ba,"original",estimator)]
            filtered=peakrows[(ba,"exclude_source_flagged_training_sensitivity",estimator)]
            d_original=number(original,"weather_minus_calendar_MAE_MW")
            d_filtered=number(filtered,"weather_minus_calendar_MAE_MW")
            cal_original=number(original,"calendar_peak_MAE_MW")
            cal_filtered=number(filtered,"calendar_peak_MAE_MW")
            wx_original=number(original,"weather_peak_MAE_MW")
            wx_filtered=number(filtered,"weather_peak_MAE_MW")
            calendar_change=cal_filtered-cal_original
            weather_change=wx_filtered-wx_original
            if abs((weather_change-calendar_change)-(d_filtered-d_original))>0.00002:
                raise ValueError("Training sensitivity decomposition identity failure")
            source_training_sensitivity.append({
                "original_calendar_mae_mw":cal_original,
                "original_weather_mae_mw":wx_original,
                "filtered_calendar_mae_mw":cal_filtered,
                "filtered_weather_mae_mw":wx_filtered,
                "calendar_mae_change_mw":calendar_change,
                "weather_mae_change_mw":weather_change,
                "ba":ba,"estimator":estimator,
                "original_training_delta_mae_mw":d_original,
                "source_flagged_training_exclusion_delta_mae_mw":d_filtered,
                "delta_change_mw":d_filtered-d_original,
                "direction_reversal":d_original*d_filtered<0,
                "weather_winning_held_years_original":int(original["weather_wins_of_3"]),
                "weather_winning_held_years_training_sensitivity":int(filtered["weather_wins_of_3"]),
                "weather_winning_held_years_change":(
                    int(filtered["weather_wins_of_3"])-int(original["weather_wins_of_3"])),
                "individual_year_MAE_values_available_in_source":False,
                "training_only_sensitivity":True,
                "test_years_independently_blind":False,
            })
    high=event[("high_load","ridge")]; highh=event[("high_load","huber")]
    if int(high["pooled_persistent_days"])!=142 or int(high["episodes"])!=19:
        raise ValueError("Original SRP high-load denominator changed")
    if number(high,"weather_minus_calendar_MAE_MW")<=0 or number(highh,"weather_minus_calendar_MAE_MW")>=0:
        raise ValueError("Expected Ridge/Huber high-load directional disagreement")
    return {
        "source_scope":"committed aggregate CSV source-only retrospective inspection",
        "test_years_inspected":"2023–2025",
        "annual_ba_target_summaries":len(ann),
        "immutable_peak_model_summaries":len(peakrows),
        "srp_persistent_event_summaries":len(event),
        "annual_weather_mae_better_ba_target_groups":sum(
            number(r,"weather_minus_baseline_MAE_MW")<0 for r in ann.values()),
        "srp_original_ridge_annual_peak_delta_mw":number(peakrows[("SRP","original","ridge")],"weather_minus_calendar_MAE_MW"),
        "srp_original_huber_annual_peak_delta_mw":number(peakrows[("SRP","original","huber")],"weather_minus_calendar_MAE_MW"),
        "srp_persistent_high_load_days":142,
        "srp_persistent_high_load_episodes":19,
        "srp_persistent_high_load_ridge_delta_mw":number(high,"weather_minus_calendar_MAE_MW"),
        "srp_persistent_high_load_huber_delta_mw":number(highh,"weather_minus_calendar_MAE_MW"),
        "srp_persistent_event_contrasts":srp_event_contrasts,
        "source_flagged_training_sensitivity":source_training_sensitivity,
        "outcome_underforecast_fraction_recomputed":False,
        "note":"Signed underforecast fraction requires date-level paired predictions; not present in these three aggregate CSVs.",
        "weather_is_realized_era5":True,
        "geography_approved":False,"blind_test":False,
        "prospective_forecast_validation":False,
    }

def markdown(r):
    return (
        "# C2 E3 committed retrospective evidence cross-check\n\n"
        "**Actual committed aggregate CSVs only; no refit or new empirical training.**\n\n"
        f"- {r['annual_ba_target_summaries']} BA×target annual mean summary rows; "
        f"{r['annual_weather_mae_better_ba_target_groups']}/12 show lower mean MAE with realized ERA5. "
        "This is **not** the count of individual winning held-year folds.\n"
        f"- SRP whole-year peak: Ridge ΔMAE **{r['srp_original_ridge_annual_peak_delta_mw']:+.3f} MW**, "
        f"Huber ΔMAE **{r['srp_original_huber_annual_peak_delta_mw']:+.3f} MW**.\n"
        f"- SRP persistent observed high-load days: {r['srp_persistent_high_load_days']} days / "
        f"{r['srp_persistent_high_load_episodes']} episodes; Ridge ΔMAE "
        f"**{r['srp_persistent_high_load_ridge_delta_mw']:+.3f} MW**, Huber ΔMAE "
        f"**{r['srp_persistent_high_load_huber_delta_mw']:+.3f} MW**.\n\n"
        "- The separate source-flagged *training-only* sensitivity is recorded in `summary.json` "
        "for all four BAs and both estimators; no test records are asserted cleaned, "
        "and a difference between independently fitted model-pair MAEs is not a causal treatment effect.\n\n"
        "**CRITICAL:** Annual and persistent high-load figures refer to **different denominator cohorts**. "
        "Do not subtract them or treat the event subset as independent of the annual set. "
        "No daily-level signed underforecast fraction can be recomputed from these aggregate tables; "
        "prior 100% SRP high-load Huber underforecast claims remain attributable only to "
        "the separate original date-level audit, not verified by this cross-check.\n\n"
        "All comparisons are on already inspected 2023–2025 load observations with realized "
        "candidate-area ERA5, not issued weather, certified BA geography or a blind forward forecast.\n"
    )

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",default=".")
    p.add_argument("--out",required=True)
    a=p.parse_args()
    root=Path(a.root)
    r=audit(read(root/ANNUAL),read(root/PEAK),read(root/PERSIST))
    dst=Path(a.out)
    if dst.exists():raise FileExistsError("Refuse to overwrite existing results")
    dst.mkdir(parents=True)
    (dst/"summary.json").write_text(json.dumps(r,indent=2)+"\n")
    (dst/"README.md").write_text(markdown(r))
    print(markdown(r))
if __name__=="__main__":main()
