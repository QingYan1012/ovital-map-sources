"""Exercise the same selection code loaded in the portal without network access."""
from pathlib import Path
import shutil
import subprocess
import unittest


class PortalRoadTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node.js required for portal checks")
    def test_automatic_roads_and_manual_labels(self):
        path = Path(__file__).resolve().parents[1] / "ovital_sources/templates/road_plan.js"
        script = path.read_text(encoding="utf8") + """
const assert = require('node:assert/strict');
let route = 'overseas';
const document = {getElementById: () => ({value: route})};
const ROAD_PLAN = {global:[346,361,350,348], labels:[349,348], night:[347,480],
                   bing:[350,346], china:[331,344], plain:[342,343], china_google:[345]};
const base = {map_id:213, projection_code:0, region:'global', min_zoom:1,
              max_zoom:20, overlay_id_2:346, is_satellite:true};
const ROAD_OVERLAYS = [349,347,480,348,350,361,346,345,331].map(map_id => ({
  ...base, map_id, network_route:map_id===350?'china-direct':'overseas',
  projection_code:[331,345].includes(map_id)?1:0,
  region:[331,345].includes(map_id)?'china':'global'
}));
const SOURCE_BY_ID = Object.fromEntries(ROAD_OVERLAYS.map(row => [row.map_id,row]));
assert.equal(qrRoads(base).selected,346);
assert.equal(qrRoads({...base,overlay_id_2:0}).selected,0);
route='china-direct';
assert.equal(qrRoads(base).selected,350);
route='overseas';
for(const expected of [361,350,348,0]){
  ROAD_PLAN.global.shift();
  const plan=qrRoads(base);
  assert.equal(plan.selected,expected);
  assert.ok(roadStatus(plan,expected,true).includes(expected?'已自动替补':'暂无可用路网'));
}
for (route of ['','china-direct','overseas']){
  const plan=qrRoads(base);
  assert.equal(plan.first,0);
  assert.equal(plan.selected,0);
  assert.ok(plan.rows.some(r=>r.map_id===349));
  assert.ok(roadStatus(plan,349,false).includes('手动选择图层'));
}
route='overseas';
const china={...base,region:'china',projection_code:1,overlay_id_2:331};
assert.equal(qrRoads(china).selected,345);
ROAD_PLAN.china_google=[];
assert.equal(qrRoads(china).selected,331);
ROAD_PLAN.china=[];
assert.equal(qrRoads(china).selected,0);
"""
        result = subprocess.run(["node", "-"], input=script, encoding="utf8",
                                capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
