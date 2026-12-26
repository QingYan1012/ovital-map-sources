import io
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

from ovital_sources import nasa_latest as n
from ovital_sources.deduplicator import assign_map_ids
from ovital_sources.models import MapSource
from ovital_sources.ovmap_codec import read_ovmap_file
from ovital_sources.qr_codec import decode_ovobj_qr


NOW = datetime(2026, 1, 1, 2, tzinfo=timezone.utc)


def jpeg(value):
    img = Image.new("RGB", (256,256))
    if value:
        img.paste((value,80,40), (0,0,128,128))
    buf = io.BytesIO()
    img.save(buf, "JPEG")
    return buf.getvalue()


BLACK, A, B = jpeg(0), jpeg(40), jpeg(230)


def reader(url, timeout):
    day = url.split("/default/")[1][:10]
    if "TrueColor" in url and day == "2026-01-01":
        return 200, BLACK, day
    return 200, A if "/8/" in url else B, day


class LatestTests(unittest.TestCase):
    def test_independent_dates(self):
        report = n.scan(now=NOW, reader=reader)
        self.assertEqual([s["imagery_date"] for s in report["sources"]], ["2026-01-01","2025-12-31"])
        for s in report["sources"]:
            self.assertIn(s["imagery_date"], s["name"])
            self.assertIn(s["imagery_date"], s["ovital_url"])
            self.assertIn(s["imagery_date"], s["preview"])
            self.assertGreaterEqual(len(s["regions"]), 2)
            self.assertNotEqual(s["map_id"],s["dynamic_id"])

    def test_no_unconfirmed_dates(self):
        for result in ((200, A, ""), (200, B, "2022-01-01"), (404, b"", "")):
            row, attempts = n.select(581, NOW, reader=lambda *_:result)
            self.assertIsNone(row)
            self.assertEqual(len(attempts),7)

    def test_duplicate_pixels(self):
        row, attempts = n.select(581, NOW, reader=lambda u,t:(200,A,u.split("/default/")[1][:10]))
        self.assertIsNone(row)
        self.assertEqual(attempts[0]["checks"][1]["result"],"duplicate")

    def test_throttle(self):
        report = n.scan(now=NOW,reader=lambda *_:(429,b"",""))
        self.assertFalse(report["sources"])
        self.assertEqual(len(report["checks"]),1)
        self.assertEqual(len(report["checks"]["581"][0]["checks"]),1)

    def test_reserved_ids(self):
        s = MapSource(name="other",host="example.org",url_path="/tiles",map_id=581)
        assign_map_ids([s],start_id=581)
        self.assertEqual(s.map_id,583)

    def test_export_and_expiry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dest = root/"dist/nasa-latest"
            report = n.scan(now=NOW, reader=reader)
            n.write_outputs(root,report)
            decoded = read_ovmap_file(dest/"maps.ovmap")
            for source, row in zip(decoded,report["sources"],strict=True):
                qr = decode_ovobj_qr(row["ovobj_qr"])
                self.assertEqual(source.map_id,qr.map_id)
                self.assertEqual(source.full_ovital_url,qr.full_ovital_url)
                self.assertIn(row["imagery_date"],source.name)
            report["sources"].pop()
            n.write_outputs(root,report)
            self.assertFalse((dest/"582.png").exists())
            self.assertEqual(len(read_ovmap_file(dest/"maps.ovmap")),1)
            report["sources"].clear()
            n.write_outputs(root,report)
            self.assertFalse(list(dest.iterdir()))
            self.assertEqual(json.loads((root/"dist/nasa-latest.json").read_text("utf8"))["sources"],[])
