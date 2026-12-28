import hashlib
import json
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.request import Request

from ovital_sources import admission, composites, discoverer, performance, prober
from ovital_sources.deduplicator import canonical_key
from ovital_sources.discovery_cache import DiscoveryCache
from ovital_sources.health_tracker import should_defer_probe
from ovital_sources.intake import Intake
from ovital_sources.material_diff import normalize_text


class SpeedTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.plan = performance.Plan({})
        self.url = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        self.s = discoverer.extract_sources_from_text(self.url)[0]

    def test_blob_cache_round_trip_and_changed_branch(self):
        cache = DiscoveryCache(self.root, self.plan)
        origin = "discover:github:test/project/map.js"
        blob = self.url.encode()
        sha = hashlib.sha1(b"blob %d\0" % len(blob) + blob, usedforsecurity=False).hexdigest()

        def parse(raw):
            return discoverer.extract_sources_from_text(raw.decode(), origin)

        first = cache.parse(origin, sha, lambda: blob, parse)
        first[0].alive = True
        second = cache.parse(origin, sha, lambda: self.fail("refetched"), parse)
        self.assertFalse(second[0].alive)
        self.assertEqual(self.plan.counts["file_hits"], 1)
        self.assertEqual(self.plan.counts["file_lookups"], 2)
        self.assertEqual(self.plan.counts["file_fetches"], 1)
        self.assertFalse(cache.parse(origin, "new", lambda: b"", parse))

    def test_cache_does_not_hide_errors_or_secrets(self):
        cache = DiscoveryCache(self.root, self.plan)
        with self.assertRaises(ValueError):
            cache.parse("x", "abc", lambda: b"", lambda b: int("bad"))
        self.assertFalse(cache.path.exists())

    def test_shared_request_and_headers(self):
        def read(*args):
            time.sleep(.02)
            return 200, b"tile", 4

        def request(i):
            return self.plan.read(self.s, Request(self.url), 7, None)

        with patch.object(prober, "_read_probe_tile", side_effect=read) as mock:
            with ThreadPoolExecutor(8) as pool:
                self.assertEqual(len(list(pool.map(request, range(8)))), 8)
            self.assertEqual(mock.call_count, 1)
            self.plan.read(self.s, Request(self.url, headers={"Referer": "other"}), 7, None)
            self.assertEqual(mock.call_count, 2)
        self.assertEqual(self.plan.counts["tile_lookups"], 9)
        self.assertEqual(self.plan.counts["tile_hits"], 7)
        self.assertEqual(self.plan.counts["tile_fetches"], 2)

    def test_timeout_retry_and_no_failed_cache(self):
        self.plan.ledger[canonical_key(self.s)] = {"avg_ms": 120}
        with patch.object(prober, "_read_probe_tile",
                          side_effect=[TimeoutError(), TimeoutError(), (200, b"a", 1)]) as mock:
            with self.assertRaises(TimeoutError):
                self.plan.read(self.s, Request(self.url), 7, None)
            self.plan.read(self.s, Request(self.url), 7, None)
            self.assertEqual([c.args[1] for c in mock.call_args_list], [3, 7, 3])

    def test_main_and_mirrors_share_worker_limit(self):
        plan = performance.Plan({}, workers=1)
        counts = []

        def check(*args, **kwargs):
            time.sleep(.005)
            counts.append(plan.active)

        with patch.object(prober, "probe_source", side_effect=check):
            with ThreadPoolExecutor(4) as pool:
                jobs = [pool.submit(fn, self.s, 7) for fn in [plan.mirror, plan.probe]*3]
                for job in jobs:
                    job.result()
        self.assertEqual(counts, [1]*6)
        self.assertEqual(plan.active, 0)

    def test_host_caps_and_fairness(self):
        other = discoverer.extract_sources_from_text(self.url.replace("tile.", "tiles."))[0]
        with ThreadPoolExecutor(2) as pool:
            order = []
            def submit(pool, src):
                order.append(src)
                return pool.submit(lambda: True)
            list(performance.scheduled(pool, [self.s, self.s, other], submit, 2, lambda host: 1))
            self.assertEqual(order, [self.s, other, self.s])
        self.plan.ledger[canonical_key(self.s)] = {"streak_fail": 2}
        self.assertEqual(self.plan.prepare([self.s, other], 4), 4)
        self.assertEqual(self.plan.limits[self.s.host], 1)

    def test_quick_only_reuses_recent_stable(self):
        now = datetime.now(timezone.utc)
        s = self.s
        s.map_id = 123
        path = self.root / "sub.json"
        path.write_text(json.dumps(dict(sources=[dict(map_id=123, health=dict(
            alive=True, verified_at=now.isoformat()))])))
        args = ([s], [s], {canonical_key(s): {"streak_ok": 5}}, path)
        self.assertEqual(performance.reuse_recent(*args, now)[1], [s])
        self.assertFalse(performance.reuse_recent(*args, now+timedelta(hours=6))[1])
        pending = {admission.fingerprint(s): dict(status="存量待复核")}
        self.assertFalse(performance.reuse_recent(*args, now, pending)[1])
        s.is_satellite = True
        self.assertFalse(performance.reuse_recent(*args, now)[1])

    def test_chronic_retry(self):
        now = datetime(2026, 1, 2, 12, tzinfo=timezone.utc)
        rec = dict(streak_fail=3, last_seen="2026-01-01T00:00:00Z", last_error="timeout")
        self.assertFalse(should_defer_probe(rec, now=now))
        rec["streak_fail"] += 1
        self.assertTrue(should_defer_probe(rec, now=now))
        self.assertFalse(should_defer_probe(rec, now=now+timedelta(days=8)))

    def test_composite_order_and_stop(self):
        path = Path(__file__).resolve().parents[1] / "data/google_overlay_spec.json"
        def probe(s, timeout):
            return prober.ProbeResult(True)
        spec, live, rows = composites.resolve_composite_pack(path, probe)
        self.assertEqual([r["map_id"] for r in rows], [s["map_id"] for s in spec["slots"]])
        self.assertEqual(len(live), len(rows))
        self.assertTrue(all(sum(bool(a["alive"]) for a in r["attempts"]) == 1 for r in rows))

    def test_template_and_wms(self):
        self.assertTrue(discoverer.extract_sources_from_text(self.url.replace("{", "$"+"{")))
        audit = Intake()
        rows = audit.run("test", discoverer.extract_sources_from_text, self.url+"?service=WMS&bbox={bbox}")
        self.assertFalse(rows)
        self.assertEqual(audit.errors["test"]["wms_requires_bbox"], 1)

    def test_report_round_trip(self):
        path = self.root / "performance.json"
        path.write_text(json.dumps([{}] * 30))
        changes = dict(generated_at="2026-01-01T00:00:00Z", added_count=0, removed_count=0)
        with patch("builtins.print"):
            performance.record(path, self.plan, "quick", {"feeds": {}}, changes, 0)
        rows = json.loads(path.read_text())
        self.assertEqual(len(rows), 30)
        self.assertIn("快速", performance.panel(rows[-1:]))
        self.assertEqual(normalize_text("a<!--perf-->1<!--/perf-->"), "a")

    def test_cache_report_denominators_and_legacy_rows(self):
        file = self.root / "perf.json"
        self.plan.counts.update(tile_lookups=10, tile_hits=4, tile_fetches=6, retries=2)
        changes = dict(generated_at="2026-12-28T00:00:00Z", added_count=0, removed_count=0)
        with patch("builtins.print"):
            history = performance.record(file, self.plan, "full", {"feeds": {}}, changes, 0)
        row = history[-1]
        self.assertIsNone(row["file_hit_rate"])
        self.assertEqual(row["tile_hit_rate"], 40)
        self.assertEqual(row["tile_fetches"], 8)
        self.assertIn("4/10", performance.panel(history))
        del row["tile_lookups"]
        self.assertNotIn("4/10", performance.panel(history))

    def test_history_and_new_are_disjoint(self):
        audit = Intake()
        rows = [discoverer.extract_sources_from_text(self.url.replace("tile.", name+"."))[0]
                for name in ("prior", "first", "deferred", "recovery")]
        audit.groups["previous_live_pool"] = [rows[0]]
        audit.groups["other"] = rows[1:]
        feed = audit.results(rows, {id(rows[2]): "deferred"},
                             {admission.identity(rows[3])})["feeds"]["other"]
        self.assertEqual((feed["new"], feed["historical"], feed["deferred"]), (1, 2, 1))

    def test_search_rotation_keeps_budget(self):
        queries = ["specific" + str(i) for i in range(24)]
        a = discoverer.search_window(queries, 0, 24)
        b = discoverer.search_window(queries, 1, 24)
        self.assertNotEqual(a, b)
        self.assertIn("ovmap", a)
        self.assertEqual(len(set(a)), 10)
        self.assertEqual(len(discoverer.search_window(queries, 0, 6)), 4)
        self.assertFalse(discoverer.search_window([], 1, 24))

    def test_public_topics_and_private_exclusion(self):
        items = [dict(full_name="one/urls", topics=["xyz"]), dict(full_name="one/tiles", private=True)]
        with patch.object(discoverer, "_http_get", return_value=json.dumps(dict(items=items)).encode()):
            found = discoverer.search_github_candidate_repos(["xyz"], set())
        self.assertEqual([r["full_name"] for r in found], ["one/urls"])

    def test_host_dispatch_multiple_limits(self):
        sources = [discoverer.extract_sources_from_text(self.url.replace("tile.", host+"."))[0]
                   for host in ("sample", "test", "third") for i in range(11)]
        with ThreadPoolExecutor(5) as pool:
            out = list(performance.scheduled(pool, sources, lambda p, s: p.submit(id, s),
                                             5, lambda h: 1 if h.startswith("test.") else 3))
        self.assertCountEqual([id(s) for s in sources], [result for _, result in out])
        self.assertTrue(all(id(s) == result for s, result in out))

    def test_host_backoff_respects_rate_limit(self):
        self.plan.ledger[canonical_key(self.s)] = dict(last_error="http_429")
        self.plan.prepare([self.s], 80)
        self.assertEqual(self.plan.limit(self.s.host), 1)
