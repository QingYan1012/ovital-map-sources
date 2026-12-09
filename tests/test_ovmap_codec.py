"""Unit tests for native OvitalMap (.ovmap) binary encoder and decoder."""

from __future__ import annotations

import struct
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
    parse_serverpart_range,
)
from ovital_sources.ovmap_codec import (
    OVMAP_MAGIC,
    OvmapFormatError,
    decode_ovmap,
    encode_ovmap,
    read_ovmap_file,
    write_ovmap_file,
)


class TestOvmapCodec(unittest.TestCase):
    def test_round_trip_multiple_sources(self) -> None:
        sources = [
            MapSource(
                name="高德卫星影像图",
                host="wprd0{$serverpart}.is.autonavi.com",
                url_path="/appmaptile?x={$x}&y={$y}&z={$z}&style=6",
                group="国内主流",
                map_id=201,
                min_zoom=1,
                max_zoom=18,
                projection=PROJ_WEBMERCATOR_CHINA,
                image_format=FMT_JPG,
                port=443,
                use_https=True,
                serverpart_start=1,
                serverpart_end=4,
                tile_size=256,
                is_satellite=True,
            ),
            MapSource(
                name="OpenTopoMap等高线",
                host="{$serverpart}.tile.opentopomap.org",
                url_path="/{$z}/{$x}/{$y}.png",
                group="户外地形",
                map_id=238,
                min_zoom=1,
                max_zoom=17,
                projection=PROJ_WEBMERCATOR_GLOBAL,
                image_format=FMT_PNG,
                port=443,
                use_https=True,
                serverpart_start=ord("a"),
                serverpart_end=ord("c"),
                tile_size=256,
            ),
            MapSource(
                name="天地图影像经纬度",
                host="t{$serverpart}.tianditu.gov.cn",
                url_path="/DataServer?T=img_c&x={$x}&y={$y}&l={$z}",
                group="天地图",
                map_id=405,
                min_zoom=1,
                max_zoom=18,
                projection=PROJ_LATLON,
                image_format=FMT_JPG,
                port=80,
                use_https=False,
                serverpart_start=0,
                serverpart_end=7,
                tile_size=512,
                overlay_id_1=407,
                overlay_id_2=408,
                is_overlay=False,
            ),
        ]

        blob = encode_ovmap(sources)
        self.assertEqual(blob[:4], OVMAP_MAGIC)
        file_size = struct.unpack_from("<I", blob, 4)[0]
        self.assertEqual(file_size, len(blob))

        decoded = decode_ovmap(blob, origin="unit-test")
        self.assertEqual(len(decoded), len(sources))
        for orig, dec in zip(sources, decoded):
            self.assertEqual(dec.map_id, orig.map_id)
            self.assertEqual(dec.name, orig.name)
            self.assertEqual(dec.host, orig.host)
            self.assertEqual(dec.url_path, orig.url_path)
            self.assertEqual(dec.group, orig.group)
            self.assertEqual(dec.min_zoom, orig.min_zoom)
            self.assertEqual(dec.max_zoom, orig.max_zoom)
            self.assertEqual(dec.projection, orig.projection)
            self.assertEqual(dec.image_format, orig.image_format)
            self.assertEqual(dec.port, orig.port)
            self.assertEqual(dec.use_https, orig.use_https)
            self.assertEqual(dec.serverparts, orig.serverparts)
            self.assertEqual(dec.tile_size, orig.tile_size)
            self.assertEqual(dec.overlay_id_1, orig.overlay_id_1)
            self.assertEqual(dec.overlay_id_2, orig.overlay_id_2)

    def test_file_write_and_read(self) -> None:
        src = MapSource(
            name="Esri World Imagery",
            host="server.arcgisonline.com",
            url_path="/ArcGIS/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}",
            group="高清卫星",
            map_id=461,
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.ovmap"
            written = write_ovmap_file(path, [src])
            self.assertEqual(written, path.stat().st_size)
            out = read_ovmap_file(path)
            self.assertEqual(len(out), 1)
            self.assertEqual(out[0].name, "Esri World Imagery")

    def test_rejects_corrupted_header_and_zlib(self) -> None:
        with self.assertRaises(OvmapFormatError):
            decode_ovmap(b"BAD")
        with self.assertRaises(OvmapFormatError):
            decode_ovmap(b"XXXX" + b"\x00" * 30)
        with self.assertRaises(OvmapFormatError):
            decode_ovmap(b"OviO" + struct.pack("<5I", 30, 10, 104, 100, 0) + b"not-zlib")

    def test_serverpart_parsing_and_bounds(self) -> None:
        self.assertEqual(parse_serverpart_range("0-3"), (0, 3))
        self.assertEqual(parse_serverpart_range("a-d"), (ord("a"), ord("d")))
        self.assertEqual(parse_serverpart_range(["1", "2", "3", "4"]), (1, 4))
        self.assertEqual(parse_serverpart_range(""), (0, 0))
        # Pathological serverpart range must be safely clamped to avoid unbounded allocation
        bad = MapSource(name="bad", host="x.com", url_path="/{$z}/{$x}/{$y}.png", serverpart_start=0, serverpart_end=999999)
        self.assertEqual(bad.serverparts, [])


if __name__ == "__main__":
    unittest.main()
