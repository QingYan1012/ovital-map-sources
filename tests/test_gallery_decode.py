"""Validate actual published QR pixels, including payloads and overlay bindings."""
import io
import json
from pathlib import Path
import unittest

from ovital_sources.composites import gallery_encoding
from ovital_sources.qr_codec import decode_ovobj_qr, render_qr_png
from ovital_sources.readme_qr import DISPLAY_SIZE, ROWS

try:
    import cv2
    import numpy as np
    from PIL import Image
except ImportError:
    cv2 = None

ROOT = Path(__file__).resolve().parents[1]


class GalleryDecodeTests(unittest.TestCase):
    @unittest.skipUnless(cv2, "Install opencv-python-headless and Pillow for QR checks")
    def test_gallery_decodes_at_display_sizes(self):
        dist = ROOT / "dist"
        payloads = {}
        for name in ("subscription", "google-road-overlay"):
            feed = json.loads((dist / (name + ".json")).read_text(encoding="utf8"))
            for row in feed["sources"]:
                if name != "subscription" or row["map_id"] == 201:
                    payloads[row["map_id"]] = row["ovobj_qr"]
        for _, _, entries in ROWS:
            for mid, _ in entries:
                folder = "common" if mid == 201 else "google-road-overlay"
                path = dist / "qr" / folder / f"{mid}.png"
                if mid not in payloads and not path.exists():
                    continue
                with self.subTest(mid=mid):
                    expected = payloads[mid]
                    mask, border = gallery_encoding(mid)
                    png = render_qr_png(expected, mask=mask, border=border)
                    with Image.open(path) as img:
                        pixels = np.asarray(img.convert("L"))
                    with Image.open(io.BytesIO(png)) as generated:
                        self.assertTrue(np.array_equal(pixels, np.asarray(generated.convert("L"))))
                    for size in (None, DISPLAY_SIZE, 2 * DISPLAY_SIZE):
                        with self.subTest(size=size or "native"):
                            raster = pixels if not size else cv2.resize(
                                pixels, (size, size), interpolation=cv2.INTER_AREA)
                            actual, _, _ = cv2.QRCodeDetector().detectAndDecode(raster)
                            self.assertEqual(actual, expected)
                            self.assertEqual(decode_ovobj_qr(actual).map_id, mid)
