"""Synthetic-only guards for original E2 episode bootstrap. No real observations."""
import unittest
from scripts.c2_e2_real_episode_cluster_bootstrap import episode_boot,calculate

class TestEpisodeClusterBootstrap(unittest.TestCase):
    def test_deterministic_and_episode_equal(self):
        groups={"ep1":[1.0,3.0],"ep2":[5.0],"ep3":[9.0]}
        x=episode_boot(groups,seed=4,reps=1000)
        self.assertEqual(x,episode_boot(groups,seed=4,reps=1000))
        self.assertAlmostEqual(x[0],(2+5+9)/3)
        self.assertLessEqual(x[1],x[0])
        self.assertGreaterEqual(x[2],x[0])
    def test_sparse_two_matched_episodes_withholds_interval(self):
        data={"ep1":[1.0],"ep2":[],"ep3":[3.0],"ep4":[]}
        x=episode_boot(data,seed=7,reps=1000)
        self.assertEqual(x[0],2)
        self.assertIsNone(x[1])
        self.assertIsNone(x[2])
    def test_no_match_withholds_interval(self):
        x=episode_boot({"ep1":[],"ep2":[],"ep3":[]},seed=7,reps=1000)
        self.assertIsNone(x[0])
        self.assertIsNone(x[1])
    def test_frozen_14_episode_roster_required(self):
        with self.assertRaisesRegex(ValueError,"51-day 14-episode"):
            calculate([],[],200)
    def test_invalid_replicate_count(self):
        with self.assertRaisesRegex(ValueError,"at least 200"):
            calculate([],[],100)

if __name__=="__main__":
    unittest.main()
