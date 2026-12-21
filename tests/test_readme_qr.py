import re
import unittest
from pathlib import Path

from ovital_sources.readme_qr import ROWS, _image, gallery


def entry(mid, overlay=False, dependency=0, grid=1):
    return (dict(name="Test", projection_code=grid, is_overlay=overlay,
                 overlay_id_1=dependency), f"{mid}.png")


class ReadmeQRTests(unittest.TestCase):
    def test_order_and_single(self):
        images = {800: entry(800, dependency=801), 801: entry(801, True), 201: entry(201)}
        page = "\n".join(gallery(images))
        self.assertEqual(page.count("<img "), 3)
        self.assertLess(page.index("801.png"), page.index("800.png"))
        self.assertIn("单层", page)
        self.assertIn("| 801 | 800 |", page)

    def test_missing_or_incompatible_overlay(self):
        for overlays in ({}, {801: entry(801, True, grid=0)}, {801: entry(801)}):
            page = "\n".join(gallery({800: entry(800, dependency=801), **overlays}))
            self.assertNotIn("800.png", page)
        self.assertNotIn("800.png", "\n".join(gallery({800: entry(800)})))

    def test_shared_annotation(self):
        images = {803: entry(803, True, grid=0), 802: entry(802, False, 803, 0),
                  804: entry(804, False, 803, 0)}
        page = "\n".join(gallery(images))
        self.assertEqual(page.count('src="803.png"'), 1)
        self.assertIn("| 803 | 802 |", page)
        self.assertIn("| 803 | 804 |", page)

    def test_all_slots_display_at_same_size(self):
        images = {}
        for _, grid, entries in ROWS:
            overlay = entries[0][0]
            for mid, _ in entries:
                dep = 0 if mid in (overlay, 201, 812, 822) else overlay
                images[mid] = entry(mid, mid == overlay, dep, int(grid == "GCJ-02"))
        page = "\n".join(gallery(images))
        self.assertEqual(re.findall(r'<img [^>]*width="(\d+)"', page), ["224"] * 12)
        for mid in images:
            self.assertEqual(page.count(f'src="{mid}.png"'), 1)
            self.assertIn(f']({mid}.png)', page)
        self.assertEqual(page.count("🟢 第一步"), 4)
        self.assertEqual(page.count("🔵 第二步"), 5)
        self.assertEqual(page.count("🟣 单层导入"), 3)

    def test_png_dimensions_do_not_change_display_size(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for size in (488, 520, 552):
                png = Path(f"{size}.png")
                (root / png).write_bytes(b"\x89PNG\r\n\x1a\n" + bytes(8) + size.to_bytes(4, "big") * 2)
                layer = entry(201)[0]
                output = gallery({201: _image(root, layer, png)})
                self.assertIn('width="224"', "\n".join(output))
