"""Synthetic tests for reporting-day source pairing and hour-ending boundary."""
import datetime as dt
import unittest
from scripts.c2_e2_real_2024_reporting_day_sensitivity import audit

class TestHourEndingDayAudit(unittest.TestCase):
    def test_utc_midnight_vs_local_operating_day(self):
        # CISO PDT midnight July 1 = 2024-07-01 07Z hour end.
        rows={}
        for j in range(24):
            instant=dt.datetime(2024,7,1,7,tzinfo=dt.timezone.utc)+dt.timedelta(hours=j)
            rows["CISO",instant]={"D":100.0+j,"DF":105.0+j}
        daily,paired,summary=audit(rows)
        local={r["date"]:r for r in daily if r["ba"]=="CISO" and r["mode"]=="reporting_local"}
        self.assertEqual(local["2024-06-30"]["observed_unique_hours"],1)
        self.assertEqual(local["2024-07-01"]["observed_unique_hours"],23)
        self.assertFalse(local["2024-07-01"]["complete"])
        self.assertEqual(summary[0]["2024_complete_reporting_local_days"],0)

    def test_full_dst_spring_local_day_is_23_hours(self):
        # March 10, 2024, CISO hour endings 09Z March 10 through 07Z March 11.
        records={}
        start=dt.datetime(2024,3,10,9,tzinfo=dt.timezone.utc)
        for i in range(23):
            records["CISO",start+dt.timedelta(hours=i)]={"D":200.0,"DF":205.0}
        days,_,_=audit(records)
        local=[x for x in days if x["ba"]=="CISO" and x["mode"]=="reporting_local"
               and x["date"]=="2024-03-10"]
        self.assertEqual(len(local),1)
        self.assertEqual(local[0]["expected_hours"],23)
        self.assertTrue(local[0]["complete"])

    def test_full_dst_fall_local_day_is_25_hours(self):
        start=dt.datetime(2024,11,3,8,tzinfo=dt.timezone.utc)
        records={("BPAT",start+dt.timedelta(hours=i)):{"D":200.0,"DF":205.0}
                 for i in range(25)}
        days,_,_=audit(records)
        local=[x for x in days if x["ba"]=="BPAT" and x["mode"]=="reporting_local"
               and x["date"]=="2024-11-03"]
        self.assertEqual(local[0]["expected_hours"],25)
        self.assertTrue(local[0]["complete"])

    def test_both_types_required_for_complete_day(self):
        start=dt.datetime(2024,7,1,8,tzinfo=dt.timezone.utc)
        data={("CISO",start+dt.timedelta(hours=i)):{"D":200.0,"DF":205.0}
              for i in range(24)}
        data["CISO",start+dt.timedelta(hours=4)]={"D":200.0}
        days,_,_=audit(data)
        local=[x for x in days if x["ba"]=="CISO" and x["mode"]=="reporting_local"
               and x["date"]=="2024-07-01"]
        self.assertFalse(local[0]["complete"])

if __name__=="__main__":unittest.main()
