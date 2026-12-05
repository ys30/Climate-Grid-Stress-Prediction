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
if __name__=="__main__":unittest.main()
