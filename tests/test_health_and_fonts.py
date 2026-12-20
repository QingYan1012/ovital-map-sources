"""Unit tests for long-term health tracker, road font-size adjuster, multi-imagery packs, and 1-bit QR PNG."""

from __future__ import annotations

import struct
import tempfile
import unittest
from pathlib import Path

from ovital_sources.deduplicator import canonical_key, deduplicate_sources
from ovital_sources.health_tracker import (
    is_graceable_hard_failure,
    is_hard_failure,
    load_health_ledger,
    reconcile_health,
    save_health_ledger,
)
from ovital_sources.models import (
    FMT_JPG,
    FMT_PNG,
    PROJ_WEBMERCATOR_CHINA,
    PROJ_WEBMERCATOR_GLOBAL,
    MapSource,
)
from ovital_sources.overlay_binder import (
    apply_road_font_size,
    bind_default_road_overlays,
    build_multi_imagery_groups,
)
from ovital_sources.publisher import contains_private_secret, publish_all, redact_url_secrets
from ovital_sources.qr_codec import render_qr_png


class TestHealthAndFonts(unittest.TestCase):
    def test_health_tracker_anti_flap_grace_and_hard_eviction(self) -> None:
        s_stable = MapSource(name="StableSat", host="stable.example.org", url_path="/{$z}/{$x}/{$y}.jpg", alive=True, latency_ms=120)
        s_hard = MapSource(name="BrokenSat", host="broken.example.org", url_path="/{$z}/{$x}/{$y}.jpg", alive=True, latency_ms=100)
        ledger: dict = {}

        # 2 consecutive healthy runs establish streak_ok=2
        for _ in range(2):
            s_stable.alive = True
            s_hard.alive = True
            live, dead, _ = reconcile_health([s_stable, s_hard], ledger)
            self.assertEqual(len(live), 2)
            self.assertEqual(len(dead), 0)

        # Cycle 3: transient timeout on stable -> grace; permanent 401 on broken -> drop immediately
        s_stable.alive = False
        s_stable.probe_error = "timeout"
        s_hard.alive = False
        s_hard.probe_error = "http_401"
        live, dead, stats = reconcile_health([s_stable, s_hard], ledger)
        self.assertEqual(stats["grace_preserved"], 1)
        self.assertEqual([s.name for s in live], ["StableSat"])
        self.assertEqual([s.name for s in dead], ["BrokenSat"])
        self.assertTrue(is_hard_failure("http_401"))
        self.assertTrue(is_hard_failure("blank_or_placeholder"))
        self.assertFalse(is_graceable_hard_failure("http_401"))
        self.assertFalse(is_hard_failure("timeout"))

        # Cycle 4: second consecutive transient timeout -> now cleanly evicted
        s_stable.alive = False
        s_stable.probe_error = "timeout"
        live2, dead2, stats2 = reconcile_health([s_stable], ledger)
        self.assertEqual(stats2["grace_preserved"], 0)
        self.assertEqual(len(live2), 0)
        self.assertEqual([s.name for s in dead2], ["StableSat"])

        # Persistence round-trip
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "health.json"
            save_health_ledger(p, ledger)
            reloaded = load_health_ledger(p)
            self.assertEqual(len(reloaded), len(ledger))

    def test_stable_source_gets_one_grace_for_single_404(self) -> None:
        src = MapSource(name="HK LandsD", host="hk.example.org", url_path="/{$z}/{$x}/{$y}.png", alive=True, latency_ms=90)
        ledger: dict = {}
        for _ in range(5):
            src.alive = True
            reconcile_health([src], ledger)
        src.alive = False
        src.probe_error = "http_404"
        live, dead, stats = reconcile_health([src], ledger)
        self.assertEqual(stats["grace_preserved"], 1)
        self.assertEqual(len(live), 1)
        self.assertTrue(is_hard_failure("http_404"))
        self.assertTrue(is_graceable_hard_failure("http_404"))
        src.alive = False
        src.probe_error = "http_404"
        live2, dead2, stats2 = reconcile_health([src], ledger)
        self.assertEqual(stats2["grace_preserved"], 0)
        self.assertEqual(len(dead2), 1)

    def test_road_font_size_adjuster_preserves_placeholders_across_providers(self) -> None:
        g_road = MapSource(
            name="Google 纯路网地名注记",
            host="mt{$serverpart}.google.com",
            url_path="/vt/lyrs=h&hl=zh-CN&x={$x}&y={$y}&z={$z}",
            is_overlay=True,
            image_format=FMT_PNG,
        )
        g_large = apply_road_font_size(g_road, "large")
        self.assertIn("scale=2", g_large.url_path)
        self.assertIn("x={$x}&y={$y}&z={$z}", g_large.url_path)
        self.assertEqual(g_large.tile_size, 512)
        self.assertTrue(g_large.name.endswith("[大字]"))
        self.assertNotIn("scale=", g_road.url_path)  # original not mutated

        g_xl = apply_road_font_size(g_road, "xlarge")
        self.assertIn("scale=4", g_xl.url_path)

        a_road = MapSource(
            name="高德路网标注",
            host="webst0{$serverpart}.is.autonavi.com",
            url_path="/appmaptile?style=8&x={$x}&y={$y}&z={$z}",
            is_overlay=True,
            projection=PROJ_WEBMERCATOR_CHINA,
        )
        self.assertIn("scl=2", apply_road_font_size(a_road, "small").url_path)
        self.assertIn("ltype=11", apply_road_font_size(a_road, "nolabel").url_path)
        self.assertIn("ltype=4", apply_road_font_size(a_road, "xlarge").url_path)

        t_road = MapSource(
            name="腾讯路网标注",
            host="rt{$serverpart}.map.gtimg.com",
            url_path="/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=3&version=255",
            is_overlay=True,
            projection=PROJ_WEBMERCATOR_CHINA,
        )
        self.assertIn("styleid=2", apply_road_font_size(t_road, "small").url_path)
        self.assertIn("styleid=3", apply_road_font_size(t_road, "large").url_path)

        with self.assertRaises(ValueError):
            apply_road_font_size(g_road, "giant")

    def test_multi_imagery_groups_and_one_bit_qr_png_compactness(self) -> None:
        sources = [
            MapSource(name="Google 卫星影像", host="mt{$serverpart}.google.com", url_path="/vt/lyrs=s&x={$x}&y={$y}&z={$z}", map_id=208, projection=PROJ_WEBMERCATOR_GLOBAL, image_format=FMT_JPG, is_satellite=True, origin="curated"),
            MapSource(name="Bing 必应卫星", host="ecn.t{$serverpart}.tiles.virtualearth.net", url_path="/tiles/a{$x}{$y}{$z}{4}.jpeg?g=15664", map_id=216, projection=PROJ_WEBMERCATOR_GLOBAL, image_format=FMT_JPG, is_satellite=True, origin="curated"),
            MapSource(name="高德卫星影像图", host="webst0{$serverpart}.is.autonavi.com", url_path="/appmaptile?style=6&x={$x}&y={$y}&z={$z}", map_id=200, projection=PROJ_WEBMERCATOR_CHINA, image_format=FMT_JPG, is_satellite=True, origin="curated"),
            MapSource(name="高德路网标注", host="webst0{$serverpart}.is.autonavi.com", url_path="/appmaptile?style=8&x={$x}&y={$y}&z={$z}", map_id=283, category="overlays-thematic", projection=PROJ_WEBMERCATOR_CHINA, image_format=FMT_PNG, is_overlay=True, origin="curated"),
            MapSource(name="天地图影像中文注记", host="t{$serverpart}.tianditu.gov.cn", url_path="/DataServer?T=cia_w&tk=demo&x={$x}&y={$y}&l={$z}", map_id=285, category="overlays-thematic", projection=PROJ_WEBMERCATOR_GLOBAL, image_format=FMT_PNG, is_overlay=True, origin="curated"),
        ]
        bind_default_road_overlays(sources)
        groups = build_multi_imagery_groups(sources)
        ids = {g["id"] for g in groups}
        self.assertIn("global-wgs84-hd", ids)
        self.assertIn("china-gcj02-aligned", ids)

        # Verify 1-bit monochrome PNG QR compactness and valid PNG IHDR bit_depth=1
        png = render_qr_png("ovobj?t=37&id=810&na=dGVzdA&po=1&pt=443&hn=bXQwLmdvb2dsZS5jb20&ul=Lw", scale=8, border=4)
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
        _w, _h, bit_depth, color_type = struct.unpack(">IIBB", png[16:26])
        self.assertEqual(bit_depth, 1)
        self.assertEqual(color_type, 0)
        self.assertLess(len(png), 2500)

    def test_secret_filtering_and_health_ledger_redaction(self) -> None:
        # Assemble synthetic tokens dynamically so the test file itself never carries literal secrets
        fake_mapbox = "sk." + "eyJ1IjoidGVzdCIsImEiOiJja2FiYzEyMzQ1NiJ9." + "AbCdEfGhIjKlMnOpQrStUvWx"
        fake_google = "AIza" + "SyDummyKeyForUnitTestOnly0123456789"
        fake_gh = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"
        fake_aws = "AKIA" + "IOSFODNN7EXAMPLE"

        for tok in (fake_mapbox, fake_google, fake_gh, fake_aws):
            self.assertTrue(contains_private_secret(tok))
            redacted = redact_url_secrets(f"https://example.org/tile?token={tok}&secret=xyz&ok=1")
            self.assertNotIn(tok, redacted)
            self.assertNotIn("xyz", redacted)
            self.assertIn("ok=1", redacted)

        # deduplicate_sources must strip upstream sources carrying leaked private tokens
        leaked_mb = MapSource(
            name="LeakedMapbox",
            host="api.mapbox.com",
            url_path=f"/styles/v1/mapbox/satellite-v9/tiles/{{$z}}/{{$x}}/{{$y}}?access_token={fake_mapbox}",
        )
        leaked_g = MapSource(
            name="LeakedGoogle",
            host="tile.googleapis.com",
            url_path=f"/v1/2dtiles/{{$z}}/{{$x}}/{{$y}}?key={fake_google}",
        )
        clean_src = MapSource(
            name="CleanOSM",
            host="tile.openstreetmap.org",
            url_path="/{$z}/{$x}/{$y}.png",
        )
        unique, removed = deduplicate_sources([leaked_mb, leaked_g, clean_src])
        self.assertEqual([s.name for s in unique], ["CleanOSM"])
        self.assertEqual(removed, 2)

        # reconcile_health and load_health_ledger must redact tokens even if called directly
        ledger: dict = {}
        leaked_mb.alive = False
        leaked_mb.probe_error = f"http_401:{fake_mapbox}"
        reconcile_health([leaked_mb], ledger)
        for k in ledger:
            self.assertNotIn(fake_mapbox, k)
            self.assertIn("<REDACTED>", k)

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "legacy_health.json"
            p.write_text(
                f'{{"api.mapbox.com/tiles/{{z}}/{{x}}/{{y}}?access_token={fake_mapbox}":{{"ok":1}}}}',
                encoding="utf-8",
            )
            reloaded = load_health_ledger(p)
            self.assertTrue(reloaded)
            for k in reloaded:
                self.assertNotIn(fake_mapbox, k)

            # publish_all must also redact tokens echoed inside dead_sources probe_error
            out = Path(tmp) / "out"
            keyed_path = Path(tmp) / "keyed.json"
            keyed_path.write_text("[]", encoding="utf-8")
            publish_all(
                root_dir=out,
                live_sources=[clean_src],
                dead_sources=[leaked_mb],
                origin_stats={"curated": 1},
                collected_count=2,
                dedup_removed_count=0,
                keyed_templates_path=keyed_path,
            )
            report_text = (out / "dist" / "report.json").read_text(encoding="utf-8")
            self.assertNotIn(fake_mapbox, report_text)

    def test_tianditu_uppercase_layer_param_preserved_in_canonical_key(self) -> None:
        img = MapSource(
            name="天地图影像",
            host="t{$serverpart}.tianditu.gov.cn",
            url_path="/DataServer?T=img_w&x={$x}&y={$y}&l={$z}&tk=demo1",
        )
        cia = MapSource(
            name="天地图注记",
            host="t{$serverpart}.tianditu.gov.cn",
            url_path="/DataServer?T=cia_w&x={$x}&y={$y}&l={$z}&tk=demo1",
        )
        self.assertNotEqual(canonical_key(img), canonical_key(cia))
        self.assertNotEqual(
            redact_url_secrets(canonical_key(img)),
            redact_url_secrets(canonical_key(cia)),
        )


if __name__ == "__main__":
    unittest.main()
