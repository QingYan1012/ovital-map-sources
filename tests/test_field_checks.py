import io
import json
import tempfile
import unittest
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from ovital_sources import field_checks as fc
from ovital_sources.models import MapSource
from ovital_sources.quality import score


class FieldTests(unittest.TestCase):
    def setUp(self):
        self.src = MapSource("test", "example.org", "/tile", map_id=200)
        self.now = datetime(2026, 12, 21, tzinfo=timezone.utc)
        self.row = dict(time="2026-12-20T03:00:00Z", cities=7, success=6, median_ms=50)

    def test_eligibility(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/"data").mkdir()
            checks = {"endpoints":{"200":fc.endpoint(self.src)}, "cloud":{"200":self.row},
                      "alignment":[dict(reference=215, moving=200)]}
            (root/"data/field-checks.json").write_text(json.dumps(checks))
            cloud, regions = fc.observations(root, [self.src], self.now)
            self.assertTrue(cloud[200]["active"])
            self.assertFalse(regions)
            later, _ = fc.observations(root, [self.src], self.now.replace(day=29))
            self.assertFalse(later[200]["active"])
            self.src.url_path = "/new"
            self.assertFalse(fc.observations(root, [self.src], self.now)[0])

    def test_private_observations_do_not_publish(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/"data").mkdir()
            (root/"local-quality").mkdir()
            (root/"data/field-checks.json").write_text(json.dumps(dict(
                endpoints={"200":fc.endpoint(self.src)},cloud={},alignment=[])))
            (root/"local-quality/cloud.json").write_text(json.dumps({"200":dict(self.row,cities=3)}))
            self.assertFalse(fc.observations(root,[self.src],self.now)[0])
            self.assertFalse(fc.observations(root,[self.src],self.now,local=True)[0][200]["active"])

    def test_ignored_observations(self):
        hist = dict(samples=12,ok=10)
        self.assertEqual(score(hist,None),score(hist,None,dict(self.row,active=False)))
        self.assertGreater(score(hist,None,dict(self.row,active=True)),
                           score(hist,None,dict(self.row,active=True,median_ms=1000)))

    def test_cloud_validation(self):
        def item(city,mime,ms):
            return dict(probe=dict(city=city,country="CN"),result=dict(
                headers={"content-type":mime},timings={"total":ms},statusCode=200))
        t = fc.urlsplit(fc.TARGETS[200])
        d = dict(id="1",status="finished",target=t.hostname,createdAt=self.row["time"],
                 measurementOptions=dict(protocol="HTTP",request=dict(method="GET",path=t.path,query=t.query)),
                 results=[item("A","image/png",30),item("A","image/png",10),
                          item("B","text/html",10),item("C","image/jpeg",40)])
        result = fc.summarize(d,200)
        self.assertEqual((result["cities"],result["success"],result["median_ms"],result["p95_ms"]),(3,2,35,40))
        d["target"]="other.org"
        with self.assertRaises(ValueError):
            fc.summarize(d,200)

    def test_deterministic_archive(self):
        ov = MapSource("ov","example.org","/road",map_id=331,is_overlay=True)
        buf = fc.qr_bundle([self.src,ov])
        self.assertEqual(buf,fc.qr_bundle([ov,self.src]))
        with zipfile.ZipFile(io.BytesIO(buf)) as z:
            self.assertEqual(z.namelist(),["1-overlays/331.png","2-maps/200.png"])
        self.src.name="modified"
        self.assertNotEqual(buf,fc.qr_bundle([self.src,ov]))

    def test_refresh_failure_keeps_last_result(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"local-quality/cloud.json"
            p.parent.mkdir()
            p.write_text("{}")
            with patch.object(fc,"api",side_effect=[[dict(location=dict(country="CN",city="A"))],OSError()]):
                with self.assertRaises(OSError):
                    fc.refresh(Path(folder))
            self.assertEqual(p.read_text(),"{}")
