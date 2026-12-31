import json
import unittest
from base64 import b64decode
from pathlib import Path

from ovital_sources.mapbox import mapbox_records
from ovital_sources.qr_codec import decode_ovobj_qr, ovital_b64encode

ROOT = Path(__file__).resolve().parents[1]


class MapboxTests(unittest.TestCase):
    def setUp(self):
        rows = json.loads((ROOT / "data/keyed_templates.json").read_text(encoding="utf8"))
        self.rows = [r for r in rows if r["provider"] == "Mapbox"]

    def test_public_templates(self):
        records = mapbox_records(self.rows, [])
        self.assertEqual(len(records), 10)
        self.assertEqual(len({r["url_path"] for r in self.rows}), 10)
        for row, record in zip(self.rows, records):
            self.assertTrue(row["url_path"].endswith("?access_token=YOUR_MAPBOX_TOKEN"))
            self.assertIn(row["url_path"].encode(), b64decode(record["record"]))
            if row["tile_size"] == 512:
                self.assertIsNone(record["qr"])
                self.assertIn("@2x.jpg90", row["url_path"])
            else:
                src = decode_ovobj_qr(record["qr"] + "&ul=" + ovital_b64encode(row["url_path"]))
                self.assertEqual(src.map_id, row["map_id"])
                self.assertEqual(src.host, "api.mapbox.com")
                self.assertEqual(src.url_path, row["url_path"])
                self.assertEqual(src.max_zoom, 22)

    def test_refuse_wrong_host_or_conflicting_id(self):
        row = self.rows[0]
        self.assertEqual(mapbox_records([dict(row, host="example.com")], []), [])
        self.assertEqual(mapbox_records([row], [row]), [])
        self.assertEqual(mapbox_records([dict(row, url_path="/bad")], []), [])
