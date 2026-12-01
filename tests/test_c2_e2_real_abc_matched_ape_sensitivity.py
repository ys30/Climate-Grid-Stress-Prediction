"""Synthetic-only C2 E2 selected-pair APE contrasts; never real evidence."""
import csv, hashlib, json, tempfile, unittest
from datetime import date, timedelta
from pathlib import Path
from scripts.c2_e2_real_abc_matched_ape_sensitivity import analyze

COUNTS={"CISO":(17,5),"AZPS":(16,5),"BPAT":(18,4)}

class TestMatchedAPESensitivity(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.events=self.root/"events.csv"
        self.controls=self.root/"controls.csv"
        self.weather={}
        es=[];cs=[];ws=[]
        for ba,(days,episodes) in COUNTS.items():
            for i in range(days):
                es.append(dict(ba=ba,date_utc=(date(2024,7,1)+timedelta(days=i)).isoformat(),
                    episode_id=f"{ba}_ep{i%episodes}",peak_mw=100,ape_pct=5))
            for i in range(25):
                cs.append(dict(ba=ba,date_utc=(date(2023,7,3)+timedelta(days=i)).isoformat(),
                    peak_mw=100,ape_pct=2))
        self.write(self.events,es)
        self.write(self.controls,cs)
        self.synthetic=[]
        for label in "ABC":
            p=self.root/f"proxy_{label}.csv"
            w=[dict(ba=r["ba"],date_utc=r["date_utc"],temperature_mean_c=20) for r in es+cs]
            self.write(p,w)
            meta={"sha256_csv":hashlib.sha256(p.read_bytes()).hexdigest(),
                  "source_dataset":"SYNTHETIC CONTRACT ONLY","spatial_method":label,
                  "source_geometry_sha256":"a"*64,"original_real_era5":True,
                  "geography_approved":False,"model_training_eligible":False}
            p.with_suffix(".manifest.json").write_text(json.dumps(meta))
            self.weather[label]=str(p)

    @staticmethod
    def write(p,rows):
        with p.open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader();writer.writerows(rows)

    def test_full_combinations_and_valid_descriptive_contrast(self):
        pairs,summary,common=analyze(self.events,self.controls,self.weather)
        self.assertEqual(len(summary),54)
        self.assertEqual(len(common),18)
        self.assertTrue(pairs)
        self.assertTrue(all(abs(float(p["event_minus_control_ape_pp"])-3)<1e-8 for p in pairs))
        self.assertTrue(all(x["common_matched_events_with_different_controls"]==0 for x in common))

    def test_incomplete_weather_rejected(self):
        p=Path(self.weather["B"])
        raw=p.read_text().splitlines()
        p.write_text("\n".join(raw[:-1])+"\n")
        meta=p.with_suffix(".manifest.json")
        m=json.loads(meta.read_text())
        m["sha256_csv"]=hashlib.sha256(p.read_bytes()).hexdigest()
        meta.write_text(json.dumps(m))
        with self.assertRaisesRegex(ValueError,"missing/extraneous"):
            analyze(self.events,self.controls,self.weather)

    def test_unapproved_geometry_cannot_be_claimed_approved(self):
        p=Path(self.weather["C"]).with_suffix(".manifest.json")
        meta=json.loads(p.read_text())
        meta["geography_approved"]=True
        p.write_text(json.dumps(meta))
        with self.assertRaisesRegex(ValueError,"unapproved geography"):
            analyze(self.events,self.controls,self.weather)

if __name__=="__main__":
    unittest.main()
