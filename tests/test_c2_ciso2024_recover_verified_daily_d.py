"""Contract tests for recovering the pinned, independently archived CISO D source."""
import csv
import datetime as dt
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.c2_ciso2024_recover_verified_daily_d import produce

HEADERS=("ba","timestamp_utc","demand_mw","original_source_he_utc")

def make(root,omit=None,wrong_hour_ending=False):
    path=Path(root)/"source.csv"
    with path.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=HEADERS);writer.writeheader()
        for n in range(366*24):
            stamp=dt.datetime(2024,1,1)+dt.timedelta(hours=n)
            if stamp==omit:continue
            ending=(stamp+dt.timedelta(hours=1)).strftime("%Y-%m-%dT%H")
            if wrong_hour_ending and n==0:ending="2024-01-01T03"
            writer.writerow({"ba":"CISO","timestamp_utc":stamp.strftime("%Y-%m-%dT%H:%M:%SZ"),
                             "demand_mw":1000+(n%24),
                             "original_source_he_utc":ending})
    return path

class TestPinnedActualDemandSource(unittest.TestCase):
    def test_full_leap_year_source_reproduces_complete_daily_peaks(self):
        with tempfile.TemporaryDirectory() as td:
            source=make(td)
            import hashlib
            digest=hashlib.sha256(source.read_bytes()).hexdigest()
            with patch("scripts.c2_ciso2024_recover_verified_daily_d.EXPECTED_SHA256",digest):
                m=produce(source,Path(td)/"out")
            self.assertEqual(m["complete_days"],366)
            self.assertEqual(m["unique_hourly_observations"],8784)
            self.assertFalse(m["forecast_available"])
            with (Path(td)/"out"/"daily_peak_2024.csv").open(newline="") as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),366)
            self.assertEqual(float(rows[0]["daily_peak_mw"]),1023.0)
    def test_missing_observed_hour_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            source=make(td,omit=dt.datetime(2024,3,10,2))
            import hashlib
            digest=hashlib.sha256(source.read_bytes()).hexdigest()
            with patch("scripts.c2_ciso2024_recover_verified_daily_d.EXPECTED_SHA256",digest):
                with self.assertRaisesRegex(ValueError,"incomplete"):
                    produce(source,Path(td)/"out")
    def test_bad_hour_ending_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            source=make(td,wrong_hour_ending=True)
            import hashlib
            digest=hashlib.sha256(source.read_bytes()).hexdigest()
            with patch("scripts.c2_ciso2024_recover_verified_daily_d.EXPECTED_SHA256",digest):
                with self.assertRaisesRegex(ValueError,"hour-ending"):
                    produce(source,Path(td)/"out")
    def test_pinned_archive_hash_is_mandatory(self):
        with tempfile.TemporaryDirectory() as td:
            source=make(td)
            with self.assertRaisesRegex(ValueError,"SHA-256 mismatch"):
                produce(source,Path(td)/"out")
if __name__=="__main__":
    unittest.main()
