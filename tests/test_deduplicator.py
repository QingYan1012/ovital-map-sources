"""Unit tests for canonical URL normalization, deduplication, classification, and map_id assignment."""

from __future__ import annotations

import unittest

from ovital_sources.deduplicator import (
    assign_map_ids,
    canonical_key,
    classify_category,
    deduplicate_sources,
    normalize_host_signature,
    normalize_path_signature,
)
from ovital_sources.models import MapSource


class TestDeduplicator(unittest.TestCase):
    def test_host_normalization_collapses_mirrors_and_subdomains(self) -> None:
        self.assertEqual(
            normalize_host_signature("services.arcgisonline.com"),
            normalize_host_signature("server.arcgisonline.com"),
        )
        self.assertEqual(
            normalize_host_signature("mt0.google.com"),
            normalize_host_signature("mt{$serverpart}.google.com"),
        )
        self.assertEqual(
            normalize_host_signature("a.tile.openstreetmap.org"),
            normalize_host_signature("tile.openstreetmap.org"),
        )
        self.assertEqual(
            normalize_host_signature("webst01.is.autonavi.com"),
            normalize_host_signature("webst0{$serverpart}.is.autonavi.com"),
        )

    def test_path_normalization_sorts_query_and_strips_volatile_params(self) -> None:
        p1 = normalize_path_signature("/appmaptile?z={$z}&x={$x}&y={$y}&style=6&v=123")
        p2 = normalize_path_signature("/appmaptile?style=6&x={x}&y={y}&z={z}&version=999")
        self.assertEqual(p1, p2)

        a1 = normalize_path_signature("/ArcGIS/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}")
        a2 = normalize_path_signature("/arcgis/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}")
        self.assertEqual(a1, a2)

    def test_deduplication_prefers_curated_and_https(self) -> None:
        http_dup = MapSource(
            name="Esri Imagery HTTP",
            host="services.arcgisonline.com",
            url_path="/arcgis/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}",
            port=80,
            use_https=False,
            origin="github:soneverdance/ovital",
        )
        https_curated = MapSource(
            name="Esri ArcGIS 全球高清卫星影像",
            host="server.arcgisonline.com",
            url_path="/ArcGIS/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}",
            port=443,
            use_https=True,
            origin="curated",
            curated_rank=16,
        )
        self.assertEqual(canonical_key(http_dup), canonical_key(https_curated))
        unique, removed = deduplicate_sources([http_dup, https_curated])
        self.assertEqual(removed, 1)
        self.assertEqual(len(unique), 1)
        self.assertEqual(unique[0].name, "Esri ArcGIS 全球高清卫星影像")
        self.assertTrue(unique[0].use_https)

    def test_classification_rules(self) -> None:
        canvas = MapSource(
            name="Arcgis_World_Dark_Gray_Base",
            host="services.arcgisonline.com",
            url_path="/arcgis/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{$z}/{$y}/{$x}",
            is_satellite=True,
            origin="ovmap",
        )
        self.assertEqual(classify_category(canvas), "vector-street")

        strava = MapSource(
            name="Strava.Ride",
            host="heatmap-external-a.strava.com",
            url_path="/tiles/ride/hot/{$z}/{$x}/{$y}.png",
            origin="github:geopandas/xyzservices",
        )
        self.assertEqual(classify_category(strava), "overlays-thematic")

        topo = MapSource(
            name="Arcgis_World_Shaded_Relief",
            host="services.arcgisonline.com",
            url_path="/arcgis/rest/services/World_Shaded_Relief/MapServer/tile/{$z}/{$y}/{$x}",
            is_satellite=True,
            origin="ovmap",
        )
        self.assertEqual(classify_category(topo), "outdoor-topo")

        historical = MapSource(
            name="Esri Wayback 历史卫星影像 (2014-12-30)",
            host="wayback.maptiles.arcgis.com",
            url_path="/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/5844/{$z}/{$y}/{$x}",
            is_satellite=True,
            origin="discover:esri-wayback",
        )
        self.assertEqual(classify_category(historical), "historical-imagery")

        latest = MapSource(
            name="Esri Wayback 最新卫星影像 (2026-12-17)",
            host="wayback.maptiles.arcgis.com",
            url_path="/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/{$z}/{$y}/{$x}",
            is_satellite=True,
            origin="discover:esri-wayback",
        )
        self.assertEqual(classify_category(latest), "satellite-imagery")

    def test_gaode_style6_optional_params_dedup_but_style7_and_style8_do_not(self) -> None:
        sat_plain = MapSource(
            name="高德卫星影像图",
            host="webst0{$serverpart}.is.autonavi.com",
            url_path="/appmaptile?style=6&x={$x}&y={$y}&z={$z}",
            origin="curated",
        )
        sat_extra = MapSource(
            name="高德卫星影像（NextGIS）",
            host="webst01.is.autonavi.com",
            url_path="/appmaptile?lang=zh_cn&size=1&scale=1&style=6&x={$x}&y={$y}&z={$z}",
            origin="discover:nextgis-qms",
        )
        self.assertEqual(canonical_key(sat_plain), canonical_key(sat_extra))
        unique, removed = deduplicate_sources([sat_extra, sat_plain])
        self.assertEqual(removed, 1)
        self.assertEqual(unique[0].name, "高德卫星影像图")

        normal_extra = MapSource(
            name="高德标准地图（Normal）",
            host="webrd01.is.autonavi.com",
            url_path="/appmaptile?lang=zh_cn&size=1&scale=1&style=7&x={$x}&y={$y}&z={$z}",
        )
        normal_plain = MapSource(
            name="高德地图大字体（老版）",
            host="webst0{$serverpart}.is.autonavi.com",
            url_path="/appmaptile?style=7&x={$x}&y={$y}&z={$z}",
        )
        self.assertNotEqual(canonical_key(normal_extra), canonical_key(normal_plain))

        road_extra = MapSource(
            name="高德矢量电子地图",
            host="webrd0{$serverpart}.is.autonavi.com",
            url_path="/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={$x}&y={$y}&z={$z}",
        )
        road_plain = MapSource(
            name="高德路网标注（透明叠加）",
            host="webst0{$serverpart}.is.autonavi.com",
            url_path="/appmaptile?style=8&x={$x}&y={$y}&z={$z}",
        )
        self.assertNotEqual(canonical_key(road_extra), canonical_key(road_plain))

    def test_assign_map_ids_uniqueness_and_preservation(self) -> None:
        s1 = MapSource(name="A", host="tile-a.example.org", url_path="/{$z}/{$x}/{$y}.png", map_id=461)
        s2 = MapSource(name="B", host="tile-b.example.org", url_path="/{$z}/{$x}/{$y}.png", map_id=461)  # collision
        s3 = MapSource(name="C", host="tile-c.example.org", url_path="/{$z}/{$x}/{$y}.png", map_id=0)
        assign_map_ids([s1, s2, s3])
        ids = [s1.map_id, s2.map_id, s3.map_id]
        self.assertEqual(len(set(ids)), 3)
        self.assertEqual(s1.map_id, 461)
        self.assertTrue(all(200 <= mid <= 999 for mid in ids))


if __name__ == "__main__":
    unittest.main()
