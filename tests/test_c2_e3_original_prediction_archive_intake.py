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
    def test_third_historical_outer_bundle_is_pinned_not_recovered(self):
        from scripts.c2_e3_original_prediction_archive_intake import EXPECTED
        name="C2_20261126_Four_BA_Persistent_Event_Paired_Weekblock_Audit.zip"
        self.assertEqual(
            EXPECTED[name],
            "e8b38e7402eab3808b9518587e01f8ec511927176671231d8a4e051d9e93dc5f")
        # Merely listing a third historical digest must never let unrelated
        # local fixtures pass the true-source archive admission gate.
        with self.assertRaisesRegex(ValueError,"Frozen archive SHA-256 mismatch"):
            verify(self.file)

    def test_fixture_inventory_not_empirical(self):
        r=verify(self.file,expected_sha=self.sha,allow_fixture=True)
        self.assertEqual(r["csv_candidates"][0]["rows"],1)
        self.assertTrue(r["crc_all_members_verified"])
        self.assertFalse(r["all_52392_predictions_independently_verified"])
        self.assertIn("synthetic_fixture",r["status"])
    def test_unpinned_archive_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"Frozen archive SHA-256 mismatch"):verify(self.file)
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
    def test_oversized_expanded_size_fails_before_crc_decompression(self):
        from unittest.mock import patch
        with patch("scripts.c2_e3_original_prediction_archive_intake.MAX_ARCHIVE_EXPANDED_BYTES",10):
            with self.assertRaisesRegex(ValueError,"total expanded"):
                verify(self.file,expected_sha=self.sha,allow_fixture=True)
    def test_windows_drive_path_is_rejected(self):
        from scripts.c2_e3_original_prediction_archive_intake import safe_member
        self.assertFalse(safe_member("C:/escape.csv"))
        self.assertFalse(safe_member("C:\\\\escape.csv"))
        self.assertFalse(safe_member("../escape.csv"))
        self.assertFalse(safe_member("."))
        self.assertTrue(safe_member("original/predictions.csv"))
    def test_symbolic_link_rejected_before_csv_read(self):
        info=zipfile.ZipInfo("link.csv")
        info.create_system=3
        info.external_attr=(0o120777<<16)
        with zipfile.ZipFile(self.file,"w") as z:
            z.writestr(info,"dest.csv")
        sha=hashlib.sha256(self.file.read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError,"Symbolic-link"):
            verify(self.file,expected_sha=sha,allow_fixture=True)
    def test_renamed_original_bytes_accepted_only_against_frozen_hash(self):
        from unittest.mock import patch
        with patch("scripts.c2_e3_original_prediction_archive_intake.EXPECTED",
                   {"actual_original_archive.zip":self.sha}):
            r=verify(self.file)
            self.assertEqual(r["frozen_original_archive"],"actual_original_archive.zip")
            self.assertEqual(r["status"],"original_archive_integrity_verified_inventory_only")
            with self.assertRaisesRegex(ValueError,"Supplied digest conflicts"):
                verify(self.file,expected_sha="f"*64)
    def test_correct_original_name_with_wrong_bytes_not_admitted(self):
        from unittest.mock import patch
        with patch("scripts.c2_e3_original_prediction_archive_intake.EXPECTED",
                   {"fixture.zip":"0"*64}):
            with self.assertRaisesRegex(ValueError,"Frozen archive SHA-256 mismatch"):
                verify(self.file)
    def test_nul_member_name_never_safe(self):
        from scripts.c2_e3_original_prediction_archive_intake import safe_member
        self.assertFalse(safe_member("archive"+chr(0)+".csv"))
if __name__=="__main__":unittest.main()
