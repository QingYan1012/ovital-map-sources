import io
import unittest
from datetime import date, timedelta

from PIL import Image
from ovital_sources import admission as a, review_profiles as profiles
from ovital_sources.models import MapSource


def source(host="example.org", path="/tiles", **kwargs):
    return MapSource(name="sample", host=host, url_path=path, alive=True, **kwargs)


class ReviewTests(unittest.TestCase):
    def test_upgrade_only_esri_tile(self):
        url = "http://services.arcgisonline.com/arcgis/rest/services/World_Terrain_Base/MapServer/tile/8/2/3"
        self.assertEqual(profiles.secure_tile(url), url.replace("http:", "https:"))
        for other in [url.replace(".com", ".com.example.org"), url.replace("tile", "info"),
                      url.replace(".com", ".com:8080")]:
            self.assertEqual(profiles.secure_tile(other), other)

    def test_wayback_same_grid_only(self):
        base = "https://wayback.maptiles.arcgis.com/arcgis/MapServer/tile/18966/10/388/843"
        target = "/arcgis/mapserver/tile/28163/10/388/843"
        self.assertIn("18966 → 28163", profiles.redirect_reason(base, target))
        for other in ["https://example.org"+target, target+"1", None, "//bad.example.com"+target]:
            self.assertEqual(profiles.redirect_reason(base, other), "重定向")

    def test_polar_preview(self):
        for s in [source("server.arcgisonline.com", "/ArcGIS/rest/services/Polar/Antarctic_Imagery/MapServer/tile/"),
                  source("gibs.earthdata.nasa.gov", "/wmts/epsg3413/best")]:
            self.assertIn("极区", a.grid_issue(s))
            row = dict(preview="https://example.org")
            profiles.describe(s, row)
            self.assertIsNone(row["preview"])
            self.assertFalse(a.check(s,reader=lambda *args:self.fail())["accepted"])

    def test_tokyo(self):
        s = source("boiledorange73.sakura.ne.jp", "/ws/tile/Tokyo5000-900913/xyz", max_zoom=17)
        first = a.choose_probe_targets(s)[0]
        self.assertEqual(first, (35.6812,139.7671,14))
        self.assertEqual(a.targets(s)[-1][-1],17)

    def test_heatmap_size_is_scoped(self):
        s = source(profiles.HEAT, "/tiles/ride/hot/xyz")
        def tile(_, x, y, z, timeout):
            if z >= 12:
                return None, "HTTP 403"
            b = io.BytesIO()
            im = Image.new("RGBA", (512,512), (0,0,0,0))
            im.putpixel((1,1), (x % 256, y % 256, z, 255))
            im.save(b, "PNG")
            return b.getvalue(), ""
        self.assertTrue(a.decode(tile(None, 1, 2, 10, 1)[0], source())[1])
        result = a.check(s, reader=tile)
        self.assertEqual(result["highest"],11)
        self.assertFalse(result["accepted"])
        self.assertIn("HTTP 403", result["reasons"])

    def test_review_survives_rotation(self):
        s = source()
        key = a.fingerprint(s)
        last = dict(rows=[dict(key=key,status="存量待复核", reasons=["跨瓦片内容重复"])])
        day = date.today()
        if int(key[:8],16)%7 == day.toordinal()%7:
            day += timedelta(days=1)
        rows = a.assess([s],[s],{},{},last,3,checker=lambda *args:self.fail(),today=day)
        self.assertEqual(rows[0]["status"],"存量待复核")
        self.assertTrue(s.alive)
