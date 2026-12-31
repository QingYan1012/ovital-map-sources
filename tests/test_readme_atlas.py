import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from ovital_sources.readme_atlas import collection, panel, ranking, trend, write_charts
from ovital_sources.readme_guide import diagnostics, picks


def source(mid, samples=8, **extra):
    health = dict(alive=True, latency_ms=mid, historical_availability={
        "samples": samples, "rate": 0.9, "streak_ok": 1,
    })
    health.update(extra)
    return dict(map_id=mid, health=health, name="<test> & map", category="vector-street",
                network_route="overseas", is_overlay=False, projection="WGS84")


class AtlasTests(unittest.TestCase):
    def test_collection_common_scale(self):
        for counts in [(1200, 599, 265), (0, 0, 0)]:
            card = ET.fromstring(panel("筛选", collection(*counts)))
            bars = card.findall(".//{*}rect[@class='bar']")
            tracks = card.findall(".//{*}rect[@class='track']")
            self.assertEqual((len(bars), len(tracks)), (3, 3))
            self.assertEqual(len({r.get("x") for r in bars + tracks}), 1)
            self.assertEqual(len({r.get("width") for r in tracks}), 1)
            for bar, track, count in zip(bars, tracks, counts):
                self.assertEqual(bar.get("y"), track.get("y"))
                expected = float(track.get("width")) * count / max(1, counts[0])
                self.assertAlmostEqual(float(bar.get("width")), expected, places=2)
            labels = card.findall(".//{*}text[@text-anchor='end']")
            self.assertEqual([t.text for t in labels], [f"{v:,}" for v in counts])
            self.assertEqual(len({t.get("x") for t in labels}), 1)

    def test_flat_trend(self):
        card = ET.fromstring(panel("趋势", trend({"2026-01-02": 7, "2026-01-01": 7})))
        dots = card.findall(".//{*}circle")
        self.assertEqual(len(dots), 2)
        self.assertEqual(dots[0].get("cy"), dots[1].get("cy"))
        self.assertLess(float(dots[0].get("cx")), float(dots[1].get("cx")))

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
