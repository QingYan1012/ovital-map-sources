import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from ovital_sources.readme_atlas import ranking, write_charts
from ovital_sources.readme_guide import diagnostics, picks


def source(mid, samples=8, **extra):
    health = dict(alive=True, latency_ms=mid, historical_availability={
        "samples": samples, "rate": 0.9, "streak_ok": 1,
    })
    health.update(extra)
    return dict(map_id=mid, health=health, name="<test> & map", category="vector-street",
                network_route="overseas", is_overlay=False, projection="WGS84")


class AtlasTests(unittest.TestCase):
    def test_rankings(self):
        rows = [source(1, grace=True), source(2, alive=False), source(3, 4),
                source(4), source(5, 10), source(6, latency_ms=None)]
        self.assertEqual([r["map_id"] for r in ranking(rows, True)], [5, 4, 6])
        self.assertEqual([r["map_id"] for r in ranking(rows, False)], [3, 4, 5])

    def test_empty_and_unverified(self):
        output = "\n".join(diagnostics([], {}, {}) + picks([], {}, "/"))
        self.assertIn("暂无匹配", output)
        self.assertIn("尚未整包复验", output)
        self.assertEqual(output.count("<details>"), output.count("</details>"))

    def test_chart_history_and_escaping(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            meta = dict(collected_count=1, unique_count=1)
            data = dict(meta=meta, sources=[])
            for n in range(31):
                meta["generated_at"] = f"2026-01-{n+1:02d}T00:00:00Z"
                write_charts(root, data)
            data["sources"] = [source(2)]
            write_charts(root, data)
            charts = root / "docs/readme"
            history = json.loads((charts / "history.json").read_text())
            self.assertEqual(len(history), 30)
            self.assertEqual(history[meta["generated_at"]], 1)
            self.assertEqual(len(list(charts.glob("*.svg"))), 6)
            for path in charts.glob("*.svg"):
                ET.parse(path)
            self.assertIn("&lt;test&gt; &amp; map", (charts / "latency.svg").read_text(encoding="utf8"))
