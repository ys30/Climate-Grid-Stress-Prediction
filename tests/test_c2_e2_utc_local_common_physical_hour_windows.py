"""Synthetic physical interval tests; genuine EIA-930 observations require source workflow."""
import datetime as dt
import unittest
from scripts.c2_e2_utc_local_common_physical_hour_windows import reconstruct,UTC

class TestOriginalHourlyWindowIntersection(unittest.TestCase):
    def fixture(self,ba="CISO",date=dt.date(2024,7,10)):
        first=dt.datetime(2024,7,8,tzinfo=UTC)
        data={}
        for i in range(120):
            midpoint=first+dt.timedelta(minutes=30,hours=i)
            val=float(1000+i)
            data[(ba,midpoint+dt.timedelta(minutes=30))]={"D":val,"DF":val+10}
        return data,{(ba,date.isoformat())}
    def test_hour_ending_midpoint_and_local_UTC_intersection(self):
        rows,hours=reconstruct(*self.fixture())
        self.assertEqual(len(rows),1)
        r=rows[0]
        self.assertEqual(r["UTC_source_interval_hours"],24)
        self.assertEqual(r["local_source_interval_hours"],24)
        self.assertEqual(r["physically_identical_source_hour_intersection"],17)
        self.assertEqual(r["UTC_only_hours"],7)
        self.assertEqual(r["local_only_hours"],7)
        self.assertFalse(r["same_physical_24h_window"])
        self.assertEqual(len(hours),31)
        self.assertEqual(sum(h["hour_partition"]=="intersection" for h in hours),17)
        self.assertTrue(all(h["source_UTC_interval_midpoint"].endswith(":30:00+00:00") for h in hours))
    def test_missing_original_source_hour_fails_closed(self):
        records,labels=self.fixture()
        del records[next(k for k in records if k[1].hour==12 and k[1].date()==dt.date(2024,7,10))]
        with self.assertRaisesRegex(ValueError,"incomplete authentic"):
            reconstruct(records,labels)
    def test_actual_DST_spring_local_day_23_hours(self):
        records={}
        first=dt.datetime(2024,3,8,tzinfo=UTC)
        for i in range(120):
            midpoint=first+dt.timedelta(hours=i,minutes=30)
            records[("CISO",midpoint+dt.timedelta(minutes=30))]={"D":100.0,"DF":102.0}
        rows,_=reconstruct(records,{("CISO","2024-03-10")})
        self.assertEqual(rows[0]["local_source_interval_hours"],23)
        self.assertEqual(rows[0]["UTC_source_interval_hours"],24)
        self.assertGreater(rows[0]["physically_identical_source_hour_intersection"],0)

    def test_fall_back_local_day_has_25_hours(self):
        records={}
        first=dt.datetime(2024,11,1,tzinfo=UTC)
        for i in range(144):
            midpoint=first+dt.timedelta(hours=i,minutes=30)
            records[("BPAT",midpoint+dt.timedelta(minutes=30))]={"D":100.0+i,"DF":103.0+i}
        rows,hours=reconstruct(records,{("BPAT","2024-11-03")})
        r=rows[0]
        self.assertEqual(r["local_source_interval_hours"],25)
        self.assertEqual(r["UTC_source_interval_hours"],24)
        self.assertEqual(len(hours),len(set(h["source_UTC_interval_midpoint"] for h in hours)))
        self.assertEqual(len(hours),24+25-r["physically_identical_source_hour_intersection"])

    def test_arizona_phoenix_does_not_switch_dst(self):
        for day in ("2024-03-10","2024-07-10","2024-11-03"):
            date=dt.date.fromisoformat(day)
            first=dt.datetime.combine(date-dt.timedelta(days=2),dt.time(),tzinfo=UTC)
            records={}
            for i in range(144):
                midpoint=first+dt.timedelta(hours=i,minutes=30)
                records[("AZPS",midpoint+dt.timedelta(minutes=30))]={"D":100.0,"DF":105.0}
            rows,_=reconstruct(records,{("AZPS",day)})
            r=rows[0]
            self.assertEqual(r["local_source_interval_hours"],24)
            self.assertEqual(r["physically_identical_source_hour_intersection"],17)

    def test_boundary_specific_peak_is_not_attributed_to_common_hours(self):
        records,labels=self.fixture()
        ba,day=next(iter(labels))
        # July CISO is UTC-7; 01:30 UTC belongs to the UTC day only.
        t=dt.datetime(2024,7,10,2,tzinfo=UTC)  # 01:30 interval midpoint
        records[(ba,t)]={"D":9999.0,"DF":9990.0}
        rows,hours=reconstruct(records,labels)
        r=rows[0]
        self.assertEqual(r["UTC_peak_MW"],9999.0)
        self.assertLess(r["local_peak_MW"],9999.0)
        self.assertLess(r["intersection_peak_MW"],9999.0)
        self.assertTrue(r["different_observed_peak_timestamp_sets"])
        self.assertEqual(next(h for h in hours if h["source_UTC_interval_midpoint"]=="2024-07-10T01:30:00+00:00")["hour_partition"],"utc_only")
if __name__=="__main__":unittest.main()
