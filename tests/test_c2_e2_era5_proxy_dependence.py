"""Offline controls for E1 candidate-BA temperature dependence; no invented ERA5 results."""
import unittest
from scripts.c2_e2_era5_proxy_dependence import pair_stats,analyze

class TestCandidateERA5Dependence(unittest.TestCase):
    def test_high_correlation_can_coexist_with_large_offset(self):
        r=pair_stats([(1,4),(2,5),(3,6),(4,7)])
        self.assertAlmostEqual(r["pearson_r"],1)
        self.assertEqual(r["mean_abs_t_difference_c"],3)
        self.assertEqual(r["mean_signed_a_minus_b_c"],-3)
    def test_nearest_rank_p95(self):
        r=pair_stats([(float(i),float(2*i)) for i in range(1,21)])
        self.assertEqual(r["p95_abs_t_difference_c"],19)
    def test_zero_variance_fails(self):
        with self.assertRaisesRegex(ValueError,"variance"):
            pair_stats([(1,2),(1,3)])
    def test_insufficient_hours_fails(self):
        with self.assertRaisesRegex(ValueError,"insufficient"):
            pair_stats([(1,2)])
    def test_incomplete_year_fails(self):
        with self.assertRaisesRegex(ValueError,"completeness"):
            analyze({(2024,"2024-01-01T00:00"):dict.fromkeys(("AZPS","SRP","CISO","BPAT"),0.)})
if __name__=="__main__":unittest.main()
