import json
import tempfile
import unittest
from pathlib import Path
from ovital_sources.models import MapSource
from ovital_sources.quality import generate, issues, measure, score, offset_m
from ovital_sources.ovmap_codec import read_ovmap_file
from ovital_sources.overlay_binder import select_best_road_overlay


class QualityTests(unittest.TestCase):
    def setUp(self):
        self.src = MapSource("<test>", "example.org", "/{$z}/{$x}/{$y}", map_id=201,
                             min_zoom=15, max_zoom=17, is_satellite=True, alive=True)
        self.ov = MapSource("labels", "example.org", "/{$z}/{$x}/{$y}", map_id=202,
                            is_overlay=True, alive=True)

    def test_duplicate_tiles_do_not_pass(self):
        result = measure(self.src, (39, 116), reader=lambda *_: (b"placeholder", 5), pause=0)
        self.assertIsNone(result["highest"])
        self.assertEqual(result["levels"], {15: False, 17: False})

    def test_zoom_and_latency(self):
        times = iter([99, 4, 17, 9, 8])
        r = measure(self.src, (39, 116), reader=lambda url, _: (url.encode(), next(times)), pause=0)
        self.assertEqual((r["highest"], r["median_ms"]), (17, 17))

    def test_unreachable(self):
        def offline(*_):
            raise TimeoutError()
        r = measure(self.src, (39, 116), reader=offline, pause=0)
        self.assertEqual(score(None, r), 0)
        self.assertIsNone(r["median_ms"])
        self.assertIsNone(score({}, None))

    def test_control_distance(self):
        self.assertAlmostEqual(offset_m([0, 0, 0, .001]), 111.2, places=1)
        with self.assertRaises(ValueError):
            offset_m([91, 0, 0, 0])

    def test_incompatible_roads(self):
        self.src.name = "混合图（路网偏）"
        self.assertTrue(issues(self.src, {}))
        self.src.name = "影像"
        self.src.overlay_id_1 = 202
        self.assertTrue(issues(self.src, {}))
        self.ov.projection = 1
        self.assertTrue(issues(self.src, {202:self.ov}))
        self.ov.projection = 0
        self.ov.max_zoom = 12
        self.assertIsNone(select_best_road_overlay(self.src, [self.ov]))
        self.assertTrue(issues(self.src, {202:self.ov}))

    def test_recommended_roundtrip_and_cleanup(self):
        self.src.overlay_id_2 = 202
        sources = [self.src, self.ov]
        items = [s.to_subscription_dict() for s in sources]
        for d in items:
            d["health"]["historical_availability"] = dict(ok=9, samples=9, rate=1)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root/"dist/ovmap/recommended.ovmap"
            r = generate(root, sources, items)
            self.assertEqual(r["base_count"], 1)
            page = (root/"dist/quality.html").read_text(encoding="utf-8")
            for marker in ('id="guide-hero"', 'id="qr-china"', 'id="qr-overseas"',
                           'id="multi-imagery"', 'id="catalog"', 'id="repos-dir"',
                           'id="fieldDialog"', 'data:application/zip;base64,'):
                self.assertIn(marker, page)
            self.assertEqual([x.map_id for x in read_ovmap_file(path)], [201, 202])
            self.assertNotIn("<test>", (root/"dist/quality.html").read_text(encoding="utf-8"))
            generate(root, sources, items, controls={"201":[[0, 0, 0, .001]]})
            self.assertFalse(path.exists())
            self.assertFalse((root/"dist/recommended-qr.zip").exists())
            items[0]["health"]["grace"] = True
            generate(root, sources, items)
            self.assertFalse(path.exists())
