"""Synthetic-only decomposition invariants; no observational data."""
import unittest
from datetime import date
from scripts.c2_e2_bootstrap_matching_decomposition import one_draw

class TestDecomposition(unittest.TestCase):
    def setUp(self):
        self.events=[{"ba":"CISO","day":date(2024,7,1),"episode":"one","load":100.0,"ape":3.0},
            {"ba":"CISO","day":date(2024,7,8),"episode":"one","load":100.0,"ape":4.0}]
        self.controls=[{"ba":"CISO","day":date(2023,7,3),"episode":"","load":100.0,"ape":1.0},
            {"ba":"CISO","day":date(2023,7,10),"episode":"","load":100.0,"ape":2.0}]
        self.weather={(x["ba"],x["day"]):20.0 for x in self.events+self.controls}
        self.fixed={"2024-07-01":"2023-07-03","2024-07-08":"2023-07-10"}
    def test_repeated_episode_is_pseudodata_not_new_observed_events(self):
        r=one_draw(self.events,self.controls,("one","one"),self.weather,self.fixed)
        self.assertEqual(r["duplicate_original_event_dates"],2)
        self.assertEqual(r["matched_fixed"],4)
        self.assertEqual(r["matched_refit"],2)
        self.assertEqual(r["common"]+r["lost"],r["matched_fixed"])
        self.assertEqual(r["common"]+r["gained"],r["matched_refit"])
        self.assertAlmostEqual(r["total_pp"],
            r["common_assignment_substitution_pp"]+r["coverage_composition_residual_pp"])
    def test_no_original_fixed_pair_is_reported_missing(self):
        r=one_draw(self.events,self.controls,("one",),self.weather,{})
        self.assertFalse(r["matched_both"])
        self.assertEqual(r["matched_fixed"],0)
        self.assertEqual(r["duplicate_original_event_dates"],0)
    def test_both_empty_still_count_duplicate_date(self):
        r=one_draw(self.events,[],("one","one"),self.weather,{})
        self.assertFalse(r["matched_both"])
        self.assertEqual(r["duplicate_original_event_dates"],2)
        self.assertEqual((r["matched_fixed"],r["matched_refit"]),(0,0))

if __name__=="__main__":
    unittest.main()
