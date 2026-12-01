"""Synthetic-only negative contracts for original episode leave-one-out."""
import unittest
from unittest.mock import patch
from datetime import date,timedelta
from scripts.c2_e2_real_episode_leave_one_out import compute

def events():
    result=[]
    for ba,n,k in (("CISO",17,5),("AZPS",16,5),("BPAT",18,4)):
        for i in range(n):
            result.append({"ba":ba,"day":date(2024,7,1)+timedelta(days=i),
                           "episode":f"{ba}_{i%k}","ape":1.0})
    return result

def summary():
    return [dict(ba=ba,month_window=w,temp_caliper_c=str(cal),proxy=p,matched_days="0")
        for ba in ("CISO","AZPS","BPAT")
        for w in ("same_month","adjacent_month") for cal in (2,4,6) for p in "ABC"]

class TestLeaveOneEpisode(unittest.TestCase):
    def test_empty_matches_preserve_all_14_episode_exclusions(self):
        def read(path):
            if path=="summary":return summary()
            if path=="pairs":return []
            raise AssertionError(path)
        with patch("scripts.c2_e2_real_episode_leave_one_out.cohort",return_value=events()),patch("scripts.c2_e2_real_episode_leave_one_out.read",side_effect=read):
            rows=compute("events","pairs","summary")
        self.assertEqual(len(rows),252)
        self.assertTrue(all(r["insufficient_remaining_matches"] for r in rows))
    def test_wrong_matching_summary_is_rejected(self):
        with patch("scripts.c2_e2_real_episode_leave_one_out.cohort",return_value=events()),patch("scripts.c2_e2_real_episode_leave_one_out.read",return_value=[]):
            with self.assertRaisesRegex(ValueError,"54"):
                compute("events","pairs","summary")

if __name__=="__main__":
    unittest.main()
