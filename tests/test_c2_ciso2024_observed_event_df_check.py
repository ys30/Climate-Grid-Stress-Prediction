"""Synthetic contract tests only; real EIA forecast evidence must come from Actions."""
import csv
import datetime as dt
import tempfile
import unittest
from pathlib import Path
from scripts.c2_ciso2024_observed_event_df_check import evaluate

D=("ba","date_utc","daily_peak_mw","hours")
DF=("ba","date_utc","paired_hours","actual_daily_peak_mw","forecast_daily_peak_mw",
    "signed_peak_error_mw","signed_actual_peak_hour_error_mw")

def fixture(root,*,missing_df=False,revised=False):
    src=Path(root)/"actual.csv"; scored=Path(root)/"scored.csv"
    with src.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=D);w.writeheader()
        for i in range(366):
            day=(dt.date(2024,1,1)+dt.timedelta(days=i)).isoformat()
            peak=600 if i in (247,248) else 100
            w.writerow(dict(ba="CISO",date_utc=day,daily_peak_mw=peak,hours=24))
    with scored.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=DF);w.writeheader()
        for i in ((247,) if missing_df else (247,248)):
            day=(dt.date(2024,1,1)+dt.timedelta(days=i)).isoformat()
            actual=602 if revised and i==248 else 600
            w.writerow(dict(ba="CISO",date_utc=day,paired_hours=24,
                            actual_daily_peak_mw=actual,forecast_daily_peak_mw=actual-30,
                            signed_peak_error_mw=-30,signed_actual_peak_hour_error_mw=-50))
    return src,scored

class TestObservedEventDfCheck(unittest.TestCase):
    def test_matched_day_errors_separate_daily_max_and_actual_peak_hour(self):
        with tempfile.TemporaryDirectory() as d:
            r=evaluate(*fixture(d),threshold_mw=500)
            self.assertEqual(r["persistent_episodes"],1)
            self.assertEqual(r["all_events"]["paired_days"],2)
            self.assertEqual(r["all_events"]["daily_max_difference"]["mae_mw"],30)
            self.assertEqual(r["all_events"]["actual_peak_hour_difference"]["mae_mw"],50)
            self.assertEqual(r["all_events"]["daily_max_difference"]["underforecast_fraction"],1)
    def test_full_episode_coverage_and_denominators(self):
        with tempfile.TemporaryDirectory() as d:
            result=evaluate(*fixture(d),threshold_mw=500)
            self.assertEqual(result["complete_episodes"],1)
            self.assertEqual(result["partially_covered_episodes"],0)
            self.assertEqual(result["uncovered_episodes"],0)
            self.assertEqual(result["episode_coverage"][0]["frozen_duration_days"],2)
            self.assertTrue(result["episode_coverage"][0]["complete_event_coverage"])
    def test_partial_episode_is_never_called_complete(self):
        with tempfile.TemporaryDirectory() as d:
            result=evaluate(*fixture(d,missing_df=True),threshold_mw=500)
            self.assertEqual(result["complete_episodes"],0)
            self.assertEqual(result["partially_covered_episodes"],1)
            self.assertFalse(result["episode_coverage"][0]["complete_event_coverage"])
    def test_revision_mismatch_breaks_complete_coverage(self):
        with tempfile.TemporaryDirectory() as d:
            result=evaluate(*fixture(d,revised=True),threshold_mw=500)
            self.assertEqual(result["complete_episodes"],0)
            self.assertEqual(result["episode_coverage"][0]["source_revision_mismatch_days"],1)
    def test_missing_df_day_not_scored(self):
        with tempfile.TemporaryDirectory() as d:
            r=evaluate(*fixture(d,missing_df=True),threshold_mw=500)
            self.assertEqual(r["all_events"]["paired_days"],1)
            self.assertEqual(r["all_events"]["admissible_days"],1)
            self.assertEqual(r["all_events"]["event_days"],2)
    def test_revision_mismatch_excluded_not_silently_scored(self):
        with tempfile.TemporaryDirectory() as d:
            r=evaluate(*fixture(d,revised=True),threshold_mw=500)
            self.assertEqual(r["all_events"]["paired_days"],2)
            self.assertEqual(r["all_events"]["source_revision_mismatch_days"],1)
            self.assertEqual(r["all_events"]["admissible_days"],1)
    def test_reject_incomplete_archived_year(self):
        with tempfile.TemporaryDirectory() as d:
            src,scored=fixture(d)
            src.write_text("".join(line for line in src.read_text().splitlines(keepends=True) if not line.startswith("CISO,2024-01-01,")))
            with self.assertRaisesRegex(ValueError,"full independently archived"):
                evaluate(src,scored,threshold_mw=500)
    def test_reject_incomplete_eia_df_day(self):
        with tempfile.TemporaryDirectory() as d:
            src,scored=fixture(d)
            scored.write_text(scored.read_text().replace(",24,600,",",23,600,"))
            with self.assertRaisesRegex(ValueError,"incomplete scored"):
                evaluate(src,scored,threshold_mw=500)
if __name__=="__main__":unittest.main()
