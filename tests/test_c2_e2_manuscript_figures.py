"""Source-verified Markdown table parser contracts for C2 E2 figures."""
import unittest
from pathlib import Path
from scripts.c2_e2_manuscript_figures import load_main,load_decomposition

ROOT=Path(__file__).resolve().parents[1]

class TestC2E2FigureSources(unittest.TestCase):
    def test_original_matching_coverage_is_frozen(self):
        rows=load_main(ROOT/"reports/C2_E2_VERIFIED_MANUSCRIPT_MAIN_TABLE.md")
        self.assertEqual(len(rows),9)
        match={(r["ba"],r["proxy"]):r["matched_days"] for r in rows}
        self.assertEqual(match[("CISO","A")],5)
        self.assertEqual(match[("AZPS","B")],16)
        self.assertEqual(match[("BPAT","C")],11)

    def test_two_order_nine_column_markdown_reconciles(self):
        rows=load_decomposition(ROOT/"reports/C2_E2_VERIFIED_TWO_ORDER_COMMON_SUPPORT_RESULTS.md")
        self.assertEqual(len(rows),9)
        for row in rows:
            self.assertAlmostEqual(row["symmetric_substitution_pp"]+
                                   row["symmetric_coverage_pp"],
                                   row["total_pp"],delta=3e-6)

if __name__=="__main__":unittest.main()
