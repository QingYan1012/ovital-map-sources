"""Unit tests for confirmed projection, Tencent Y-flip, and name corrections."""

from __future__ import annotations

import unittest

from ovital_sources.collector import collect_all
from ovital_sources.deduplicator import canonical_key, load_map_id_registry
from ovital_sources.models import PROJ_WEBMERCATOR_CHINA, PROJ_WEBMERCATOR_GLOBAL, MapSource
from ovital_sources.normalize import (
    flipped_tencent_canonical_key,
    infer_known_projection,
    migrate_tencent_canonical_keys,
    normalize_source,
    rewrite_tencent_y_axis,
)


class TestNormalize(unittest.TestCase):
    def test_personal_tianditu_key_is_replaced_with_placeholder(self) -> None:
        src = MapSource(
            name="天地图影像中文注记",
            host="t{$serverpart}.tianditu.gov.cn",
            url_path="/DataServer?T=cia_w&tk=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa&x={$x}&y={$y}&l={$z}",
        )
        normalize_source(src)
        self.assertIn("tk=YOUR_TIANDITU_TK", src.url_path)
        self.assertNotIn("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", src.url_path)
        self.assertTrue(src.requires_key)

        curated = MapSource(
            name="天地图占位",
            host="t0.tianditu.gov.cn",
            url_path="/DataServer?T=cia_w&tk=YOUR_TIANDITU_TK&x={$x}&y={$y}&l={$z}",
        )
        normalize_source(curated)
        self.assertIn("tk=YOUR_TIANDITU_TK", curated.url_path)
        self.assertTrue(curated.requires_key)

    def test_gaode_and_google_cn_imagery_are_gcj02(self) -> None:
        self.assertEqual(
            infer_known_projection(
                "webrd01.is.autonavi.com",
                "/appmaptile?lang=zh_cn&size=1&scale=1&style=7&x={$x}&y={$y}&z={$z}",
            ),
            PROJ_WEBMERCATOR_CHINA,
        )
        self.assertEqual(
            infer_known_projection(
                "www.google.cn",
                "/maps/vt?lyrs=s@189&gl=cn&x={$x}&y={$y}&z={$z}",
            ),
            PROJ_WEBMERCATOR_CHINA,
        )
        self.assertEqual(
            infer_known_projection(
                "www.google.cn",
                "/maps/vt?lyrs=y@189&gl=cn&x={$x}&y={$y}&z={$z}",
            ),
            PROJ_WEBMERCATOR_CHINA,
        )

    def test_google_road_maps_are_gcj02(self) -> None:
        self.assertEqual(
            infer_known_projection(
                "www.google.cn",
                "/maps/vt?lyrs=m@189&gl=cn&x={$x}&y={$y}&z={$z}",
                PROJ_WEBMERCATOR_GLOBAL,
            ),
            PROJ_WEBMERCATOR_CHINA,
        )
        self.assertEqual(
            infer_known_projection(
                "mt{$serverpart}.google.com",
                "/vt/lyrs=m&hl=zh-CN&x={$x}&y={$y}&z={$z}",
                PROJ_WEBMERCATOR_GLOBAL,
            ),
            PROJ_WEBMERCATOR_CHINA,
        )
        self.assertEqual(
            infer_known_projection(
                "mt{$serverpart}.google.com",
                "/vt/lyrs=s&hl=zh-CN&x={$x}&y={$y}&z={$z}",
                PROJ_WEBMERCATOR_GLOBAL,
            ),
            PROJ_WEBMERCATOR_GLOBAL,
        )

    def test_previous_live_google_road_maps_are_corrected(self) -> None:
        src = MapSource(
            name="Google_TMS_10",
            host="www.google.cn",
            url_path="/maps/vt?lyrs=m@189&gl=cn&x={$x}&y={$y}&z={$z}",
            projection=PROJ_WEBMERCATOR_GLOBAL,
            origin="previous-live",
        )
        self.assertIsNone(normalize_source(src))
        self.assertEqual(src.projection, PROJ_WEBMERCATOR_CHINA)

    def test_tencent_unflipped_y_is_rewritten(self) -> None:
        self.assertEqual(
            rewrite_tencent_y_axis(
                "p{$serverpart}.map.gtimg.com",
                "/sateTiles/{$z}/{$x/16}/{$y/16}/{$x}_{$y}.jpg",
            ),
            "/sateTiles/{$z}/{$x/16}/{$y!/16}/{$x}_{$y!}.jpg",
        )
        already = "/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=0"
        self.assertEqual(rewrite_tencent_y_axis("rt{$serverpart}.map.gtimg.com", already), already)

    def test_previous_live_gaode_normal_is_corrected_and_renamed(self) -> None:
        src = MapSource(
            name="Gaode.Normal",
            host="webrd01.is.autonavi.com",
            url_path="/appmaptile?lang=zh_cn&size=1&scale=1&style=7&x={$x}&y={$y}&z={$z}",
            projection=PROJ_WEBMERCATOR_GLOBAL,
            origin="github:geopandas/xyzservices",
        )
        self.assertIsNone(normalize_source(src))
        self.assertEqual(src.projection, PROJ_WEBMERCATOR_CHINA)
        self.assertEqual(src.name, "高德标准地图（Normal）")

    def test_tencent_rewrite_changes_identity_and_migrates_registry(self) -> None:
        src = MapSource(
            name="腾讯卫星地图",
            host="p{$serverpart}.map.gtimg.com",
            url_path="/sateTiles/{$z}/{$x/16}/{$y/16}/{$x}_{$y}.jpg",
            projection=PROJ_WEBMERCATOR_CHINA,
        )
        old_key = canonical_key(src)
        changed = normalize_source(src)
        self.assertIsNotNone(changed)
        assert changed is not None
        self.assertEqual(changed[0], old_key)
        self.assertEqual(changed[1], canonical_key(src))
        self.assertIn("{$y!}", src.url_path)
        registry = {old_key: 208}
        moved = migrate_tencent_canonical_keys(registry)
        self.assertEqual(moved, 1)
        self.assertEqual(registry.get(canonical_key(src)), 208)
        self.assertNotIn(old_key, registry)
        self.assertEqual(flipped_tencent_canonical_key(old_key), canonical_key(src))

    def test_collect_all_normalizes_previous_live_projection(self) -> None:
        import json
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            curated = root / "curated.json"
            curated.write_text("[]", encoding="utf-8")
            prev = root / "subscription.json"
            prev.write_text(
                json.dumps(
                    {
                        "sources": [
                            {
                                "name": "Gaode.Normal",
                                "host": "webrd01.is.autonavi.com",
                                "url_path": "/appmaptile?lang=zh_cn&size=1&scale=1&style=7&x={$x}&y={$y}&z={$z}",
                                "scheme": "http",
                                "port": 80,
                                "projection_code": 0,
                                "origin": "github:geopandas/xyzservices",
                                "map_id": 207,
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            sources, _stats = collect_all(
                curated_path=curated,
                include_remote=False,
                enable_discover=False,
                previous_subscription_path=prev,
            )
            self.assertEqual(len(sources), 1)
            self.assertEqual(sources[0].projection, PROJ_WEBMERCATOR_CHINA)
            self.assertEqual(sources[0].name, "高德标准地图（Normal）")
            self.assertEqual(sources[0].map_id, 207)

        empty = load_map_id_registry(None)
        self.assertEqual(empty["ids"], {})


if __name__ == "__main__":
    unittest.main()
