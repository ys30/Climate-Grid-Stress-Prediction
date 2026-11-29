"""Synthetic-only end-to-end tests of frozen C2 E2 structural admission."""
import csv
import hashlib
import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from scripts.c2_e2_frozen_cohort_gate import inspect

COUNTS = {"CISO": (17, 5), "AZPS": (16, 5), "BPAT": (18, 4)}

def csv_write(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

class TestFrozenE2Cohort(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.events = []
        self.controls = []
        self.weather = []
        for ba, (n_days, n_episodes) in COUNTS.items():
            for i in range(n_days):
                day = date(2024, 7, 1) + timedelta(days=i)
                self.events.append(dict(ba=ba, date_utc=day.isoformat(),
                    episode_id=f"{ba}-e{i % n_episodes}", peak_mw=100, ape_pct=2))
                self.weather.append(dict(ba=ba, date_utc=day.isoformat(),
                    temperature_mean_c=20))
            for i in range(4):
                day = date(2023, 7, 3) + timedelta(days=i)
                self.controls.append(dict(ba=ba, date_utc=day.isoformat(),
                    peak_mw=100, ape_pct=2))
                self.weather.append(dict(ba=ba, date_utc=day.isoformat(),
                    temperature_mean_c=19))
        self.ep = self.dir / "events.csv"
        self.cp = self.dir / "controls.csv"
        self.write_cohorts()
        self.proxies = {"A": str(self.dir / "A.csv"), "B": str(self.dir / "B.csv")}
        self.write_weather()

    def write_cohorts(self):
        csv_write(self.ep, self.events, ["ba","date_utc","episode_id","peak_mw","ape_pct"])
        csv_write(self.cp, self.controls, ["ba","date_utc","peak_mw","ape_pct"])

    def write_weather(self):
        for name, path in self.proxies.items():
            filename = Path(path)
            csv_write(filename, self.weather, ["ba","date_utc","temperature_mean_c"])
            meta = dict(sha256_csv=hashlib.sha256(filename.read_bytes()).hexdigest(),
                source_dataset="SYNTHETIC STRUCTURAL TEST ONLY",
                spatial_method=name, source_geometry_sha256="a"*64,
                geography_approved=False, original_real_era5=True,
                model_training_eligible=False)
            filename.with_suffix(".manifest.json").write_text(json.dumps(meta))

    def check(self):
        return inspect(self.ep, self.cp, self.proxies)

    def test_51_days_14_episodes_pass_structural_only(self):
        result = self.check()
        self.assertEqual(sum(result["frozen_2024_event_days"].values()), 51)
        self.assertEqual(sum(result["frozen_2024_episodes"].values()), 14)
        self.assertTrue(result["full_cohort_weather_complete"])
        self.assertFalse(result["real_era5_source_independently_authenticated"])
        self.assertFalse(result["model_training_permitted"])

    def test_missing_event_rejected(self):
        self.events.pop()
        self.write_cohorts()
        with self.assertRaisesRegex(ValueError, "event-day cohort mismatch"):
            self.check()

    def test_changed_episode_count_rejected(self):
        self.events[0]["episode_id"] = "an-extra-episode"
        self.write_cohorts()
        with self.assertRaisesRegex(ValueError, "episode cohort mismatch"):
            self.check()

    def test_missing_weather_date_rejected(self):
        self.weather.pop()
        self.write_weather()
        with self.assertRaisesRegex(ValueError, "weather coverage mismatch"):
            self.check()

    def test_weather_csv_tamper_rejected(self):
        filename = Path(self.proxies["A"])
        with filename.open("a") as f:
            f.write("\n")
        with self.assertRaisesRegex(ValueError, "SHA mismatch"):
            self.check()

    def test_duplicate_control_date_rejected(self):
        self.controls.append(dict(self.controls[0]))
        self.write_cohorts()
        with self.assertRaisesRegex(ValueError, "duplicate cohort day"):
            self.check()

    def test_missing_second_proxy_rejected(self):
        with self.assertRaisesRegex(ValueError, "at least two"):
            inspect(self.ep, self.cp, {"A": self.proxies["A"]})

    def test_extra_weather_day_rejected(self):
        self.weather.append(dict(ba="CISO",date_utc="2023-08-15",temperature_mean_c=20))
        self.write_weather()
        with self.assertRaisesRegex(ValueError, "weather coverage mismatch"):
            self.check()

if __name__ == "__main__":
    unittest.main()
