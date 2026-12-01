"""Synthetic-only C2 E2 matchability selection guard tests (not observational results)."""
import unittest
from datetime import date
from scripts.c2_e2_real_matchability_selection_diagnostic import diagnose

class TestMatchabilitySelection(unittest.TestCase):
    @staticmethod
    def input_rows():
        event_counts={"CISO":(17,5),"AZPS":(16,5),"BPAT":(18,4)}
        # Synthetic input parser mock is not used: we test the public fail-closed
        # cohort count and immutable scenario validation in a focused unit.
        return event_counts

    def test_missing_original_roster_cannot_be_reported(self):
        from unittest.mock import patch
        with patch("scripts.c2_e2_real_matchability_selection_diagnostic.cohort", return_value=[]):
            with self.assertRaisesRegex(ValueError,"51-day roster"):
                diagnose("not-read.csv","not-read.csv","not-read.csv")

    def test_full_roster_rejects_wrong_episode_count(self):
        from unittest.mock import patch
        rows=[]
        for ba,(n,_) in self.input_rows().items():
            for i in range(n):
                rows.append({"ba":ba,"day":date(2024,7,1).replace(day=i+1),"episode":"one",
                             "ape":1.0})
        with patch("scripts.c2_e2_real_matchability_selection_diagnostic.cohort",return_value=rows):
            with self.assertRaisesRegex(ValueError,"episode structure"):
                diagnose("not-read.csv","not-read.csv","not-read.csv")

if __name__=="__main__":
    unittest.main()
