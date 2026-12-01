"""Synthetic-only two-order decomposition tests, not observational results."""
import unittest
import csv
import tempfile
from pathlib import Path
from datetime import date
from scripts.c2_e2_bootstrap_two_order_common_support import one_draw, write_csv

class TestTwoOrderCommonMatching(unittest.TestCase):
    def setUp(self):
        self.events=[
            {"ba":"CISO","day":date(2024,7,1),"episode":"one","load":100.0,"ape":3.0},
            {"ba":"CISO","day":date(2024,7,8),"episode":"one","load":100.0,"ape":4.0}]
        self.controls=[
            {"ba":"CISO","day":date(2023,7,3),"episode":"","load":100.0,"ape":1.0},
            {"ba":"CISO","day":date(2023,7,10),"episode":"","load":100.0,"ape":2.0}]
        self.weather={(r["ba"],r["day"]):20.0 for r in self.events+self.controls}
        self.original={"2024-07-01":"2023-07-03",
                       "2024-07-08":"2023-07-10"}

    def test_repeated_episode_preserved_and_all_identities_hold(self):
        r=one_draw(self.events,self.controls,("one","one"),self.weather,self.original)
        self.assertEqual(r["duplicate_real_event_days"],2)
        self.assertEqual(r["fixed_n"],4)
        self.assertEqual(r["refit_n"],2)
        self.assertEqual(r["common_n"]+r["lost_n"],r["fixed_n"])
        self.assertEqual(r["common_n"]+r["gained_n"],r["refit_n"])
        for x,y in [
            ("replacement_forward_pp","coverage_forward_pp"),
            ("coverage_reverse_pp","replacement_reverse_pp"),
            ("replacement_symmetric_pp","coverage_symmetric_pp")
        ]:
            self.assertAlmostEqual(r[x]+r[y],r["total_pp"],places=10)
        self.assertAlmostEqual(r["replacement_symmetric_pp"],
            (r["replacement_forward_pp"]+r["replacement_reverse_pp"])/2,places=10)

    def test_same_support_as_original_fixed_controls(self):
        r=one_draw(self.events,self.controls,("one",),self.weather,self.original)
        self.assertEqual((r["fixed_n"],r["refit_n"],r["common_n"]),(2,2,2))
        self.assertTrue(r["valid_common"])
        self.assertAlmostEqual(r["coverage_forward_pp"],0,places=10)
        self.assertAlmostEqual(r["coverage_reverse_pp"],0,places=10)
        self.assertAlmostEqual(r["total_pp"],r["common_change_pp"],places=10)

    def test_missing_fixed_match_does_not_invent_common_support(self):
        r=one_draw(self.events,self.controls,("one",),self.weather,{})
        self.assertFalse(r["valid_paired"])
        self.assertFalse(r["valid_common"])
        self.assertEqual(r["common_n"],0)

    def test_empty_historical_control_does_not_create_effect(self):
        r=one_draw(self.events,[],("one","one"),self.weather,{})
        self.assertFalse(r["valid_paired"])
        self.assertEqual(r["duplicate_real_event_days"],2)
        self.assertEqual(r["refit_n"],0)

    def test_csv_preserves_unmatched_and_matched_draws_in_any_order(self):
        empty=one_draw(self.events,[],("one",),self.weather,{})
        valid=one_draw(self.events,self.controls,("one",),self.weather,self.original)
        for ordered in ([empty,valid],[valid,empty]):
            with tempfile.TemporaryDirectory() as folder:
                destination=Path(folder)/"results.csv"
                write_csv(destination,ordered)
                with destination.open(newline="",encoding="utf-8") as stream:
                    rows=list(csv.DictReader(stream))
                self.assertEqual(len(rows),2)
                self.assertIn("total_pp",rows[0])
                self.assertIn("valid_common",rows[0])
                self.assertEqual(sum(r["total_pp"]=="" for r in rows),1)

    def test_unknown_original_episode_rejected(self):
        with self.assertRaisesRegex(ValueError,"unknown"):
            one_draw(self.events,self.controls,("fake",),self.weather,self.original)

if __name__=="__main__":
    unittest.main()
