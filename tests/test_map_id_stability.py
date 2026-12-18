"""Cross-build map_id stability, material-diff, and offline publish determinism."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ovital_sources.deduplicator import (
    assign_map_ids,
    canonical_key,
    deduplicate_sources,
    identity_key,
    load_map_id_registry,
    save_map_id_registry,
)
from ovital_sources.material_diff import material_blob, strip_volatile
from ovital_sources.models import FMT_JPG, FMT_PNG, PROJ_WEBMERCATOR_GLOBAL, MapSource, ProbeResult
from ovital_sources.overlay_binder import build_multi_imagery_groups
from ovital_sources.prober import normalize_probe_error
from ovital_sources.publisher import publish_all
from ovital_sources.secrets import should_exclude_from_live_publish


def _src(name: str, host: str, path: str, **kwargs) -> MapSource:
    return MapSource(
        name=name,
        host=host,
        url_path=path,
        image_format=kwargs.get("image_format", FMT_PNG),
        projection=kwargs.get("projection", PROJ_WEBMERCATOR_GLOBAL),
        origin=kwargs.get("origin", "curated"),
        map_id=kwargs.get("map_id", 0),
        is_satellite=kwargs.get("is_satellite", False),
        curated_rank=kwargs.get("curated_rank", 999),
        alive=True,
        latency_ms=kwargs.get("latency_ms", 100),
        verified_at="2026-12-17T00:00:00Z",
    )


class TestMapIdStability(unittest.TestCase):
    def test_registry_keeps_ids_when_neighbor_added_or_removed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg_path = Path(tmp) / "map_ids.json"
            a = _src("A", "alpha.example.com", "/{$z}/{$x}/{$y}.png")
            b = _src("B", "bravo.example.com", "/{$z}/{$x}/{$y}.png")
            c = _src("C", "charlie.example.com", "/{$z}/{$x}/{$y}.png")
            assign_map_ids([a, b, c], registry_path=reg_path)
            id_a, id_b, id_c = a.map_id, b.map_id, c.map_id

            # Remove B, add D — A and C must keep IDs; D gets a new never-used ID
            d = _src("D", "delta.example.com", "/{$z}/{$x}/{$y}.png")
            a2 = _src("A", "alpha.example.com", "/{$z}/{$x}/{$y}.png")
            c2 = _src("C", "charlie.example.com", "/{$z}/{$x}/{$y}.png")
            assign_map_ids([a2, c2, d], registry_path=reg_path)
            self.assertEqual(a2.map_id, id_a)
            self.assertEqual(c2.map_id, id_c)
            self.assertNotEqual(d.map_id, id_b)
            self.assertNotIn(d.map_id, {id_a, id_b, id_c})

            # Bring B back — must reclaim original id_b, not d's id
            b2 = _src("B", "bravo.example.com", "/{$z}/{$x}/{$y}.png")
            assign_map_ids([a2, b2, c2, d], registry_path=reg_path)
            self.assertEqual(b2.map_id, id_b)

    def test_curated_win_preserves_previous_live_map_id(self) -> None:
        curated = _src("Esri", "server.arcgisonline.com", "/ArcGIS/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}", origin="curated")
        previous = _src(
            "Esri old name",
            "server.arcgisonline.com",
            "/ArcGIS/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}",
            origin="previous-live",
            map_id=215,
        )
        unique, removed = deduplicate_sources([curated, previous])
        self.assertEqual(removed, 1)
        self.assertEqual(len(unique), 1)
        self.assertEqual(unique[0].origin, "curated")
        self.assertEqual(unique[0].map_id, 215)

    def test_seeded_registry_matches_published_subscription_ids(self) -> None:
        root = Path(__file__).resolve().parents[1]
        reg = load_map_id_registry(root / "data" / "map_ids.json")
        sub = json.loads((root / "dist" / "subscription.json").read_text(encoding="utf-8"))
        # Reload via previous-live loader semantics
        from ovital_sources.collector import load_previous_live_sources

        sources = load_previous_live_sources(root / "dist" / "subscription.json")
        assign_map_ids(sources, registry=dict(reg))  # in-memory copy
        by_url = {identity_key(s): s.map_id for s in sources}
        mismatches = []
        for item in sub["sources"]:
            src = MapSource(
                name=item["name"],
                host=item["host"],
                url_path=item["url_path"],
                port=int(item.get("port", 443)),
                use_https=item.get("scheme", "https") == "https",
            )
            key = identity_key(src)
            if by_url.get(key) != item["map_id"]:
                mismatches.append((item["map_id"], by_url.get(key), item["name"]))
        self.assertEqual(mismatches, [])


class TestArtifactDeterminism(unittest.TestCase):
    def test_latency_bucket_and_stable_multi_imagery_order(self) -> None:
        sources = [
            _src("ZuluSat", "z.example.com", "/{$z}/{$x}/{$y}.jpg", is_satellite=True, origin="discover:x", latency_ms=999, curated_rank=50),
            _src("AlphaSat", "alpha.example.com", "/{$z}/{$x}/{$y}.jpg", is_satellite=True, origin="curated", latency_ms=10, curated_rank=1),
            _src("BetaSat", "bravo.example.com", "/{$z}/{$x}/{$y}.jpg", is_satellite=True, origin="curated", latency_ms=800, curated_rank=1),
        ]
        for i, s in enumerate(sources):
            s.map_id = 300 + i
            s.projection = PROJ_WEBMERCATOR_GLOBAL
            s.host = s.host  # keep
            # Make them match global-wgs84-hd predicate hosts
        sources[0].host = "server.arcgisonline.com"
        sources[0].name = "Esri Z"
        sources[1].host = "mt0.google.com"
        sources[1].name = "Google A"
        sources[2].host = "ecn.t0.tiles.virtualearth.net"
        sources[2].name = "Bing B"
        g1 = build_multi_imagery_groups(sources)
        # Change only latencies drastically
        sources[0].latency_ms = 1
        sources[1].latency_ms = 5000
        sources[2].latency_ms = 2
        g2 = build_multi_imagery_groups(sources)
        self.assertEqual(
            [m["map_id"] for m in g1[0]["members"]],
            [m["map_id"] for m in g2[0]["members"]],
        )
        # Published latency is bucketed
        d = sources[1].to_subscription_dict()
        self.assertEqual(d["health"]["latency_ms"], 5000)

    def test_material_diff_ignores_latency_and_timestamps(self) -> None:
        a = {"meta": {"generated_at": "2026-01-01T00:00:00Z"}, "sources": [{"map_id": 1, "latency_ms": 10, "name": "A"}]}
        b = {"meta": {"generated_at": "2026-01-02T00:00:00Z"}, "sources": [{"map_id": 1, "latency_ms": 999, "name": "A"}]}
        self.assertEqual(strip_volatile(a), strip_volatile(b))
        c = {"meta": {"generated_at": "2026-01-02T00:00:00Z"}, "sources": [{"map_id": 1, "latency_ms": 999, "name": "B"}]}
        self.assertNotEqual(strip_volatile(a), strip_volatile(c))

    def test_normalize_probe_error_collapses_timeouts(self) -> None:
        self.assertEqual(normalize_probe_error("<urlopen error timed out>"), "timeout")
        self.assertEqual(normalize_probe_error("timeout"), "timeout")
        self.assertEqual(normalize_probe_error("http_404:whatever"), "http_404")
        self.assertEqual(normalize_probe_error("<urlopen error [Errno 101] Network is unreachable>"), "host_unreachable:network")

    def test_thunderforest_with_apikey_excluded_from_live(self) -> None:
        self.assertTrue(
            should_exclude_from_live_publish(
                "a.tile.thunderforest.com",
                "/pioneer/{$z}/{$x}/{$y}.png?apikey=TEST_FAKE_KEY_NOT_REAL",
                origin="discover:nextgis-quickmapservices",
            )
        )

    def test_publish_all_skips_duplicate_artifacts_and_is_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            (root / "dist").mkdir()
            (root / "docs").mkdir()
            (root / "data" / "keyed_templates.json").write_text("[]", encoding="utf-8")
            live = [
                _src("Sat", "server.arcgisonline.com", "/ArcGIS/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}", is_satellite=True, latency_ms=123),
            ]
            live[0].map_id = 215
            live[0].alive = True
            publish_all(
                root_dir=root,
                live_sources=live,
                dead_sources=[],
                origin_stats={"curated": 1},
                collected_count=1,
                dedup_removed_count=0,
                keyed_templates_path=root / "data" / "keyed_templates.json",
            )
            self.assertTrue((root / "dist" / "subscription.json").exists())
            self.assertFalse((root / "dist" / "subscription.min.json").exists())
            self.assertFalse((root / "dist" / "multi-imagery.json").exists())
            # Portal must not call third-party QR API
            html = (root / "docs" / "index.html").read_text(encoding="utf-8")
            self.assertNotIn("api.qrserver.com", html)
            self.assertIn("createDataURL", html)

            sub1 = json.loads((root / "dist" / "subscription.json").read_text(encoding="utf-8"))
            live[0].latency_ms = 456
            publish_all(
                root_dir=root,
                live_sources=live,
                dead_sources=[],
                origin_stats={"curated": 1},
                collected_count=1,
                dedup_removed_count=0,
                keyed_templates_path=root / "data" / "keyed_templates.json",
            )
            sub2 = json.loads((root / "dist" / "subscription.json").read_text(encoding="utf-8"))
            self.assertEqual(strip_volatile(sub1), strip_volatile(sub2))


if __name__ == "__main__":
    unittest.main()
