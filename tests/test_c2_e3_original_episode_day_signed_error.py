import unittest
from scripts.c2_e3_original_episode_day_signed_error import evaluate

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
if __name__=="__main__":unittest.main()
