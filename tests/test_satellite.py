from datetime import date
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ovital_sources import nasa_daily as daily, nasa_latest, satellite as sat
from ovital_sources.collector import load_curated_sources
from ovital_sources.deduplicator import deduplicate_sources, assign_map_ids
from ovital_sources.models import MapSource
from ovital_sources.ovmap_codec import decode_ovmap
from ovital_sources.portal import build_portal_html

ROOT = Path(__file__).resolve().parents[1]
DAY = date(2026, 12, 27)


def layers():
    return [s for s in load_curated_sources(ROOT / "data/curated_sources.json") if daily.matches(s)]


def verified(s, day="2026-12-27"):
    s.alive = True
    return dict(s.to_subscription_dict(), imagery={"product_date": day})


class SatelliteTests(unittest.TestCase):
    def test_all_bands_survive_registry(self):
        sources, _ = deduplicate_sources(layers())
        self.assertEqual(len(sources), 8)
        reg = json.loads((ROOT/"data/map_ids.json").read_text(encoding="utf8"))
        assign_map_ids(sources, registry=reg)
        self.assertEqual(len({s.map_id for s in sources}), 8)
        self.assertTrue({271, 272} <= {s.map_id for s in sources})
        self.assertFalse({581, 582} & {s.map_id for s in sources})
        self.assertTrue(all(daily.matches(s) for s in sources))

    def test_unverified_date_is_not_today(self):
        s = layers()[0]
        with patch.object(daily, "inspect", side_effect=lambda b: ("image", b)):
            result = daily.probe(s, 1, "2026-12-27T12:00:00Z", lambda url,t:(200,url,""))
        self.assertFalse(result.alive)
        self.assertEqual(sat.annotation(s), {})

    def test_viirs_control_url_and_date(self):
        s = layers()[0]
        def read(url, timeout):
            self.assertNotIn(".jpeg.jpeg", url)
            return 200, url, "2026-12-26"
        with patch.object(daily, "inspect", side_effect=lambda b: ("image", b)):
            result = daily.probe(s, 1, "2026-12-27T12:00:00Z", read)
        self.assertEqual(result.error, daily.WAIT)
        self.assertEqual(sat.annotation(s), {})

    def test_legacy_preserves_actual_date(self):
        s = layers()[0]
        s.url_path = s.url_path.replace("NOAA21", "SNPP")
        with patch.object(daily, "inspect", side_effect=lambda b: ("image", b)):
            result = daily.probe(s, 1, "2026-12-27T12:00:00Z", lambda url,t:(200,url,"2026-11-02"))
        self.assertTrue(result.alive)
        self.assertEqual(sat.annotation(s)["product_date"], "2026-11-02")

    def test_release_not_capture(self):
        s = MapSource("Esri Wayback 最新卫星影像 (2026-12-17)", "wayback.maptiles.arcgis.com", "/tile/1/")
        self.assertEqual(sat.annotation(s), {"release_date":"2026-12-17"})

    def test_fallback_and_expiry(self):
        a, b = layers()[0], layers()[3]
        a.map_id, b.map_id = 583, 586
        primary = verified(a)
        secondary = verified(b)
        backup = nasa_latest.layer(582, "2026-12-26")
        row = dict(verified(backup), imagery_date="2026-12-26")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"dist").mkdir()
            path = root/"dist/satellite-daily.ovmap"
            for mid in (583, 586, 582):
                chosen = sat.write_bundle(root, [primary,secondary], [row], DAY)
                self.assertEqual(chosen[0]["map_id"], mid)
                self.assertEqual(decode_ovmap(path.read_bytes())[0].map_id, mid)
                if mid == 583:
                    primary["health"]["grace"] = True
                secondary["imagery"]["product_date"] = "2026-11-01" if mid == 586 else "2026-12-27"
            self.assertEqual(sat.write_bundle(root, [], [row], date(2026,12,29)), [])
            self.assertFalse(path.exists())

    def test_catalogue(self):
        def feature(cloud):
            return {"id":"S2C_50TMK_20261227_0_L2A", "properties":{"datetime":"2026-12-27T01:00:00Z",
                    "eo:cloud_cover":cloud}, "assets":{"visual":{}}}
        def fetch(url):
            self.assertIn("intersects=", url)
            return {"features":[feature(v) for v in [None,-1,101,0,5.5]]}
        result = sat.search(sat.CITIES[0], DAY, fetch)
        self.assertEqual(len(result["items"]), 2)

    def test_cached_city_and_offline(self):
        def timeout(url):
            raise TimeoutError()
        with TemporaryDirectory() as tmp, patch.object(sat,"CITIES",sat.CITIES[:1]):
            root=Path(tmp)
            (root/"dist").mkdir()
            previous={"date":"2026-12-26","cities":[{"name":"北京","items":[["2026-12-26",1,"id"]]}]}
            (root/"dist/satellite.json").write_text(json.dumps(previous),encoding="utf8")
            result=sat.refresh(root,[],DAY,timeout)
            self.assertEqual(result["cities"][0]["cached"], "2026-12-26")
            self.assertTrue(result["cities"][0]["unavailable"])

    def test_portal_without_snapshot(self):
        sub = json.loads((ROOT/"dist/subscription.json").read_text(encoding="utf8"))
        page = build_portal_html(sub, [])
        for control in ("satLaunch","satPickMode","satDays","satCloud","satCompare","satQuery"):
            self.assertIn('id="'+control+'"',page)
