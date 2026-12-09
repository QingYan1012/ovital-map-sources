"""Unit tests for universal imagery road-overlay binding and self-contained .ovmap packaging."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ovital_sources.models import (
    FMT_JPG,
    FMT_PNG,
    PROJ_LATLON,
    PROJ_WEBMERCATOR_CHINA,
    PROJ_WEBMERCATOR_GLOBAL,
    MapSource,
)
from ovital_sources.overlay_binder import (
    bind_default_road_overlays,
    is_hybrid_imagery,
    is_imagery_source,
    is_transparent_road_overlay,
    pair_imagery_with_overlay,
)
from ovital_sources.ovmap_codec import read_ovmap_file
from ovital_sources.publisher import publish_all
from ovital_sources.qr_codec import decode_ovobj_qr, encode_ovobj_qr


class TestOverlayBinder(unittest.TestCase):
    def test_projection_aligned_auto_binding_and_hybrid_exclusion(self) -> None:
        sources = [
            # Imagery across all 3 projections + 1 hybrid
            MapSource(
                name="高德卫星影像图",
                host="webst0{$serverpart}.is.autonavi.com",
                url_path="/appmaptile?style=6&x={$x}&y={$y}&z={$z}",
                category="china-mainstream",
                map_id=200,
                projection=PROJ_WEBMERCATOR_CHINA,
                image_format=FMT_JPG,
                is_satellite=True,
                network_route="china-direct",
            ),
            MapSource(
                name="Google 卫星影像（无偏移 WGS84）",
                host="mt{$serverpart}.google.com",
                url_path="/vt/lyrs=s&hl=zh-CN&x={$x}&y={$y}&z={$z}",
                category="satellite-imagery",
                map_id=208,
                projection=PROJ_WEBMERCATOR_GLOBAL,
                image_format=FMT_JPG,
                is_satellite=True,
                network_route="overseas",
            ),
            MapSource(
                name="Google 卫星混合图（中文标注）",
                host="mt{$serverpart}.google.com",
                url_path="/vt/lyrs=y&hl=zh-CN&x={$x}&y={$y}&z={$z}",
                category="satellite-imagery",
                map_id=210,
                projection=PROJ_WEBMERCATOR_GLOBAL,
                image_format=FMT_JPG,
                is_satellite=True,
                network_route="overseas",
            ),
            MapSource(
                name="Esri ArcGIS 全球高清卫星影像",
                host="server.arcgisonline.com",
                url_path="/ArcGIS/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}",
                category="satellite-imagery",
                map_id=214,
                projection=PROJ_WEBMERCATOR_GLOBAL,
                image_format=FMT_JPG,
                is_satellite=True,
                network_route="china-direct",
            ),
            MapSource(
                name="天地图江苏省影像图",
                host="jiangsu.tianditu.gov.cn",
                url_path="/mapjs2/rest/services/MapJS/js_yxdt_latest/MapServer/tile/{$z}/{$y}/{$x}",
                category="tianditu-provincial",
                map_id=442,
                projection=PROJ_LATLON,
                image_format=FMT_JPG,
                is_satellite=False,
                network_route="china-direct",
            ),
            # Road overlays across all 3 projections + 1 mislabeled opaque terrain map
            MapSource(
                name="高德路网标注（透明叠加）",
                host="webst0{$serverpart}.is.autonavi.com",
                url_path="/appmaptile?style=8&x={$x}&y={$y}&z={$z}",
                category="overlays-thematic",
                map_id=283,
                projection=PROJ_WEBMERCATOR_CHINA,
                image_format=FMT_PNG,
                is_overlay=True,
                origin="curated",
                curated_rank=3,
            ),
            MapSource(
                name="天地图影像中文注记（透明叠加·WGS84）",
                host="t{$serverpart}.tianditu.gov.cn",
                url_path="/DataServer?T=cia_w&tk=demo&x={$x}&y={$y}&l={$z}",
                category="overlays-thematic",
                map_id=285,
                projection=PROJ_WEBMERCATOR_GLOBAL,
                image_format=FMT_PNG,
                is_overlay=True,
                origin="curated",
                curated_rank=9,
            ),
            MapSource(
                name="Google 纯路网地名注记（透明叠加·WGS84）",
                host="mt{$serverpart}.google.com",
                url_path="/vt/lyrs=h&hl=zh-CN&x={$x}&y={$y}&z={$z}",
                category="overlays-thematic",
                map_id=289,
                projection=PROJ_WEBMERCATOR_GLOBAL,
                image_format=FMT_PNG,
                is_overlay=True,
                origin="curated",
                curated_rank=15,
            ),
            MapSource(
                name="天地图江苏省影像注记",
                host="jiangsu.tianditu.gov.cn",
                url_path="/mapjs2/rest/services/MapJS/js_yxzj_latest/MapServer/tile/{$z}/{$y}/{$x}",
                category="tianditu-provincial",
                map_id=443,
                projection=PROJ_LATLON,
                image_format=FMT_PNG,
                is_overlay=True,
            ),
            MapSource(
                name="腾讯地形图",
                host="p{$serverpart}.map.gtimg.com",
                url_path="/demTiles/{$z}/{$x/16}/{$y/16}/{$x}_{$y}.jpg",
                category="outdoor-topo",
                map_id=253,
                projection=PROJ_WEBMERCATOR_CHINA,
                is_overlay=True,  # mislabeled in upstream .ovmap
            ),
        ]

        self.assertFalse(is_transparent_road_overlay(sources[-1]))
        self.assertTrue(is_imagery_source(sources[4]))
        self.assertTrue(is_hybrid_imagery(sources[2]))

        stats = bind_default_road_overlays(sources)
        self.assertEqual(stats["imagery_count"], 5)
        self.assertEqual(stats["bound_count"], 4)  # 4 pure imagery bound, hybrid left unbound
        self.assertEqual(stats["overlay_count"], 4)

        by_id = {s.map_id: s for s in sources}
        # GCJ-02 Amap Sat -> GCJ-02 Amap Road (283)
        self.assertEqual(by_id[200].overlay_id_1, 283)
        self.assertEqual(by_id[200].overlay_id_2, 283)
        # WGS84 Google Sat -> WGS84 Google Road (289)
        self.assertEqual(by_id[208].overlay_id_2, 289)
        # Hybrid Google Sat -> unbound (0)
        self.assertEqual(by_id[210].overlay_id_2, 0)
        # WGS84 Esri Sat -> WGS84 Tianditu cia_w (285)
        self.assertEqual(by_id[214].overlay_id_2, 285)
        # LatLon Jiangsu Sat -> LatLon Jiangsu label (443) and is_satellite promoted to True
        self.assertEqual(by_id[442].overlay_id_2, 443)
        self.assertTrue(by_id[442].is_satellite)

    def test_pair_imagery_with_overlay_qr_roundtrip_and_self_contained_ovmap(self) -> None:
        sat = MapSource(
            name="Bing 必应高清卫星影像",
            host="ecn.t{$serverpart}.tiles.virtualearth.net",
            url_path="/tiles/a{$x}{$y}{$z}{4}.jpeg?g=15664",
            category="satellite-imagery",
            map_id=216,
            projection=PROJ_WEBMERCATOR_GLOBAL,
            image_format=FMT_JPG,
            is_satellite=True,
            alive=True,
        )
        road = MapSource(
            name="Esri 全球透明交通路网（透明叠加）",
            host="server.arcgisonline.com",
            url_path="/ArcGIS/rest/services/Reference/World_Transportation/MapServer/tile/{$z}/{$y}/{$x}",
            category="overlays-thematic",
            map_id=293,
            projection=PROJ_WEBMERCATOR_GLOBAL,
            image_format=FMT_PNG,
            is_overlay=True,
            alive=True,
        )

        ov, bound = pair_imagery_with_overlay(sat, road)
        self.assertEqual(sat.overlay_id_2, 0)  # original not mutated
        self.assertEqual(bound.overlay_id_1, 293)
        self.assertEqual(bound.overlay_id_2, 293)

        # QR payload round-trip preserves native overlay binding
        payload = encode_ovobj_qr(bound)
        self.assertIn("oy=1&df=293,16777215,293,16777215", payload)
        decoded_qr = decode_ovobj_qr(payload)
        self.assertEqual(decoded_qr.overlay_id_1, 293)
        self.assertEqual(decoded_qr.overlay_id_2, 293)

        # Publishing satellite category pack auto-includes referenced road overlay 293
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            keyed = root / "keyed.json"
            keyed.write_text("[]", encoding="utf-8")
            sub = publish_all(
                root_dir=root,
                live_sources=[bound, ov],
                dead_sources=[],
                origin_stats={"curated": 2},
                collected_count=2,
                dedup_removed_count=0,
                keyed_templates_path=keyed,
                repo_slug="test/repo",
            )
            sat_pack = root / "dist" / "ovmap" / "by-category" / "02-satellite-imagery.ovmap"
            decoded_pack = {s.map_id: s for s in read_ovmap_file(sat_pack)}
            self.assertEqual(set(decoded_pack.keys()), {216, 293})
            self.assertEqual(decoded_pack[216].overlay_id_2, 293)

            # Portal HTML exposes interactive road overlay selector
            portal = (root / "docs" / "index.html").read_text(encoding="utf-8")
            self.assertIn("qrOverlaySelect", portal)
            self.assertIn("withOverlayOnOvobj", portal)
            self.assertIn("openSourceQr", portal)
            self.assertEqual(sub["sources"][0]["overlay_name"], road.name)

    def test_ecological_and_airspace_overlays_recognized_without_displacing_default_road(self) -> None:
        from ovital_sources.prober import choose_probe_targets

        wdpa = MapSource(
            name="WDPA 全球自然保护区与国家公园红线（透明叠加）",
            host="data-gis.unep-wcmc.org",
            url_path="/server/rest/services/ProtectedSites/The_World_Database_of_Protected_Areas/MapServer/tile/{$z}/{$y}/{$x}",
            category="overlays-thematic",
            map_id=310,
            projection=PROJ_WEBMERCATOR_GLOBAL,
            is_overlay=True,
            max_zoom=14,
        )
        ofm = MapSource(
            name="OpenFlightMaps 航空空域与禁飞/管制区（透明叠加）",
            host="nwy-tiles-api.prod.newaydata.com",
            url_path="/tiles/{$z}/{$x}/{$y}.png?path=latest/aero/latest",
            category="overlays-thematic",
            map_id=311,
            projection=PROJ_WEBMERCATOR_GLOBAL,
            is_overlay=True,
            min_zoom=4,
            max_zoom=14,
        )
        self.assertTrue(is_transparent_road_overlay(wdpa))
        self.assertTrue(is_transparent_road_overlay(ofm))
        self.assertEqual(choose_probe_targets(wdpa)[0][2], 6)
        self.assertEqual(choose_probe_targets(ofm)[0][2], 8)


if __name__ == "__main__":
    unittest.main()
