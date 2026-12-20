"""End-to-end tests for publishing .ovmap packs, JSON subscriptions, QGIS XML, HTML portal, and README."""

from __future__ import annotations

import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from ovital_sources.models import MapSource
from ovital_sources.ovmap_codec import read_ovmap_file
from ovital_sources.publisher import build_qgis_xyz_xml, format_beijing_time, publish_all, redact_url_secrets


class TestPublisher(unittest.TestCase):
    def test_publish_all_outputs_valid_artifacts(self) -> None:
        live = [
            MapSource(
                name="高德卫星影像图",
                host="wprd0{$serverpart}.is.autonavi.com",
                url_path="/appmaptile?x={$x}&y={$y}&z={$z}&style=6",
                group="国内主流",
                category="china-mainstream",
                map_id=200,
                serverpart_start=1,
                serverpart_end=4,
                origin="curated",
                curated_rank=1,
                alive=True,
                latency_ms=120,
                http_status=200,
                detected_mime="image/jpeg",
                tile_bytes=12345,
                verified_at="2026-12-09T00:00:00Z",
            ),
            MapSource(
                name="OpenTopoMap",
                host="{$serverpart}.tile.opentopomap.org",
                url_path="/{$z}/{$x}/{$y}.png",
                group="户外地形",
                category="outdoor-topo",
                map_id=201,
                serverpart_start=ord("a"),
                serverpart_end=ord("c"),
                origin="curated",
                curated_rank=2,
                alive=True,
                latency_ms=340,
                http_status=200,
                detected_mime="image/png",
                tile_bytes=23456,
                verified_at="2026-12-09T00:00:00Z",
            ),
        ]
        dead = [
            MapSource(
                name="DeadMap",
                host="dead.example.invalid",
                url_path="/{$z}/{$x}/{$y}.png",
                alive=False,
                probe_error="timeout",
                verified_at="2026-12-09T00:00:00Z",
            )
        ]

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            keyed_path = root / "keyed.json"
            keyed_path.write_text("[]", encoding="utf-8")

            sub = publish_all(
                root_dir=root,
                live_sources=live,
                dead_sources=dead,
                origin_stats={"curated": 3},
                collected_count=4,
                dedup_removed_count=1,
                keyed_templates_path=keyed_path,
                repo_slug="testuser/ovital-map-sources",
            )

            self.assertEqual(sub["meta"]["live_count"], 2)
            self.assertEqual(sub["meta"]["dead_count"], 1)

            # Verify JSON feeds
            sub_json = json.loads((root / "dist" / "subscription.json").read_text(encoding="utf-8"))
            self.assertEqual(len(sub_json["sources"]), 2)
            self.assertFalse((root / "dist" / "subscription.min.json").exists())
            self.assertFalse((root / "dist" / "multi-imagery.json").exists())

            # Verify native .ovmap packs decode back cleanly
            decoded_all = read_ovmap_file(root / "dist" / "ovmap" / "all-live.ovmap")
            self.assertEqual(len(decoded_all), 2)
            self.assertEqual(decoded_all[0].map_id, 200)

            # Verify QGIS XML parses cleanly
            xml_text = (root / "dist" / "qgis-xyz-tiles.xml").read_text(encoding="utf-8")
            xml_root = ET.fromstring(xml_text)
            self.assertEqual(xml_root.tag, "qgsXYZTilesConnections")
            self.assertEqual(len(xml_root.findall("xyztiles")), 2)

            # Verify portal HTML and README
            html_text = (root / "docs" / "index.html").read_text(encoding="utf-8")
            self.assertIn("高德卫星影像图", html_text)
            readme_text = (root / "README.md").read_text(encoding="utf-8")
            self.assertIn("curated-top.ovmap", readme_text)
            self.assertIn("OpenTopoMap", readme_text)
            self.assertIn("ubuntu-latest", readme_text)
            self.assertIn("不代表中国大陆访问速度", readme_text)
            self.assertIn("不代表中国大陆访问速度", html_text)
            self.assertIn("项目特色", readme_text)
            self.assertIn("快速开始", readme_text)
            self.assertIn("常见问题", readme_text)
            self.assertIn("actions/workflows/ci.yml/badge.svg", readme_text)
            self.assertNotIn("Star History", readme_text)
            self.assertNotIn("github/v/release", readme_text)
            self.assertIn("本分类", readme_text)
            self.assertIn("绑定叠加", readme_text)
            self.assertIn("takedown Issue", readme_text)
            self.assertNotIn("historical_availability", readme_text)
            self.assertIn("exportSelectedJson", html_text)
            self.assertIn("exportSelectedQrList", html_text)
            self.assertIn("toggleSourceSelect", html_text)
            self.assertNotIn("toggleImagerySelect", html_text)

            report = json.loads((root / "dist" / "report.json").read_text(encoding="utf-8"))
            self.assertIn("historical_availability_note", report["meta"])
            self.assertIn("overseas runners", report["meta"]["historical_availability_note"])

    def test_category_pack_count_note_and_placeholder_hygiene(self) -> None:
        live = [
            MapSource(
                name="卫星底图",
                host="sat.example.org",
                url_path="/{$z}/{$x}/{$y}.jpg",
                category="satellite-imagery",
                map_id=210,
                overlay_id_1=350,
                overlay_id_2=350,
                is_satellite=True,
                alive=True,
            ),
            MapSource(
                name="透明路网",
                host="road.example.org",
                url_path="/{$z}/{$x}/{$y}.png",
                category="overlays-thematic",
                map_id=350,
                is_overlay=True,
                alive=True,
            ),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            keyed_path = root / "keyed.json"
            keyed_path.write_text("[]", encoding="utf-8")
            publish_all(
                root_dir=root,
                live_sources=live,
                dead_sources=[],
                origin_stats={"curated": 2},
                collected_count=2,
                dedup_removed_count=0,
                keyed_templates_path=keyed_path,
            )
            readme = (root / "README.md").read_text(encoding="utf-8")
            self.assertIn("本分类 1 + 绑定叠加 1", readme)
            curated = Path(__file__).resolve().parent.parent / "data" / "curated_sources.json"
            spec = Path(__file__).resolve().parent.parent / "data" / "google_overlay_spec.json"
            for path in (curated, spec):
                text = path.read_text(encoding="utf-8")
                self.assertIn("YOUR_TIANDITU_TK", text)
                self.assertNotRegex(text, r"tk=[A-Fa-f0-9]{32}")

    def test_qgis_xml_skips_quadkey_and_expressions(self) -> None:
        bing = MapSource(
            name="Bing",
            host="ecn.t{$serverpart}.tiles.virtualearth.net",
            url_path="/tiles/a{$x}{$y}{$z}{4}.jpeg",
        )
        xml_root = ET.fromstring(build_qgis_xyz_xml([bing]))
        self.assertEqual(len(xml_root.findall("xyztiles")), 0)

    def test_redact_url_secrets_masks_tokens(self) -> None:
        fake_tok = "sk" + ".eyJ1IjoiZGVtbyJ9.abc123"
        url = f"https://api.mapbox.com/v4/tile/1/2/3.jpg?access_token={fake_tok}&foo=1"
        redacted = redact_url_secrets(url)
        self.assertNotIn(fake_tok, redacted)
        self.assertIn("access_token=<REDACTED>", redacted)
        self.assertIn("foo=1", redacted)

        fake_preview = "preview_key_" + "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
        preview_url = f"https://example.invalid/arcgis/rest/services/demo/{fake_preview}/MapServer/tile/1/2/3"
        preview_redacted = redact_url_secrets(preview_url)
        self.assertNotIn("aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", preview_redacted)
        self.assertIn("preview_key_<REDACTED>", preview_redacted)

        fake_gtoken = "0123456789abcdef0123456789abcdef"
        gtoken_url = f"https://example.invalid/proxy?GTOKEN={fake_gtoken}&z=1"
        gtoken_redacted = redact_url_secrets(gtoken_url)
        self.assertNotIn(fake_gtoken, gtoken_redacted)
        self.assertIn("GTOKEN=<REDACTED>", gtoken_redacted)

    def test_format_beijing_time_handles_rollover_and_fallback(self) -> None:
        self.assertEqual(format_beijing_time("2026-12-12T18:30:00Z"), "2026-12-13 02:30 (北京时间)")
        self.assertEqual(format_beijing_time("2026-12-13T01:17:00Z"), "2026-12-13 09:17 (北京时间)")
        self.assertEqual(format_beijing_time("invalid-ts"), "invalid-ts")


if __name__ == "__main__":
    unittest.main()
