"""Synthetic-only invariants for independent original local-episode re-Hungarian audit."""
import unittest
from scripts.c2_e2_audit_real_local_episode_rematch import audit

class AuditLocalRematch(unittest.TestCase):
    def fixture(self):
        summary=[];details=[]
        for ba,n in {"CISO":5,"AZPS":4,"BPAT":4}.items():
            for p in "ABC":
                for m in ("same_month","adjacent_month"):
                    for c in (2,4,6):
                        for ep in range(n):
                            name=f"{ba}_EP{ep}"
                            summary.append({"ba":ba,"proxy":p,"month_window":m,"temperature_caliper_c":str(c),
                              "excluded_local_episode":name,"remaining_eligible_event_days":"1",
                              "reoptimized_matched_days":"1","original_day_mean_APE_pp":"1.0",
                              "reoptimized_leave_episode_out_APE_pp":"1.0",
                              "shared_event_days_with_changed_controls":"0",
                              "newly_matched_event_days_after_rematch":"0",
                              "formerly_matched_event_days_lost":"0",
                              "original_vs_reoptimized_sign_flip":"False"})
                            details.append({"ba":ba,"proxy":p,"month_window":m,"temperature_caliper_c":str(c),
                              "excluded_local_episode":name,"event_day":"2024-07-01","rematched":"True",
                              "original_control_day":"2023-07-03","reoptimized_control_day":"2023-07-03",
                              "APE_difference_pp":"1.0"})
        manifest={"historical_matching_reoptimized_after_episode_removal":True,"scenario_rows":234}
        return summary,details,manifest

    def test_full_234(self):
        summary,details,manifest=self.fixture()
        result=audit(summary,details,manifest)
        self.assertEqual(result["verified_rematch_scenarios"],234)
        self.assertEqual(result["reoptimized_sign_flip_episode_scenarios"],0)

    def test_duplicate_original_control_rejected(self):
        summary,details,manifest=self.fixture()
        details.append(dict(details[0],event_day="2024-07-02"))
        summary[0]["remaining_eligible_event_days"]="2"
        summary[0]["reoptimized_matched_days"]="2"
        with self.assertRaisesRegex(ValueError,"control duplicated"):
            audit(summary,details,manifest)

    def test_mutated_sign_flip_rejected(self):
        summary,details,manifest=self.fixture()
        summary[0]["original_vs_reoptimized_sign_flip"]="True"
        with self.assertRaisesRegex(ValueError,"sign flip mislabeled"):
            audit(summary,details,manifest)

if __name__=="__main__":unittest.main()
