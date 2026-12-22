import unittest
from datetime import date, datetime, timezone, timedelta

from ovital_sources.health_tracker import should_defer_probe, reconcile_health
from ovital_sources.models import MapSource
from ovital_sources.reliability import grade, record_day, windows
from ovital_sources.overlay_binder import select_best_road_overlay


class ReliabilityTests(unittest.TestCase):
    def test_boundaries_and_same_day(self):
        rec = {}
        for day in (1, 2, 24, 25, 31, 31):
            record_day(rec, f"2026-01-{day:02d}", day == 31)
        report = windows(rec, date(2026, 1, 31))
        self.assertEqual(report["7"], dict(days=2, samples=3, rate=.6667))
        self.assertEqual(report["30"], dict(days=4, samples=5, rate=.4))
        self.assertFalse(windows(rec, date(2026, 3, 2)))

    def test_grace_counts_as_failure(self):
        src = MapSource(name="demo", host="example.org", url_path="/abc")
        ledger = {}
        for passed in (True, True, False):
            src.alive = passed
            src.probe_error = "" if passed else "timeout"
            reconcile_health([src], ledger)
        rec = next(iter(ledger.values()))
        self.assertTrue(rec["grace"])
        self.assertEqual(windows(rec)["7"]["rate"], .6667)
        src.alive = True
        reconcile_health([src], ledger)
        self.assertNotIn("last_error", next(iter(ledger.values())))

    def test_backoff(self):
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        for error, hours in [("http_401", 168), ("http_404", 96), ("timeout", 24), ("unknown", 48)]:
            rec = dict(last_seen="2026-01-01T00:00:00Z", last_error=error, streak_fail=3)
            self.assertTrue(should_defer_probe(rec, now=now + timedelta(hours=hours-1)))
            self.assertFalse(should_defer_probe(rec, now=now + timedelta(hours=hours)))

    def test_grade(self):
        row = dict(issues=[], history=1, samples=12, regional=[dict(status="pass")],
                   cloud=dict(active=True, success=19, cities=20))
        self.assertEqual(grade(row), "S")
        row["cloud"]["active"] = False
        self.assertEqual(grade(row), "A")
        self.assertEqual(grade(dict(row, history=.85)), "B")
        self.assertEqual(grade(dict(row, history=.84)), "C")
        self.assertEqual(grade(dict(row, samples=4)), "待验证")
        self.assertEqual(grade(dict(row, issues=["risk"])), "异常")

    def test_overlay_coverage(self):
        base = MapSource(name="base", host="example.org", url_path="/a", region="europe")
        road = MapSource(name="road", host="example.org", url_path="/b", region="china", map_id=300)
        self.assertIsNone(select_best_road_overlay(base, [road]))
        road.region = "global"
        self.assertIs(select_best_road_overlay(base, [road]), road)
