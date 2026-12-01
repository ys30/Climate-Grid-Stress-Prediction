"""Synthetic-only rematching tests. No synthetic results are observational evidence."""
import csv
import tempfile
import unittest
from collections import defaultdict
from datetime import date,timedelta
from pathlib import Path
from unittest.mock import patch

from scripts.c2_e2_era5_weather_common_support import matching
from scripts.c2_e2_real_episode_loo_rematch import compute

BAS=("CISO","AZPS","BPAT")
COUNTS={"CISO":(17,5),"AZPS":(16,5),"BPAT":(18,4)}

class TestEpisodeRematch(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name)
        self.summary=root/"summary.csv"
        self.pairs=root/"pairs.csv"
        self.events=[];self.controls=[]
        for ba,(n,episodes) in COUNTS.items():
            for i in range(n):
                self.events.append({"ba":ba,"day":date(2024,7,1)+timedelta(days=i),
                    "episode":f"{ba}_ep{i%episodes}","load":100.0,"ape":2.0+i/100})
            for i in range(30):
                self.controls.append({"ba":ba,"day":date(2023,7,1)+timedelta(days=i),
                    "episode":"","load":100.0,"ape":1.0+i/100})
        self.t={(r["ba"],r["day"]):20.0 for r in self.events+self.controls}
        rows=[];summary=[]
        for ba in BAS:
            ev=sorted((x for x in self.events if x["ba"]==ba),key=lambda r:r["day"])
            co=sorted((x for x in self.controls if x["ba"]==ba),key=lambda r:r["day"])
            e=[{**r,"t":20} for r in ev]
            c=[{**r,"t":20} for r in co]
            for window in ("same_month","adjacent_month"):
                for cal in (2,4,6):
                    _,matches=matching(e,c,window,cal,"t")
                    for proxy in "ABC":
                        summary.append({"ba":ba,"month_window":window,"temp_caliper_c":cal,"proxy":proxy,"matched_days":len(matches)})
                        for i,j in matches.items():
                            rows.append({"ba":ba,"month_window":window,"temp_caliper_c":cal,
                                "proxy":proxy,"event_date":e[i]["day"].isoformat(),
                                "control_date":c[j]["day"].isoformat()})
        self._csv(self.summary,summary)
        self._csv(self.pairs,rows)

    @staticmethod
    def _csv(path,rows):
        with path.open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader();w.writerows(rows)

    def _run(self):
        def fake_cohort(path,year,event):
            return self.events if event else self.controls
        def fake_exposure(path):
            return self.t,{"spatial_method":path,"geography_approved":False}
        with patch("scripts.c2_e2_real_episode_loo_rematch.cohort",side_effect=fake_cohort),patch("scripts.c2_e2_real_episode_loo_rematch.exposure",side_effect=fake_exposure):
            return compute("events","controls",{"A":"A","B":"B","C":"C"},self.pairs,self.summary)

    def test_reoptimization_252_original_episode_scenarios(self):
        rows=self._run()
        self.assertEqual(len(rows),252)
        self.assertTrue(all(r["fixed_survivor_matched_days"] <= r["original_full_matched_days"] for r in rows))
        self.assertTrue(all(r["remaining_original_event_days"]>0 for r in rows))

    def test_corrupted_original_pair_rejected(self):
        rows=list(csv.DictReader(self.pairs.open()))
        rows[0]["control_date"]="2023-07-31"
        self._csv(self.pairs,rows)
        with self.assertRaisesRegex(ValueError,"not reproduced"):
            self._run()

    def test_missing_abc_exposure_rejected(self):
        with patch("scripts.c2_e2_real_episode_loo_rematch.cohort",side_effect=lambda path,year,event:self.events if event else self.controls):
            with self.assertRaisesRegex(ValueError,"all three"):
                compute("events","controls",{"A":"A","B":"B"},self.pairs,self.summary)

if __name__=="__main__":
    unittest.main()
