"""No invented BA reporting zone: synthetic-only UTC/local conversion gates."""
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

from scripts.c2_e2_eia930_utc_reporting_day_audit import audit,parse_utc,zone_config

ZONES={"CISO":ZoneInfo("America/Los_Angeles"),
       "AZPS":ZoneInfo("America/Phoenix"),
       "BPAT":ZoneInfo("America/Los_Angeles")}

class TestLocalReportingDateAudit(unittest.TestCase):
    def test_source_zone_is_explicit_and_not_inferred(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"zones.json"
            p.write_text(json.dumps({k:v.key for k,v in ZONES.items()}))
            result=zone_config(p)
            self.assertEqual(set(result),set(ZONES))
            p.write_text(json.dumps({"CISO":"PST","AZPS":"MST","BPAT":"UTC"}))
            with self.assertRaises(ValueError):zone_config(p)

    def test_timezone_offset_is_mandatory(self):
        with self.assertRaises(ValueError):parse_utc("2024-07-01T08:00:00")
        with self.assertRaises(ValueError):parse_utc("2024-07-01T08:00:00-07:00")
        self.assertEqual(parse_utc("2024-07-01T08:00:00Z").hour,8)

    def test_utc_calendar_day_crosses_previous_local_date(self):
        rows=[{"ba":"CISO","timestamp_utc":"2024-07-01T02:00:00Z",
               "source_date_utc":"2024-07-01"},
              {"ba":"AZPS","timestamp_utc":"2024-07-01T02:00:00+00:00",
               "source_date_utc":"2024-07-01"}]
        hourly,days,summary=audit(rows,ZONES)
        self.assertTrue(all(r["local_date"]=="2024-06-30" for r in hourly))
        self.assertTrue(all(r["local_weekday_differs"]=="True" for r in hourly))
        self.assertTrue(all(r["local_month_differs"]=="True" for r in hourly))
        self.assertEqual(summary[0]["utc_vs_local_date_mismatches"],1)
        self.assertTrue(all(r["complete_local_day_verified"]=="False" for r in days))

    def test_dst_local_day_23_and_25_hours_no_automatic_completeness(self):
        # Synthetic UTC hourly streams across US 2024 DST transitions.
        for start,n_expected in ((dt.datetime(2024,3,10,9,tzinfo=dt.timezone.utc),23),
                                  (dt.datetime(2024,11,3,8,tzinfo=dt.timezone.utc),25)):
            rows=[{"ba":"CISO",
                   "timestamp_utc":(start+dt.timedelta(hours=i)).isoformat()}
                  for i in range(n_expected)]
            hourly,days,_=audit(rows,ZONES)
            self.assertEqual(len(days),1)
            self.assertEqual(days[0]["observed_hour_ending_timestamps"],n_expected)
            self.assertEqual(days[0]["complete_local_day_verified"],"False")

    def test_local_midnight_hour_ending_belongs_to_prior_operating_day(self):
        # 07:00Z July 1 = 00:00 PDT July 1, ending June 30 hour 24.
        rows=[{"ba":"CISO","timestamp_utc":"2024-07-01T07:00:00Z"}]
        hourly,days,_=audit(rows,ZONES)
        self.assertEqual(hourly[0]["local_instant_calendar_date"],"2024-07-01")
        self.assertEqual(hourly[0]["local_date"],"2024-06-30")
        self.assertEqual(days[0]["local_date"],"2024-06-30")
        # An hour ending 01:00 PDT July 1 is counted on July 1.
        rows=[{"ba":"CISO","timestamp_utc":"2024-07-01T08:00:00Z"}]
        hourly,_,_=audit(rows,ZONES)
        self.assertEqual(hourly[0]["local_date"],"2024-07-01")

    def test_duplicate_and_wrong_cohort_date_rejected(self):
        row={"ba":"BPAT","timestamp_utc":"2024-07-01T02:00:00Z"}
        with self.assertRaises(ValueError):audit([row,row],ZONES)
        with self.assertRaises(ValueError):
            audit([{**row,"source_date_utc":"2024-06-30"}],ZONES)

if __name__=="__main__":unittest.main()
