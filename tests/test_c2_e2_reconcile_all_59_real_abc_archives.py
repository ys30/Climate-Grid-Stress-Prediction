"""Synthetic-only fail-closed entry tests for the real 59-archive reconciler."""
import json
import tempfile
import unittest
from pathlib import Path
from scripts.c2_e2_reconcile_all_59_real_abc_archives import reconcile

class TestArchiveReconciliation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.plan = self.root/"plan.json"
        self.plan.write_text(json.dumps({"type":"C2_E2_UNAPPROVED_SPATIAL_ERA5_DATE_ACQUISITION_PLAN"}))
        self.archive = self.root/"archives"
        self.archive.mkdir()
        self.dest = self.root/"out"

    def test_missing_first_archive_fails_before_merge(self):
        with self.assertRaisesRegex(ValueError,"missing original source archive batch 1"):
            reconcile(self.plan,self.archive,self.dest)
        self.assertFalse(self.dest.exists())

    def test_missing_provenance_is_not_silently_skipped(self):
        (self.archive/"batch1").mkdir()
        with self.assertRaisesRegex(ValueError,"one provenance file"):
            reconcile(self.plan,self.archive,self.dest)
        self.assertFalse(self.dest.exists())

    def test_duplicate_provenance_is_rejected(self):
        f=self.archive/"batch1"
        for child in ("a","b"):
            (f/child).mkdir(parents=True)
            (f/child/"source_provenance.json").write_text("{}")
        with self.assertRaisesRegex(ValueError,"found 2"):
            reconcile(self.plan,self.archive,self.dest)
        self.assertFalse(self.dest.exists())

if __name__=="__main__":
    unittest.main()
