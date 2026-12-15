"""C2 E3 B2 independent geometry source-lineage safety regression tests."""
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/"protocols/C2_E3_B2_SOURCE_LINEAGE_ADMISSION_STATUS_20261215.json"

class SourceLineageAdmission(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x=json.loads(DOC.read_text())
    def test_no_fake_independence_based_on_high_polygon_overlap(self):
        c=self.x["source_comparisons"]["cec_hifld_ciso"]
        self.assertGreater(c["same_method_make_valid_iou"],0.95)
        self.assertGreater(c["same_method_buffer0_iou"],0.95)
        self.assertEqual(c["CEC_HIFLD_same_original_cartographic_lineage"],"UNKNOWN")
        self.assertIs(c["independence_of_polygon_lineage_proven"],False)
        self.assertIs(c["CEC_source_validity_for_2020_to_2025_established"],False)
        self.assertEqual(c["cec_source_feature_count"],2)
        self.assertIs(c["cec_source_feature_2_valid"],False)
    def test_bpat_not_substituted_by_transmission_or_service_territory(self):
        c=self.x["source_comparisons"]["bpa_operator_boundary"]
        for k in ("official_dated_BPAT_control_area_GIS_polygon_acquired",
                  "transmission_asset_map_accepted_as_BAA_polygon",
                  "retail_service_territory_accepted_as_BAA_polygon",
                  "HIFLD_BPAt_repair_approved"):
            self.assertIs(c[k],False,k)
    def test_e2_wave_verified_is_not_complete_or_geography_approval(self):
        c=self.x["source_comparisons"]["e2_actual_demand_sources"]
        self.assertEqual((c["wave1_verified_ba_years"],c["wave2_verified_ba_years"],c["wave3_verified_ba_years"]),(8,6,8))
        self.assertLess(c["wave3_verified_ba_years"],c["wave3_expected_ba_years"])
        self.assertEqual(c["wave3_missing_or_expired_ba_year"],"AZPS:2023")
        self.assertIs(c["source_hour_coverage_is_not_geographical_source_admission"],True)
        for number,path in enumerate(c["status_documents"]):
            actual=json.loads((ROOT/path).read_text())
            self.assertEqual(actual["verified_ba_years"],c[f"wave{number+1}_verified_ba_years"])
    def test_azps_2023_new_source_anomaly_evidence_is_not_wave3_pass(self):
        e=self.x["source_comparisons"]["e2_actual_demand_sources"]
        a=e["azps_2023_new_independent_forensic_evidence"]
        self.assertEqual(a["separate_source_retrieval_run_id"],49596169751)
        self.assertEqual(a["source_2023_UTC_hours_present"],8760)
        self.assertEqual(a["invalid_negative_values"],2)
        self.assertFalse(a["strict_annual_QA_pass"])
        self.assertFalse(a["geographic_or_weather_model_admitted"])
        self.assertEqual(e["wave3_verified_ba_years"],8)

    def test_all_geographical_model_admission_gates_remain_closed(self):
        gates=self.x["approval_gates"]
        self.assertEqual(len(gates),8)
        for k,v in gates.items():
            self.assertIs(v,False,k)

if __name__=="__main__":
    unittest.main()
