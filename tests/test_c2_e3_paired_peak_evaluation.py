"""E3 paired daily-peak evaluation contracts, synthetic fixtures only."""
import unittest
from scripts.c2_e3_paired_peak_evaluation import evaluate

def one(day="2024-07-01", actual="100", model="calendar", pred="90", regime="calendar_only", episode="ep1"):
    return dict(ba="CISO",date=day,year_block="previously_inspected_test",
                model=model,regime=regime,actual_peak_mw=actual,
                predicted_peak_mw=pred,episode_id=episode)

def pair():
    return [one(),one(model="weather",pred="95",regime="hindsight_oracle")]

def run(rows):
    return evaluate(rows,reference_model="calendar",challenger_model="weather")

class TestPairedPeak(unittest.TestCase):
    def test_paired_signed_error_and_underforecast(self):
        r=run(pair())[0]
        self.assertEqual(r["paired_delta_mae_mw"],-5)
        self.assertEqual(r["reference"]["mean_signed_error_mw"],-10)
        self.assertEqual(r["challenger"]["underforecast_fraction"],1)
        self.assertFalse(r["episode_interval_admitted"])
        self.assertFalse(r["operational_forecast_skill_admitted"])
        self.assertFalse(r["high_demand_tail_alert_recall_estimated"])
    def test_observed_target_mismatch_fails(self):
        rows=pair();rows[1]["actual_peak_mw"]="101"
        with self.assertRaisesRegex(ValueError,"mismatch"):run(rows)
    def test_episode_mismatch_fails(self):
        rows=pair();rows[1]["episode_id"]="ep2"
        with self.assertRaisesRegex(ValueError,"mismatch"):run(rows)
    def test_no_matched_days_fails(self):
        with self.assertRaisesRegex(ValueError,"No exactly paired"):run(pair()[:1])
    def test_duplicate_fails(self):
        with self.assertRaisesRegex(ValueError,"Duplicate"):run(pair()+[pair()[0]])
    def test_invalid_year_block_fails(self):
        rows=pair();rows[0]["year_block"]="development_train"
        with self.assertRaisesRegex(ValueError,"Year-block"):run(rows)
    def test_negative_actual_fails(self):
        rows=pair();rows[0]["actual_peak_mw"]="-1"
        with self.assertRaisesRegex(ValueError,"nonphysical"):run(rows)
    def test_multiple_days_paired_not_independent_episodes(self):
        rows=pair()
        rows.extend([one(day="2024-07-02",pred="120"),one(day="2024-07-02",model="weather",
                     pred="110",regime="hindsight_oracle")])
        r=run(rows)[0]
        self.assertEqual(r["paired_days"],2)
        self.assertEqual(r["episode_count"],1)
        self.assertEqual(r["reference"]["underforecast_fraction"],0.5)
if __name__=="__main__":unittest.main()
