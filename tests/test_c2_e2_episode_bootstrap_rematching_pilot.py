"""Synthetic-only episode bootstrap rematching contract tests, not real evidence."""
import unittest
from datetime import date
from scripts.c2_e2_episode_bootstrap_rematching_pilot import resample_once,percentile,run

class TestEpisodeBootstrapRematching(unittest.TestCase):
    def setUp(self):
        self.events=[
            {"ba":"CISO","day":date(2024,7,1),"episode":"original_ep",
             "load":100.0,"ape":3.0},
            {"ba":"CISO","day":date(2024,7,8),"episode":"original_ep",
             "load":100.0,"ape":4.0}]
        self.controls=[
            {"ba":"CISO","day":date(2023,7,3),"episode":"",
             "load":100.0,"ape":1.0},
            {"ba":"CISO","day":date(2023,7,10),"episode":"",
             "load":100.0,"ape":2.0}]
        self.temps={(x["ba"],x["day"]):20.0 for x in self.events+self.controls}
        self.fixed={"2024-07-01":"2023-07-03","2024-07-08":"2023-07-10"}
    def test_repeated_episode_occurrences_are_not_unique_real_days(self):
        x,y,nfixed,nrefit,duplicates=resample_once(
            self.events,self.controls,("original_ep","original_ep"),
            self.temps,self.fixed)
        self.assertEqual(duplicates,2)
        self.assertEqual(nfixed,4)
        self.assertEqual(nrefit,2)
        self.assertAlmostEqual(x,2.0)
        self.assertIsNotNone(y)
    def test_single_occurrence_reproduces_fixed_match_count(self):
        _,_,nf,nr,d=resample_once(
            self.events,self.controls,("original_ep",),self.temps,self.fixed)
        self.assertEqual((nf,nr,d),(2,2,0))
    def test_missing_controls_report_empty_refit_not_fake_observation(self):
        x,y,nfixed,nrefit,duplicates=resample_once(
            self.events,[],("original_ep",),self.temps,{})
        self.assertIsNone(x)
        self.assertIsNone(y)
        self.assertEqual((nfixed,nrefit,duplicates),(0,0,0))
    def test_percentile_deterministic(self):
        self.assertEqual(percentile([0,1,2,3,4],0.5),2)
        self.assertAlmostEqual(percentile([0,10],0.025),0.25)
    def test_short_pilot_refused_before_data_access(self):
        with self.assertRaisesRegex(ValueError,"at least 100"):
            run("missing","missing",{},"missing","missing",50)

if __name__=="__main__":unittest.main()
