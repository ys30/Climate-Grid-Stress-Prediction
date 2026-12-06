"""Synthetic-only contract tests for original ZIP member provenance extraction."""
import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
from scripts.c2_e3_extract_verified_original_member import extract_verified_csv

class TestExtractVerifiedOriginalMember(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root=Path(td.name)
        self.archive=self.root/"backup_renamed.zip"
        self.csv=b"ba,utc_day,actual\nSRP,2024-01-01,10\n"
        with zipfile.ZipFile(self.archive,"w") as z:
            z.writestr("original/data.csv",self.csv)
            z.writestr("notes.txt","test fixture only")
        self.digest=hashlib.sha256(self.archive.read_bytes()).hexdigest()
        self.output=self.root/"source.csv"
        self.patch=patch("scripts.c2_e3_original_prediction_archive_intake.EXPECTED",
                         {"original_frozen.zip":self.digest})
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_byte_identical_csv_and_source_hash_lineage(self):
        info=extract_verified_csv(self.archive,"original/data.csv",self.output)
        self.assertEqual(self.output.read_bytes(),self.csv)
        self.assertEqual(info["frozen_original_archive"],"original_frozen.zip")
        self.assertEqual(info["source_archive_sha256"],self.digest)
        self.assertEqual(info["source_csv_sha256"],hashlib.sha256(self.csv).hexdigest())
        self.assertEqual(info["source_csv_rows"],1)
        self.assertFalse(info["original_to_normalized_schema_mapping_verified"])
        report=json.loads((self.root/"source.csv.source.json").read_text())
        self.assertEqual(report["source_member"],"original/data.csv")
        self.assertFalse(report["daily_predictive_statistics_independently_recomputed"])

    def test_non_csv_or_unknown_member_fails_before_output(self):
        with self.assertRaisesRegex(ValueError,"not a verified source CSV"):
            extract_verified_csv(self.archive,"notes.txt",self.output)
        self.assertFalse(self.output.exists())

    def test_existing_output_never_overwritten(self):
        self.output.write_text("retain me")
        with self.assertRaises(FileExistsError):
            extract_verified_csv(self.archive,"original/data.csv",self.output)
        self.assertEqual(self.output.read_text(),"retain me")

    def test_forged_zip_bytes_fail_frozen_sha(self):
        with self.archive.open("ab") as f:
            f.write(b"tampered")
        with self.assertRaisesRegex(ValueError,"SHA-256 mismatch"):
            extract_verified_csv(self.archive,"original/data.csv",self.output)
        self.assertFalse(self.output.exists())

if __name__=="__main__":
    unittest.main()
