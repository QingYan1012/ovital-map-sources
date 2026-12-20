import unittest
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from ovital_sources.cli import check_publication, label_wayback
from ovital_sources.health_tracker import should_defer_probe


class UpdateTests(unittest.TestCase):
    def test_retry_boundary(self):
        row = dict(streak_fail=3, fail=4, last_seen="2026-01-01T00:00:00Z")
        self.assertTrue(should_defer_probe(row, now=datetime(2026, 1, 2, 23, 59, tzinfo=timezone.utc)))
        self.assertFalse(should_defer_probe(row, now=datetime(2026, 1, 3, tzinfo=timezone.utc)))
        self.assertEqual(row["fail"], 4)
        self.assertFalse(should_defer_probe(dict(streak_fail=3)))

    def test_guard(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "old.json"
            path.write_text('{"sources":[1,2,3,4,5]}', encoding="utf-8")
            check_publication(path, 4, {"discover:feed": 1})
            with self.assertRaises(ValueError):
                check_publication(path, 3, {"github:feed": 1})
            with self.assertRaises(ValueError):
                check_publication(path, 5, {"previous_live_pool": 5, "github:feed": 0})

    def test_wayback(self):
        rows = [SimpleNamespace(name=f"Esri Wayback 最新卫星影像 (2026-{m}-01)", map_id=m)
                for m in (11, 12, 10)]
        label_wayback(rows)
        self.assertEqual([r.map_id for r in rows], [11, 12, 10])
        self.assertEqual([r.map_id for r in rows if "最新" in r.name], [12])
        self.assertEqual(rows[0].category, "historical-imagery")
