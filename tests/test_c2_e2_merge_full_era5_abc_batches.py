"""Contract tests only: synthetic plan is not original ERA5 evidence."""
import json
import tempfile
import unittest
from pathlib import Path
from scripts.c2_e2_merge_full_era5_abc_batches import merge

class TestFullERA5BatchMerge(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.plan = self.root / "plan.json"
        self.output = self.root / "out"

    def write_plan(self, dates, **kwargs):
        plan = dict(type="C2_E2_UNAPPROVED_SPATIAL_ERA5_DATE_ACQUISITION_PLAN",
                    geography_approved=False, model_training_permitted=False,
                    batches=[{"index":1,"utc_dates":dates}],
                    upstream_cohort_csv_sha256={"2024_events":"a"*64,"2023_controls":"b"*64})
        plan.update(kwargs)
        self.plan.write_text(json.dumps(plan))
        return plan

    def test_missing_entire_408_day_plan_rejected(self):
        self.write_plan(["2023-01-01"])
        with self.assertRaisesRegex(ValueError,"408 distinct"):
            merge(self.plan,[],self.output)
        self.assertFalse(self.output.exists())

    def test_duplicate_408_date_plan_rejected(self):
        self.write_plan(["2023-01-01"]*408)
        with self.assertRaisesRegex(ValueError,"408 distinct"):
            merge(self.plan,[],self.output)

    def test_missing_batch_rejected_before_write(self):
        from datetime import date,timedelta
        dates=[(date(2023,1,1)+timedelta(days=i)).isoformat() for i in range(408)]
        self.write_plan(dates)
        with self.assertRaisesRegex(ValueError,"all original planned source batches"):
            merge(self.plan,[],self.output)
        self.assertFalse(self.output.exists())

    def test_false_geography_admission_rejected(self):
        self.write_plan(["2023-01-01"],geography_approved=True)
        with self.assertRaisesRegex(ValueError,"scientific admission"):
            merge(self.plan,[],self.output)

if __name__=="__main__":
    unittest.main()
