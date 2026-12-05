"""Synthetic-only contracts for an independent true-source episode audit."""
import unittest
from scripts.c2_e2_audit_real_local_episode_uncertainty import review

class TestRealEpisodeReconciliation(unittest.TestCase):
    def fixture(self):
        original={"CISO":(17,5),"AZPS":(13,4),"BPAT":(18,4)}
        bootstrap=[];loo=[]
        for ba,(n,ep) in original.items():
            for month in ("same_month","adjacent_month"):
                for cal in (2,4,6):
                    for proxy in "ABC":
                        b={"ba":ba,"month_window":month,"temp_caliper_c":str(cal),"proxy":proxy,
                           "source_local_event_days":str(n),"source_local_episodes":str(ep),
                           "matched_days":"1","episodes_with_matches":"1",
                           "day_weighted_APE_contrast_pp":"1",
                           "episode_equal_APE_contrast_pp":"1",
                           "bootstrap_95pct_lower_pp":"-1",
                           "bootstrap_95pct_upper_pp":"2",
                           "bootstrap_valid_draws":"3000",
                           "bootstrap_requested_draws":"3000",
                           "interval_status":"EXPLORATORY_CONDITIONAL"}
                        bootstrap.append(b)
                        for j in range(ep):
                            loo.append({"ba":ba,"month_window":month,"temp_caliper_c":str(cal),
                              "proxy":proxy,"excluded_local_episode":f"{ba}_{j}",
                              "original_pairs_reoptimized":"False",
                              "matched_days_original":"1",
                              "matched_days_remaining":str(0 if j==0 else 1),
                              "matched_days_removed":str(1 if j==0 else 0),
                              "full_day_mean_APE_contrast_pp":"1",
                              "leave_episode_out_day_mean_APE_contrast_pp":"" if j==0 else "1",
                              "sign_flip_relative_to_full":"False"})
        manifest={"fixed_historical_control_matching":True,"matching_selection_uncertainty_included":False}
        return bootstrap,loo,manifest

    def test_source_54_and_234_rows(self):
        b,l,m=self.fixture()
        result=review(b,l,m)
        self.assertEqual(result["intervals_containing_zero"],54)
        self.assertEqual(result["real_fixed_pair_episode_LOO_scenarios"],234)
        self.assertEqual(len(result["sensitivity_adjacent_month_2C"]),9)

    def test_missing_episode_is_rejected(self):
        b,l,m=self.fixture()
        with self.assertRaisesRegex(ValueError,"LOO coverage"):
            review(b,l[:-1],m)

    def test_mutated_bootstrap_interval_rejected(self):
        b,l,m=self.fixture()
        b[0]["bootstrap_95pct_lower_pp"]="nan"
        with self.assertRaisesRegex(ValueError,"nonfinite"):
            review(b,l,m)

    def test_source_manifest_rejects_reoptimized_pair_claim(self):
        b,l,m=self.fixture()
        m["fixed_historical_control_matching"]=False
        with self.assertRaisesRegex(ValueError,"unapproved"):
            review(b,l,m)

if __name__=="__main__":unittest.main()
