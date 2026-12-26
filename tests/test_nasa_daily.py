import io
from datetime import datetime, timedelta, timezone
from unittest import TestCase
from unittest.mock import patch

from PIL import Image
from ovital_sources import admission, health_tracker as health, nasa_daily as daily, prober
from ovital_sources.models import MapSource


NOW = datetime(2026, 12, 26, 3, tzinfo=timezone.utc)


def source(layer="TrueColor"):
    return MapSource(name="MODIS", host=daily.HOST, min_zoom=1, max_zoom=9,
                     url_path="/wmts/epsg3857/best/MODIS_Aqua_CorrectedReflectance_" + layer
                     + "/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpg")


def jpeg(value, textured=False):
    im = Image.new("RGB", (256, 256), (value,)*3)
    if textured:
        im.paste((12, 32, 128), (32,32,160,192))
    buf = io.BytesIO()
    im.save(buf, "JPEG")
    return buf.getvalue()


BLACK = jpeg(0)
A, B = jpeg(50, True), jpeg(190, True)


def pending(url, timeout):
    if "/default//" in url:
        return 200, BLACK, ""
    return 200, A if "/8/" in url else B, "2026-12-25"


class DailyTests(TestCase):
    def test_scope(self):
        self.assertTrue(daily.matches(source("Bands721")))
        self.assertFalse(daily.matches(source("Other")))
        for field, value in [("host","gibs.earthdata.nasa.gov.example.org"),("projection",1),
                             ("requires_key",True),("max_zoom",10),("tile_size",512)]:
            s = source()
            setattr(s,field,value)
            self.assertFalse(daily.matches(s))

    def test_fills(self):
        for data, kind in [(BLACK,"black"),(jpeg(255),"white"),(jpeg(131),"low_texture"),
                           (b"<html>","invalid"),(A,"image")]:
            self.assertEqual(daily.inspect(data)[0],kind)

    def test_missing_default_is_not_success(self):
        s=source()
        result=daily.probe(s,2,NOW.isoformat(),pending)
        self.assertFalse(result.alive)
        self.assertEqual(result.error,daily.WAIT)
        self.assertEqual(s.daily_check["recent_date"],"2026-12-25")
        self.assertEqual(len(s.daily_check["samples"]),9)

    def test_dates_must_match(self):
        s=source()
        def mismatch(url,t):
            code,body,day=pending(url,t)
            return code,body,"2026-12-23" if day else ""
        self.assertEqual(daily.probe(s,1,NOW.isoformat(),mismatch).error,daily.BLANK)
        self.assertIsNone(s.daily_check["recent_date"])

    def test_duplicates_are_not_coverage(self):
        s=source()
        self.assertFalse(daily.probe(s,1,NOW.isoformat(),lambda *_:(200,A,"")).alive)

    def test_no_historical_fallback_on_auth_or_rate_limit(self):
        for status in (401,403,410,429):
            s=source()
            r=daily.probe(s,1,NOW.isoformat(),lambda *_:(status,b"",""))
            self.assertEqual(r.error,"http_"+str(status))
            self.assertEqual(len(s.daily_check["samples"]),1)

    def test_recovery_requires_default(self):
        s=source()
        values=iter([BLACK,A,B])
        result=daily.probe(s,1,NOW.isoformat(),lambda *_:(200,next(values),"2026-12-26"))
        s.alive=result.alive
        self.assertTrue(s.alive)
        rows=admission.assess([s],[],{},{admission.identity(s):271},{},1)
        self.assertTrue(rows[0]["accepted"])
        self.assertEqual(rows[0]["highest"],9)
        self.assertIn("/default//",result.tested_url)

    def test_previously_listed_only(self):
        s=source()
        key=admission.identity(s)
        for listed in (True,False):
            ledger={key:dict(ok=22,fail=5,streak_ok=2,last_ok=NOW.isoformat())}
            s.alive=False
            s.probe_error=daily.probe(s,2,NOW.isoformat(),pending).error
            rows=admission.assess([s],[source()] if listed else [],ledger,{key:271},{},1)
            live,dead,_=health.reconcile_health([s],ledger,now_iso="2026-12-26T04:00:00Z",prune_days=99999)
            self.assertEqual(bool(live),listed)
            self.assertEqual(ledger[key]["ok"],22)
            self.assertEqual(ledger[key]["fail"],6)
            self.assertEqual(ledger[key]["days"]["2026-12-26"],[0,1])

    def test_grace_expires(self):
        s=source()
        s.probe_error=daily.probe(s,1,NOW.isoformat(),pending).error
        s.daily_check["previous_live"]=True
        for hours,failures,want in [(36,1,True),(37,1,False),(12,2,False),(-1,0,False)]:
            rec=dict(streak_ok=3,streak_fail=failures,last_ok=(NOW-timedelta(hours=hours)).isoformat())
            self.assertEqual(daily.may_preserve(s,rec,NOW.isoformat()),want)

    def test_retry_only_for_daily_coverage(self):
        s=source()
        rec=dict(streak_fail=5,last_seen=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        for reason,want in [(daily.BLANK,True),("http_403",False)]:
            ready,_=health.partition_probe_targets([s],{admission.identity(s):dict(rec,last_error=reason)})
            self.assertEqual(bool(ready),want)

    def test_real_pipeline_dispatch(self):
        s=source()
        with patch.object(daily,"probe",return_value=prober.ProbeResult(alive=False,error=daily.WAIT)) as check:
            prober.probe_all([s],max_workers=1)
        check.assert_called_once()
        self.assertEqual(s.probe_error,daily.WAIT)

    def test_broken_transfer_is_not_a_success(self):
        from http.client import IncompleteRead
        with patch("urllib.request.build_opener") as opener:
            opener.return_value.open.side_effect = IncompleteRead(b"partial")
            self.assertEqual(daily.read_tile("https://gibs.earthdata.nasa.gov/", 1), (0, b"", ""))

    def test_second_control_date_at_year_boundary(self):
        s = source()
        def control(url, timeout):
            if "/2025-12-30/" in url:
                return 200, A if "/8/" in url else B, "2025-12-30"
            return 200, BLACK, ""
        result = daily.probe(s, 1, "2026-01-01T00:12:00Z", control)
        self.assertEqual(result.error, daily.WAIT)
        self.assertEqual(s.daily_check["recent_date"], "2025-12-30")
