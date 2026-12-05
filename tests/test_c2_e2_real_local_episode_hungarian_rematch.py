"""Synthetic-only contracts for 13-episode local genuine-data re-matching adapter."""
import datetime as dt
import unittest
from scripts.c2_e2_real_local_episode_hungarian_rematch import run

class TestRematching(unittest.TestCase):
    def test_rematching_preserves_234_scenarios_and_unique_historical_controls(self):
        sizes={"CISO":(17,5,352),"AZPS":(13,4,340),"BPAT":(18,4,347)}
        ev=[];co=[];weather={}
        for ba,(days,episodes,nctrl) in sizes.items():
            for i in range(days):
                day=dt.date(2024,7,1)+dt.timedelta(days=i)
                r={"ba":ba,"day":day,"episode":f"{ba}_EP{i%episodes}",
                   "load":100.0,"ape":float(i+1)}
                ev.append(r)
            for i in range(nctrl):
                day=dt.date(2023,1,1)+dt.timedelta(days=i)
                co.append({"ba":ba,"day":day,"episode":"",
                           "load":100.0,"ape":2.0})
        for r in ev+co:
            for proxy in "ABC":weather[(r["ba"],r["day"],proxy)]=20.0
        scenarios,details=run(ev,co,weather)
        self.assertEqual(len(scenarios),234)
        self.assertEqual(len(weather),3261)
        self.assertTrue(details)
        for r in scenarios:
            self.assertTrue(r["actual_history_reoptimized"])
            self.assertLessEqual(r["reoptimized_matched_days"],
                                 r["remaining_eligible_event_days"])

    def test_incomplete_source_cohort_rejected(self):
        with self.assertRaisesRegex(ValueError,"unverified local event"):
            run([],[],{})

if __name__=="__main__":unittest.main()
