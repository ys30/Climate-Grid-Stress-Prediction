"""Strict E3 forecasting as-of vs post-hoc ERA5 separation (synthetic)."""
import unittest
from scripts.c2_e3_feature_availability_gate import audit

def rec(**kw):
    r=dict(ba="CISO",target_utc="2024-07-01T12:00:00Z",
       issue_utc="2024-06-30T12:00:00Z",
       weather_valid_utc="2024-07-01T12:00:00Z",
       weather_available_utc="2024-07-02T12:00:00Z",
       weather_kind="era5_reanalysis",claimed_regime="hindsight_oracle")
    r.update(kw)
    return r

class TestE3AsOf(unittest.TestCase):
    def test_era5_hindsight_not_issuetime(self):
        a=audit([rec()])[0]
        self.assertFalse(a["feature_asof_eligible"])
        self.assertFalse(a["operational_forecast_skill_admitted"])
        self.assertEqual(a["year_block"],"previously_inspected_test")
    def test_reanalysis_cannot_be_mislabeled_forecast(self):
        with self.assertRaisesRegex(ValueError,"Non-as-of"):
            audit([rec(claimed_regime="issue_time_candidate")])
    def test_nwp_not_available_at_issue_rejected(self):
        with self.assertRaisesRegex(ValueError,"Non-as-of"):
            audit([rec(weather_kind="nwp_forecast",claimed_regime="issue_time_candidate")])
    def test_nwp_available_at_issue_only_candidate(self):
        a=audit([rec(weather_kind="nwp_forecast",
          weather_available_utc="2024-06-30T11:59:00Z",
          claimed_regime="issue_time_candidate")])[0]
        self.assertTrue(a["feature_asof_eligible"])
        self.assertFalse(a["forecast_issue_provenance_independently_verified"])
        self.assertFalse(a["operational_forecast_skill_admitted"])
    def test_issue_after_target_rejected(self):
        with self.assertRaisesRegex(ValueError,"precede"):
            audit([rec(issue_utc="2024-07-01T12:00:00Z")])
    def test_wrong_weather_valid_hour_rejected(self):
        with self.assertRaisesRegex(ValueError,"match target"):
            audit([rec(weather_valid_utc="2024-07-01T13:00:00Z")])
    def test_duplicate_rejected(self):
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            audit([rec(),rec()])
    def test_year_block_uninspected_not_invented(self):
        for year,expect in ((2020,"development_train"),(2023,"development_validation"),(2025,"previously_inspected_test")):
            a=audit([rec(target_utc=f"{year}-07-01T12:00:00Z",
                         weather_valid_utc=f"{year}-07-01T12:00:00Z",
                         issue_utc=f"{year}-06-30T12:00:00Z",
                         weather_available_utc=f"{year}-07-02T12:00:00Z")])
            self.assertEqual(a[0]["year_block"],expect)
            self.assertFalse(a[0]["blind_test"])
if __name__=="__main__":unittest.main()
