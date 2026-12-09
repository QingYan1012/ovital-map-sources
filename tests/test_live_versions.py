"""Unit tests for dynamic upstream version tracking (Google kh/v, Bing g=, Sentinel-2)."""

from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

from ovital_sources.composites import resolve_composite_pack
from ovital_sources.live_versions import (
    LiveVersions,
    apply_live_versions,
    detect_latest_bing_generation,
    detect_latest_google_kh_version,
    detect_latest_sentinel2_year,
    load_live_versions,
    refresh_live_versions,
    save_live_versions,
)
from ovital_sources.models import MapSource, ProbeResult


class TestLiveVersions(unittest.TestCase):
    def test_detect_google_kh_version_walks_up_and_recovers_from_retired_seed(self) -> None:
        # Simulate Google only serving kh/v=1015..1017 (seed 992 is retired -> 404)
        def fake_probe(url: str, _timeout: float) -> bool:
            m = re.search(r"kh/v=(\d+)", url)
            return bool(m and 1015 <= int(m.group(1)) <= 1017)

        # Case 1: seed inside active window
        self.assertEqual(detect_latest_google_kh_version(seed_version=1015, probe_fn=fake_probe), 1017)
        # Case 2: seed retired far below active window (e.g. old 992)
        self.assertEqual(detect_latest_google_kh_version(seed_version=992, probe_fn=fake_probe), 1017)

    def test_detect_bing_generation_binary_search_finds_exact_upper_bound(self) -> None:
        def fake_probe(url: str, _timeout: float) -> bool:
            m = re.search(r"[?&]g=(\d+)", url)
            return bool(m and 10000 <= int(m.group(1)) <= 15327)

        self.assertEqual(detect_latest_bing_generation(seed_gen=14800, probe_fn=fake_probe), 15327)

    def test_detect_sentinel2_year_selects_newest_live_year(self) -> None:
        def fake_probe(url: str, _timeout: float) -> bool:
            return "s2cloudless-2025_3857" in url or "s2cloudless-2024_3857" in url

        self.assertEqual(detect_latest_sentinel2_year(seed_year=2024, probe_fn=fake_probe), 2025)

    def test_apply_live_versions_rewrites_only_target_providers(self) -> None:
        versions = LiveVersions(google_kh_version=1025, bing_generation=15420, sentinel2_year=2026)
        sources = [
            MapSource(name="Google khms", host="khms{$serverpart}.google.com", url_path="/kh/v=992&x={$x}&y={$y}&z={$z}"),
            MapSource(name="Bing Sat", host="ecn.t{$serverpart}.tiles.virtualearth.net", url_path="/tiles/a{$x}{$y}{$z}{4}.jpeg?g=14800"),
            MapSource(name="EOX Sentinel-2 无云卫星影像 (2024)", host="tiles.maps.eox.at", url_path="/wmts/1.0.0/s2cloudless-2024_3857/default/GoogleMapsCompatible/{$z}/{$y}/{$x}.jpg"),
            MapSource(name="Amap", host="webst0{$serverpart}.is.autonavi.com", url_path="/appmaptile?style=6&x={$x}&y={$y}&z={$z}"),
        ]
        changed = apply_live_versions(sources, versions)
        self.assertEqual(changed, 3)
        self.assertIn("/kh/v=1025&", sources[0].url_path)
        self.assertIn("?g=15420", sources[1].url_path)
        self.assertIn("s2cloudless-2026_3857", sources[2].url_path)
        self.assertIn("(2026)", sources[2].name)
        self.assertEqual(sources[3].url_path, "/appmaptile?style=6&x={$x}&y={$y}&z={$z}")

    def test_composite_pack_applies_live_versions_to_mirrors(self) -> None:
        spec_path = Path(__file__).resolve().parent.parent / "data" / "google_overlay_spec.json"
        versions = LiveVersions(google_kh_version=1030, bing_generation=15555, sentinel2_year=2026)
        seen_urls: list[str] = []

        def fake_probe(src: MapSource, _timeout: float) -> ProbeResult:
            seen_urls.append(src.full_ovital_url)
            # Fail google mt to verify khms fallback uses v=1030
            if "mt{$serverpart}.google.com" in src.host and src.map_id == 810:
                return ProbeResult(alive=False, http_status=503, error="simulated")
            return ProbeResult(alive=True, latency_ms=99, http_status=200, detected_mime="image/jpeg", tile_bytes=2048)

        _spec, resolved, _audits = resolve_composite_pack(
            spec_path=spec_path,
            probe_fn=fake_probe,
            live_versions=versions,
        )
        by_id = {s.map_id: s for s in resolved}
        self.assertIn("g=15555", by_id[804].url_path)
        self.assertIn("/kh/v=1030&", by_id[810].url_path)

    def test_live_versions_persistence_and_skip_probe(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "live-versions.json"
            v = LiveVersions(google_kh_version=1018, bing_generation=15123, sentinel2_year=2025, checked_at="2026-12-09T00:00:00Z", probed=True)
            save_live_versions(p, v)
            loaded = load_live_versions(p)
            self.assertEqual(loaded.google_kh_version, 1018)
            self.assertEqual(loaded.bing_generation, 15123)
            self.assertEqual(loaded.sentinel2_year, 2025)

            skipped = refresh_live_versions(seed_path=p, skip_probe=True)
            self.assertEqual(skipped.google_kh_version, 1018)
            self.assertFalse(skipped.probed)

    def test_fresh_curated_overrides_stale_previous_live_pool(self) -> None:
        from ovital_sources.collector import load_previous_live_sources
        from ovital_sources.deduplicator import deduplicate_sources
        import json

        with tempfile.TemporaryDirectory() as tmp:
            prev_path = Path(tmp) / "subscription.json"
            prev_path.write_text(
                json.dumps(
                    {
                        "sources": [
                            {
                                "name": "高德卫星影像图",
                                "host": "webst0{$serverpart}.is.autonavi.com",
                                "url_path": "/appmaptile?style=6&x={$x}&y={$y}&z={$z}",
                                "scheme": "https",
                                "port": 443,
                                "serverpart": "1-4",
                                "origin": "curated",
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            prev = load_previous_live_sources(prev_path)
            fresh = MapSource(
                name="高德卫星影像图",
                host="webst0{$serverpart}.is.autonavi.com",
                url_path="/appmaptile?style=6&x={$x}&y={$y}&z={$z}",
                port=80,
                use_https=False,
                serverpart_start=1,
                serverpart_end=4,
                origin="curated",
            )
            unique, removed = deduplicate_sources([fresh, *prev])
            self.assertEqual(removed, 1)
            self.assertEqual(len(unique), 1)
            self.assertFalse(unique[0].use_https)
            self.assertEqual(unique[0].port, 80)


if __name__ == "__main__":
    unittest.main()
