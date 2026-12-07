"""Synthetic-only B matched-estimator diagnostics; no original ZIP recovered."""
import unittest
from scripts.c2_e3_b_matched_estimator_contrasts import compare

def row(date,est,episode="e1",actual=100,calendar=90,weather=95,flag="False"):
    return {"ba":"SRP","utc_day":date,"target":"peak","estimator":est,
            "event":"high_load","episode_id":episode,
            "actual_demand_mw":str(actual),"calendar_prediction_mw":str(calendar),
            "weather_prediction_mw":str(weather),"source_flagged":flag}

class TestMatchedEstimatorContrasts(unittest.TestCase):
    def test_complete_matching_computes_common_date_contrast(self):
        r=[]
        for date in ("2024-07-01","2024-07-02"):
            r.extend([row(date,"ridge",calendar=90,weather=95),
                      row(date,"huber",calendar=92,weather=99)])
        a=compare(r,expected_rows=4)
        self.assertEqual(len(a),1)
        z=a[0]
        self.assertEqual(z["matched_ba_utc_date_target_event_keys"],2)
        self.assertEqual(z["ridge_only_keys"],0)
        self.assertEqual(z["huber_only_keys"],0)
        self.assertEqual(z["ridge_delta_mae_mw_on_matched_keys"],-5)
        self.assertEqual(z["huber_delta_mae_mw_on_matched_keys"],-7)
        self.assertEqual(z["huber_minus_ridge_weather_augmentation_delta_mae_mw"],-2)
        self.assertEqual(z["huber_weather_underforecast_fraction"],1)
        self.assertFalse(z["original_prediction_archive_authenticated"])
        self.assertFalse(z["formal_confidence_interval_admitted"])

    def test_unmatched_dates_excluded_and_reported(self):
        r=[]
        for date in ("2024-07-01","2024-07-02","2024-07-04","2024-07-05"):
            r.append(row(date,"ridge",episode="e1" if date<"2024-07-04" else "e2",
                         calendar=90,weather=95 if date<"2024-07-04" else 200))
        for date in ("2024-07-01","2024-07-02"):
            r.append(row(date,"huber",calendar=92,weather=99))
        z=compare(r,expected_rows=6)[0]
        self.assertEqual(z["matched_ba_utc_date_target_event_keys"],2)
        self.assertEqual(z["ridge_only_keys"],2)
        self.assertAlmostEqual(z["matched_key_coverage_fraction"],0.5)
        self.assertEqual(z["ridge_delta_mae_mw_on_matched_keys"],-5)
        self.assertEqual(z["huber_delta_mae_mw_on_matched_keys"],-7)

    def test_mismatched_actuals_do_not_pass_intake(self):
        r=[]
        for date in ("2024-07-01","2024-07-02"):
            r.extend([row(date,"ridge"),row(date,"huber",actual=101)])
        with self.assertRaisesRegex(ValueError,"conflicting actual"):
            compare(r,expected_rows=4)

    def test_no_cross_estimator_pairing_not_fabricated(self):
        r=[row("2024-07-01","ridge"),row("2024-07-02","ridge")]
        z=compare(r,expected_rows=2)[0]
        self.assertEqual(z["matched_ba_utc_date_target_event_keys"],0)
        self.assertIsNone(z["huber_minus_ridge_weather_augmentation_delta_mae_mw"])
        self.assertEqual(z["ridge_only_keys"],2)
        self.assertEqual(z["matched_key_coverage_fraction"],0)

if __name__=="__main__":
    unittest.main()
