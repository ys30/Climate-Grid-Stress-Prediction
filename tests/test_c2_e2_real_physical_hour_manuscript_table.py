"""Source-hour manuscript gate: synthetic tests, not empirical claims."""
import unittest
from scripts.c2_e2_real_physical_hour_manuscript_table import summarize, render

def make_rows():
    rows = []
    for ba, n in (("CISO",12),("AZPS",10),("BPAT",17)):
        for i in range(n):
            rows.append({
                "ba":ba, "same_BA_calendar_date_label":f"2024-07-{i+1:02d}",
                "UTC_source_interval_hours":"24",
                "local_source_interval_hours":"24",
                "physically_identical_source_hour_intersection":"17",
                "UTC_only_hours":"7","local_only_hours":"7",
                "UTC_peak_MW":"100","local_peak_MW":"110",
                "intersection_peak_MW":"99",
                "local_minus_UTC_peak_MW":"10",
                "UTC_archived_peak_APE_pct":"2",
                "local_archived_peak_APE_pct":"3",
                "local_minus_UTC_archived_APE_pp":"1",
                "different_observed_peak_timestamp_sets":"true",
                "same_physical_24h_window":"False",
                "same_physical_hour_intersection_is_identical_measurements":"True"
            })
    return rows

class TestPhysicalManuscript(unittest.TestCase):
    def test_valid_roster_and_descriptive_output(self):
        r = summarize(make_rows())
        self.assertEqual([x["common_date_labels"] for x in r], [12,10,17])
        self.assertEqual(r[0]["different_peak_MW_count"], 12)
        self.assertIn("not a matched event-control", render(r))
    def test_wrong_count_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "39"):
            summarize(make_rows()[:-1])
    def test_duplicate_fails_closed(self):
        rows=make_rows()
        rows[1]["same_BA_calendar_date_label"]=rows[0]["same_BA_calendar_date_label"]
        with self.assertRaisesRegex(ValueError,"duplicate"):
            summarize(rows)
    def test_partition_violation_fails_closed(self):
        rows=make_rows()
        rows[0]["UTC_only_hours"]="6"
        with self.assertRaisesRegex(ValueError, "partition"):
            summarize(rows)
    def test_false_identity_is_required(self):
        rows=make_rows()
        rows[0]["same_physical_24h_window"]="True"
        with self.assertRaisesRegex(ValueError, "identical"):
            summarize(rows)
    def test_source_peak_reproduction(self):
        rows=make_rows()
        rows[0]["local_minus_UTC_peak_MW"]="9"
        with self.assertRaisesRegex(ValueError, "Peak change"):
            summarize(rows)
if __name__ == "__main__":
    unittest.main()
