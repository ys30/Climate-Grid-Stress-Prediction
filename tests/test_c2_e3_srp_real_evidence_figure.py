import unittest
from pathlib import Path
from scripts.c2_e3_srp_real_evidence_figure import load,svg,FIELDS
class TestSRPRealFigure(unittest.TestCase):
    def test_original_repository_aggregates(self):
        out,manifest=load(Path("."))
        self.assertEqual(len(out),8)
        self.assertGreater(out[("High-load persistent","ridge")],0)
        self.assertLess(out[("High-load persistent","huber")],0)
        self.assertLess(out[("All test days (year-MAE mean)","huber")],0)
        self.assertIn("sha256",list(manifest)[1])
        self.assertIn("<svg",svg(out))
    def test_no_missing_bar_permitted(self):
        values={(n,e):0.0 for n in FIELDS for e in ("ridge","huber")}
        values[("Warm persistent","ridge")]=9999.0
        with self.assertRaisesRegex(ValueError,"clip"):svg(values)
if __name__=="__main__":unittest.main()
