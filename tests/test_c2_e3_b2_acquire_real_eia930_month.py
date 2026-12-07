"""Offline contract tests for real-source month EIA parser (not empirical data)."""
import json
import unittest
from scripts.c2_e3_b2_acquire_real_eia930_month import expected_labels,parse_month_response

def source(ba="SRP",year=2024,month=2,values=None):
    labels=expected_labels(year,month)
    rows=[{"respondent":ba,"type":"D","period":h.strftime("%Y-%m-%dT%H"),
           "value":str(100+i) if values is None else values(i)}
          for i,h in enumerate(labels)]
    return json.dumps({"response":{"total":len(rows),"data":rows}}).encode()

class TestRealMonthSourceParser(unittest.TestCase):
    def test_leap_february_exact_hours(self):
        rows,flags=parse_month_response(source(), "SRP", 2024, 2)
        self.assertEqual(len(rows),696)
        self.assertEqual(rows[0]["utc_hour_start"],"2024-02-01T00")
        self.assertEqual(rows[-1]["utc_hour_start"],"2024-02-29T23")
        self.assertEqual(flags["missing_source_values"],0)

    def test_real_source_anomalies_retained_not_filled(self):
        values=lambda i: None if i==1 else ("-3" if i==2 else "0" if i==3 else "100")
        rows,flags=parse_month_response(source(values=values),"SRP",2024,2)
        self.assertEqual(len(rows),696)
        self.assertEqual(flags["missing_source_values"],1)
        self.assertEqual(flags["nonpositive_source_values"],2)
        self.assertEqual(rows[1]["original_reported_demand_value"],"")
        self.assertEqual(rows[2]["original_reported_demand_value"],"-3")

    def test_duplicate_or_missing_hour_rejected(self):
        doc=json.loads(source())
        doc["response"]["data"].append(dict(doc["response"]["data"][0]))
        doc["response"]["total"]+=1
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            parse_month_response(json.dumps(doc).encode(),"SRP",2024,2)
        doc["response"]["data"].pop()
        doc["response"]["total"]-=2
        with self.assertRaisesRegex(ValueError,"pagination"):
            parse_month_response(json.dumps(doc).encode(),"SRP",2024,2)

    def test_wrong_ba_rejected(self):
        with self.assertRaisesRegex(ValueError,"Wrong BA"):
            parse_month_response(source(),"CISO",2024,2)

if __name__=="__main__":
    unittest.main()
