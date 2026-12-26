from copy import deepcopy
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image

from ovital_sources import admission, endpoint_review as review, prober
from ovital_sources.health_tracker import reconcile_health
from ovital_sources.models import MapSource


def picture(i):
    im = Image.new("RGB", (256, 256), (10, 10, 10))
    im.paste((100+i, 42, 25), (20, 20, 200, 200))
    buf = BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


class EndpointTests(unittest.TestCase):
    def setUp(self):
        self.un = MapSource(name="UN.ClearMap", map_id=294, host="geoservices.un.org",
                            url_path="/arcgis/rest/services/ClearMap_WebTopo/MapServer/tile/{$z}/{$y}/{$x}")
        self.alps = MapSource(name="Eastern Alps", map_id=223, host="imagico.de", max_zoom=13,
                              url_path="/map/osmim_tiles.php?layer=S2B_R022_N47_20191026T101029&z={$z}&x={$x}&y={$y!}")
        self.prior = [deepcopy(self.un)]
        self.ledger = {admission.identity(self.un): dict(ok=34, streak_ok=34,
                                                        last_ok="2026-12-26T04:25:41Z")}

    def run_probe(self, s, responses):
        replies = iter(responses)

        def read(req, timeout, context, *, metadata):
            status, body = next(replies)
            metadata["type"] = "image/jpeg"
            return status, body, len(body)

        with patch.object(prober, "_read_probe_tile", side_effect=read) as mock:
            prober.probe_all([s])
        return mock

    def reconcile(self, prior=None, now="2026-12-26T05:30:43Z"):
        return reconcile_health([self.un], self.ledger, now, previous=self.prior if prior is None else prior)

    def test_415_retry_once_then_reuse_decoded_evidence(self):
        calls = self.run_probe(self.alps, [(415, b"")] + [(200, picture(i)) for i in range(5)])
        requests = [c.args[0] for c in calls.call_args_list]
        self.assertEqual(len(requests), 6)
        self.assertEqual(requests[0].full_url, requests[1].full_url)
        self.assertEqual(requests[0].get_header("Accept"), review.NORMAL)
        self.assertTrue(all(r.get_header("Accept") == review.RASTER for r in requests[1:]))
        self.assertTrue(self.alps.alive)
        self.assertEqual(self.alps.detected_mime, "image/png")
        rows = admission.assess([self.alps], [], {}, {}, {}, 5, checker=lambda *_: self.fail())
        self.assertTrue(rows[0]["accepted"])
        self.assertEqual(len(rows[0]["samples"]), 5)

    def test_415_bounded(self):
        calls = self.run_probe(self.alps, [(415, b"")] * 3)
        self.assertEqual(calls.call_count, 3)
        self.assertFalse(self.alps.alive)
        self.assertEqual(self.alps.probe_error, "http_415")

    def test_no_grace_for_auth_or_explicit_denial(self):
        for code in (498, 499, 401, 403):
            body = json.dumps({"error": {"code": code, "message": "do-not-store"}}).encode()
            self.run_probe(self.un, [(200, body)])
            self.assertEqual(self.un.probe_error, "requires_api_key")
            self.assertNotIn("do-not-store", str(self.un.endpoint_check))
            self.assertFalse(self.reconcile()[0])

    def test_unknown_nonimage_grace_only_once(self):
        for expected in (1, 0):
            calls = self.run_probe(self.un, [(200, b"<html>gateway</html>")] * 5)
            self.assertGreaterEqual(len({c.args[0].full_url for c in calls.call_args_list}), 2)
            self.assertEqual(self.un.probe_error, review.TEMP)
            self.assertEqual(len(self.reconcile()[0]), expected)
            self.assertEqual(self.ledger[admission.identity(self.un)]["ok"], 34)

    def test_never_revive_absent_or_stale(self):
        for prior, now in [([], "2026-12-26T05:30:43Z"), (self.prior, "2026-12-27T16:25:41Z")]:
            self.setUp()
            self.run_probe(self.un, [(200, b"unavailable")] * 5)
            self.assertFalse(self.reconcile(prior, now)[0])

    def test_duplicate_or_corrupt_images_rejected(self):
        for b in [picture(0), picture(1)[:24]]:
            self.run_probe(self.un, [(200, b)] * 5)
            self.assertFalse(self.un.alive)
            self.assertFalse(self.reconcile()[0])

    def test_late_auth_overrides_images(self):
        self.run_probe(self.un, [(200, picture(i)) for i in range(3)]
                       + [(200, b'{"error":{"code":499}}')])
        self.assertFalse(self.un.alive)
        self.assertEqual(self.un.probe_error, review.AUTH)

    def test_report_history_and_privacy(self):
        self.run_probe(self.un, [(200, b'{"error":{"code":499,"message":"private-text"}}')])
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "review.json"
            for i in range(11):
                review.write_report(path, [self.un] if i else [self.alps], [], [], {})
            raw = path.read_text(encoding="utf8")
            self.assertEqual(len(json.loads(raw)["runs"]), 10)
            self.assertNotIn("private-text", raw)
            self.assertNotIn("geoservices.un.org", raw)
            self.assertIn("本轮未采集", raw)
            summary = path.with_suffix(".md").read_text(encoding="utf8")
            self.assertIn("服务码 499", summary)
            self.assertNotIn("private-text", summary)
