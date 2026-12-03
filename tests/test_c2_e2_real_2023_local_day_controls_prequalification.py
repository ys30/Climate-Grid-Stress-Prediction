"""Synthetic 2023 source-day prequalification contracts (no original source invented)."""
import datetime as dt
import unittest
from scripts.c2_e2_real_2023_local_day_controls_prequalification import make_days

UTC=dt.timezone.utc

def hours(ba,start,n,actual=100.0,forecast=105.0):
    return {(ba,start+dt.timedelta(hours=i)):{"D":actual,"DF":forecast} for i in range(n)}

class TestControlLocalDays(unittest.TestCase):
    def test_full_utc_day_is_not_necessarily_local_day(self):
        records=hours("AZPS",dt.datetime(2023,7,1,1,tzinfo=UTC),24)
        daily,_,summary=make_days(records)
        utc=next(r for r in daily if r["ba"]=="AZPS" and r["mode"]=="utc" and r["date"]=="2023-07-01")
        local=next(r for r in daily if r["ba"]=="AZPS" and r["mode"]=="reporting_local" and r["date"]=="2023-07-01")
        self.assertTrue(utc["complete_positive_D_DF"])
        self.assertFalse(local["complete_positive_D_DF"])
        self.assertFalse(local["candidate_2023_quality_pass_before_2024_P95"])
        self.assertEqual(summary[1]["2023_UTC_complete_days"],1)

    def test_spring_dst_23_hours_complete_and_ratio_valid(self):
        r=hours("CISO",dt.datetime(2023,3,12,9,tzinfo=UTC),23)
        days,_,_=make_days(r)
        local=next(x for x in days if x["ba"]=="CISO" and x["mode"]=="reporting_local" and x["date"]=="2023-03-12")
        self.assertEqual(local["expected_hours"],23)
        self.assertTrue(local["candidate_2023_quality_pass_before_2024_P95"])

    def test_autumn_dst_25_hours_complete(self):
        r=hours("BPAT",dt.datetime(2023,11,5,8,tzinfo=UTC),25)
        days,_,_=make_days(r)
        local=next(x for x in days if x["ba"]=="BPAT" and x["mode"]=="reporting_local" and x["date"]=="2023-11-05")
        self.assertEqual(local["expected_hours"],25)
        self.assertTrue(local["candidate_2023_quality_pass_before_2024_P95"])

    def test_bad_ratio_excludes_control_candidate(self):
        r=hours("AZPS",dt.datetime(2023,7,1,8,tzinfo=UTC),24,forecast=220.0)
        days,_,_=make_days(r)
        local=next(x for x in days if x["ba"]=="AZPS" and x["mode"]=="reporting_local" and x["date"]=="2023-07-01")
        self.assertTrue(local["complete_positive_D_DF"])
        self.assertFalse(local["candidate_2023_quality_pass_before_2024_P95"])

    def test_missing_df_hour_excludes_day(self):
        r=hours("AZPS",dt.datetime(2023,7,1,7,tzinfo=UTC),24)
        first=next(iter(r))
        r[first]={"D":100.0}
        days,_,_=make_days(r)
        local=next(x for x in days if x["ba"]=="AZPS" and x["mode"]=="reporting_local" and x["date"]=="2023-07-01")
        self.assertFalse(local["complete_positive_D_DF"])

    def test_comparison_never_automatically_qualifies_2024_p95(self):
        r=hours("AZPS",dt.datetime(2023,7,1,7,tzinfo=UTC),24)
        _,_,summary=make_days(r)
        self.assertFalse(summary[1]["2024_local_P95_qualification_applied"])

if __name__=="__main__":
    unittest.main()
