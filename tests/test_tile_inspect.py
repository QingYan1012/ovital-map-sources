"""Unit tests for stdlib blank-tile detection and regional probe selection."""

from __future__ import annotations

import struct
import unittest
import zlib
from pathlib import Path

from ovital_sources.models import MapSource
from ovital_sources.prober import choose_probe_targets
from ovital_sources.tile_inspect import classify_blank_tile


def _png_rgba(width: int, height: int, pixel: tuple[int, int, int, int]) -> bytes:
    raw = bytearray()
    r, g, b, a = pixel
    row = bytes([r, g, b, a]) * width
    for _ in range(height):
        raw.append(0)
        raw.extend(row)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")


_FIXTURES = Path(__file__).resolve().parent / "fixtures"
_BLACK_JPEG = (_FIXTURES / "black.jpg").read_bytes()
_WHITE_JPEG = (_FIXTURES / "white.jpg").read_bytes()
_COLOR_JPEG = (_FIXTURES / "color.jpg").read_bytes()


class TestTileInspect(unittest.TestCase):
    def test_png_transparent_white_black_and_content(self) -> None:
        self.assertEqual(classify_blank_tile(_png_rgba(8, 8, (0, 0, 0, 0))), "transparent")
        self.assertEqual(classify_blank_tile(_png_rgba(8, 8, (255, 255, 255, 255))), "white")
        self.assertEqual(classify_blank_tile(_png_rgba(8, 8, (0, 0, 0, 255))), "black")
        mixed = _png_rgba(8, 8, (12, 80, 200, 255))
        self.assertEqual(classify_blank_tile(mixed), "")

    def test_choose_probe_targets_swiss_berlin_tasmania(self) -> None:
        swiss = MapSource(name="[CH] Kanton Aargau 20cm (AGIS 2025)", host="mapproxy.osm.ch", url_path="/tiles/{$z}/{$x}/{$y}.png")
        targets = choose_probe_targets(swiss)
        self.assertAlmostEqual(targets[0][0], 47.3925, places=3)
        self.assertAlmostEqual(targets[0][1], 8.0442, places=3)

        berlin = MapSource(name="[DE] Berlin/Geoportal DOP20RGB (2025)", host="tiles.codefor.de", url_path="/berlin/{$z}/{$x}/{$y}.png")
        targets_be = choose_probe_targets(berlin)
        self.assertAlmostEqual(targets_be[0][0], 52.5200, places=3)

        tas = MapSource(name="Australia - Tasmania LIST Topographic", host="services.thelist.tas.gov.au", url_path="/tile/{$z}/{$y}/{$x}")
        targets_tas = choose_probe_targets(tas)
        self.assertAlmostEqual(targets_tas[0][0], -42.8821, places=3)

        generic_ch = MapSource(name="[CH] swissimage", host="wmts.example.ch", url_path="/{$z}/{$x}/{$y}.png")
        swiss_targets = choose_probe_targets(generic_ch)
        self.assertGreaterEqual(len(swiss_targets), 3)
        self.assertTrue(any(abs(lat - 46.9480) < 0.01 for lat, _lon, _z in swiss_targets))


class TestJpegBlankPlaceholders(unittest.TestCase):
    def test_baseline_jpeg_blank_and_content(self) -> None:
        self.assertEqual(classify_blank_tile(_BLACK_JPEG), "black")
        self.assertEqual(classify_blank_tile(_WHITE_JPEG), "white")
        self.assertEqual(classify_blank_tile(_COLOR_JPEG), "")


if __name__ == "__main__":
    unittest.main()
