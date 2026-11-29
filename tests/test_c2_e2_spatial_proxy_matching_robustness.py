"""Strict offline matching-robustness tests; synthetic temperature is NEVER observational evidence."""
import hashlib,json,tempfile,unittest
from datetime import date
from pathlib import Path
from scripts.c2_e2_spatial_proxy_matching_robustness import exposure,compare

def cohorts():
    es=[];cs=[]
    for i,ba in enumerate(("CISO","AZPS","BPAT")):
        es.append({"ba":ba,"day":date(2024,7,1),"episode":f"episode_{ba}","load":100+i*10,"ape":2.0})
        cs.append({"ba":ba,"day":date(2023,7,3),"episode":"","load":100+i*10,"ape":1.0})
    return es,cs

def proxy(es,cs,temp_event=22,temp_control=22):
    t={(x["ba"],x["day"]):(temp_event if x in es else temp_control) for x in es+cs}
    return (t,{"source_dataset":"synthetic test only"})

class TestSpatialProxyRobustness(unittest.TestCase):
    def test_complete_same_dates_identical_exposure(self):
        e,c=cohorts();s,changes,_=compare(e,c,{"a":proxy(e,c),"b":proxy(e,c)})
        self.assertEqual(len(s),36)
        self.assertEqual(len(changes),0)
        self.assertTrue(all(x["original_event_days"]==1 for x in s))
        self.assertTrue(all(x["matched_days"]==1 for x in s))
    def test_different_temperature_affects_matching(self):
        e,c=cohorts()
        s,changes,_=compare(e,c,{"a":proxy(e,c),"b":proxy(e,c,temp_control=29)})
        self.assertEqual(len(changes),18)
        self.assertTrue(all(x["different_matching_eligibility"] for x in changes))
    def test_missing_weather_never_truncates_events(self):
        e,c=cohorts();p=proxy(e,c);weather=dict(p[0]);weather.pop((e[0]["ba"],e[0]["day"]))
        with self.assertRaisesRegex(ValueError,"coverage differs"):
            compare(e,c,{"a":p,"b":(weather,{})})
    def test_extra_date_cannot_expand_cohort(self):
        e,c=cohorts();p=proxy(e,c);weather=dict(p[0]);weather[("CISO",date(2023,7,4))]=18.
        with self.assertRaisesRegex(ValueError,"coverage differs"):
            compare(e,c,{"a":p,"b":(weather,{})})
    def test_single_proxy_refused(self):
        e,c=cohorts()
        with self.assertRaisesRegex(ValueError,"two geographic"):
            compare(e,c,{"a":proxy(e,c)})
    def test_source_manifest_sha_enforced(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"a.csv";p.write_text("ba,date_utc,temperature_mean_c\nCISO,2023-07-03,21\n")
            m=p.with_suffix(".manifest.json")
            m.write_text(json.dumps({"sha256_csv":"bad","source_dataset":"ERA5",
                "spatial_method":"polygon","source_geometry_sha256":"f"*64,
                "geography_approved":False,"original_real_era5":True,"model_training_eligible":False}))
            with self.assertRaisesRegex(ValueError,"SHA mismatch"):
                exposure(p)
    def test_fake_source_blocked_even_when_digest_matches(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"a.csv";p.write_text("ba,date_utc,temperature_mean_c\nCISO,2023-07-03,21\n")
            m=p.with_suffix(".manifest.json")
            m.write_text(json.dumps({"sha256_csv":hashlib.sha256(p.read_bytes()).hexdigest(),
                "source_dataset":"fabricated","spatial_method":"polygon","source_geometry_sha256":"f"*64,
                "geography_approved":False,"original_real_era5":False,"model_training_eligible":False}))
            with self.assertRaisesRegex(ValueError,"real ERA5 source"):
                exposure(p)
if __name__=="__main__":unittest.main()
