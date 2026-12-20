import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ovital_sources.collector import convert_xyz_url_to_ovital
from ovital_sources.deduplicator import deduplicate_sources
from ovital_sources.discoverer import (
    discover_web_sources, extract_sources_from_json, extract_sources_from_text,
    extract_sources_from_qgis_xml, extract_wmts, select_repositories,
)
from ovital_sources.intake import Intake
from ovital_sources.prober import render_tile_url

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
WMTS = """<Capabilities xmlns="http://www.opengis.net/wmts/1.0" xmlns:o="urn:ows">
<Contents><Layer><o:Identifier>photo</o:Identifier><Style isDefault="true"><o:Identifier>normal</o:Identifier></Style>
<Dimension><o:Identifier>Time</o:Identifier><Default>2025-01-01</Default></Dimension>
<Format>image/jpeg</Format><TileMatrixSetLink><TileMatrixSet>web</TileMatrixSet></TileMatrixSetLink>
<ResourceURL resourceType="tile" format="image/jpeg"
 template="https://maps.arcgis.com/{Layer}/{Time}/{Style}/{TileMatrixSet}/{TileMatrix}/{TileRow}/{TileCol}.jpg"/>
</Layer><TileMatrixSet><o:Identifier>web</o:Identifier><o:SupportedCRS>urn:ogc:def:crs:EPSG::3857</o:SupportedCRS>
<TileMatrix><o:Identifier>web:3</o:Identifier><MatrixWidth>8</MatrixWidth><MatrixHeight>8</MatrixHeight></TileMatrix>
</TileMatrixSet></Contents></Capabilities>"""


class PathTests(unittest.TestCase):
    def test_current_feed_roundtrip(self):
        text = (ROOT/"dist/subscription.json").read_text(encoding="utf-8")
        rows = json.loads(text)["sources"]
        parsed = extract_sources_from_json(text, preserve_ids=True)
        self.assertEqual(len(rows), len(parsed))
        for original, source in zip(rows, parsed):
            result = source.to_subscription_dict()
            for field in ("map_id", "ovital_url", "projection_code", "format", "serverpart",
                          "min_zoom", "max_zoom", "overlay_id_1", "overlay_id_2", "is_satellite", "is_overlay"):
                self.assertEqual(original[field], result[field], (original["map_id"], field))
            self.assertNotIn("{", render_tile_url(source, 3, 2, 3))

    def test_quadkey(self):
        for q in ("{q}", "{quadkey}", "{$x}{$y}{$z}{4}", "{x}{y}{z}{4}"):
            src, = extract_sources_from_text("https://t0.tiles.virtualearth.net/a"+q+".jpeg")
            self.assertTrue(render_tile_url(src,3,5,3).endswith("/a213.jpeg"))
            self.assertTrue(src.standard_xyz_url.endswith("/a{q}.jpeg"))

    def test_math(self):
        t = "https://p0.map.gtimg.com/{$z}/{$x/16}/{$y!/16}/{$x}_{$y!}.jpg"
        src, = extract_sources_from_text(t)
        self.assertTrue(render_tile_url(src,35,3,6).endswith("/6/2/3/35_60.jpg"))
        self.assertIsNone(convert_xyz_url_to_ovital(t.replace("/16","/0")))
        self.assertIsNone(convert_xyz_url_to_ovital(BASE+"{4}"))

    def test_encoded_no_scheme(self):
        src, = extract_sources_from_text("//tile.openstreetmap.org/%7Bz%7D/%7Bx%7D/%7By%7D.png?q=a%26b")
        self.assertEqual(src.full_ovital_url,"https://tile.openstreetmap.org/{$z}/{$x}/{$y}.png?q=a%26b")

    def test_nested_tilejson(self):
        items=extract_sources_from_json(json.dumps({"url":"https://openstreetmap.org/",
           "features":[{"properties":{"name":"one","scheme":"tms","tiles":[BASE],"minzoom":0,"maxzoom":21}}],
           "sources":{"second":{"url":BASE,"map_id":200,"overlay_id_1":222},"vector":{"tiles":[BASE],"type":"vector"}}}))
        self.assertEqual(len(items),2)
        self.assertEqual((items[0].min_zoom,items[0].max_zoom),(0,21))
        self.assertTrue(render_tile_url(items[0],3,2,3).endswith("/3/3/5.png"))
        self.assertEqual((items[1].map_id,items[1].overlay_id_1),(0,0))

    def test_wmts(self):
        s, = extract_wmts(WMTS)
        self.assertEqual(s.min_zoom,s.max_zoom)
        self.assertEqual(render_tile_url(s,1,2,3),"https://maps.arcgis.com/photo/2025-01-01/normal/web/web:3/2/1.jpg")
        self.assertFalse(extract_wmts(WMTS.replace("3857","32650")))
        self.assertFalse(extract_wmts(WMTS,layers=["other"]))

    def test_wmts_kvp(self):
        raw=WMTS.replace('<Contents>','''<o:Operation name="GetTile"><o:Get xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="https://maps.arcgis.com/wmts?"/></o:Operation><Contents>''').replace('resourceType="tile"','resourceType="other"')
        src,=extract_wmts(raw)
        self.assertIn("TileMatrix=web:3&TileRow=2&TileCol=1",render_tile_url(src,1,2,3))

    def test_cached_arcgis(self):
        data=dict(singleFusedMapCache=True,tileInfo=dict(format="JPEG",cols=256,rows=256,
                  spatialReference=dict(wkid=102100),lods=[dict(level=z) for z in range(19)]))
        endpoint="https://server.arcgisonline.com/ArcGIS/rest/services/Test/MapServer?f=pjson"
        s,=extract_sources_from_json(json.dumps(data),service_url=endpoint)
        self.assertTrue(render_tile_url(s,3,5,7).endswith("/MapServer/tile/7/5/3"))
        data["tileInfo"]["origin"] = {"x": 0, "y": 0}
        self.assertFalse(extract_sources_from_json(json.dumps(data), service_url=endpoint))
        del data["tileInfo"]["origin"]
        data["singleFusedMapCache"]=False
        self.assertFalse(extract_sources_from_json(json.dumps(data),service_url=endpoint))

    def test_qgs(self):
        s,=extract_sources_from_qgis_xml("<qgis><datasource>type=xyz&amp;url=https%3A%2F%2Ftile.openstreetmap.org%2F%7Bz%7D%2F%7Bx%7D%2F%7By%7D.png&amp;zmax=19</datasource></qgis>")
        self.assertEqual(s.max_zoom,19)
        self.assertEqual(s.standard_xyz_url,BASE)

    def test_rotation_refills(self):
        reg={x:dict(full_name=x,last_crawled_at=x,yield_count=1) for x in ("z","a","b")}
        fresh=[dict(full_name=x) for x in ("z","x","y","banned")]
        picks=select_repositories(reg,fresh,{"BANNED"},5)
        self.assertEqual([p["full_name"] for p in picks],["x","a","y","b","z"])
        self.assertEqual(select_repositories(reg,fresh,set(),1,1)[0]["full_name"],"a")

    def test_accounting_and_errors(self):
        a=Intake()
        rows=a.run("upstream",extract_sources_from_json,json.dumps({"tiles":[BASE,BASE,BASE+"?key=demo",BASE+".pbf"]}))
        unique,_=deduplicate_sources(rows)
        one=a.results(unique,{id(unique[0]):"deferred"})["feeds"]["upstream"]
        self.assertEqual((one["parsed"],one["duplicates"],one["deferred"],one["failed"]),(2,1,1,0))
        self.assertEqual(one["reasons"],{"key_or_placeholder":1,"vector_tile":1})
        self.assertNotIn("demo",json.dumps(one))

    def test_feed_isolation(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            feeds=[dict(type="tilejson",url="source",name="ok"),dict(type="wmts",url="error",name="down")]
            (root/"seeds").write_text(json.dumps(dict(web_feeds=feeds)))
            def get(address,**kw):
                if address=="error":
                    raise TimeoutError()
                return json.dumps(dict(tiles=[BASE])).encode()
            a=Intake()
            with patch("ovital_sources.discoverer._http_get",get):
                sources,stats=discover_web_sources(root/"seeds",root/"registry",max_repos=0,audit=a)
            self.assertEqual(len(sources),1)
            self.assertEqual(stats["discover:down"],0)
            self.assertEqual(a.errors["discover:down"]["upstream_TimeoutError"],1)

    def test_qgis_restricted(self):
        row = ["connections-xyz", "Test", "", "", "", BASE, "", "19", "0"]
        restricted = row.copy()
        restricted[4] = "Requires ArcGIS Online subscription"
        text = "\n".join("sources.append(" + json.dumps(r) + ")" for r in [row, restricted])
        audit = Intake()
        source, = audit.run("qgis", extract_sources_from_text, text)
        self.assertEqual((source.name, source.max_zoom), ("Test", 19))
        self.assertEqual(audit.errors["qgis"]["restricted_qgis_entry"], 1)

    def test_unsupported_grid_and_vector(self):
        bad = WMTS.replace("<MatrixWidth>", "<TopLeftCorner>0 0</TopLeftCorner><MatrixWidth>")
        self.assertFalse(extract_wmts(bad, "test"))
        self.assertFalse(extract_sources_from_json(json.dumps(dict(format="pbf", tiles=[BASE]))))
