"""Contract-only nested source archive tests; no real C2 prediction ZIP present."""
import hashlib
import io
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from scripts.c2_e3_inventory_frozen_nested_archive import inventory_nested


def make_nested(inner_name="predictions.csv",inner_text="ba,actual\nSRP,120\n"):
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w",compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr(inner_name,inner_text)
    return b.getvalue()


class TestNestedArchiveInventory(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.outer=Path(tmp.name)/"outer.zip"

    def write_outer(self,nested):
        with zipfile.ZipFile(self.outer,"w",compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr("nested/original_event.zip",nested)
        return hashlib.sha256(self.outer.read_bytes()).hexdigest()

    def inspect_fixture(self):
        digest=hashlib.sha256(self.outer.read_bytes()).hexdigest()
        with patch("scripts.c2_e3_original_prediction_archive_intake.EXPECTED",
                   {"synthetic_outer.zip":digest}):
            return inventory_nested(self.outer,"nested/original_event.zip")

    def test_frozen_outer_nested_csv_inventory_never_claims_rows_reproduced(self):
        self.write_outer(make_nested())
        r=self.inspect_fixture()
        self.assertEqual(r["outer_original_archive"],"synthetic_outer.zip")
        self.assertTrue(r["inner_zip_crc_verified"])
        self.assertEqual(r["inner_csv_candidates"][0]["rows"],1)
        self.assertFalse(r["original_prediction_row_lineage_verified"])
        self.assertFalse(r["inner_zip_sha256_independently_frozen"])
        self.assertFalse(r["inner_csv_candidates"][0]["is_authenticated_original_prediction_ledger"])

    def test_unpinned_outer_fails(self):
        self.write_outer(make_nested())
        with self.assertRaisesRegex(ValueError,"Frozen archive SHA-256 mismatch"):
            inventory_nested(self.outer,"nested/original_event.zip")

    def test_zip_slip_in_inner_rejected(self):
        self.write_outer(make_nested("../bad.csv"))
        with self.assertRaisesRegex(ValueError,"Unsafe or duplicate nested member"):
            self.inspect_fixture()

    def test_wrong_inner_member_rejected(self):
        self.write_outer(make_nested())
        digest=hashlib.sha256(self.outer.read_bytes()).hexdigest()
        with patch("scripts.c2_e3_original_prediction_archive_intake.EXPECTED",
                   {"synthetic_outer.zip":digest}):
            with self.assertRaisesRegex(ValueError,"not an outer archive file member"):
                inventory_nested(self.outer,"nested/missing.zip")

    def test_nested_size_gate_before_inflating(self):
        self.write_outer(make_nested())
        digest=hashlib.sha256(self.outer.read_bytes()).hexdigest()
        with patch("scripts.c2_e3_original_prediction_archive_intake.EXPECTED",
                   {"synthetic_outer.zip":digest}),patch(
                   "scripts.c2_e3_inventory_frozen_nested_archive.MAX_NESTED_ZIP_BYTES",10):
            with self.assertRaisesRegex(ValueError,"safe read limit"):
                inventory_nested(self.outer,"nested/original_event.zip")


if __name__=="__main__":
    unittest.main()
