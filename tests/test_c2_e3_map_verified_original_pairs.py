"""Synthetic mapping tests: mock archive proof; no original archive recovered."""
import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.c2_e3_map_verified_original_pairs import normalize
from scripts.c2_e3_original_episode_day_signed_error import COLUMNS

class TestVerifiedOriginalPairMap(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.source=self.root/"source.csv"
        self.archive=self.root/"synthetic.zip"
        self.archive.write_bytes(b"fixture")
        self.source.with_name("source.csv.source.json").write_text("{}")
        self.mapping=self.root/"mapping.json"
        self.out=self.root/"normalized.csv"
        self.schema={c:"raw_"+c for c in COLUMNS}
        self.mapping.write_text(json.dumps({
            "mapping_version":1,"source_columns":self.schema,
            "reviewed_one_row_per_within_estimator_pair":True}))
        self.records=[]
        for date in ("2024-07-01","2024-07-02"):
            for estimator in ("ridge","huber"):
                data=dict(zip(COLUMNS,(
                    "SRP",date,"peak",estimator,"high_load","ep1",
                    "120","100","115","False")))
                self.records.append({"raw_"+c:v for c,v in data.items()})
        self.save()

    def save(self):
        with self.source.open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(self.schema.values()))
            w.writeheader()
            w.writerows(self.records)

    def invoke(self):
        with patch("scripts.c2_e3_map_verified_original_pairs.verify_exported_csv",
                   return_value={"source_archive_sha256":"f"*64}):
            return normalize(self.archive,self.source,self.mapping,self.out,
                             expected_rows=4)

    def test_one_to_one_frozen_backed_contract(self):
        report=self.invoke()
        self.assertEqual(report["source_rows"],4)
        self.assertEqual(report["normalized_rows"],4)
        self.assertEqual(report["source_rows_dropped"],0)
        self.assertFalse(report["historical_model_training_reproduced"])
        with self.out.open(newline="") as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),4)
        self.assertEqual(rows[0]["actual_demand_mw"],"120")
        self.assertTrue(Path(str(self.out)+".lineage.json").exists())

    def test_unpaired_source_row_count_fails_closed(self):
        self.records.pop()
        self.save()
        with self.assertRaisesRegex(ValueError,"not the expected within-estimator paired ledger"):
            self.invoke()
        self.assertFalse(self.out.exists())

    def test_reused_column_mapping_is_rejected(self):
        config=json.loads(self.mapping.read_text())
        config["source_columns"]["calendar_prediction_mw"]="raw_weather_prediction_mw"
        self.mapping.write_text(json.dumps(config))
        with self.assertRaisesRegex(ValueError,"reuse a column"):
            self.invoke()

    def test_missing_export_manifest_is_rejected(self):
        self.source.with_name("source.csv.source.json").unlink()
        with self.assertRaises(FileNotFoundError):
            self.invoke()

    def test_original_row_observation_conflict_is_rejected(self):
        self.records[1]["raw_actual_demand_mw"]="999"
        self.save()
        with self.assertRaisesRegex(ValueError,"conflicting actual"):
            self.invoke()

    def test_refuse_overwrite(self):
        self.invoke()
        with self.assertRaises(FileExistsError):
            self.invoke()

if __name__=="__main__":
    unittest.main()
