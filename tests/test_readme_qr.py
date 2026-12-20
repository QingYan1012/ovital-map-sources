import unittest

from ovital_sources.readme_qr import gallery


def entry(mid, overlay=False, dependency=0, grid=1):
    return (dict(name="Test", projection_code=grid, is_overlay=overlay,
                 overlay_id_1=dependency), f"{mid}.png", 195)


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
