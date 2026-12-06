import unittest
from scripts.c2_e3_original_episode_day_signed_error import evaluate,episode_influence,duration_stratified_errors,cohort_denominator_audit,normalized_csv_provenance

def row(day,est="huber",event="high_load",episode="ep",base=70,weather=80):
    return dict(ba="SRP",utc_day=day,target="peak",estimator=est,event=event,episode_id=episode,
      actual_demand_mw="100",calendar_prediction_mw=str(base),
      weather_prediction_mw=str(weather),source_flagged="False")
class TestOriginalEpisodeDay(unittest.TestCase):
    def test_two_day_episode_metrics_are_paired(self):
        a=evaluate([row("2024-07-01"),row("2024-07-02")],expected_rows=2)
        self.assertEqual(a[0]["episodes"],1)
        self.assertEqual(a[0]["paired_days"],2)
        self.assertEqual(a[0]["weather"]["underforecast_fraction"],1)
        self.assertEqual(a[0]["weather_minus_calendar_mae_mw"],-10)
        self.assertFalse(a[0]["blind_validation"])
    def test_reject_missing_original_denominator(self):
        with self.assertRaisesRegex(ValueError,"row count"):evaluate([row("2024-07-01")])
    def test_reject_wrong_year(self):
        with self.assertRaisesRegex(ValueError,"Outside inspected"):
            evaluate([row("2027-07-01"),row("2027-07-02")],expected_rows=2)
    def test_reject_noncontiguous_episode(self):
        with self.assertRaisesRegex(ValueError,"Noncontiguous"):
            evaluate([row("2024-07-01"),row("2024-07-03")],expected_rows=2)
    def test_reject_duplicate_label(self):
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            evaluate([row("2024-07-01"),row("2024-07-01")],expected_rows=2)
    def test_reject_anonymous_episode(self):
        with self.assertRaisesRegex(ValueError,"Episode must be sourced"):
            evaluate([row("2024-07-01",episode=""),row("2024-07-02",episode="")],expected_rows=2)
    def test_reject_ambiguous_source_flag(self):
        a=row("2024-07-01");a["source_flagged"]=""
        with self.assertRaisesRegex(ValueError,"explicit boolean"):
            evaluate([a,row("2024-07-02")],expected_rows=2)
    def test_ridge_huber_shared_observation_must_agree(self):
        rows=[row("2024-07-01"),row("2024-07-02"),
              row("2024-07-01",est="ridge"),row("2024-07-02",est="ridge")]
        self.assertEqual(len(evaluate(rows,expected_rows=4,require_both_estimators=True)),2)
        rows[2]["actual_demand_mw"]="101"
        with self.assertRaisesRegex(ValueError,"physical BA/date/target"):
            evaluate(rows,expected_rows=4,require_both_estimators=True)
    def test_within_estimator_pairs_do_not_require_other_estimator(self):
        rows=[row("2024-07-01"),row("2024-07-02")]
        result=evaluate(rows,expected_rows=2,require_both_estimators=False)
        self.assertEqual(result[0]["paired_days"],2)
        denominators=cohort_denominator_audit(rows,expected_rows=2)
        self.assertEqual(denominators["within_estimator_calendar_weather_pairs"],2)
        self.assertEqual(denominators["event_day_keys_with_single_estimator"],2)
        self.assertEqual(denominators["event_day_keys_with_both_estimators"],0)
        self.assertFalse(denominators["ridge_huber_pairing_required_for_within_estimator_audit"])
    def test_optional_ridge_huber_completeness_reports_both(self):
        rows=[row("2024-07-01"),row("2024-07-02"),
              row("2024-07-01",est="ridge"),row("2024-07-02",est="ridge")]
        denominators=cohort_denominator_audit(rows,expected_rows=4)
        self.assertEqual(denominators["event_day_keys_with_both_estimators"],2)
        self.assertEqual(denominators["event_day_keys_with_single_estimator"],0)
        evaluate(rows,expected_rows=4,require_both_estimators=True)
    def test_missing_estimator_pair_is_rejected_for_real_ledger(self):
        with self.assertRaisesRegex(ValueError,"Missing Ridge/Huber"):
            evaluate([row("2024-07-01"),row("2024-07-02")],
                     expected_rows=2,require_both_estimators=True)
    def test_cross_estimator_source_flag_mismatch_rejected(self):
        rows=[row("2024-07-01"),row("2024-07-02"),
              row("2024-07-01",est="ridge"),row("2024-07-02",est="ridge")]
        rows[3]["source_flagged"]="True"
        with self.assertRaisesRegex(ValueError,"physical BA/date/target"):
            evaluate(rows,expected_rows=4,require_both_estimators=True)
    def test_leave_one_episode_out_and_source_flag_sensitivity(self):
        rows=[
            row("2024-07-01",episode="a",base=80,weather=90),
            row("2024-07-02",episode="a",base=80,weather=90),
            row("2024-08-01",episode="b",base=80,weather=70),
            row("2024-08-02",episode="b",base=80,weather=70),
        ]
        rows[2]["source_flagged"]="True"
        result=episode_influence(rows,expected_rows=4)[0]
        self.assertEqual(result["paired_days"],4)
        self.assertEqual(result["independent_episodes"],2)
        self.assertEqual(result["original_delta_mae_mw"],0)
        self.assertEqual(result["unflagged_days"],3)
        self.assertAlmostEqual(result["unflagged_delta_mae_mw"],-10/3)
        self.assertEqual(result["max_abs_leave_one_episode_influence_mw"],10)
        self.assertEqual(len(result["leave_one_episode_out"]),2)
        self.assertFalse(result["formal_cluster_interval_admitted"])
    def test_one_episode_does_not_invent_leave_one_out(self):
        data=[row("2024-07-01"),row("2024-07-02")]
        result=episode_influence(data,expected_rows=2)[0]
        self.assertIsNone(result["max_abs_leave_one_episode_influence_mw"])
        self.assertEqual(result["leave_one_episode_out"],[])
    def test_duration_groups_preserve_whole_episodes_and_day_weights(self):
        rows=[]
        for episode,start,n,base,weather in [
                ("short",1,2,70,80),("medium",10,5,70,90),
                ("long",20,8,70,70)]:
            for day in range(start,start+n):
                rows.append(row("2024-07-%02d"%day,episode=episode,
                                base=base,weather=weather))
        result=duration_stratified_errors(rows,expected_rows=15)
        self.assertEqual({r["duration"] for r in result},{"2-3d","4-7d","8+d"})
        values={r["duration"]:r for r in result}
        self.assertEqual([values[k]["paired_days"] for k in ("2-3d","4-7d","8+d")],
                         [2,5,8])
        self.assertEqual(sum(r["independent_episodes"] for r in result),3)
        self.assertEqual(values["2-3d"]["weather_underforecast_fraction"],1)
        self.assertEqual(values["4-7d"]["weather_minus_calendar_mae_mw"],-20)
        self.assertFalse(values["8+d"]["confidence_interval_admitted"])
    def test_same_episode_id_other_year_is_distinct(self):
        rows=[row("2023-07-01"),row("2023-07-02"),
              row("2024-07-01"),row("2024-07-02")]
        result=duration_stratified_errors(rows,expected_rows=4)[0]
        self.assertEqual(result["independent_episodes"],2)
    def test_overlapping_event_labels_same_physical_day_consistent(self):
        rows=[row("2024-07-01",event="cold"),
              row("2024-07-02",event="cold"),
              row("2024-07-01",event="high_load"),
              row("2024-07-02",event="high_load")]
        self.assertEqual(len(evaluate(rows,expected_rows=4)),2)
        # Changing the same observed peak in just one event category
        # is not permitted even when neither row is a duplicate key.
        rows[2]["actual_demand_mw"]="101"
        with self.assertRaisesRegex(ValueError,"physical BA/date/target"):
            evaluate(rows,expected_rows=4)
    def test_overlapping_event_source_flag_consistent(self):
        rows=[row("2024-07-01",event="cold"),
              row("2024-07-02",event="cold"),
              row("2024-07-01",event="warm"),
              row("2024-07-02",event="warm")]
        rows[3]["source_flagged"]="True"
        with self.assertRaisesRegex(ValueError,"physical BA/date/target"):
            evaluate(rows,expected_rows=4)
    def test_model_and_event_row_counts_not_independent_days(self):
        rows=[]
        for estimator in ("ridge","huber"):
            for event in ("cold","high_load"):
                rows += [row("2024-07-01",est=estimator,event=event),
                         row("2024-07-02",est=estimator,event=event)]
        audit=cohort_denominator_audit(rows,expected_rows=8)
        self.assertEqual(audit["ledger_model_event_rows"],8)
        self.assertEqual(audit["unique_ba_day_target_event_keys"],4)
        self.assertEqual(audit["unique_physical_ba_day_target_keys"],2)
        self.assertEqual(audit["physical_ba_day_target_keys_in_multiple_event_categories"],2)
        self.assertEqual(audit["unique_sourced_event_ids_by_ba_year_target_event"],2)
        self.assertFalse(audit["formal_independence_assumption_admitted"])
    def test_same_ba_calendar_day_across_targets_not_independent_days(self):
        rows=[]
        for target in ("peak","p95","mean"):
            for day in ("2024-07-01","2024-07-02"):
                r=row(day,est="huber",event="high_load")
                r["target"]=target
                rows.append(r)
        audit=cohort_denominator_audit(rows,expected_rows=6)
        self.assertEqual(audit["ledger_model_event_rows"],6)
        self.assertEqual(audit["unique_ba_utc_calendar_days"],2)
        self.assertEqual(audit["unique_ba_utc_days_in_multiple_targets"],2)
        self.assertEqual(audit["unique_physical_ba_day_target_keys"],6)
        self.assertEqual(audit["ba_denominators"][0]["unique_utc_calendar_days"],2)
    def test_estimators_events_and_targets_do_not_inflate_ba_calendar_days(self):
        rows=[]
        for target in ("peak","p95"):
            for estimator in ("ridge","huber"):
                for event in ("cold","high_load"):
                    for day in ("2024-07-01","2024-07-02"):
                        r=row(day,est=estimator,event=event)
                        r["target"]=target
                        rows.append(r)
        audit=cohort_denominator_audit(rows,expected_rows=16)
        self.assertEqual(audit["ledger_model_event_rows"],16)
        self.assertEqual(audit["unique_ba_utc_calendar_days"],2)
        self.assertEqual(audit["unique_physical_ba_day_target_keys"],4)
        self.assertEqual(audit["unique_ba_day_target_event_keys"],8)
        self.assertEqual(audit["event_day_keys_with_both_estimators"],8)
    def test_original_negative_demand_retained_with_qa_counter(self):
        rows=[row("2023-07-01"),row("2023-07-02")]
        rows[0]["actual_demand_mw"]="-20"
        rows[0]["source_flagged"]="True"
        result=evaluate(rows,expected_rows=2)[0]
        self.assertEqual(result["paired_days"],2)
        self.assertEqual(result["nonpositive_observed_days"],1)
        self.assertEqual(result["source_flagged_days"],1)
        self.assertAlmostEqual(result["weather"]["mae_mw"],(100+20)/2)
        duration=duration_stratified_errors(rows,expected_rows=2)[0]
        self.assertEqual(duration["nonpositive_observed_days"],1)
    def test_finite_negative_model_predictions_not_deleted(self):
        rows=[row("2024-07-01",base=-4,weather=-9),row("2024-07-02")]
        result=evaluate(rows,expected_rows=2)[0]
        self.assertEqual(result["negative_calendar_prediction_days"],1)
        self.assertEqual(result["negative_weather_prediction_days"],1)
        self.assertEqual(result["paired_days"],2)
    def test_nonfinite_predictions_still_rejected(self):
        rows=[row("2024-07-01"),row("2024-07-02")]
        rows[0]["weather_prediction_mw"]="nan"
        with self.assertRaisesRegex(ValueError,"Nonfinite"):
            evaluate(rows,expected_rows=2)
    def test_same_model_prediction_cannot_change_with_event_label(self):
        rows=[row("2024-07-01",event="cold"),
              row("2024-07-02",event="cold"),
              row("2024-07-01",event="high_load"),
              row("2024-07-02",event="high_load")]
        rows[2]["weather_prediction_mw"]="91"
        with self.assertRaisesRegex(ValueError,"conflicting calendar/weather predictions"):
            evaluate(rows,expected_rows=4)
    def test_different_models_can_predict_different_values(self):
        rows=[row("2024-07-01"),row("2024-07-02"),
              row("2024-07-01",est="ridge",base=50,weather=40),
              row("2024-07-02",est="ridge",base=50,weather=40)]
        result=evaluate(rows,expected_rows=4,require_both_estimators=True)
        self.assertEqual(len(result),2)
    def test_normalized_csv_digest_never_authenticates_original_archive(self):
        p=normalized_csv_provenance("a"*64)
        self.assertEqual(p["normalized_csv_sha256"],"a"*64)
        self.assertEqual(p["admission"],
                         "normalized_csv_descriptive_audit_only_unverified_source")
        self.assertFalse(p["frozen_original_archive_sha256_verified"])
        self.assertFalse(p["normalization_lineage_verified_against_original_archive"])
        self.assertFalse(p["independent_source_admission"])
if __name__=="__main__":unittest.main()
