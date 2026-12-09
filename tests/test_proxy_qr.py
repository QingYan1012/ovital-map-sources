"""Unit tests for self-hosted Cloudflare Workers Google tile proxy QR generator."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ovital_sources.composites import build_proxy_google_sources, write_proxy_qr_bundle
from ovital_sources.models import FMT_JPG, FMT_PNG, PROJ_WEBMERCATOR_CHINA, PROJ_WEBMERCATOR_GLOBAL, MapSource, ProbeResult
from ovital_sources.qr_codec import decode_ovobj_qr


class TestProxyQr(unittest.TestCase):
    def test_build_proxy_google_sources_with_key_and_overlay_bindings(self) -> None:
        sources = build_proxy_google_sources(
            proxy_host="https://tiles.mygeo.org/",
            access_key="sec123",
            use_https=True,
        )
        self.assertEqual(len(sources), 6)
        by_id = {s.map_id: s for s in sources}
        self.assertEqual(set(by_id.keys()), {830, 831, 832, 840, 841, 842})

        # WGS84 combo: 830 -> 831 via custom Workers host with access key
        self.assertEqual(by_id[830].host, "tiles.mygeo.org")
        self.assertIn("&k=sec123", by_id[830].url_path)
        self.assertEqual(by_id[830].projection, PROJ_WEBMERCATOR_GLOBAL)
        self.assertEqual(by_id[830].overlay_id_1, 831)
        self.assertEqual(by_id[830].overlay_id_2, 831)
        self.assertEqual(by_id[830].image_format, FMT_JPG)
        self.assertTrue(by_id[831].is_overlay)
        self.assertEqual(by_id[831].image_format, FMT_PNG)

        # GCJ-02 combo: 840 -> 841 (841 goes direct to Amap HTTP to save Worker quota!)
        self.assertEqual(by_id[840].host, "tiles.mygeo.org")
        self.assertIn("gl=cn", by_id[840].url_path)
        self.assertEqual(by_id[840].projection, PROJ_WEBMERCATOR_CHINA)
        self.assertEqual(by_id[840].overlay_id_1, 841)
        self.assertEqual(by_id[841].host, "webst0{$serverpart}.is.autonavi.com")
        self.assertFalse(by_id[841].use_https)
        self.assertEqual(by_id[841].port, 80)
        self.assertNotIn("sec123", by_id[841].url_path)

    def test_rejects_unsafe_private_proxy_hosts(self) -> None:
        for bad in ("localhost", "127.0.0.1", "192.168.1.1", "example.com", ""):
            with self.assertRaises(ValueError):
                build_proxy_google_sources(bad)

    def test_write_proxy_qr_bundle_outputs_valid_pngs_and_manifest(self) -> None:
        def fake_probe(src: MapSource, _timeout: float) -> ProbeResult:
            return ProbeResult(
                alive=True,
                latency_ms=88,
                http_status=200,
                detected_mime="image/png" if src.is_overlay else "image/jpeg",
                tile_bytes=2048,
                verified_at="2026-12-09T05:25:00Z",
            )

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "custom-proxy"
            manifest = write_proxy_qr_bundle(
                out_dir=out_dir,
                proxy_host="tiles.mygeo.org",
                access_key="k999",
                verify=True,
                probe_fn=fake_probe,
            )
            self.assertEqual(manifest["count"], 6)
            self.assertTrue((out_dir / "manifest.json").exists())
            saved = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(len(saved["entries"]), 6)
            for item in saved["entries"]:
                self.assertTrue(item["alive"])
                png_path = Path(item["qr_png"])
                self.assertTrue(png_path.exists())
                self.assertTrue(png_path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
                decoded = decode_ovobj_qr(item["ovobj_qr"])
                self.assertEqual(decoded.map_id, item["map_id"])


if __name__ == "__main__":
    unittest.main()
