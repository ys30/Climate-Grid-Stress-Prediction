"""Manifest acceptance contract for real hourly source archives (fixture only)."""
import csv,hashlib,json,tempfile,unittest
from pathlib import Path
from scripts.c2_e2_local_day_era5_hourly_aggregate_gate import read_hourly_sources

class TestRealBatchManifest(unittest.TestCase):
    def test_seven_date_source_manifest_is_accepted_and_hash_verified(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);csvpath=root/"local_day_real_ERA5_ABC_batch_001_HOURLY.csv"
            with csvpath.open("w",newline="") as f:
                writer=csv.DictWriter(f,fieldnames=["spatial_proxy","ba","timestamp_utc_start","weighted_temperature_c"])
                writer.writeheader()
                writer.writerow({"spatial_proxy":"A","ba":"CISO",
                    "timestamp_utc_start":"2023-01-01T00:00:00+00:00","weighted_temperature_c":"10"})
            meta={"status":"REAL_ORIGINAL_ARCO_ERA5_HOURLY_BATCH_UNAPPROVED",
                 "hourly_joint_csv_filename":csvpath.name,
                 "hourly_joint_csv_sha256":hashlib.sha256(csvpath.read_bytes()).hexdigest(),
                 "source_BA_proxy_hour_rows":1,
                 "date_sources":[{"observed_UTC_hour_rows":1}],
                 "candidate_BA_geography_approved":False,
                 "original_hourly_temperature_retrieved":True}
            manifest=root/"source_hourly_batch_manifest.json"
            manifest.write_text(json.dumps(meta))
            self.assertEqual(len(read_hourly_sources([csvpath],[manifest])),1)
            csvpath.write_text(csvpath.read_text()+"\n")
            with self.assertRaisesRegex(ValueError,"SHA mismatch"):
                read_hourly_sources([csvpath],[manifest])

    def test_arbitrary_unverified_manifest_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);csvpath=root/"unverified.csv"
            csvpath.write_text("spatial_proxy,ba,timestamp_utc_start,weighted_temperature_c\n")
            manifest=root/"manifest.json"
            manifest.write_text(json.dumps({"source_hourly_CSV_sha256":hashlib.sha256(csvpath.read_bytes()).hexdigest()}))
            with self.assertRaisesRegex(ValueError,"unrecognized"):
                read_hourly_sources([csvpath],[manifest])

if __name__=="__main__":unittest.main()
