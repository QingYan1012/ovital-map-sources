"""Unit tests for native OvitalMap `ovobj?t=37` QR codec and pure-Python PNG QR renderer."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ovital_sources.models import FMT_JPG, FMT_PNG, PROJ_WEBMERCATOR_CHINA, PROJ_WEBMERCATOR_GLOBAL, MapSource
from ovital_sources.qr_codec import (
    decode_ovobj_qr,
    encode_ovobj_qr,
    make_qr_matrix,
    ovital_b64decode,
    ovital_b64encode,
    render_qr_png,
    write_ovobj_qr_png,
)


class TestQrCodec(unittest.TestCase):
    def test_exact_match_real_ovital_qr_payloads(self) -> None:
        # Real payloads decoded directly from official OvitalMap PC QR exports
        real_cases = [
            "ovobj?t=37&id=461&na=QXJjZ2lzX1dvcmxkX0ltYWdlcnk&po=0&ml=17&mt=1&mf=3&oy=1&df=408,16777215,408,16777215&hn=c2VydmljZXMuYXJjZ2lzb25saW5lLmNvbQ&ul=L0FyY0dJUy9yZXN0L3NlcnZpY2VzL1dvcmxkX0ltYWdlcnkvTWFwU2VydmVyL3RpbGUveyR6fS97JHl9L3skeH0",
            "ovobj?t=37&id=534&na=6auY5b635Y2r5pif5Zu_&po=0&pn=1&mt=1&mf=3&hs=1&he=4&hn=d2Vic3QweyRzZXJ2ZXJwYXJ0fS5pcy5hdXRvbmF2aS5jb20&ul=L2FwcG1hcHRpbGU-eD17JHh9Jnk9eyR5fSZ6PXsken0mc3R5bGU9Ng",
            "ovobj?t=37&id=238&na=T3BlblRPUE-nrYnpq5jnur-lm74&po=1&ml=19&mt=1&pt=443&hs=97&he=99&hn=eyRzZXJ2ZXJwYXJ0fS50aWxlLm9wZW50b3BvbWFwLm9yZw&ul=L3sken0veyR4fS97JHl9LnBuZw",
            "ovobj?t=37&id=204&na=6IW_6K6v5Y2r5pif5Zyw5Zu_&po=0&pn=1&mt=1&mf=3&he=3&oy=1&df=205,16777215,205,16777215&hn=cHskc2VydmVycGFydH0ubWFwLmd0aW1nLmNvbQ&ul=L3NhdGVUaWxlcy97JHp9L3skeC8xNn0veyR5LzE2fS97JHh9X3skeX0uanBn",
        ]
        for payload in real_cases:
            src = decode_ovobj_qr(payload)
            reencoded = encode_ovobj_qr(src)
            self.assertEqual(reencoded, payload)

    def test_google_road_overlay_qr_roundtrip(self) -> None:
        base = MapSource(
            name="谷歌卫星+高德路网（GCJ-02 国内对齐）",
            host="mt{$serverpart}.google.com",
            url_path="/vt/lyrs=s&hl=zh-CN&gl=cn&x={$x}&y={$y}&z={$z}",
            map_id=820,
            max_zoom=21,
            projection=PROJ_WEBMERCATOR_CHINA,
            image_format=FMT_JPG,
            port=443,
            use_https=True,
            serverpart_start=0,
            serverpart_end=3,
            overlay_id_1=821,
            overlay_id_2=821,
            is_satellite=True,
        )
        qr_str = encode_ovobj_qr(base)
        self.assertIn("oy=1&df=821,16777215,821,16777215", qr_str)
        self.assertIn("po=1", qr_str)
        self.assertIn("pn=1", qr_str)
        self.assertIn("pt=443", qr_str)
        dec = decode_ovobj_qr(qr_str)
        self.assertEqual(dec.map_id, 820)
        self.assertEqual(dec.overlay_id_1, 821)
        self.assertEqual(dec.overlay_id_2, 821)
        self.assertEqual(dec.projection, PROJ_WEBMERCATOR_CHINA)
        self.assertEqual(dec.url_path, base.url_path)

        overlay = MapSource(
            name="高德透明路网注记（GCJ-02·叠加层）",
            host="webst0{$serverpart}.is.autonavi.com",
            url_path="/appmaptile?style=8&x={$x}&y={$y}&z={$z}",
            map_id=821,
            max_zoom=18,
            projection=PROJ_WEBMERCATOR_CHINA,
            image_format=FMT_PNG,
            port=443,
            use_https=True,
            serverpart_start=1,
            serverpart_end=4,
            is_overlay=True,
        )
        ov_qr = encode_ovobj_qr(overlay)
        self.assertNotIn("mt=1", ov_qr)
        self.assertNotIn("mf=3", ov_qr)
        dec_ov = decode_ovobj_qr(ov_qr)
        self.assertTrue(dec_ov.is_overlay)
        self.assertEqual(dec_ov.image_format, FMT_PNG)
        self.assertEqual(dec_ov.serverparts, ["1", "2", "3", "4"])

    def test_pure_python_qr_png_rendering(self) -> None:
        mat = make_qr_matrix("ovobj?t=37&id=810&na=dGVzdA&po=1&pt=443&hn=bXQwLmdvb2dsZS5jb20&ul=Lw")
        self.assertEqual(len(mat), len(mat[0]))
        self.assertGreaterEqual(len(mat), 21)

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "810.png"
            src = MapSource(
                name="Test",
                host="mt0.google.com",
                url_path="/vt/lyrs=s&x={$x}&y={$y}&z={$z}",
                map_id=810,
                projection=PROJ_WEBMERCATOR_GLOBAL,
            )
            payload = write_ovobj_qr_png(p, src)
            self.assertTrue(payload.startswith("ovobj?t=37&"))
            blob = p.read_bytes()
            self.assertTrue(blob.startswith(b"\x89PNG\r\n\x1a\n"))
            self.assertGreater(len(blob), 200)


if __name__ == "__main__":
    unittest.main()
