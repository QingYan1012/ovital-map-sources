"""Unit tests for tile coordinate projection math, URL rendering, and image magic-byte checks."""

from __future__ import annotations

import unittest

from ovital_sources.collector import convert_xyz_url_to_ovital
from ovital_sources.models import PROJ_LATLON, PROJ_WEBMERCATOR_GLOBAL, MapSource
from ovital_sources.prober import (
    choose_probe_targets,
    detect_image_mime,
    latlon_to_xyz,
    render_tile_url,
    xyz_to_quadkey,
)


class TestProber(unittest.TestCase):
    def test_latlon_to_xyz_beijing_webmercator(self) -> None:
        x, y = latlon_to_xyz(39.9042, 116.4074, 10, PROJ_WEBMERCATOR_GLOBAL)
        self.assertEqual((x, y), (843, 388))

    def test_latlon_to_xyz_latlon_projection(self) -> None:
        x, y = latlon_to_xyz(39.9042, 116.4074, 10, PROJ_LATLON)
        self.assertEqual(x, 843)
        self.assertTrue(0 <= y < 512)

    def test_xyz_to_quadkey(self) -> None:
        # Standard Microsoft Bing Maps QuadKey spec example: (3, 5, 3) -> "213"
        self.assertEqual(xyz_to_quadkey(3, 5, 3), "213")
        self.assertEqual(xyz_to_quadkey(0, 0, 1), "0")

    def test_render_tile_url_expressions(self) -> None:
        tencent = MapSource(
            name="腾讯卫星",
            host="p{$serverpart}.map.gtimg.com",
            url_path="/sateTiles/{$z}/{$x/16}/{$y!/16}/{$x}_{$y!}.jpg",
            serverpart_start=0,
            serverpart_end=3,
        )
        # z=10, x=843, y=388 -> inv_y = 1023 - 388 = 635 -> 843//16=52, 635//16=39
        rendered = render_tile_url(tencent, 843, 388, 10)
        self.assertEqual(rendered, "https://p0.map.gtimg.com/sateTiles/10/52/39/843_635.jpg")

        bing = MapSource(
            name="Bing",
            host="ecn.t{$serverpart}.tiles.virtualearth.net",
            url_path="/tiles/a{$x}{$y}{$z}{4}.jpeg",
            serverpart_start=0,
            serverpart_end=3,
        )
        self.assertEqual(
            render_tile_url(bing, 3, 5, 3),
            "https://ecn.t0.tiles.virtualearth.net/tiles/a213.jpeg",
        )

    def test_detect_image_mime_magic_bytes(self) -> None:
        self.assertEqual(detect_image_mime(b"\x89PNG\r\n\x1a\n" + b"\x00" * 20), "image/png")
        self.assertEqual(detect_image_mime(b"\xff\xd8\xff\xe0" + b"\x00" * 20), "image/jpeg")
        self.assertEqual(detect_image_mime(b"RIFF\x12\x34\x56\x78WEBP" + b"\x00" * 20), "image/webp")
        self.assertEqual(detect_image_mime(b"GIF89a" + b"\x00" * 20), "image/gif")
        # HTML/JSON/XML error responses disguised as HTTP 200 must be rejected
        self.assertEqual(detect_image_mime(b"<!DOCTYPE html><html>Error</html>"), "")
        self.assertEqual(detect_image_mime(b'{"error": {"code": 403}}'), "")
        self.assertEqual(detect_image_mime(b"<?xml version='1.0'?><Exception/>"), "")
        self.assertEqual(detect_image_mime(b""), "")

    def test_choose_probe_targets_regional(self) -> None:
        tw = MapSource(name="台湾通用电子地图", host="wmts.nlsc.gov.tw", url_path="/wmts/EMAP/{$z}/{$y}/{$x}")
        targets = choose_probe_targets(tw)
        self.assertAlmostEqual(targets[0][0], 25.0330, places=3)

        jp = MapSource(name="日本国土地理院", host="cyberjapandata.gsi.go.jp", url_path="/xyz/std/{$z}/{$x}/{$y}.png")
        targets_jp = choose_probe_targets(jp)
        self.assertAlmostEqual(targets_jp[0][0], 35.6762, places=3)

    def test_convert_xyz_url_to_ovital_rejects_keyed(self) -> None:
        self.assertIsNone(
            convert_xyz_url_to_ovital("https://api.example.com/{z}/{x}/{y}.png?apikey={apikey}")
        )
        ok = convert_xyz_url_to_ovital(
            "https://{s}.basemaps.cartocdn.com/{variant}/{z}/{x}/{y}.png",
            subdomains="abcd",
            variant_vars={"variant": "dark_all"},
        )
        self.assertIsNotNone(ok)
        assert ok is not None
        host, port, use_https, path, sp = ok
        self.assertEqual(host, "{$serverpart}.basemaps.cartocdn.com")
        self.assertEqual(port, 443)
        self.assertTrue(use_https)
        self.assertEqual(path, "/dark_all/{$z}/{$x}/{$y}.png")
        self.assertEqual(sp, (ord("a"), ord("d")))


if __name__ == "__main__":
    unittest.main()
