import io
import unittest
from datetime import date
from unittest.mock import patch

from ovital_sources import admission as a
from ovital_sources.models import MapSource
from ovital_sources.deduplicator import assign_map_ids
from ovital_sources.health_tracker import is_hard_failure


def source(**kwargs):
    return MapSource(**dict(dict(name="demo", host="maps.example.org", alive=True,
                                 url_path="/{\u0024z}/{\u0024x}/{\u0024y}.png", max_zoom=15), **kwargs))


def sample(color=2, alpha=255):
    from PIL import Image
    im = Image.new("RGBA", (256, 256), (color, 35, 45, alpha))
    im.putpixel((8, 8), (200, 60, 90, alpha))
    f = io.BytesIO()
    im.save(f, "PNG")
    return f.getvalue()


class AdmissionTests(unittest.TestCase):
    def test_stable_ids(self):
        reg = {"ids": {}}
        s = source()
        assign_map_ids([s], registry=reg)
        self.assertEqual(reg["ids"][a.identity(s)], s.map_id)
        self.assertEqual(a.classify(s, {}, {}, {}), "首次发现")
        self.assertEqual(a.classify(s, {}, {}, reg["ids"]), "恢复候选")
        changed = source(max_zoom=16)
        self.assertEqual(a.classify(changed, {a.identity(s):s}, {}, {}), "路径或配置变更")

    def test_guard(self):
        old = [source(map_id=i) for i in range(200, 210)]
        a.guard_retention(old, old[:8])
        with self.assertRaises(ValueError):
            a.guard_retention(old, old[:7] + [source(map_id=i) for i in range(300, 310)])

    def test_dates_and_projection(self):
        self.assertTrue(a.grid_issue(source(url_path="/epsg3413/xyz")))
        self.assertTrue(a.grid_issue(source(host="webst01.is.autonavi.com")))
        self.assertEqual(a.freshness(source(name="2020-02-30"), date.today()), "无效日期")
        self.assertEqual(a.freshness(source(name="2030-12-25"), date(2026, 3, 1)), "日期在未来")

    def test_unsafe_and_keyed(self):
        for s in [source(host="127.0.0.1"), source(requires_key=True)]:
            self.assertIsNone(a.fetch(s, 1, 1, 1, 1)[0])

    def test_duplicate_and_exclusion(self):
        s, t = source(), source(url_path="/b")
        def replay(*args):
            return dict(accepted=True, reasons=[], samples=[dict(x=i,y=2,z=5,pixels=str(i)) for i in (1,2)])
        rows = a.assess([s,t], [], {}, {}, {}, 1, checker=replay)
        self.assertFalse(s.alive or t.alive)
        self.assertTrue(is_hard_failure(s.probe_error))
        self.assertEqual(rows[0]["status"], "待验证")
        self.assertEqual(rows[1]["duplicates"], [rows[0]["key"]])

    def test_quarantine(self):
        s = source()
        def invalid(*args):
            return dict(accepted=False, reasons=["图片损坏或不支持"], samples=[])
        rows = a.assess([s], [], {}, {}, {}, 1, checker=invalid)
        self.assertFalse(s.alive)
        result = a.report([s], rows, [], dict(trend=[{}]*30))
        self.assertEqual(len(result["trend"]), 30)
        self.assertEqual(result["counts"], {"隔离":1})
        self.assertNotIn(s.host, str(result))

    def test_recovery(self):
        s = source(map_id=222)
        def ok(*args):
            return dict(accepted=True, reasons=[], samples=[])
        rows = a.assess([s], [], {a.identity(s):{"ok":1}}, {}, {}, 1, checker=ok)
        r = a.report([s], rows, [s], {})
        self.assertEqual(r["rows"][0]["kind"], "恢复上线")
        self.assertEqual(r["trend"][0]["passed"], 1)

    def test_decode(self):
        self.assertIn("损坏", a.decode(b"broken",source())[1])
        self.assertEqual(a.decode(sample(alpha=0),source(is_overlay=True))[1], "全透明")
        self.assertEqual(a.decode(sample(),source(is_overlay=True))[1], "叠加层不透明")
        self.assertFalse(a.decode(sample(alpha=120),source(is_overlay=True))[1])
        self.assertTrue(a.decode(sample(),source(tile_size=512))[1])

    def test_repeated_placeholder(self):
        r = a.check(source(),reader=lambda *args:(sample(),""))
        self.assertFalse(r["accepted"])
        self.assertIn("跨瓦片内容重复",r["reasons"])

    def test_retry_and_throttle(self):
        seq = iter([(None,"超时")] + [(sample(i),"") for i in range(5)])
        r = a.check(source(),reader=lambda *args:next(seq))
        self.assertTrue(r["accepted"])
        self.assertEqual(r["samples"][0]["retry"], "超时")
        self.assertEqual(r["highest"], 15)
        r = a.check(source(),reader=lambda *args:(None,"限流"))
        self.assertEqual(len(r["samples"]),1)
