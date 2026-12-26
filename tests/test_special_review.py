import json
import tempfile
import unittest
from pathlib import Path

from ovital_sources import admission, review_profiles as profiles, special_review
from ovital_sources.models import MapSource


def source(host="example.org", path="/xyz", **kw):
    return MapSource(name="test", host=host, url_path=path, map_id=400, **kw)


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        ctx = tempfile.TemporaryDirectory()
        self.addCleanup(ctx.cleanup)
        self.root = Path(ctx.name)
        (self.root / "data").mkdir()
        (self.root / "dist").mkdir()
        self.s = source()
        self.record = dict(id=400, key=admission.fingerprint(self.s), name="name",
                           checked="2026-12-26", status="通过", note="original")
        self.archive = self.root / "data/review-15.json"
        self.archive.write_text(json.dumps(dict(rows=[self.record])), encoding="utf8")

    def attach(self, sources, report):
        special_review.attach(self.root, report, sources, self.root / "dist")
        return report["special"][0]

    def test_two_builds(self):
        for state in ("通过", "存量待复核"):
            report = dict(admission=dict(mode="live", rows=[dict(id=400, status=state)]))
            item = self.attach({400:self.s}, report)
            self.assertTrue(item["linked"])
            self.assertEqual(item["status"], "通过")
            self.assertEqual(item["current"], state)
            self.assertEqual((self.root / "dist/review-15.json").read_bytes(), self.archive.read_bytes())

    def test_stale_or_removed(self):
        self.assertFalse(self.attach({}, {})["linked"])
        item = self.attach({400:source(path="/new")}, {})
        self.assertEqual(item["current"], "配置已变更")
        self.assertFalse(item["linked"])

    def test_offline_is_not_a_live_pass(self):
        self.assertEqual(self.attach({400:self.s}, {})["current"], "本轮未复核")


class CompatibilityTests(unittest.TestCase):
    def test_native(self):
        for host, path, z, size in [
            ("gibs.earthdata.nasa.gov","/wmts/epsg3413/best/a/default/500m/{$z}/{$y}/{$x}.jpeg",1,512),
            ("server.arcgisonline.com","/ArcGIS/rest/services/Polar/Antarctic_Imagery/MapServer/tile/{$z}/{$y}/{$x}",4,256)
        ]:
            s = source(host,path)
            r = {}
            profiles.describe(s,r)
            self.assertIsNone(r["preview"])
            self.assertEqual(r["native"]["size"], size)
            self.assertEqual(len(set(r["native"]["urls"])),4)
            self.assertEqual({t[2] for t in admission.targets(s)}, {z})
            self.assertTrue(admission.grid_issue(s))

    def test_heat_limit(self):
        r = {}
        profiles.describe(source(profiles.HEAT, "/tiles/all/hot/a"),r,dict(highest=14))
        self.assertEqual(r["preview_limit"],11)

    def test_repeated(self):
        s = source("a.basemaps.cartocdn.com","/dark_all/a")
        r = dict(preview="https://example.org")
        profiles.describe(s,r,dict(status="存量待复核",reasons=["跨瓦片内容重复"]))
        self.assertTrue(r["repeated"])
        self.assertIsNone(r["preview"])
        clean = {}
        profiles.describe(s,clean,dict(status="通过",reasons=[]))
        self.assertNotIn("repeated",clean)

    def test_archive(self):
        r = {}
        profiles.describe(source(profiles.WAYBACK),r,dict(reasons=["历史版本回退 22 → 14"]))
        self.assertTrue(r["strict_archive"])
