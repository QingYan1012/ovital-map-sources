"""Unit tests for autonomous web & GitHub map source discovery and diff changelog."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ovital_sources.discoverer import (
    discover_esri_wayback_historical,
    discover_esri_wayback_latest,
    extract_sources_from_json,
    extract_sources_from_qgis_xml,
    extract_sources_from_text,
    is_safe_public_host,
    load_upstream_registry,
    save_upstream_registry,
)
from ovital_sources.models import MapSource
from ovital_sources.publisher import compute_subscription_diff


class TestDiscoverer(unittest.TestCase):
    def test_ssrf_guard_blocks_private_and_example_hosts(self) -> None:
        self.assertFalse(is_safe_public_host("localhost"))
        self.assertFalse(is_safe_public_host("127.0.0.1"))
        self.assertFalse(is_safe_public_host("192.168.1.10"))
        self.assertFalse(is_safe_public_host("10.0.0.1"))
        self.assertFalse(is_safe_public_host("169.254.169.254"))
        self.assertFalse(is_safe_public_host("example.com"))
        self.assertFalse(is_safe_public_host("tiles.internal"))
        self.assertTrue(is_safe_public_host("mt{$serverpart}.google.com"))
        self.assertTrue(is_safe_public_host("tile.openstreetmap.org"))
        self.assertTrue(is_safe_public_host("218.2.231.245"))

    def test_extract_sources_from_qgis_xml(self) -> None:
        xml = """<?xml version="1.0" encoding="UTF-8"?>
        <qgsXYZTilesConnections version="1.0">
          <xyztiles name="Carto Voyager" url="https://a.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}.png" zmin="0" zmax="20" />
          <xyztiles name="Local SSRF" url="http://127.0.0.1:8080/tiles/{z}/{x}/{y}.png" zmin="0" zmax="18" />
          <xyztiles name="Keyed" url="https://api.example.org/tiles/{z}/{x}/{y}.png?apikey={apikey}" zmin="0" zmax="18" />
        </qgsXYZTilesConnections>
        """
        sources = extract_sources_from_qgis_xml(xml)
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0].name, "Carto Voyager")
        self.assertEqual(sources[0].max_zoom, 20)
        self.assertEqual(sources[0].url_path, "/rastertiles/voyager/{$z}/{$x}/{$y}.png")

    def test_extract_sources_from_text_handles_ranges_and_blocks_secrets(self) -> None:
        fake_sk = "sk" + ".eyJ1IjoiZGVtbyJ9.secret"
        sample_md = f"""
| 高德卫星 | https://webst0{{1-4}}.is.autonavi.com/appmaptile?style=6&x={{x}}&y={{y}}&z={{z}} |
| 私有测试 | https://api.mapbox.com/v4/tiles/{{z}}/{{x}}/{{y}}.jpg?access_token={fake_sk} |
| 占位符模板 | https://t0.tianditu.gov.cn/DataServer?T=img_w&x={{x}}&y={{y}}&l={{z}}&tk=YOUR_TIANDITU_TK |
| 内网 | http://192.168.0.5/tiles/{{z}}/{{x}}/{{y}}.png |
"""
        sources = extract_sources_from_text(sample_md, origin="discover:md-test")
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0].name, "高德卫星")
        self.assertEqual(sources[0].serverpart_spec, "1-4")
        self.assertEqual(sources[0].projection, 1)  # GCJ-02 auto-detected

    def test_extract_sources_from_json(self) -> None:
        payload = json.dumps(
            [
                {
                    "name": "GSI Photo",
                    "url": "https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg",
                    "min_zoom": 2,
                    "max_zoom": 18,
                }
            ]
        )
        sources = extract_sources_from_json(payload)
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0].name, "GSI Photo")
        self.assertEqual(sources[0].min_zoom, 2)
        self.assertTrue(sources[0].is_satellite)

    def test_discover_esri_wayback_latest_sorts_by_date(self) -> None:
        fake_cfg = {
            "100": {
                "itemTitle": "World Imagery (Wayback 2024-01-18)",
                "itemURL": "https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/100/{level}/{row}/{col}",
            },
            "200": {
                "itemTitle": "World Imagery (Wayback 2026-11-12)",
                "itemURL": "https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/200/{level}/{row}/{col}",
            },
        }
        with patch("ovital_sources.discoverer._http_get", return_value=json.dumps(fake_cfg).encode("utf-8")):
            sources = discover_esri_wayback_latest("https://example.invalid/wb.json", max_releases=1)
        self.assertEqual(len(sources), 1)
        self.assertIn("2026-11-12", sources[0].name)
        self.assertIn("/tile/200/{$z}/{$y}/{$x}", sources[0].url_path)

    def test_discover_esri_wayback_historical_keeps_one_release_per_earlier_year(self) -> None:
        fake_cfg = {
            "10": {
                "itemTitle": "World Imagery (Wayback 2014-02-20)",
                "itemURL": "https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/10/{level}/{row}/{col}",
            },
            "11": {
                "itemTitle": "World Imagery (Wayback 2014-12-30)",
                "itemURL": "https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/11/{level}/{row}/{col}",
            },
            "20": {
                "itemTitle": "World Imagery (Wayback 2024-12-12)",
                "itemURL": "https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/20/{level}/{row}/{col}",
            },
            "30": {
                "itemTitle": "World Imagery (Wayback 2026-09-24)",
                "itemURL": "https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/30/{level}/{row}/{col}",
            },
            "31": {
                "itemTitle": "World Imagery (Wayback 2026-10-29)",
                "itemURL": "https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/31/{level}/{row}/{col}",
            },
            "32": {
                "itemTitle": "World Imagery (Wayback 2026-11-12)",
                "itemURL": "https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/32/{level}/{row}/{col}",
            },
        }
        with patch("ovital_sources.discoverer._http_get", return_value=json.dumps(fake_cfg).encode("utf-8")):
            sources = discover_esri_wayback_historical("https://example.invalid/wb.json")
        names = [src.name for src in sources]
        self.assertEqual(names, [
            "Esri Wayback 历史卫星影像 (2014-12-30)",
            "Esri Wayback 历史卫星影像 (2024-12-12)",
        ])
        self.assertTrue(all(src.category == "historical-imagery" for src in sources))
        self.assertTrue(all(src.projection == 0 for src in sources))
        self.assertIn("/tile/11/{$z}/{$y}/{$x}", sources[0].url_path)

    def test_registry_persistence_and_diff_changelog(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg_path = Path(tmp) / "upstreams.json"
            save_upstream_registry(reg_path, {"foo/bar": {"yield_count": 5}})
            loaded = load_upstream_registry(reg_path)
            self.assertEqual(loaded["foo/bar"]["yield_count"], 5)

            prev_sub = Path(tmp) / "subscription.json"
            prev_sub.write_text(
                json.dumps(
                    {
                        "sources": [
                            {
                                "name": "OldMap",
                                "host": "old.tile.org",
                                "url_path": "/{$z}/{$x}/{$y}.png",
                                "scheme": "https",
                                "port": 443,
                                "ovital_url": "https://old.tile.org/{$z}/{$x}/{$y}.png",
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            new_live = [
                MapSource(name="NewMap", host="new.tile.org", url_path="/{$z}/{$x}/{$y}.png")
            ]
            diff = compute_subscription_diff(prev_sub, new_live, "2026-12-09T04:00:00Z")
            self.assertEqual(diff["added_count"], 1)
            self.assertEqual(diff["removed_count"], 1)
            self.assertEqual(diff["summary"], "+1 / -1 (total 1)")

    def test_discover_editor_layer_index_parses_switch_and_zoom(self) -> None:
        from ovital_sources.discoverer import discover_editor_layer_index

        fake_eli = {
            "features": [
                {
                    "properties": {
                        "name": "CyclOSM Global",
                        "type": "tms",
                        "category": "osmbasedmap",
                        "url": "https://{switch:a,b,c}.tile-cyclosm.openstreetmap.fr/cyclosm/{zoom}/{x}/{y}.png",
                        "min_zoom": 1,
                        "max_zoom": 20,
                    }
                },
                {
                    "properties": {
                        "name": "Japan Airphoto",
                        "type": "tms",
                        "category": "photo",
                        "country_code": "JP",
                        "url": "https://cyberjapandata.gsi.go.jp/xyz/airphoto/{zoom}/{x}/{y}.png",
                    }
                },
                {
                    "properties": {
                        "name": "Skipped WMS",
                        "type": "wms",
                        "url": "https://example.org/wms",
                    }
                },
            ]
        }
        with patch("ovital_sources.discoverer._http_get", return_value=json.dumps(fake_eli).encode("utf-8")):
            sources = discover_editor_layer_index("https://example.invalid/eli.geojson")
        self.assertEqual(len(sources), 2)
        self.assertEqual(sources[0].serverpart_spec, "a-c")
        self.assertEqual(sources[0].max_zoom, 20)
        self.assertTrue(sources[1].is_satellite)
        self.assertTrue(sources[1].name.startswith("[JP]"))

    def test_discover_nextgis_qms_handles_tms_y_origin_and_portal_guide(self) -> None:
        from ovital_sources.discoverer import discover_nextgis_qms

        def fake_get(url: str, **_kw) -> bytes:
            if "/2480/" in url:
                return json.dumps(
                    {
                        "id": 2480,
                        "name": "2GIS",
                        "url": "https://tile1.maps.2gis.com/tiles?x={x}&y={y}&z={z}",
                        "z_min": 0,
                        "z_max": 19,
                        "y_origin_top": False,
                    }
                ).encode("utf-8")
            return json.dumps({"results": [{"id": 2480, "name": "2GIS"}]}).encode("utf-8")

        with patch("ovital_sources.discoverer._http_get", side_effect=fake_get):
            sources = discover_nextgis_qms("https://qms.nextgis.com/api/v1/geoservices", queries=["2gis"], max_services=5)
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0].name, "2GIS")
        self.assertIn("{$y!}", sources[0].url_path)
        self.assertEqual(sources[0].max_zoom, 19)


if __name__ == "__main__":
    unittest.main()
