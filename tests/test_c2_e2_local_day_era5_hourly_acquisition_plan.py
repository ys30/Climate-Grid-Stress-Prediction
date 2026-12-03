"""Synthetic BA-local interval planning and exact source cohort gates."""
import datetime as dt
import tempfile,unittest,csv
from pathlib import Path
from scripts.c2_e2_local_day_era5_hourly_acquisition_plan import utc_hours,plan

class TestLocalWeatherPlan(unittest.TestCase):
    def test_spring_DST_23_and_fall_DST_25(self):
        self.assertEqual(len(utc_hours("CISO",dt.date(2024,3,10))),23)
        self.assertEqual(len(utc_hours("BPAT",dt.date(2024,11,3))),25)
        self.assertEqual(len(utc_hours("AZPS",dt.date(2024,3,10))),24)

    def test_month_year_boundary_and_first_hour_start(self):
        stamps=utc_hours("AZPS",dt.date(2024,1,1))
        self.assertEqual(stamps[0],dt.datetime(2024,1,1,7,tzinfo=dt.timezone.utc))
        stamps=utc_hours("CISO",dt.date(2024,12,31))
        self.assertEqual(stamps[-1].date(),dt.date(2025,1,1))

    def test_full_original_source_cohort_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            events=Path(tmp)/"events.csv";controls=Path(tmp)/"controls.csv"
            for file,rows in ((events,[{"ba":"CISO","local_date":"2024-07-01"}]),
                              (controls,[{"ba":"CISO","local_date":"2023-07-01"}])):
                with file.open("w",newline="") as f:
                    w=csv.DictWriter(f,fieldnames=["ba","local_date"])
                    w.writeheader();w.writerows(rows)
            with self.assertRaises(ValueError):plan(events,controls)

if __name__=="__main__":unittest.main()
