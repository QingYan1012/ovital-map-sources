import unittest

from ovital_sources.network_overlays import available, order, overlay_plan
from ovital_sources.readme_guide import network_guide
from ovital_sources.readme_qr import ROWS


def layer(mid, rate=1.0, latency=100, china=False, **values):
    row = dict(map_id=mid, name=str(mid), is_overlay=True, is_road_overlay=True,
               min_zoom=1, max_zoom=20, projection_code=int(china),
               region="china" if china else "global",
               network_route="china-direct" if china else "overseas",
               health=dict(alive=True, latency_ms=latency,
                           historical_availability=dict(samples=20, rate=rate)))
    row.update(values)
    return row


class NetworkOverlayTests(unittest.TestCase):
    def test_google_first_and_failover(self):
        rows = [layer(350, latency=25), layer(348, latency=50), layer(346), layer(361)]
        self.assertEqual(overlay_plan(rows, {})["global"], [346, 361, 350, 348])
        rows[2]["health"]["alive"] = False
        self.assertEqual(overlay_plan(rows, {})["global"][0], 361)
        rows[3]["health"]["grace"] = True
        self.assertEqual(overlay_plan(rows, {})["global"], [350, 348])
        report = {"rows": [{"id": 350, "issues": ["review"]}]}
        self.assertEqual(overlay_plan(rows, report)["global"], [348])
        rows[1]["requires_key"] = True
        self.assertEqual(overlay_plan(rows, report)["global"], [])

    def test_history_and_latency(self):
        rows = [layer(346, rate=.8), layer(350, latency=0), layer(348, latency=25)]
        self.assertEqual(overlay_plan(rows, {})["global"], [348, 350, 346])
        rows[1]["health"]["latency_ms"] = 10
        self.assertEqual(overlay_plan(rows, {})["global"][0], 350)

    def test_mainland_ranking_uses_domestic_measurements(self):
        rows = [layer(331, rate=.7, china=True), layer(344, china=True)]
        self.assertEqual(overlay_plan(rows, {})["china"], [331, 344])
        cloud = dict(active=True, cities=10, success=0)
        report = {"rows": [{"id": 331, "cloud": cloud}]}
        self.assertEqual(overlay_plan(rows, report)["china"], [344])
        cloud["active"] = False
        self.assertEqual(overlay_plan(rows, report)["china"], [331, 344])

    def test_reject_mismatched_projection_region_and_zoom(self):
        rows = [layer(346, projection_code=1), layer(361, region="china"),
                layer(350, min_zoom=19), layer(348, is_overlay=False)]
        base = layer(215, max_zoom=18, is_overlay=False, is_satellite=True)
        self.assertEqual(order(available(rows, {}), "global", base=base), [])
        self.assertNotIn("215 ·", "\n".join(network_guide(rows+[base], {}, [])))
        self.assertFalse(overlay_plan([layer(345, china=True)], {})["global"])

    def test_pack_order_and_subscription_ids(self):
        self.assertEqual([group[2][0][0] for group in ROWS], [811, 801, 803, 821])
        text = "\n".join(network_guide([layer(346)], {}, []))
        self.assertIn("346 ·", text)
        self.assertNotIn("811 ·", text)
        self.assertNotIn("958 ·", text)

    def test_night_and_labels_only_never_supply_roads(self):
        rows = [layer(347), layer(480, max_zoom=16), layer(349)]
        plan = overlay_plan(rows, {})
        self.assertEqual(plan["night"], [347, 480])
        self.assertEqual(plan["global"], [])
        self.assertEqual(plan["bing"], [])
        rows[0]["health"]["grace"] = True
        self.assertEqual(overlay_plan(rows, {})["night"], [480])
        self.assertEqual(order(available(rows, {}), "night", base=layer(215, min_zoom=17)), [])
        rows[1]["health"]["alive"] = False
        self.assertEqual(overlay_plan(rows, {})["night"], [])
