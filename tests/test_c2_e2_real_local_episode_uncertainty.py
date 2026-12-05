"""Synthetic episode-level descriptive sensitivity contracts (no empirical claim)."""
import unittest
from scripts.c2_e2_real_local_episode_uncertainty import study

class TestLocalEpisodeUncertainty(unittest.TestCase):
    def test_full_local_roster_and_54cells_with_withheld_sparse_intervals(self):
        count={"CISO":(17,5),"AZPS":(13,4),"BPAT":(18,4)}
        events=[]
        for ba,(n,episodes) in count.items():
            for i in range(n):
                events.append({"ba":ba,"local_date":f"2024-07-{i+1:02d}",
                    "episode_id":f"{ba}_{i%episodes}"})
        summary=[{"ba":ba,"month_window":w,"temperature_caliper_c":cal,"proxy":p,"matched_days":0}
                 for ba in count for w in ("same_month","adjacent_month")
                 for cal in (2,4,6) for p in "ABC"]
        results,loo=study(events,[],summary,200)
        self.assertEqual(len(results),54)
        self.assertEqual(len(loo),234)
        self.assertTrue(all(x["interval_status"].startswith("WITHHELD") for x in results))

    def test_duplicate_event_rejected(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):
            study([{"ba":"CISO","local_date":"2024-07-01","episode_id":"x"}]*2,[],[],200)

if __name__=="__main__":unittest.main()
