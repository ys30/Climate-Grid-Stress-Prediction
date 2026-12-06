"""C2 E3 paired episode-day signed-error re-audit from ORIGINAL recovered rows.

Fail-closed provenance: require digest-pinned normalized CSV and expected row
count. The digest identifies only the supplied normalized CSV, not an original
source ZIP or its lineage. This scorer does not authenticate frozen original
archive bytes. No original daily empirical claims until independent recovery.
"""
import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from datetime import date
from pathlib import Path

COLUMNS=("ba","utc_day","target","estimator","event","episode_id","actual_demand_mw",
         "calendar_prediction_mw","weather_prediction_mw","source_flagged")
BAS={"AZPS","BPAT","CISO","SRP"}
ESTIMATORS={"ridge","huber"}
EVENTS={"cold","warm","high_load"}
TARGETS={"peak","p95","mean"}
EXPECTED_ORIGINAL_ROWS=7626

def flag(value):
    if value not in ("True","False","true","false","1","0"):
        raise ValueError("Source flagged status must be explicit boolean")
    return value.lower() in ("true","1")

def evaluate(rows,*,expected_rows=EXPECTED_ORIGINAL_ROWS, require_both_estimators=False):
    if len(rows)!=expected_rows:
        raise ValueError(f"Wrong paired ledger row count: {len(rows)} != {expected_rows}")
    by_group=defaultdict(list)
    seen=set()
    episodes=defaultdict(list)
    same_target_observations={}
    physical_day_observations={}
    physical_model_predictions={}
    estimator_membership=defaultdict(set)
    for line,r in enumerate(rows,2):
        try:
            if not set(COLUMNS).issubset(r):
                raise ValueError("Missing required paired-ledger columns")
            ba,target,est,event=r["ba"],r["target"],r["estimator"],r["event"]
            if ba not in BAS or target not in TARGETS or est not in ESTIMATORS or event not in EVENTS:
                raise ValueError("Unregistered BA/estimator/event")
            day=date.fromisoformat(r["utc_day"])
            if day.year not in (2023,2024,2025):
                raise ValueError("Outside inspected historical evaluation years")
            episode=r["episode_id"]
            if not episode:raise ValueError("Episode must be sourced, not inferred")
            k=(ba,day,target,est,event)
            if k in seen:raise ValueError("Duplicate same-estimator BA/day/event")
            seen.add(k)
            actual=float(r["actual_demand_mw"])
            base=float(r["calendar_prediction_mw"])
            weather=float(r["weather_prediction_mw"])
            # Preserve finite original negative/zero demand or predictions:
            # these are source/model anomalies for sensitivity analysis, not
            # grounds for silently excluding the physical test date.
            if not all(map(math.isfinite,(actual,base,weather))):
                raise ValueError("Nonfinite original source or model prediction")
            source_flagged=flag(r["source_flagged"])
            # The same BA/date/target can appear in several OVERLAPPING event
            # strata. Its original load and source QA may not change with
            # event label or model. Avoid silently treating conflicting
            # versions of one physical source day as independent evidence.
            physical=(ba,day,target)
            physical_fingerprint=(actual,source_flagged)
            if (physical in physical_day_observations and
                    physical_day_observations[physical] != physical_fingerprint):
                raise ValueError("Same physical BA/date/target has conflicting actual or source flag")
            physical_day_observations[physical]=physical_fingerprint
            # Different event labels are overlapping slices of the SAME
            # already fitted model predictions, never independent forecasts.
            model_key=(ba,day,target,est)
            model_predictions=(base,weather)
            if (model_key in physical_model_predictions and
                    physical_model_predictions[model_key] != model_predictions):
                raise ValueError("Same BA/date/target/estimator has conflicting calendar/weather predictions across event labels")
            physical_model_predictions[model_key]=model_predictions
            # Compare Ridge/Huber only on identical source targets/events.
            shared=(ba,day,target,event)
            fingerprint=(actual,episode,source_flagged)
            if shared in same_target_observations and same_target_observations[shared]!=fingerprint:
                raise ValueError("Ridge/Huber source target or episode/flag mismatch")
            same_target_observations[shared]=fingerprint
            estimator_membership[shared].add(est)
            entry={"ba":ba,"day":day,"year":day.year,"target":target,"estimator":est,"event":event,
                   "episode":episode,"actual":actual,"base":base,"weather":weather,
                   "source_flagged":source_flagged}
            by_group[(ba,target,event,est)].append(entry)
            episodes[(ba,target,event,est,day.year,episode)].append(day)
        except (ValueError,TypeError,KeyError,OverflowError) as err:
            raise ValueError(f"Original paired CSV row {line}: {err}") from err
    if require_both_estimators:
        missing=[key for key,estimators in estimator_membership.items()
                 if estimators != ESTIMATORS]
        if missing:
            raise ValueError(f"Missing Ridge/Huber pair on {len(missing)} sourced days; first={missing[0]}")
    # Each frozen episode must be a contiguous run >= 2 dates, and cannot
    # share an episode identifier with a second discontinuous cluster.
    for key,days in episodes.items():
        ordered=sorted(days)
        if len(ordered)<2 or len(set(ordered))!=len(ordered) or any(
            (b-a).days!=1 for a,b in zip(ordered,ordered[1:])):
            raise ValueError(f"Noncontiguous or singleton sourced episode: {key}")
    reports=[]
    for (ba,target,event,est),group in sorted(by_group.items()):
        baseline=[r["base"]-r["actual"] for r in group]
        challenger=[r["weather"]-r["actual"] for r in group]
        def metrics(errors):
            return {"mae_mw":sum(map(abs,errors))/len(errors),
                "mean_signed_error_mw":sum(errors)/len(errors),
                "underforecast_days":sum(e<0 for e in errors),
                "underforecast_fraction":sum(e<0 for e in errors)/len(errors),
                "mean_underforecast_magnitude_mw":(
                    sum(-e for e in errors if e<0)/sum(e<0 for e in errors)
                    if any(e<0 for e in errors) else 0)}
        ekeys={(r["year"],r["episode"]) for r in group}
        reports.append({"ba":ba,"target":target,"event":event,"estimator":est,
                        "paired_days":len(group),"episodes":len(ekeys),
                        "source_flagged_days":sum(r["source_flagged"] for r in group),
                        "nonpositive_observed_days":sum(r["actual"]<=0 for r in group),
                        "negative_calendar_prediction_days":sum(r["base"]<0 for r in group),
                        "negative_weather_prediction_days":sum(r["weather"]<0 for r in group),
                        "calendar":metrics(baseline),"weather":metrics(challenger),
                        "weather_minus_calendar_mae_mw":(
                            metrics(challenger)["mae_mw"]-metrics(baseline)["mae_mw"]),
                        "formal_confidence_interval_admitted":False,
                        "blind_validation":False,"issued_weather_forecast_verified":False})
    return reports

def episode_influence(rows, *, expected_rows=EXPECTED_ORIGINAL_ROWS,
                      require_both_estimators=False):
    """Descriptive leave-one-episode-out MAE influence, not a CI or model refit.

    An episode is keyed by BA, year, target, event, estimator and sourced
    episode_id. This function inherits the strict input checks in evaluate().
    """
    evaluate(rows, expected_rows=expected_rows,
             require_both_estimators=require_both_estimators)
    groups=defaultdict(list)
    for r in rows:
        day=date.fromisoformat(r["utc_day"])
        group=(r["ba"],r["target"],r["event"],r["estimator"])
        episode=(day.year,r["episode_id"])
        actual=float(r["actual_demand_mw"])
        base=float(r["calendar_prediction_mw"])
        weather=float(r["weather_prediction_mw"])
        groups[group].append({
            "episode":episode,"delta_day_abs_error":abs(weather-actual)-abs(base-actual),
            "flagged":flag(r["source_flagged"])})
    results=[]
    for (ba,target,event,estimator),items in sorted(groups.items()):
        by_episode=defaultdict(list)
        for item in items:
            by_episode[item["episode"]].append(item["delta_day_abs_error"])
        n=len(items)
        total=sum(i["delta_day_abs_error"] for i in items)
        full=total/n
        leave=[]
        for key,values in sorted(by_episode.items()):
            if len(values)==n:
                continue  # one episode: report LOO as unavailable, not a valid zero
            delta=(total-sum(values))/(n-len(values))
            leave.append({"year":key[0],"episode_id":key[1],"excluded_days":len(values),
                          "remaining_delta_mae_mw":delta,
                          "influence_mw":delta-full})
        unflagged=[i["delta_day_abs_error"] for i in items if not i["flagged"]]
        results.append({
            "ba":ba,"target":target,"event":event,"estimator":estimator,
            "paired_days":n,"independent_episodes":len(by_episode),
            "original_delta_mae_mw":full,
            "unflagged_days":len(unflagged),
            "unflagged_delta_mae_mw":sum(unflagged)/len(unflagged) if unflagged else None,
            "max_abs_leave_one_episode_influence_mw":(max(abs(i["influence_mw"]) for i in leave) if leave else None),
            "leave_one_episode_out":leave,
            "descriptive_only":True,"blind_validation":False,
            "formal_cluster_interval_admitted":False})
    return results

def duration_stratified_errors(rows, *, expected_rows=EXPECTED_ORIGINAL_ROWS,
                               require_both_estimators=False):
    """Within-estimator episode-length subsets, descriptive and nonblind.

    Each sourced episode is entirely assigned to one duration bin, even if
    it spans multiple months. Percentages are event-DAY weighted, with
    independent episode counts reported separately. No statistical CI.
    """
    evaluate(rows, expected_rows=expected_rows,
             require_both_estimators=require_both_estimators)
    episode_rows=defaultdict(list)
    for r in rows:
        day=date.fromisoformat(r["utc_day"])
        key=(r["ba"],r["target"],r["event"],r["estimator"],day.year,r["episode_id"])
        actual=float(r["actual_demand_mw"])
        episode_rows[key].append((
            day,actual,float(r["calendar_prediction_mw"]),
            float(r["weather_prediction_mw"]),flag(r["source_flagged"])))
    buckets=defaultdict(list)
    for key,values in episode_rows.items():
        n=len(values)
        duration="2-3d" if n<=3 else ("4-7d" if n<=7 else "8+d")
        group=(*key[:4],duration)
        for day,actual,base,weather,flagged in values:
            buckets[group].append((key[4],key[5],day,actual,base,weather,flagged))
    out=[]
    for (ba,target,event,estimator,duration),data in sorted(buckets.items()):
        errs_b=[base-actual for _,_,_,actual,base,_,_ in data]
        errs_w=[weather-actual for _,_,_,actual,_,weather,_ in data]
        n=len(data)
        n_under=sum(e<0 for e in errs_w)
        event_ids={(year,episode) for year,episode,*_ in data}
        flagged=sum(item[-1] for item in data)
        out.append({
            "ba":ba,"target":target,"event":event,"estimator":estimator,
            "duration":duration,"paired_days":n,
            "independent_episodes":len(event_ids),
            "source_flagged_days":flagged,
            "nonpositive_observed_days":sum(item[3]<=0 for item in data),
            "negative_calendar_prediction_days":sum(item[4]<0 for item in data),
            "negative_weather_prediction_days":sum(item[5]<0 for item in data),
            "calendar_mae_mw":sum(abs(e) for e in errs_b)/n,
            "weather_mae_mw":sum(abs(e) for e in errs_w)/n,
            "weather_minus_calendar_mae_mw":(
                sum(abs(e) for e in errs_w)-sum(abs(e) for e in errs_b))/n,
            "weather_signed_error_mw":sum(errs_w)/n,
            "weather_underforecast_fraction":n_under/n,
            "weather_underforecast_magnitude_mw":(
                sum(-e for e in errs_w if e<0)/n_under if n_under else 0),
            "descriptive_only":True,
            "confidence_interval_admitted":False,
            "operational_skill_admitted":False})
    return out

def cohort_denominator_audit(rows, *, expected_rows=EXPECTED_ORIGINAL_ROWS):
    """Disclose overlapping targets, events and estimator-level source days.

    BA x UTC date is the count of unique BA calendar days; BA x UTC date
    x target is a *distinct outcome* count, not an independent physical-day
    count. Neither equals a number of independent meteorological episodes.
    """
    evaluate(rows, expected_rows=expected_rows)
    observed=defaultdict(set)
    ba_utc_days=set()
    ba_utc_day_targets=defaultdict(set)
    event_days=set()
    estimators_by_event_day=defaultdict(set)
    episode_keys=set()
    per_ba=defaultdict(lambda:{"ledger_rows":0,"event_day_keys":set(),
                               "utc_days":set(),
                               "physical_day_target_keys":set()})
    for r in rows:
        day=date.fromisoformat(r["utc_day"])
        physical=(r["ba"],day,r["target"])
        ba_day=(r["ba"],day)
        ba_utc_days.add(ba_day)
        ba_utc_day_targets[ba_day].add(r["target"])
        observed[physical].add(r["event"])
        event_day=(r["ba"],day,r["target"],r["event"])
        event_days.add(event_day)
        estimators_by_event_day[event_day].add(r["estimator"])
        episode_keys.add((r["ba"],r["target"],r["event"],day.year,r["episode_id"]))
        stats=per_ba[r["ba"]]
        stats["ledger_rows"]+=1
        stats["utc_days"].add(day)
        stats["event_day_keys"].add(event_day)
        stats["physical_day_target_keys"].add(physical)
    return {
        "ledger_model_event_rows":len(rows),
        "unique_ba_utc_calendar_days":len(ba_utc_days),
        "unique_ba_utc_days_in_multiple_targets":sum(
            len(targets)>1 for targets in ba_utc_day_targets.values()),
        "unique_physical_ba_day_target_keys":len(observed),
        "unique_ba_day_target_event_keys":len(event_days),
        "event_day_keys_with_both_estimators":sum(
            models==ESTIMATORS for models in estimators_by_event_day.values()),
        "event_day_keys_with_single_estimator":sum(
            len(models)==1 for models in estimators_by_event_day.values()),
        "within_estimator_calendar_weather_pairs":len(rows),
        "ridge_huber_pairing_required_for_within_estimator_audit":False,
        "unique_sourced_event_ids_by_ba_year_target_event":len(episode_keys),
        "physical_ba_day_target_keys_in_multiple_event_categories":sum(
            len(v)>1 for v in observed.values()),
        "ba_denominators":[{
            "ba":ba,"model_event_rows":values["ledger_rows"],
            "unique_utc_calendar_days":len(values["utc_days"]),
            "unique_physical_day_target_keys":len(values["physical_day_target_keys"]),
            "unique_event_day_keys":len(values["event_day_keys"]),
        } for ba,values in sorted(per_ba.items())],
        "do_not_sum_event_strata_as_independent_physical_dates":True,
        "blind_test":False,
        "formal_independence_assumption_admitted":False,
    }

def normalized_csv_provenance(digest):
    """Do not mistake an input CSV hash for a recovered original archive."""
    return {
        "admission":"normalized_csv_descriptive_audit_only_unverified_source",
        "normalized_csv_sha256":digest,
        "frozen_original_archive_sha256_verified":False,
        "normalization_lineage_verified_against_original_archive":False,
        "independent_source_admission":False,
    }

def run(csv_path,expected_sha,output):
    path=Path(csv_path)
    if not path.is_file():raise FileNotFoundError(path)
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    if digest!=expected_sha:raise ValueError("Input original ledger SHA-256 mismatch")
    with path.open(newline="",encoding="utf-8-sig") as f:
        rd=csv.DictReader(f)
        if not set(COLUMNS).issubset(rd.fieldnames or ()):
            raise ValueError("Original ledger must be explicitly mapped to frozen schema")
        data=list(rd)
    # Historical 7,626 rows are WITHIN-estimator calendar/weather pairs;
    # neither the frozen count nor source report proves Ridge/Huber completeness.
    # Cross-estimator presence is reported in denominators, not required.
    report=evaluate(data,require_both_estimators=False)
    influence=episode_influence(data,require_both_estimators=False)
    durations=duration_stratified_errors(data,require_both_estimators=False)
    denominator_audit=cohort_denominator_audit(data)
    out=Path(output)
    if out.exists():raise FileExistsError("Refuse output overwrite")
    out.parent.mkdir(parents=True,exist_ok=True)
    # A user-provided normalized CSV digest only checks local file identity.
    # It does NOT establish that original archive bytes were recovered, nor
    # that the normalized rows are mapped faithfully from that archive.
    out.write_text(json.dumps({**normalized_csv_provenance(digest),
          "rows":len(data),"results":report,
          "episode_influence":influence,
          "episode_duration_strata":durations,
          "cohort_denominators":denominator_audit},indent=2)+"\n")
    return report

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--csv",required=True)
    p.add_argument("--sha256",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    print(json.dumps(run(a.csv,a.sha256,a.out),indent=2))
if __name__=="__main__":main()
