"""Synthetic 51 UTC vs 48 local source-roster contracts, not observed data."""
import unittest
from scripts.c2_e2_utc_local_event_label_overlap import cohort,compare,EXPECTED_UTC,EXPECTED_LOCAL,EXPECTED_UTC_EP,EXPECTED_LOCAL_EP

def fixture(mode):
    sizes=EXPECTED_UTC if mode=="utc" else EXPECTED_LOCAL
    eps=EXPECTED_UTC_EP if mode=="utc" else EXPECTED_LOCAL_EP
    rows=[]
    for ba,n in sizes.items():
        for i in range(n):
            core={"ba":ba,"episode_id":f"{ba}-{i%eps[ba]}"}
            if mode=="utc":
                core.update({"date_utc":f"2024-07-{i+1:02d}","peak_mw":"100","ape_pct":"2"})
            else:
                core.update({"local_date":f"2024-07-{i+1:02d}","actual_peak_mw":"101","archived_peak_APE_pct":"3"})
            rows.append(core)
    return rows

class TestCommonCalendarLabel(unittest.TestCase):
    def test_exact_source_cohort_conservation(self):
        u=cohort(fixture("utc"),"utc");l=cohort(fixture("local"),"local")
        groups,pairs=compare(u,l)
        self.assertEqual(sum(x["utc_event_BA_days"] for x in groups),51)
        self.assertEqual(sum(x["local_event_BA_days"] for x in groups),48)
        self.assertEqual(len(pairs),48)
        self.assertTrue(all(r["same_physical_daily_interval"] is False for r in pairs))
    def test_duplicate_event_source_rejected(self):
        rows=fixture("utc")
        with self.assertRaisesRegex(ValueError,"duplicate"):
            cohort(rows+[dict(rows[0])],"utc")
    def test_wrong_frozen_original_local_episode_rejected(self):
        rows=fixture("local")
        rows[0]["episode_id"]="NEW-EXTRA"
        with self.assertRaisesRegex(ValueError,"event/episode counts"):
            cohort(rows,"local")
if __name__=="__main__":unittest.main()
