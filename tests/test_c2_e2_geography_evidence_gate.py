"""Fail-closed geography provenance checks; synthetic polygons are tests ONLY."""
import hashlib,json,tempfile,unittest
from pathlib import Path
from scripts.c2_e2_geography_evidence_gate import audit,REVIEWS
class TestGate(unittest.TestCase):
 def fixture(self,root):
  root=Path(root);features=[]
  for i,ba in enumerate(("AZPS","BPAT","CISO","SRP")):
   lon=-119+2*i
   features.append({"type":"Feature","properties":{"ba":ba},"geometry":{"type":"Polygon","coordinates":[[[lon,35],[lon+1,35],[lon+1,36],[lon,36],[lon,35]]]}})
  g=root/"g.json";g.write_text(json.dumps({"type":"FeatureCollection","features":features}))
  e={"geometry_sha256":hashlib.sha256(g.read_bytes()).hexdigest(),"source_url":"https://example.org",
     "source_vintage":"2024","target_years":list(range(2020,2026)),"license":"test",
     "target_estimand":"BA_area_weighted_2m_temperature","historical_boundaries_approved":False,"reviews":{}}
  for name in REVIEWS:
   f=root/(name+".md");f.write_text("test fixture "+name)
   e["reviews"][name]={"file":f.name,"sha256":hashlib.sha256(f.read_bytes()).hexdigest(),"reviewed":False}
  ep=root/"e.json";ep.write_text(json.dumps(e));return g,ep,root
 def test_no_automatic_approval(self):
  with tempfile.TemporaryDirectory() as tmp:
   g,e,r=self.fixture(tmp);o=audit(g,e,r)
   self.assertFalse(o["evidence_complete"])
   self.assertEqual(o["model_admission"],"BLOCKED_PENDING_INDEPENDENT_SCIENTIFIC_APPROVAL")
   self.assertEqual(len(o["source_polygon_pairwise_overlap"]),6)
 def test_review_tampering(self):
  with tempfile.TemporaryDirectory() as tmp:
   g,e,r=self.fixture(tmp);(r/"spatial_overlap.md").write_text("changed")
   self.assertFalse(audit(g,e,r)["checks"]["five_sha_pinned_review_documents"])
 def test_geometry_tampering(self):
  with tempfile.TemporaryDirectory() as tmp:
   g,e,r=self.fixture(tmp);g.write_text(g.read_text()+" ")
   self.assertFalse(audit(g,e,r)["checks"]["geometry_sha"])
 def test_review_reference_path_traversal(self):
  with tempfile.TemporaryDirectory() as tmp:
   g,e,r=self.fixture(tmp);v=json.loads(e.read_text())
   v["reviews"]["spatial_overlap"]["file"]="../other.md";e.write_text(json.dumps(v))
   self.assertFalse(audit(g,e,r)["checks"]["five_sha_pinned_review_documents"])
 def test_approval_cannot_be_only_review_boolean(self):
  with tempfile.TemporaryDirectory() as tmp:
   g,e,r=self.fixture(tmp);v=json.loads(e.read_text())
   for k in REVIEWS:v["reviews"][k].update(reviewed=True,reviewer="example reviewer")
   e.write_text(json.dumps(v))
   self.assertFalse(audit(g,e,r)["checks"]["explicit_historical_boundary_approval"])
   self.assertFalse(audit(g,e,r)["evidence_complete"])
 def test_missing_ba_not_accepted(self):
  with tempfile.TemporaryDirectory() as tmp:
   g,e,r=self.fixture(tmp);v=json.loads(g.read_text());v["features"].pop();g.write_text(json.dumps(v))
   self.assertFalse(audit(g,e,r)["checks"]["valid_four_ba_geojson"])
if __name__=="__main__":unittest.main()
