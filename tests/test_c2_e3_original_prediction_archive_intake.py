"""Synthetic archive intake tests; never assert empirical archive recovered."""
import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path
from scripts.c2_e3_original_prediction_archive_intake import verify

class TestArchiveIntake(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup)
        self.file=Path(td.name)/"fixture.zip"
        with zipfile.ZipFile(self.file,"w",compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr("predictions.csv","ba,date,actual,prediction\nSRP,2024-01-01,10,9\n")
        self.sha=hashlib.sha256(self.file.read_bytes()).hexdigest()
    def test_fixture_inventory_not_empirical(self):
        r=verify(self.file,expected_sha=self.sha,allow_fixture=True)
        self.assertEqual(r["csv_candidates"][0]["rows"],1)
        self.assertTrue(r["crc_all_members_verified"])
        self.assertFalse(r["all_52392_predictions_independently_verified"])
        self.assertIn("synthetic_fixture",r["status"])
    def test_unpinned_archive_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"not in frozen"):verify(self.file)
    def test_tampering_rejected(self):
        with self.assertRaisesRegex(ValueError,"SHA-256"):
            verify(self.file,expected_sha="0"*64,allow_fixture=True)
    def test_path_traversal_rejected(self):
        with zipfile.ZipFile(self.file,"w") as z:z.writestr("../escape.csv","a,b\n1,2\n")
        sha=hashlib.sha256(self.file.read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError,"Unsafe"):
            verify(self.file,expected_sha=sha,allow_fixture=True)
    def test_duplicate_member_rejected(self):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore",UserWarning)
            with zipfile.ZipFile(self.file,"w") as z:
                z.writestr("same.csv","a\n1\n")
                z.writestr("same.csv","a\n2\n")
        sha=hashlib.sha256(self.file.read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            verify(self.file,expected_sha=sha,allow_fixture=True)
if __name__=="__main__":unittest.main()
