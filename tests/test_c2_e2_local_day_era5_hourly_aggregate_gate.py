"""Synthetic-only validation of real-hour source gate; no synthetic result admission."""
import datetime as dt
import unittest
from scripts.c2_e2_local_day_era5_hourly_aggregate_gate import aggregate
from scripts.c2_e2_local_day_era5_hourly_acquisition_plan import utc_hours

class TestHourAggregation(unittest.TestCase):
    def example(self,day,ba="CISO"):
        times=utc_hours(ba,day)
        windows={("event",ba,day):times}
        rows=[{"spatial_proxy":p,"ba":ba,
               "timestamp_utc_start":t.isoformat(),
               "weighted_temperature_c":str(10.0 + i)}
              for p in "ABC" for i,t in enumerate(times)]
        return windows,rows

    def test_daylight_saving_expected_hours(self):
        for day,n in ((dt.date(2024,3,10),23),(dt.date(2024,11,3),25)):
            windows,rows=self.example(day)
            daily,meta=aggregate(windows,rows)
            self.assertEqual(len(daily),3)
            self.assertEqual(daily[0]["observed_hour_count"],n)
            self.assertEqual(meta["required_BA_proxy_hour_keys"],3*n)

    def test_missing_hour_is_rejected_without_imputation(self):
        windows,rows=self.example(dt.date(2024,7,1))
        with self.assertRaisesRegex(ValueError,"missing real ERA5"):
            aggregate(windows,rows[:-1])

    def test_utc_daily_source_extras_are_counted_not_imputed(self):
        windows,rows=self.example(dt.date(2024,7,1))
        extra={"spatial_proxy":"A","ba":"CISO",
               "timestamp_utc_start":"2024-07-01T00:00:00+00:00",
               "weighted_temperature_c":"30.0"}
        # CISO local July 1 begins UTC 07:00Z, so 00:00Z is extra.
        daily,meta=aggregate(windows,rows+[extra])
        self.assertEqual(meta["extra_source_BA_proxy_hours_outside_needed_windows"],1)
        self.assertEqual(len(daily),3)

    def test_original_fourth_ba_SRP_is_ignored_but_counted(self):
        windows,rows=self.example(dt.date(2024,7,1))
        extra={"spatial_proxy":"A","ba":"SRP",
               "timestamp_utc_start":"2024-07-01T00:00:00+00:00",
               "weighted_temperature_c":"26.0"}
        daily,meta=aggregate(windows,rows+[extra])
        self.assertEqual(len(daily),3)
        self.assertEqual(meta["ignored_source_SRP_proxy_hour_rows"],1)

    def test_duplicate_and_nonphysical_source_rejected(self):
        windows,rows=self.example(dt.date(2024,7,1))
        with self.assertRaisesRegex(ValueError,"duplicate source"):
            aggregate(windows,rows+[rows[0]])
        bad=[dict(x) for x in rows];bad[0]["weighted_temperature_c"]="NaN"
        with self.assertRaisesRegex(ValueError,"nonphysical"):
            aggregate(windows,bad)

if __name__=="__main__":unittest.main()
