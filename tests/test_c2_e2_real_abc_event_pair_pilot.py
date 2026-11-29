"""Only synthetic source-shape tests; not original ERA5 evidence."""
import unittest
from scripts.c2_e2_real_abc_event_pair_pilot import PAIRS,source_daily,compare_pairs
class TestRealABCPilotContracts(unittest.TestCase):
 def fake(self,day,shift=0):
  rows=[]
  for tag in "ABC":
   for ba in ("AZPS","BPAT","CISO","SRP"):
    for h in range(24):
     rows.append({"ba":tag+"_"+ba,"weighted_temperature_celsius":20+(shift if tag=="C" else 0),
                  "timestamp_utc_start":f"{day}T{h:02d}:00:00+00:00",
                  "historical_weather_exposure_approved":False})
  return rows,{"contiguous_UTC_hours_verified":True,"row_count":288,"source_grid_cells_per_hour":100}
 def test_original_cohort_is_fixed(self):
  self.assertEqual(PAIRS,(("CISO","2024-07-03","2023-07-19"),
                            ("AZPS","2024-07-06","2023-08-05"),
                            ("BPAT","2024-01-11","2023-01-19")))
 def test_complete_day_matrix(self):
  r,meta=source_daily(self.fake)
  self.assertEqual(len(meta),6)
  self.assertEqual(len(r),72)
  self.assertEqual(len(compare_pairs(r)),3)
 def test_missing_hour_fails(self):
  def nohour(day):
   rows,meta=self.fake(day);return rows[:-1],meta
  with self.assertRaisesRegex(ValueError,"missing ERA5 exact UTC hours"):
   source_daily(nohour)
 def test_repeated_hour_with_24_rows_fails(self):
  def repeat(day):
   rows,meta=self.fake(day)
   rows[1]["timestamp_utc_start"]=rows[0]["timestamp_utc_start"]
   return rows,meta
  with self.assertRaisesRegex(ValueError,"duplicate ERA5 UTC timestamp"):
   source_daily(repeat)
 def test_missing_original_source_coverage_fails(self):
  def incorrect(day):
   rows,meta=self.fake(day);meta["row_count"]=200;return rows,meta
  with self.assertRaisesRegex(ValueError,"coverage"):
   source_daily(incorrect)
 def test_no_geography_promotion(self):
  def promoted(day):
   rows,meta=self.fake(day);rows[0]["historical_weather_exposure_approved"]=True
   return rows,meta
  with self.assertRaisesRegex(ValueError,"unapproved"):
   source_daily(promoted)
if __name__=="__main__":unittest.main()
