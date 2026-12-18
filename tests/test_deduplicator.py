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
