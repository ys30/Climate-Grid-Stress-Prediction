"""E3 evidence waterfall: no synthetic fixture can claim empirical model admission."""
import json
import tempfile
import unittest
from pathlib import Path
from scripts.c2_e3_source_to_joint_admission import build, joint_observations

class EvidenceWaterfallTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        (self.root/"docs").mkdir()
        def put(n,content):
            (self.root/"docs"/n).write_text(json.dumps(content))
        def row(ba,year,pass_):
            return {"ba":ba,"year":year,"gate_pass":pass_,
                    "status":"artifact_hash_and_annual_gate_pass" if pass_ else "artifact_absent_or_expired",
                    "raw_sha256":"a"*64 if pass_ else None,
                    "csv_sha256":"b"*64 if pass_ else None}
        put("E2_WAVE1_VERIFIED_STATUS.json",{"cohorts":[row("CISO",2020,True)]})
        put("E2_WAVE2_VERIFIED_STATUS.json",{"cohorts":[row("AZPS",2020,True)]})
        put("E2_WAVE3_VERIFIED_STATUS.json",{"cohorts":[row("AZPS",2023,False)]})
        put("E2_CISO2024_STANDALONE_SOURCE_STATUS.json",{
            "ba":"CISO","year":2024,"source_gate_pass":True,
            "status":"standalone_artifact_hash_and_annual_gate_pass",
            "raw_sha256":"a"*64,"csv_sha256":"b"*64,"evidence_document":"test"})
        put("E2_AZPS2023_DIAGNOSTIC_STATUS.json",{
            "ba":"AZPS","year":2023,"source_gate_pass":False,"invalid_numeric_rows":2})
    def test_source_verification_does_not_promote_joint_or_forecast(self):
        rows=build(self.root)
        self.assertEqual(len(rows),24)
        self.assertEqual(sum(r["eia_source_verified"] for r in rows),3)
        self.assertFalse(any(r["era5_joint_scientific_admission"] for r in rows))
        self.assertFalse(any(r["prospective_forecast_admitted"] for r in rows))
        azps=next(r for r in rows if r["ba"]=="AZPS" and r["year"]==2023)
        self.assertEqual(azps["eia_source_status"],
                         "authenticated_negative_demand_strict_gate_failed")
    def test_no_joint_directory_does_not_invent_coverage(self):
        self.assertEqual(joint_observations(None),{})
        self.assertFalse(any(r["candidate_joint_bytes_verified"] for r in build(self.root)))
    def test_nonexistent_joint_directory_fails(self):
        with self.assertRaisesRegex(ValueError,"does not exist"):
            build(self.root,self.root/"absent")
    def test_duplicate_source_evidence_rejected(self):
        f=self.root/"docs/E2_WAVE2_VERIFIED_STATUS.json"
        f.write_text(json.dumps({"cohorts":[{
            "ba":"CISO","year":2020,"gate_pass":True,
            "status":"artifact_hash_and_annual_gate_pass",
            "raw_sha256":"a"*64,"csv_sha256":"b"*64}]}))
        with self.assertRaisesRegex(ValueError,"multiple sources"):
            build(self.root)
if __name__=="__main__":unittest.main()
