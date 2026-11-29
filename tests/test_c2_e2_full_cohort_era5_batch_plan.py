"""Synthetic-only test of immutable C2 E2 ERA5 acquisition planning."""
import csv
import tempfile
import unittest
from pathlib import Path
from datetime import date, timedelta
from scripts.c2_e2_full_cohort_era5_batch_plan import plan

SIZES={"CISO":(17,5),"AZPS":(16,5),"BPAT":(18,4)}
def write(path,fields,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

class TestAcquisitionPlan(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.e=Path(t.name)/"events.csv"
        self.c=Path(t.name)/"controls.csv"
        self.events=[];self.controls=[]
        for ba,(n,k) in SIZES.items():
            for i in range(n):
                self.events.append(dict(ba=ba,date_utc=(date(2024,7,1)+timedelta(days=i)).isoformat(),
                    episode_id=f"{ba}_{i%k}",peak_mw=100,ape_pct=2))
            for i in range(4):
                self.controls.append(dict(ba=ba,date_utc=(date(2023,7,1)+timedelta(days=i)).isoformat(),
                    peak_mw=100,ape_pct=2))
        self.save()
    def save(self):
        write(self.e,["ba","date_utc","episode_id","peak_mw","ape_pct"],self.events)
        write(self.c,["ba","date_utc","peak_mw","ape_pct"],self.controls)
    def test_complete_plan_is_structural_only(self):
        p=plan(self.e,self.c,7)
        self.assertEqual(p["frozen_event_day_count"],51)
        self.assertEqual(p["unique_utc_source_dates"],22)
        self.assertEqual(p["expected_all_ba_abc_daily_rows"],264)
        self.assertEqual(sum(b["days"] for b in p["batches"]),22)
        self.assertFalse(p["authentic_external_source_provenance_verified"])
    def test_missing_event_rejected(self):
        self.events.pop();self.save()
        with self.assertRaisesRegex(ValueError,"51 event"):plan(self.e,self.c)
    def test_invalid_batch_limit_rejected(self):
        with self.assertRaisesRegex(ValueError,"batch size"):plan(self.e,self.c,0)
    def test_duplicate_control_rejected(self):
        self.controls.append(dict(self.controls[0]));self.save()
        with self.assertRaisesRegex(ValueError,"duplicate"):plan(self.e,self.c)
    def test_missing_ba_controls_rejected(self):
        self.controls=[x for x in self.controls if x["ba"]!="CISO"];self.save()
        with self.assertRaisesRegex(ValueError,"missing 2023"):plan(self.e,self.c)
if __name__=="__main__":unittest.main()
