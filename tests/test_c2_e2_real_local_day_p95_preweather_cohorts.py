"""Contracts for separate local-day P95 and preweather historical control cohort."""
import datetime as dt
import unittest
from scripts.c2_e2_real_local_day_p95_preweather_cohorts import (
    nearest_rank_p95,build_local_days,select)

UTC=dt.timezone.utc

class TestLocalP95(unittest.TestCase):
    def test_nearest_rank_and_minimum_source_coverage(self):
        with self.assertRaises(ValueError):nearest_rank_p95(list(range(1,300)))
        self.assertEqual(nearest_rank_p95(list(range(1,366))),347)

    def test_local_midnight_is_previous_operating_day(self):
        first=dt.datetime(2024,7,1,8,tzinfo=UTC)
        rows={("AZPS",first+dt.timedelta(hours=i)):{"D":100.0,"DF":110.0}
              for i in range(24)}
        local=build_local_days(rows,2024)
        day=next(r for r in local if r["ba"]=="AZPS" and r["date"]=="2024-07-01")
        self.assertTrue(day["complete_positive_D"])
        self.assertTrue(day["complete_positive_D_DF"])
        self.assertEqual(day["actual_peak_mw"],100.0)

    def test_observed_d_only_can_form_p95_but_not_archived_ape(self):
        first=dt.datetime(2024,7,1,8,tzinfo=UTC)
        rows={("AZPS",first+dt.timedelta(hours=i)):{"D":100.0}
              for i in range(24)}
        day=next(r for r in build_local_days(rows,2024)
                 if r["ba"]=="AZPS" and r["date"]=="2024-07-01")
        self.assertTrue(day["complete_positive_D"])
        self.assertFalse(day["complete_positive_D_DF"])
        self.assertIsNone(day["archived_peak_APE_pct"])

    def test_local_control_threshold_strictly_below(self):
        days24=[];days23=[]
        for ba in ("CISO","AZPS","BPAT"):
            for i in range(365):
                d=(dt.date(2024,1,1)+dt.timedelta(days=i)).isoformat()
                days24.append({"ba":ba,"date":d,"complete_positive_D":True,
                  "actual_peak_mw":float(i+1),"complete_positive_D_DF":True,
                  "archived_peak_APE_pct":1.})
            days23.extend([{"ba":ba,"date":"2023-01-01",
              "hourly_ratio_QC_0_5_to_2":True,"actual_peak_mw":346.,
              "archived_peak_APE_pct":3.},
              {"ba":ba,"date":"2023-01-02",
              "hourly_ratio_QC_0_5_to_2":True,"actual_peak_mw":347.,
              "archived_peak_APE_pct":4.}])
        _,controls,summary=select(days24,days23)
        self.assertTrue(all(x["2024_local_demand_P95_mw"]==347. for x in controls))
        self.assertEqual(len(controls),3)
        self.assertTrue(all(x["2023_local_controls_below_2024_local_P95"]==1 for x in summary))
        self.assertTrue(all(x["2024_local_daily_sample_not_full_366"] for x in summary))
if __name__=="__main__":unittest.main()
