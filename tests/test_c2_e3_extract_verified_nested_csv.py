"""Synthetic-only frozen nested CSV extraction and re-verification tests."""
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
from scripts.c2_e3_extract_verified_nested_csv import extract,verify_export

class TestVerifiedNestedCsv(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root=Path(td.name)
        self.outer=self.root/"outer.zip"
        self.csv=self.root/"out"/"original.csv"
        inner=io.BytesIO()
        self.raw=b"ba,actual\nSRP,120\n"
        with zipfile.ZipFile(inner,"w",compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr("records/day.csv",self.raw)
        with zipfile.ZipFile(self.outer,"w",compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr("event/inner.zip",inner.getvalue())
        self.parent_sha=hashlib.sha256(self.outer.read_bytes()).hexdigest()

    def frozen_fixture(self):
        return patch("scripts.c2_e3_original_prediction_archive_intake.EXPECTED",
                     {"synthetic_original_outer.zip":self.parent_sha})

    def test_exact_export_and_recheck(self):
        with self.frozen_fixture():
            result=extract(self.outer,"event/inner.zip","records/day.csv",self.csv)
            self.assertEqual(self.csv.read_bytes(),self.raw)
            self.assertFalse(result["original_prediction_ledger_admitted"])
            checked=verify_export(self.outer,self.csv)
            self.assertEqual(checked["source_csv_sha256"],
                             hashlib.sha256(self.raw).hexdigest())
            self.assertFalse(checked["daily_model_results_recomputed"])

    def test_export_tamper_rejected(self):
        with self.frozen_fixture():
            extract(self.outer,"event/inner.zip","records/day.csv",self.csv)
            self.csv.write_bytes(b"tampered")
            with self.assertRaisesRegex(ValueError,"differs from frozen parent"):
                verify_export(self.outer,self.csv)

    def test_manifest_tamper_rejected(self):
        with self.frozen_fixture():
            extract(self.outer,"event/inner.zip","records/day.csv",self.csv)
            p=Path(str(self.csv)+".nested-source.json")
            m=json.loads(p.read_text())
            m["source_csv_rows"]=7626
            p.write_text(json.dumps(m))
            with self.assertRaisesRegex(ValueError,"manifest conflicts"):
                verify_export(self.outer,self.csv)

    def test_outer_archive_must_be_frozen(self):
        with self.assertRaisesRegex(ValueError,"Frozen archive SHA-256 mismatch"):
            extract(self.outer,"event/inner.zip","records/day.csv",self.csv)
        self.assertFalse(self.csv.exists())

    def test_no_overwrite(self):
        with self.frozen_fixture():
            extract(self.outer,"event/inner.zip","records/day.csv",self.csv)
            with self.assertRaises(FileExistsError):
                extract(self.outer,"event/inner.zip","records/day.csv",self.csv)

if __name__=="__main__":
    unittest.main()
