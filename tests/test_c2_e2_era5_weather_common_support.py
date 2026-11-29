"""Offline tests for source-gated ERA5 candidate-weather support matching."""
import datetime as dt
import tempfile
import unittest
from pathlib import Path
from scripts.c2_e2_era5_weather_common_support import matching,calculate,read_weather

def day(y,m,d,temp=20,ba='CISO',episode='e',load=100):
    return {'ba':ba,'day':dt.date(y,m,d),'t':temp,'tmax':temp+10,'episode':episode,'load':load,'ape':2.0}

class TestWeatherOverlap(unittest.TestCase):
    def test_tampered_original_zip_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fake.zip';p.write_bytes(b'tampered')
            with self.assertRaisesRegex(ValueError,'ZIP SHA mismatch'):read_weather(p)
    def test_tight_temperature_caliper(self):
        e=[day(2024,7,1)]
        c=[day(2023,7,3,temp=22.1)]
        self.assertEqual(len(matching(e,c,'same_month',2)[1]),0)
        self.assertEqual(len(matching(e,c,'same_month',4)[1]),1)
    def test_optimal_one_to_one_no_reuse(self):
        es=[day(2024,7,1),day(2024,7,8)]
        cs=[day(2023,7,3)]
        counts,assigned=matching(es,cs,'same_month',None)
        self.assertEqual(counts,[1,1])
        self.assertEqual(len(assigned),1)
    def test_exact_weekday(self):
        self.assertEqual(matching([day(2024,7,1)],[day(2023,7,4)],'same_month',None)[0],[0])
    def test_cross_boundary_adjacent_month(self):
        e=[day(2024,1,1)];c=[day(2023,12,25)]
        self.assertEqual(len(matching(e,c,'adjacent_month',4)[1]),1)
        self.assertEqual(len(matching(e,c,'same_month',4)[1]),0)
    def test_full_original_cohort_conserved(self):
        e=[day(2024,7,1),day(2024,7,8)]
        c=[day(2023,7,3)]
        out,_=calculate(e,c)
        for s in out:
            if s['ba']=='CISO':
                self.assertEqual(s['original_event_days'],2)
                self.assertEqual(s['matched_days']+s['no_candidate_days']+s['competition_days'],2)
    def test_tighter_caliper_never_increases_maximum_coverage(self):
        e=[day(2024,7,1)]
        c=[day(2023,7,3,temp=23)]
        self.assertLessEqual(len(matching(e,c,'same_month',2)[1]),len(matching(e,c,'same_month',4)[1]))
if __name__=='__main__':unittest.main()
