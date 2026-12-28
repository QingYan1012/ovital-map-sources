"""Date-aware diagnostics for selected NASA GIBS daily imagery."""
from datetime import datetime, timedelta, timezone
import hashlib
import http.client
import io
import re
import time
import urllib.error
import urllib.request

from .models import ProbeResult

HOST = "gibs.earthdata.nasa.gov"
PATH = re.compile(
    r"/wmts/epsg3857/best/(?:MODIS_Aqua_CorrectedReflectance_(?:Bands721|TrueColor)"
    r"|VIIRS_NOAA2[01]_CorrectedReflectance_(?:TrueColor|BandsM11-I2-I1|BandsM3-I3-M11)"
    r"|VIIRS_SNPP_CorrectedReflectance_TrueColor)"
    r"/default//GoogleMapsCompatible_Level9/\{\$z\}/\{\$y\}/\{\$x\}\.jpe?g"
)
POINTS = (
    ("北京", 39.9042, 116.4074, 8),
    ("上海", 31.2304, 121.4737, 9),
    ("广州", 23.1291, 113.2644, 9),
    ("悉尼", -33.87, 151.21, 8),
    ("伦敦", 51.5074, -.1278, 8),
    ("洛杉矶", 34.05, -118.24, 8),
    ("布宜诺斯艾利斯", -34.60, -58.38, 8),
)
WAIT = "daily_coverage_pending"
BLANK = "daily_no_coverage"


def matches(s):
    return (s.host.lower() == HOST and s.use_https and s.port == 443 and not s.requires_key
            and not s.is_overlay and s.projection == 0 and s.tile_size == 256
            and s.min_zoom <= 8 and s.max_zoom == 9 and bool(PATH.fullmatch(s.url_path)))


def read_tile(url, timeout):
    from .admission import NoRedirect
    from .prober import DEFAULT_USER_AGENT
    req = urllib.request.Request(url, headers={"User-Agent": DEFAULT_USER_AGENT})
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=timeout) as response:
            return response.status, response.read(2097153), response.headers.get("Layer-Time-Actual", "")[:10]
    except urllib.error.HTTPError as exc:
        return exc.code, b"", ""
    except (OSError, ValueError, http.client.HTTPException):
        return 0, b"", ""


def inspect(body):
    """Treat solid fills and near-uniform images as inconclusive, never as success."""
    from PIL import Image
    if not 120 <= len(body) <= 2097152:
        return "invalid", None
    try:
        with Image.open(io.BytesIO(body), formats=("JPEG",)) as im:
            if im.size != (256, 256):
                return "invalid", None
            rgb = im.convert("RGB")
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        return "invalid", None
    ranges = rgb.getextrema()
    if all(hi <= 5 for _, hi in ranges):
        return "black", None
    if all(lo >= 250 for lo, _ in ranges):
        return "white", None
    if all(hi - lo < 3 for lo, hi in ranges):
        return "low_texture", None
    return "image", hashlib.sha256(rgb.tobytes()).hexdigest()


def coverage_points(utc):
    """Try regions that have had a local morning since UTC midnight first."""
    hour = utc.hour + utc.minute / 60
    def priority(point):
        local = hour + point[2] / 15
        return (local < 10, abs(local - 14))
    return sorted(POINTS, key=priority)


def probe(s, timeout, now, reader=read_tile):
    from .prober import latlon_to_xyz, render_tile_url
    if not matches(s):
        raise ValueError("Unsupported daily imagery endpoint")
    utc = datetime.fromisoformat(now.replace("Z", "+00:00")).astimezone(timezone.utc)
    today = utc.date()
    evidence = dict(utc=today.isoformat(), samples=[], recent_date=None)
    s.daily_check = evidence
    def fail(reason):
        return ProbeResult(alive=False, error=reason, verified_at=now)

    legacy = "/VIIRS_SNPP_" in s.url_path
    for age in ((0,) if legacy else (0, 1, 2)):
        day = (today - timedelta(days=age)).isoformat()
        distinct = set()
        # The original URL is always checked first. Control dates never replace it.
        # Try the usual control sites first, then expand to the other regions
        # before declaring the newer date unavailable.
        points = coverage_points(utc) if not age else [POINTS[i] for i in (0, 1, 3, 4, 2, 5, 6)]
        for region, lat, lon, z in points:
            x, y = latlon_to_xyz(lat, lon, z)
            url = render_tile_url(s, x, y, z)
            if age:
                url = url.replace("/default//", f"/default/{day}/").rsplit(".", 1)[0] + ".jpeg"
            start = time.monotonic()
            status, body, actual = reader(url, timeout)
            elapsed = max(1, round((time.monotonic()-start)*1000))
            row = dict(region=region, x=x, y=y, z=z, requested=day if age else "default", http=status)
            evidence["samples"].append(row)
            if status != 200:
                row["result"] = "http_" + str(status) if status else "network"
                if status in (401, 403, 410, 429) or not status:
                    return fail(row["result"] if status else "timeout")
                continue
            state, digest = inspect(body)
            row["result"] = state
            if actual and re.fullmatch(r"\d{4}-\d\d-\d\d", actual):
                row["actual"] = actual
            if state != "image":
                continue
            # Never infer an acquisition date from HTTP success or the job clock.
            try:
                actual_day = datetime.strptime(actual or "", "%Y-%m-%d").date()
            except ValueError:
                actual_day = None
            if legacy and actual_day and actual_day <= today and not distinct:
                day = actual_day.isoformat()
            if not actual_day or actual != day:
                row["result"] = "date_mismatch"
                continue
            if digest in distinct:
                row["result"] = "duplicate"
                continue
            row["pixels"] = digest
            distinct.add(digest)
            if len(distinct) == 2:
                if age:
                    evidence["recent_date"] = day
                    return fail(WAIT)
                evidence["product_date"] = day
                return ProbeResult(alive=True, latency_ms=elapsed, http_status=200,
                                   detected_mime="image/jpeg", tile_bytes=len(body),
                                   tested_url=url, verified_at=now)
        if not age:
            baseline = evidence["samples"]
            missing = {"black", "white", "low_texture", "http_404", "date_mismatch", "image"}
            if not all(r["result"] in missing for r in baseline):
                return fail("blank_or_placeholder")
            if not any(r["result"] in ("black", "white", "low_texture", "date_mismatch") for r in baseline):
                return fail("blank_or_placeholder")
    return fail(BLANK)


def may_preserve(s, rec, now):
    if (not matches(s) or s.probe_error != WAIT or not s.daily_check
            or not s.daily_check.get("previous_live") or not s.daily_check.get("recent_date")
            or rec.get("streak_ok", 0) < 1):
        return False
    try:
        elapsed = datetime.fromisoformat(now.replace("Z", "+00:00")) - datetime.fromisoformat(
            rec["last_ok"].replace("Z", "+00:00"))
    except (KeyError, TypeError, ValueError):
        return False
    # Keep every failure in the ledger. Rechecking the same pending UTC day
    # must not shorten the absolute grace window or restore removed layers.
    if rec.get("streak_fail", 0) >= 2:
        if not (rec.get("grace") and rec.get("last_error") == WAIT
                and rec.get("last_seen", "")[:10] == s.daily_check.get("utc") == now[:10]):
            return False
    return timedelta(0) <= elapsed <= timedelta(hours=36)
