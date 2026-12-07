"""C2 E3 B: matched-date Ridge-versus-Huber *descriptive* contrasts.

Inputs are authenticated only as a caller-supplied normalized CSV digest.
This does NOT independently authenticate the original frozen prediction ZIP.
Only compare the two estimators on exactly the SAME BA/UTC-day/target/event
keys; preserve absent-model rows in a coverage audit. Calendar-vs-weather
pairs within an estimator do not require Ridge-Huber co-presence.
"""
import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from scripts.c2_e3_original_episode_day_signed_error import (
    COLUMNS, EXPECTED_ORIGINAL_ROWS, evaluate, normalized_csv_provenance,
)

def compare(rows, *, expected_rows=EXPECTED_ORIGINAL_ROWS):
    # Validates date/event/episode continuity, duplicate rows, source flags,
    # cross-event predictions and consistency of original observations.
    evaluate(rows, expected_rows=expected_rows, require_both_estimators=False)
    keyed=defaultdict(dict)
    for r in rows:
        k=(r["ba"],r["utc_day"],r["target"],r["event"])
        keyed[k][r["estimator"]]=r
    groups=defaultdict(lambda:{"matched":[],"ridge_only":0,"huber_only":0})
    for (ba,utc_day,target,event),models in sorted(keyed.items()):
        dst=groups[(ba,target,event)]
        if set(models)!={"ridge","huber"}:
            if set(models)=={"ridge"}:
                dst["ridge_only"]+=1
            elif set(models)=={"huber"}:
                dst["huber_only"]+=1
            else:
                raise ValueError("Invalid estimator membership after validated intake")
            continue
        ridge=models["ridge"]
        huber=models["huber"]
        # original evaluation validates actual/episode/flag consistency.
        actual=float(ridge["actual_demand_mw"])
        def metrics(row):
            base=float(row["calendar_prediction_mw"])-actual
            wx=float(row["weather_prediction_mw"])-actual
            return {
                "calendar_abs_error":abs(base),
                "weather_abs_error":abs(wx),
                "weather_minus_calendar_abs_error":abs(wx)-abs(base),
                "weather_signed_error":wx,
            }
        dst["matched"].append((utc_day,ridge["episode_id"],metrics(ridge),metrics(huber)))
    results=[]
    for (ba,target,event),group in sorted(groups.items()):
        matched=group["matched"]
        n=len(matched)
        if n:
            # The same matched physical-day/event keys form both denominators.
            ridge_delta=sum(r["weather_minus_calendar_abs_error"] for _,_,r,_ in matched)/n
            huber_delta=sum(h["weather_minus_calendar_abs_error"] for _,_,_,h in matched)/n
            contrast=huber_delta-ridge_delta
            ridge_wx=sum(r["weather_abs_error"] for _,_,r,_ in matched)/n
            huber_wx=sum(h["weather_abs_error"] for _,_,_,h in matched)/n
            ridgeless=sum(r["weather_signed_error"]<0 for _,_,r,_ in matched)
            huberless=sum(h["weather_signed_error"]<0 for _,_,_,h in matched)
        else:
            ridge_delta=huber_delta=contrast=ridge_wx=huber_wx=None
            ridgeless=huberless=None
        # Leave-one-source-episode-out: remove *all* its matched dates from
        # both estimators. This is descriptive dependence sensitivity, not CI.
        source_episode_effects=defaultdict(list)
        for day,episode,r,h in matched:
            source_episode_effects[(day[:4],episode)].append(
                h["weather_minus_calendar_abs_error"]-
                r["weather_minus_calendar_abs_error"])
        loo=[]
        if len(source_episode_effects)>=2:
            all_effect=sum(sum(v) for v in source_episode_effects.values())
            for (year,episode),values in sorted(source_episode_effects.items()):
                remaining=n-len(values)
                if remaining<=0:
                    continue
                contrast_after=(all_effect-sum(values))/remaining
                loo.append({
                    "year":int(year),
                    "episode_id":episode,
                    "excluded_matched_days":len(values),
                    "remaining_matched_days":remaining,
                    "remaining_huber_minus_ridge_augmentation_delta_mae_mw":
                        contrast_after,
                    "change_from_full_matched_contrast_mw":
                        contrast_after-contrast,
                    "direction_changes_from_full_matched_contrast":
                        (contrast_after*contrast<0),
                })
        # Calendar-year heterogeneity uses the SAME matched keys and a
        # common denominator for both estimators, never year-mean MAE from
        # unmatched model cohorts. No blind inference from inspected years.
        by_year=defaultdict(list)
        for day,episode,r,h in matched:
            by_year[int(day[:4])].append((r,h))
        year_strata=[]
        for year,values in sorted(by_year.items()):
            count=len(values)
            ridge_year=sum(r["weather_minus_calendar_abs_error"]
                           for r,_ in values)/count
            huber_year=sum(h["weather_minus_calendar_abs_error"]
                           for _,h in values)/count
            year_strata.append({
                "year":year,
                "matched_days":count,
                "ridge_delta_mae_mw":ridge_year,
                "huber_delta_mae_mw":huber_year,
                "huber_minus_ridge_delta_mae_mw":huber_year-ridge_year,
            })
        year_deletion=[]
        if len(by_year)>=2:
            for year,values in sorted(by_year.items()):
                excluded=len(values)
                retained=n-excluded
                retained_ridge=(sum(
                    r["weather_minus_calendar_abs_error"] for _,_,r,_ in matched)
                    -sum(r["weather_minus_calendar_abs_error"] for r,_ in values))/retained
                retained_huber=(sum(
                    h["weather_minus_calendar_abs_error"] for _,_,_,h in matched)
                    -sum(h["weather_minus_calendar_abs_error"] for _,h in values))/retained
                heldout_contrast=retained_huber-retained_ridge
                year_deletion.append({
                    "excluded_year":year,
                    "excluded_matched_days":excluded,
                    "remaining_matched_days":retained,
                    "remaining_huber_minus_ridge_delta_mae_mw":heldout_contrast,
                    "direction_reversal_vs_full":heldout_contrast*contrast<0,
                })
        total=n+group["ridge_only"]+group["huber_only"]
        results.append({
            "ba":ba,"target":target,"event":event,
            "matched_ba_utc_date_target_event_keys":n,
            "source_event_keys_total":total,
            "ridge_only_keys":group["ridge_only"],
            "huber_only_keys":group["huber_only"],
            "matched_key_coverage_fraction":n/total,
            "matched_year_strata":year_strata,
            "leave_one_test_year_out":year_deletion,
            "cross_year_heterogeneity_is_descriptive":True,
            "source_episode_segments_on_matched_keys":len(source_episode_effects),
            "matched_leave_one_episode_out":loo,
            "max_abs_matched_episode_influence_mw":(
                max(abs(v["change_from_full_matched_contrast_mw"]) for v in loo)
                if loo else None),
            "matched_leave_one_episode_out_direction_reversal_count":sum(
                v["direction_changes_from_full_matched_contrast"] for v in loo),
            "all_leave_one_episode_out_same_direction_as_full":(
                not any(v["direction_changes_from_full_matched_contrast"] for v in loo)
                if loo and contrast != 0 else None),
            "episode_influence_is_descriptive_not_a_calibrated_interval":True,
            "ridge_delta_mae_mw_on_matched_keys":ridge_delta,
            "huber_delta_mae_mw_on_matched_keys":huber_delta,
            "huber_minus_ridge_weather_augmentation_delta_mae_mw":contrast,
            "ridge_weather_mae_mw_on_matched_keys":ridge_wx,
            "huber_weather_mae_mw_on_matched_keys":huber_wx,
            "ridge_weather_underforecast_fraction":ridgeless/n if n else None,
            "huber_weather_underforecast_fraction":huberless/n if n else None,
            "estimator_contrast_is_descriptive_not_a_causal_treatment_effect":True,
            "same_date_estimator_presence_verified":True,
            "formally_independent_weather_episodes_verified":False,
            "formal_confidence_interval_admitted":False,
            "original_prediction_archive_authenticated":False,
            "blind_heldout_evaluation":False,
        })
    return results

def run(csv_path,sha256,out,*,expected_rows=EXPECTED_ORIGINAL_ROWS):
    csv_path=Path(csv_path)
    digest=hashlib.sha256(csv_path.read_bytes()).hexdigest()
    if digest!=sha256:
        raise ValueError("Normalized ledger SHA-256 mismatch")
    with csv_path.open(newline="",encoding="utf-8-sig") as f:
        rd=csv.DictReader(f)
        if not set(COLUMNS).issubset(rd.fieldnames or ()):
            raise ValueError("Missing normalized ledger columns")
        rows=list(rd)
    result=compare(rows,expected_rows=expected_rows)
    out=Path(out)
    if out.exists():
        raise FileExistsError("Refuse to overwrite prior model contrast results")
    out.parent.mkdir(parents=True,exist_ok=True)
    report={**normalized_csv_provenance(digest),
            "method":"same_BA_UTC_day_target_event_Ridge_Huber_pairing",
            "total_input_ledger_model_event_rows":len(rows),
            "result_groups":result,
            "has_verified_frozen_zip_source_lineage":False,
            "new_empirical_result_without_original_archive":False}
    with out.open("x",encoding="utf-8") as f:
        json.dump(report,f,indent=2)
        f.write("\n")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",required=True)
    p.add_argument("--sha256",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    print(json.dumps(run(a.csv,a.sha256,a.out),indent=2))

if __name__=="__main__":
    main()
