"""Unit tests for self-healing Google+Road composite overlay pack builder."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ovital_sources.composites import build_and_write_composite_pack
from ovital_sources.models import FMT_JPG, FMT_PNG, PROJ_WEBMERCATOR_CHINA, PROJ_WEBMERCATOR_GLOBAL, MapSource, ProbeResult
from ovital_sources.ovmap_codec import read_ovmap_file


class TestComposites(unittest.TestCase):
    def test_failover_selects_second_mirror_and_preserves_overlay_bindings(self) -> None:
        spec_path = Path(__file__).resolve().parent.parent / "data" / "google_overlay_spec.json"

        def fake_probe(src: MapSource, _timeout: float) -> ProbeResult:
            # Simulate primary Amap webst0 (both HTTP & HTTPS) failing while wprd0 HTTPS succeeds
            if "webst0" in src.host:
                return ProbeResult(alive=False, http_status=504, error="timeout")
            return ProbeResult(
                alive=True,
                latency_ms=150,
                http_status=200,
                detected_mime="image/png" if src.is_overlay else "image/jpeg",
                tile_bytes=4096,
                tested_url=src.full_ovital_url,
                verified_at="2026-12-09T04:20:00Z",
            )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            feed = build_and_write_composite_pack(
                root_dir=root,
                spec_path=spec_path,
                repo_slug="QingYan1012/ovital-map-sources",
                probe_fn=fake_probe,
            )

            self.assertEqual(feed["live_count"], 11)
            self.assertEqual(feed["total_slots"], 11)

            # Verify slot 821 automatically failed over from amap-webst-http/https to amap-wprd-https
            audit_by_id = {a["map_id"]: a for a in feed["slots_audit"]}
            self.assertEqual(audit_by_id[821]["active_mirror"], "amap-wprd-https")
            self.assertTrue(audit_by_id[821]["used_fallback"])
            self.assertEqual(audit_by_id[810]["active_mirror"], "google-mt-zh")
            self.assertFalse(audit_by_id[810]["used_fallback"])

            # Verify native .ovmap binary decodes cleanly with exact overlay bindings & projections
            ovmap_path = root / "dist" / "ovmap" / "google-road-overlay.ovmap"
            self.assertTrue(ovmap_path.exists())
            decoded = {s.map_id: s for s in read_ovmap_file(ovmap_path)}
            self.assertEqual(
                set(decoded.keys()),
                {800, 801, 802, 803, 804, 810, 811, 812, 820, 821, 822},
            )

            # China-direct combos: 800 -> 801 (GCJ-02), 802 -> 803 (WGS84), 804 -> 803 (WGS84)
            self.assertEqual(decoded[800].overlay_id_1, 801)
            self.assertEqual(decoded[802].overlay_id_1, 803)
            self.assertEqual(decoded[804].overlay_id_1, 803)

            # Combo 1: WGS84无偏移谷歌卫星 -> 绑定 811 谷歌透明路网
            self.assertEqual(decoded[810].projection, PROJ_WEBMERCATOR_GLOBAL)
            self.assertEqual(decoded[810].overlay_id_1, 811)
            self.assertEqual(decoded[810].overlay_id_2, 811)
            self.assertEqual(decoded[810].image_format, FMT_JPG)
            self.assertTrue(decoded[811].is_overlay)
            self.assertEqual(decoded[811].image_format, FMT_PNG)

            # Combo 2: GCJ-02谷歌火星卫星 -> 绑定 821 高德透明路网 (已自动切换至 wprd0)
            self.assertEqual(decoded[820].projection, PROJ_WEBMERCATOR_CHINA)
            self.assertEqual(decoded[820].overlay_id_1, 821)
            self.assertEqual(decoded[820].overlay_id_2, 821)
            self.assertIn("wprd0", decoded[821].host)
            self.assertTrue(decoded[821].is_overlay)
            self.assertEqual(decoded[821].image_format, FMT_PNG)

            # Verify JSON feed written cleanly with china-direct & overseas routes
            feed_json = json.loads((root / "dist" / "google-road-overlay.json").read_text(encoding="utf-8"))
            self.assertEqual(len(feed_json["sources"]), 11)
            self.assertEqual(len(feed_json["qr_codes"]), 11)
            routes = {s["map_id"]: s["network_route"] for s in feed_json["sources"]}
            self.assertEqual(routes[800], "china-direct")
            self.assertEqual(routes[802], "china-direct")
            self.assertEqual(routes[810], "overseas")
            self.assertEqual(routes[820], "overseas")
            for mid in (800, 801, 802, 803, 804, 810, 811, 812, 820, 821, 822):
                qr_png = root / "dist" / "qr" / "google-road-overlay" / f"{mid}.png"
                self.assertTrue(qr_png.exists())
                self.assertTrue(qr_png.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    def test_all_mirrors_dead_marks_slot_dead_without_crash(self) -> None:
        spec_path = Path(__file__).resolve().parent.parent / "data" / "google_overlay_spec.json"

        def all_dead(_src: MapSource, _timeout: float) -> ProbeResult:
            return ProbeResult(alive=False, http_status=503, error="http_503")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            feed = build_and_write_composite_pack(
                root_dir=root,
                spec_path=spec_path,
                repo_slug="QingYan1012/ovital-map-sources",
                probe_fn=all_dead,
            )
            self.assertEqual(feed["live_count"], 0)
            self.assertTrue(all(not a["alive"] for a in feed["slots_audit"]))


if __name__ == "__main__":
    unittest.main()
