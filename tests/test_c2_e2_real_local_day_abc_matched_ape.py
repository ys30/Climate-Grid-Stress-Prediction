"""Synthetic contracts only; NOT research data or claimed empirical outcome."""
import datetime as dt,tempfile,csv,json,hashlib,unittest
from pathlib import Path
from scripts.c2_e2_real_local_day_abc_matched_ape import analyze,load_weather

class TestLocalMatchedAPE(unittest.TestCase):
    def test_fixed_historical_control_not_reused(self):
        ev=[{"ba":"CISO","day":dt.date(2024,7,1),"episode":"E1","load":100.,"ape":10.},
            {"ba":"CISO","day":dt.date(2024,7,8),"episode":"E1","load":100.,"ape":20.}]
        co=[{"ba":"CISO","day":dt.date(2023,7,3),"episode":"","load":100.,"ape":5.}]
        keys={(r["ba"],r["day"],p):25. for r in ev+co for p in "ABC"}
        # Other BAs not required for synthetic function contract; other
        # summary windows output zero matched entries (no real inference).
        details,summary,common=analyze(ev,co,keys)
        for p in "ABC":
            rows=[r for r in details if r["ba"]=="CISO" and r["proxy"]==p
                  and r["month_window"]=="adjacent_month" and r["temperature_caliper_c"]==2]
            self.assertLessEqual(len(rows),1)
        self.assertEqual(len(summary),54)
        self.assertEqual(len(common),18)

    def test_full_provenance_required_before_any_match(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);w=base/"weather.csv";m=base/"manifest.json"
            w.write_text("role,ba,local_date,spatial_proxy,expected_hour_count,observed_hour_count,temperature_mean_c,source_is_real_hourly_ERA5\n")
            m.write_text(json.dumps({"required_BA_proxy_hour_keys":78263,
                "observed_BA_proxy_hour_keys":78263,"daily_BA_proxy_rows":3261,"local_BA_days":1087,
                "daily_output_sha256":hashlib.sha256(w.read_bytes()).hexdigest(),
                "spatial_proxy_approved":False,"matched_APE_computed":False}))
            with self.assertRaisesRegex(ValueError,"coverage prerequisite"):
                load_weather(w,m,[],[])

if __name__=="__main__":unittest.main()
