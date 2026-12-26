import unittest
from copy import deepcopy
from unittest.mock import patch
from urllib.error import HTTPError

from ovital_sources import admission, prober
from ovital_sources.health_tracker import partition_probe_targets, reconcile_health
from ovital_sources.models import MapSource
from ovital_sources.review_profiles import ALPINE_POINTS, alpine_layer


class AlpineTests(unittest.TestCase):
    def setUp(self):
        self.layers = [
            MapSource(name="Alps", host="imagico.de", max_zoom=13,
                      url_path="/map/osmim_tiles.php?layer=" + key + "&z={$z}&x={$x}&y={$y!}")
            for key in ALPINE_POINTS
        ]
        self.ledger = {admission.identity(s): dict(ok=5, streak_ok=5, last_ok="2026-12-25T00:00:00Z")
                       for s in self.layers}

    def cycle(self, errors, now="2026-12-25T01:00:00Z", previous=None):
        sources = deepcopy(self.layers)
        for s, err in zip(sources, errors, strict=True):
            s.alive = not err
            s.probe_error = err
        return reconcile_health(sources, self.ledger, now,
                                previous=self.layers if previous is None else previous)

    def test_targets_and_inverted_y(self):
        for s, (x, y) in zip(self.layers, [(1096, 1328), (1076, 1324), (1064, 1320)], strict=True):
            coords = admission.targets(s)
            self.assertEqual(len(coords), 5)
            self.assertTrue(prober.render_tile_url(s, *coords[0]).endswith(f"&z=11&x={x}&y={y}"))
            self.assertEqual(len({p[:2] for p in prober.choose_probe_targets(s)}), 3)

    def test_exact_endpoint_only(self):
        for field, value in (("host", "fake.imagico.de"), ("port", 444), ("projection", 1),
                             ("url_path", self.layers[0].url_path + "&changed=1")):
            s = deepcopy(self.layers[0])
            setattr(s, field, value)
            self.assertIsNone(alpine_layer(s))

    def test_bounded_shared_failure_and_retry(self):
        for expected in [3, 3, 3, 0]:
            live, dead, stats = self.cycle(["http_415"] * 3)
            self.assertEqual(stats["grace_preserved"], expected)
            self.assertEqual(len(live), expected)
        self.assertEqual(len(partition_probe_targets(dead, self.ledger)[0]), 3)
        self.assertFalse(self.cycle(["http_415"] * 3, previous=[])[0])
        self.assertEqual(len(self.cycle([""] * 3, previous=[])[0]), 3)
        for rec in self.ledger.values():
            self.assertEqual(rec["streak_fail"], 0)
            self.assertFalse(rec["grace"])
            self.assertEqual(rec["ok"], 6)

    def test_expiry_and_missing_history(self):
        del self.ledger[admission.identity(self.layers[0])]["last_ok"]
        self.assertEqual(len(self.cycle(["timeout"] * 3)[0]), 2)
        self.assertFalse(self.cycle(["timeout"] * 3, "2026-12-26T12:00:00Z")[0])

    def test_no_extension_for_individual_or_different_failures(self):
        errors = ["http_415", "http_502", ""]
        self.assertEqual(len(self.cycle(errors)[0]), 3)
        self.assertEqual(len(self.cycle(errors)[0]), 1)

    def test_changed_new_or_rejected_never_preserved(self):
        previous = deepcopy(self.layers[:2])
        previous[0].max_zoom -= 1
        self.assertFalse(self.cycle(["http_415", "http_410", "http_415"], previous=previous)[0])
        self.assertFalse(self.cycle(["admission_review", "blank_or_placeholder", "http_401"])[0])

    def test_rate_limit_stops_retries(self):
        with patch.object(prober, "_read_probe_tile", side_effect=HTTPError("url", 429, "", {}, None)) as read:
            self.assertEqual(prober.probe_source(self.layers[0]).error, "http_429")
            read.assert_called_once()
