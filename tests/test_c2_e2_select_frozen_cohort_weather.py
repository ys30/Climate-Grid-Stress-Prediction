"""Synthetic-only regression guards for C2 E2 cohort-only weather selector."""
import json
import tempfile
import unittest
from pathlib import Path
from scripts.c2_e2_select_frozen_cohort_weather import select

class TestCohortSelector(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.merged = self.root/"merged"
        self.merged.mkdir()
        self.events = self.root/"events.csv"
        self.controls = self.root/"controls.csv"
        self.out = self.root/"output"
        (self.merged/"all_batches_source_manifest.json").write_text(json.dumps({
            "n_source_days":408,"all_expected_utc_dates_complete":True,
            "historical_ba_geography_approved":False,"model_training_permitted":False
        }))
        self.events.write_text("ba,date_utc,episode_id,peak_mw,ape_pct\n")
        self.controls.write_text("ba,date_utc,peak_mw,ape_pct\n")

    def test_empty_events_rejected(self):
        with self.assertRaisesRegex(ValueError,"51 event dates"):
            select(self.merged,self.events,self.controls,self.out)
        self.assertFalse(self.out.exists())

    def test_not_full_source_merge_rejected(self):
        manifest=self.merged/"all_batches_source_manifest.json"
        manifest.write_text(json.dumps({"n_source_days":14,
            "all_expected_utc_dates_complete":False,
            "historical_ba_geography_approved":False,"model_training_permitted":False}))
        with self.assertRaises(ValueError):
            select(self.merged,self.events,self.controls,self.out)

    def test_existing_output_protected(self):
        self.out.mkdir()
        with self.assertRaisesRegex(ValueError,"refuse overwrite"):
            select(self.merged,self.events,self.controls,self.out)

if __name__=="__main__":
    unittest.main()
