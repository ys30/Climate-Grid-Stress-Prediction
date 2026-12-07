"""Regression tests against the actual committed source CSVs and manuscript."""
import tempfile
import unittest
from pathlib import Path
from shutil import copyfile
from scripts.c2_e3_existing_retrospective_aggregate_audit import ANNUAL,PEAK,PERSIST
from scripts.c2_e3_manuscript_source_consistency import MANUSCRIPT,check

class TestManuscriptSourceConsistency(unittest.TestCase):
    def test_real_source_tables_and_caution_language(self):
        result=check(Path("."))
        self.assertEqual(result["status"],"passed_real_aggregate_tables_only")
        self.assertGreaterEqual(result["numeric_cells_checked"],40)
        self.assertFalse(result["signed_underforecast_142_day_claim_recomputed"])

    def test_modified_srp_event_cell_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for filename in (ANNUAL,PEAK,PERSIST,MANUSCRIPT):
                dest=root/filename
                dest.parent.mkdir(parents=True,exist_ok=True)
                copyfile(filename,dest)
            doc=root/MANUSCRIPT
            text=doc.read_text(encoding="utf-8")
            old="| High observed load | 142 | 19 | **+156.420** | **−290.978** |"
            if old not in text:
                self.fail("Historical Table 3 row changed; test fixture needs update")
            doc.write_text(text.replace(old,
                "| High observed load | 142 | 19 | **+999.420** | **−290.978** |"),
                encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"Manuscript drift"):
                check(root)

    def test_remove_abstract_source_warning_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for filename in (ANNUAL,PEAK,PERSIST,MANUSCRIPT):
                dest=root/filename
                dest.parent.mkdir(parents=True,exist_ok=True)
                copyfile(filename,dest)
            doc=root/MANUSCRIPT
            paper=doc.read_text(encoding="utf-8")
            marker="The two full prediction archives are currently unavailable"
            self.assertIn(marker,paper)
            doc.write_text(paper.replace(marker,
                "The two full prediction archives are currently on file"),
                encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"Abstract provenance warning missing"):
                check(root)

    def test_missing_table_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for filename in (ANNUAL,PEAK,PERSIST,MANUSCRIPT):
                dest=root/filename
                dest.parent.mkdir(parents=True,exist_ok=True)
                copyfile(filename,dest)
            doc=root/MANUSCRIPT
            doc.write_text(doc.read_text(encoding="utf-8").replace("**Table 4.**",
                            "**Table Four.**"),encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"Expected one manuscript table marker"):
                check(root)

if __name__=="__main__":
    unittest.main()
