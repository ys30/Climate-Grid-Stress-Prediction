"""Tests use synthetic local ZIP bytes; never promote fixtures to real data."""
import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path
from scripts.c2_e3_find_frozen_prediction_archives import search

class TestLocalArchiveSearch(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.original="Frozen_C2_test_only.zip"
        self.renamed=self.root/"renamed_backup.zip"
        with zipfile.ZipFile(self.renamed,"w") as z:
            z.writestr("data.csv","x,y\\n1,2\\n")
        self.digest=hashlib.sha256(self.renamed.read_bytes()).hexdigest()
        self.expected={self.original:self.digest}

    def test_hash_match_survives_renaming(self):
        report=search([self.root],expected=self.expected)
        self.assertEqual(report["verified_original_archives"],1)
        self.assertTrue(report["matches"][0]["sha256_match"])
        self.assertFalse(report["matches"][0]["frozen_filename_match"])
        self.assertEqual(report["matches"][0]["matched_original_archive"],self.original)
        self.assertFalse(report["original_rows_independently_verified"])

    def test_exact_name_with_tampered_bytes_not_verified(self):
        tampered=self.root/self.original
        tampered.write_bytes(b"fake zip bytes")
        report=search([self.root],expected=self.expected)
        match=next(x for x in report["matches"] if x["path"]==str(tampered))
        self.assertTrue(match["frozen_filename_match"])
        self.assertFalse(match["sha256_match"])

    def test_skips_symlinks_and_missing_roots(self):
        link=self.root/"linked.zip"
        try:
            link.symlink_to(self.renamed)
        except (OSError,NotImplementedError):
            self.skipTest("Symlink unavailable")
        report=search([self.root,self.root/"missing"],expected=self.expected)
        self.assertEqual(report["total_zip_files_inspected"],1)
        self.assertEqual(len(report["missing_roots"]),1)

    def test_scan_limit_fail_closed(self):
        (self.root/"another.zip").write_bytes(b"unrelated")
        with self.assertRaisesRegex(ValueError,"scan limit"):
            search([self.root],expected=self.expected,max_files=1)

    def test_size_limit_reports_skipped(self):
        report=search([self.root],expected=self.expected,max_bytes=2)
        self.assertEqual(report["verified_original_archives"],0)
        self.assertEqual(report["large_zip_files_skipped"],1)

if __name__=="__main__":
    unittest.main()
