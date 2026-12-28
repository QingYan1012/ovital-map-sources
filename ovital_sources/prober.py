"""High-concurrency tile liveness verifier with real image magic-byte validation.

Handles:
  - Standard XYZ ({$z}/{$x}/{$y}), TMS inverted Y ({$y!}), arithmetic expressions ({$z-1}, {$x/16}, {$y/16})
  - Bing QuadKey ({$x}{$y}{$z}{4})
  - EPSG:4326 / CGCS2000 Equirectangular tiles (projection == 2)
  - Region-aware probe coordinates so regional official tiles (Taiwan, HK, Japan,
    Yunnan, Xiamen, Europe, US, etc.) are tested inside their real coverage bbox.
  - Real image signature validation (PNG, JPEG, WebP, GIF) so HTTP 200 HTML/JSON/XML
    error pages and blank 0-byte tiles are accurately rejected.
  - Basemap blank/placeholder rejection (fully transparent, pure white, or pure black)
    with continued probing at later points. Transparent overlays stay healthy.
"""

from __future__ import annotations

import math
import re
import socket
import ssl
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from typing import Callable

from .models import PROJ_LATLON, MapSource, ProbeResult
from .tile_inspect import classify_blank_tile

def normalize_probe_error(error: str) -> str:
    """Collapse equivalent probe failure strings into stable taxonomy labels."""
    raw = (error or "").strip()
    if not raw:
        return ""
    low = raw.lower()
    if low.startswith("http_"):
        return low.split(":", 1)[0]
    if low.startswith("host_unreachable:"):
        return low
    if "timed out" in low or low == "timeout" or "timeout" in low and "handshake" not in low:
        return "timeout"
    if "handshake operation timed out" in low:
        return "timeout"
    if "name or service not known" in low or "getaddrinfo failed" in low or "no address associated" in low:
        return "host_unreachable:dns_or_refused"
    if "network is unreachable" in low:
        return "host_unreachable:network"
    if "connection refused" in low or "actively refused" in low:
        return "host_unreachable:dns_or_refused"
    if low.startswith("non_image_payload"):
        return "non_image_payload"
    if low.startswith("tiny_tile_"):
        return low
    if low.startswith("blank_or_placeholder"):
        return "blank_or_placeholder"
    if low.startswith("no_coverage_at_probe"):
        return "no_coverage_at_probe"
    if low.startswith("<urlopen error"):
        inner = low[len("<urlopen error"):].strip(" >")
        return normalize_probe_error(inner)
    if "remote end closed connection" in low:
        return "connection_closed"
    return raw[:80]


DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
# Read enough of the tile to decode PNG/JPEG pixels for blank/placeholder checks.
_PROBE_READ_BYTES = 512 * 1024
_HOST_TIMEOUT_BREAKER = 2

# Module-level cached SSLContext singletons (avoids reloading OS root CA store per request)
_SSL_STRICT = ssl.create_default_context()
_SSL_RELAXED = ssl.create_default_context()
_SSL_RELAXED.check_hostname = False
_SSL_RELAXED.verify_mode = ssl.CERT_NONE

# Place-specific probes run before broader regional rules so cantonal layers
# are tested inside the named coverage instead of a neighbouring city.
PLACE_PROBES: list[tuple[tuple[str, ...], tuple[tuple[float, float, tuple[int, ...]], ...]]] = [
    (("aargau", "aarau", "agis"), ((47.3925, 8.0442, (12, 14, 10)),)),
    (("fribourg", "freiburg"), ((46.8065, 7.1610, (12, 10, 14)),)),
    (("basel-stadt", "basel stadt", "basel-stadt"), ((47.5596, 7.5886, (12, 10, 14)),)),
    (("basel-landschaft", "baselland"), ((47.4840, 7.7350, (12, 10, 14)),)),
    (("zürich", "zurich", "stadt zürich", "stadt zurich"), ((47.3769, 8.5417, (12, 10, 14)),)),
    (("uster",), ((47.3470, 8.7210, (12, 10, 14)),)),
    (("bern", "kanton bern"), ((46.9480, 7.4474, (12, 10, 14)),)),
    (("genève", "geneva", "geneve"), ((46.2044, 6.1432, (12, 10, 14)),)),
]

# Regional test coordinates: keywords -> one or more (lat, lon, candidate zooms)
REGIONAL_PROBES: list[tuple[tuple[str, ...], tuple[tuple[float, float, tuple[int, ...]], ...]]] = [
    (("云南", "ynmap"), ((25.0389, 102.7183, (10, 8, 12)),)),
    (("厦门", "xmmap", "222.76.242.138"), ((24.4798, 118.0894, (11, 10, 12)),)),
    (("福建", "fjmap"), ((26.0745, 119.2965, (10, 8, 12)),)),
    (("吉林", "jlmap"), ((43.8171, 125.3235, (10, 8, 12)),)),
    (("山东", "sdmap"), ((36.6512, 117.1201, (10, 8, 12)),)),
    (("新疆", "xjmap"), ((43.8256, 87.6168, (10, 8, 12)),)),
    (("江苏", "jsmap"), ((32.0603, 118.7969, (10, 8, 12)),)),
    (("浙江", "zjmap"), ((30.2741, 120.1551, (10, 8, 12)),)),
    (("湖北", "hbmap"), ((30.5928, 114.3055, (10, 8, 12)),)),
    (("湖南", "hnmap"), ((28.2282, 112.9388, (10, 8, 12)),)),
    (("贵州", "gzmap"), ((26.6470, 106.6302, (10, 8, 12)),)),
    (("重庆", "cqmap", "数字重庆"), ((29.5630, 106.5516, (11, 10, 12)),)),
    (("台湾", "nlsc.gov.tw", "taiwan"), ((25.0330, 121.5654, (11, 10, 12)),)),
    (("香港", "landsd.gov.hk", "hong kong", "hongkong"), ((22.3193, 114.1694, (12, 11, 13)),)),
    (("東京", "东京", "tokyo", "迅速測図", "sakura.ne.jp"), ((35.6762, 139.6503, (12, 10, 14)),)),
    (("日本", "gsi.go.jp", "japan"), ((35.6762, 139.6503, (10, 8, 12)),)),
    (("新加坡", "onemap.gov.sg", "singapore"), ((1.3521, 103.8198, (12, 11, 13)),)),
    (
        ("瑞士", "swisstopo", "geo.admin.ch", "[ch]", "osm.ch", "kanton", "canton", "swissimage"),
        (
            (46.9480, 7.4474, (12, 10, 14)),
            (47.3769, 8.5417, (12, 10, 14)),
            (46.2044, 6.1432, (12, 10, 14)),
            (47.5596, 7.5886, (12, 10, 14)),
            (47.3925, 8.0442, (12, 14, 10)),
            (46.8065, 7.1610, (12, 10, 14)),
        ),
    ),
    (
        ("imagico", "eastern alps", "central alps", "western alps", "alpen"),
        (
            (47.2692, 11.4041, (11, 10, 12)),  # Innsbruck / Eastern Alps
            (47.0500, 12.1000, (10, 11, 12)),
            (46.8500, 9.5300, (10, 11, 12)),
            (46.5000, 10.0000, (10, 11, 12)),
        ),
    ),
    (("奥地利", "basemap.at", "wien.gv.at"), ((48.2082, 16.3738, (10, 8, 12)),)),
    (("法国", "geoportail", "ign.fr", "geopf.fr"), ((48.8566, 2.3522, (10, 8, 12)),)),
    (("挪威", "kartverket", "norgeskart"), ((59.9139, 10.7522, (10, 8, 12)),)),
    (("西班牙", "ign.es"), ((40.4168, -3.7038, (10, 8, 12)),)),
    (("波兰", "geoportal.gov.pl"), ((52.2297, 21.0122, (10, 8, 12)),)),
    (("berlin", "geoportal", "codefor.de"), ((52.5200, 13.4050, (12, 10, 14)),)),
    (("mecklenburg", "orka-mv", "orkamv", "schwerin", "rostock"), ((53.6355, 11.4012, (12, 13, 14)), (54.0924, 12.0991, (12, 13, 14)))),
    (("tasmania", "thelist.tas.gov.au", "hobart"), ((-42.8821, 147.3272, (12, 10, 14)),)),
    (("arcticimagery", "arctic_imagery", "polar/arctic"), ((78.2200, 15.6500, (6, 5, 7)), (80.0000, 20.0000, (5, 4, 6)))),
    (("epsg3031", "icevelocity3031", "ice_velocity_antarctica", "antarctic"), ((-80.0000, 0.0000, (3, 2, 4)),)),
    (("epsg3413", "icevelocity3413", "ice_velocity_greenland", "greenland"), ((72.0000, -40.0000, (3, 2, 4)),)),
    (("usgs", "nationalmap", "us_"), ((38.9072, -77.0369, (10, 8, 6)),)),
    (("ordnance", "os.uk", "nls.uk"), ((51.5074, -0.1278, (10, 8, 6)),)),
    (("germany", "openstreetmap.de", "bkg.bund.de", "basemap.de"), ((52.5200, 13.4050, (10, 8, 12)),)),
    (("nl.", "pdok.nl", "netherlands"), ((52.3676, 4.9041, (10, 8, 12)),)),
    (("openflightmaps", "newaydata.com"), ((48.8566, 2.3522, (8, 7, 9)),)),
    (("wdpa", "unep-wcmc.org", "globalforestwatch"), ((39.9042, 116.4074, (6, 5, 7)),)),
]

# Default probes: Beijing (dense urban for both China & Global), fallback London/Global
DEFAULT_PROBE_COORDS: list[tuple[float, float, tuple[int, ...]]] = [
    (39.9042, 116.4074, (10, 6)),
    (51.5074, -0.1278, (10, 6)),
]

_EXPR_RE = re.compile(r"\{\$([xyz]!?)\s*([+\-*/])\s*(\d+)\}")


def latlon_to_xyz(lat: float, lon: float, zoom: int, projection: int = 0) -> tuple[int, int]:
    """Convert WGS84 (lat, lon) to tile (x, y) for WebMercator or EPSG:4326."""
    n = 1 << zoom
    if projection == PROJ_LATLON:
        # Standard Tianditu / WMTS EPSG:4326 matrix: at zoom z, cols=2^z, rows=2^(z-1)
        x = int((lon + 180.0) / 360.0 * n)
        rows = max(1, n >> 1)
        y = int((90.0 - lat) / 180.0 * rows)
        return max(0, min(n - 1, x)), max(0, min(rows - 1, y))

    lat_rad = math.radians(max(-85.05112878, min(85.05112878, lat)))
    x = int((lon + 180.0) / 360.0 * n)
    y = int((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n)
    return max(0, min(n - 1, x)), max(0, min(n - 1, y))


def xyz_to_quadkey(x: int, y: int, z: int) -> str:
    """Convert XYZ tile coordinates to Bing Maps QuadKey string."""
    digits: list[str] = []
    for i in range(z, 0, -1):
        digit = 0
        mask = 1 << (i - 1)
        if x & mask:
            digit += 1
        if y & mask:
            digit += 2
        digits.append(str(digit))
    return "".join(digits)


def render_tile_url(src: MapSource, x: int, y: int, z: int, serverpart: str | None = None) -> str:
    """Render an OvitalMap URL template into a concrete HTTP/HTTPS tile URL."""
    parts = src.serverparts
    sp = serverpart if serverpart is not None else (parts[0] if parts else "0")
    inv_y = max(0, (1 << z) - 1 - y)
    qkey = xyz_to_quadkey(x, y, z)

    url = src.full_ovital_url
    url = url.replace("{$serverpart}", sp).replace("{s}", sp)
    url = url.replace("{$x}{$y}{$z}{4}", qkey).replace("{q}", qkey)
    url = url.replace("{$y!}", str(inv_y)).replace("{-y}", str(inv_y))

    # Evaluate arithmetic Ovital variables like {$z-1}, {$x/16}, {$y/16}, {$y!/16}
    vals = {"x": x, "y": y, "y!": inv_y, "z": z}

    def _eval_expr(match: re.Match[str]) -> str:
        var_val = vals[match.group(1)]
        op = match.group(2)
        num = int(match.group(3))
        if op == "+":
            return str(var_val + num)
        if op == "-":
            return str(max(0, var_val - num))
        if op == "*":
            return str(var_val * num)
        if op == "/" and num > 0:
            return str(var_val // num)
        return str(var_val)

    url = _EXPR_RE.sub(_eval_expr, url)
    url = (
        url.replace("{$x}", str(x))
        .replace("{$y}", str(y))
        .replace("{$z}", str(z))
        .replace("{x}", str(x))
        .replace("{y}", str(y))
        .replace("{z}", str(z))
    )
    # Baidu / Bing extra placeholders if present
    url = url.replace("{r}", "").replace("{@2x}", "")
    return url


def detect_image_mime(payload: bytes) -> str:
    """Inspect magic bytes to confirm payload is a real raster tile image (not HTML/JSON/XML)."""
    if len(payload) < 12:
        return ""
    if payload.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if payload.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if payload[:4] == b"RIFF" and payload[8:12] == b"WEBP":
        return "image/webp"
    if payload[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    return ""


def _source_haystack(src: MapSource) -> str:
    return f"{src.name} {src.group} {src.host} {src.url_path} {src.region}".lower()


def _is_overlay_like(src: MapSource) -> bool:
    """Transparent tiles are legitimate for overlays, heatmaps, and thematic layers."""
    if src.is_overlay:
        return True
    hay = _source_haystack(src)
    if src.category == "overlays-thematic":
        return True
    return any(tok in hay for tok in ("heatmap", "strava", "overlay", "注记", "路网"))


def choose_probe_targets(src: MapSource) -> list[tuple[float, float, int]]:
    """Select (lat, lon, zoom) probe targets tailored to the source's coverage & zoom range."""
    from .review_profiles import points
    custom = points(src)
    if custom:
        return list(dict.fromkeys((a, b, max(src.min_zoom, min(z, src.max_zoom))) for a,b,z in custom))
    hay = _source_haystack(src)
    targets: list[tuple[float, float, int]] = []

    def _clamp_z(z: int) -> int:
        return max(src.min_zoom, min(src.max_zoom, z))

    def _add_locations(locations: tuple[tuple[float, float, tuple[int, ...]], ...], limit: int) -> list[tuple[float, float, int]]:
        chosen: list[tuple[float, float, int]] = []
        for lat, lon, zooms in locations:
            for z in zooms:
                cz = _clamp_z(z)
                item = (lat, lon, cz)
                if item not in chosen:
                    chosen.append(item)
                if len(chosen) >= limit:
                    return chosen
        return chosen

    for keywords, locations in PLACE_PROBES:
        if any(k in hay for k in keywords):
            return _add_locations(locations, 3)

    for keywords, locations in REGIONAL_PROBES:
        if any(k in hay for k in keywords):
            # Regional sources may need several in-coverage cities; blank tiles continue.
            return _add_locations(locations, 8)

    # Non-regional: test Beijing first (covers China + Global), then London/Europe (covers EU/Global)
    locations = DEFAULT_PROBE_COORDS
    if src.region == "china":
        locations = [locations[0], (31.2304, 121.4737, (10, 6)), (23.1291, 113.2644, (10, 6))]
    for level in range(max(len(zs) for _, _, zs in locations)):
        for lat, lon, zooms in locations:
            if level >= len(zooms):
                continue
            z = zooms[level]
            cz = _clamp_z(z)
            if (lat, lon, cz) not in targets:
                targets.append((lat, lon, cz))
    return targets[:3]


def _build_ssl_context(verify_ssl: bool = True) -> ssl.SSLContext:
    return _SSL_STRICT if verify_ssl else _SSL_RELAXED


def _read_probe_tile(
    req: urllib.request.Request,
    timeout: float,
    context: ssl.SSLContext,
    *, metadata=None,
) -> tuple[int, bytes, int]:
    """Read a bounded response. Diagnostic requests must stay on the verified endpoint."""
    if metadata is not None:
        from .admission import NoRedirect
        opener = urllib.request.build_opener(NoRedirect(), urllib.request.HTTPSHandler(context=context))
        response = opener.open(req, timeout=timeout)
    else:
        response = urllib.request.urlopen(req, timeout=timeout, context=context)
    with response as resp:
        if metadata is not None:
            metadata["type"] = resp.headers.get("Content-Type", "")
        status = resp.status
        body = resp.read(_PROBE_READ_BYTES)
        cl = resp.headers.get("Content-Length", "")
        reported = int(cl) if cl.isdigit() else len(body)
        return status, body, max(len(body), reported)


def probe_source(
    src: MapSource,
    timeout: float = 8.0,
    host_semaphores: dict[str, threading.Semaphore] | None = None,
    sem_lock: threading.Lock | None = None,
    max_per_host: int = 2,
    dead_hosts: dict[str, str] | None = None,
    host_timeouts: dict[str, int] | None = None,
    plan=None,
) -> ProbeResult:
    """Verify live tile availability for a single MapSource by fetching a real raster tile."""
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    src.endpoint_check = None
    if src.requires_key:
        return ProbeResult(alive=False, error="requires_api_key", verified_at=now_iso)

    src.daily_check = None
    host_key = src.host.lower()
    if dead_hosts is not None and sem_lock is not None:
        with sem_lock:
            cached_err = dead_hosts.get(host_key)
        if cached_err:
            return ProbeResult(alive=False, error=f"host_unreachable:{cached_err}", verified_at=now_iso)

    from .review_profiles import native_tiles, secure_tile
    coords = native_tiles(src) or [
        (*latlon_to_xyz(lat, lon, z, src.projection), z)
        for lat, lon, z in choose_probe_targets(src)
    ]
    last_err = "no_targets"
    last_status: int | None = None
    last_url = ""
    saw_blank_basemap = False
    overlay_like = _is_overlay_like(src)

    # Acquire per-host semaphore to avoid tripping tile-server rate limits
    sem: threading.Semaphore | None = None
    if host_semaphores is not None and sem_lock is not None:
        with sem_lock:
            sem = host_semaphores.get(host_key)
            if sem is None:
                sem = threading.Semaphore(1 if host_key == "imagico.de" else max_per_host)
                host_semaphores[host_key] = sem

    ssl_strict = _SSL_STRICT
    ssl_relaxed = _SSL_RELAXED

    from . import endpoint_review, nasa_daily
    if endpoint_review.identify(src):
        from contextlib import nullcontext
        with sem if sem is not None else nullcontext():
            return endpoint_review.probe(src, timeout, now_iso)
    if nasa_daily.matches(src):
        from contextlib import nullcontext
        with sem if sem is not None else nullcontext():
            return nasa_daily.probe(src, timeout, now_iso)

    for x, y, z in coords:
        url = secure_tile(render_tile_url(src, x, y, z))
        last_url = url

        headers = {
            "User-Agent": DEFAULT_USER_AGENT,
            "Accept": "image/avif,image/webp,image/png,image/jpeg,image/*,*/*;q=0.8",
        }
        if src.referer:
            headers["Referer"] = src.referer

        req = urllib.request.Request(url, headers=headers, method="GET")

        if sem is not None:
            sem.acquire()
        try:
            # Re-check circuit breaker after waiting on per-host semaphore
            if dead_hosts is not None and sem_lock is not None:
                with sem_lock:
                    cached_err = dead_hosts.get(host_key)
                if cached_err:
                    return ProbeResult(
                        alive=False,
                        error=f"host_unreachable:{cached_err}",
                        tested_url=url,
                        verified_at=now_iso,
                    )

            t0 = time.perf_counter()
            try:
                status, body, tile_len = (plan.read(src, req, timeout, ssl_strict) if plan else
                                          _read_probe_tile(req, timeout, ssl_strict))
            except urllib.error.URLError as exc:
                # Some Chinese provincial government tile servers have legacy certs; retry once without strict verify
                if isinstance(exc.reason, ssl.SSLError):
                    t0 = time.perf_counter()
                    try:
                        status, body, tile_len = _read_probe_tile(req, timeout, ssl_relaxed)
                    except Exception:
                        # Protocol self-heal: legacy TLS-broken host may still serve clean HTTP on port 80
                        if src.use_https and src.port == 443 and url.startswith("https://"):
                            alt_url = "http://" + url[8:]
                            alt_req = urllib.request.Request(alt_url, headers=headers, method="GET")
                            t0 = time.perf_counter()
                            status, body, tile_len = _read_probe_tile(alt_req, timeout, ssl_strict)
                            if status == 200 and detect_image_mime(body):
                                src.use_https = False
                                src.port = 80
                                url = alt_url
                                last_url = alt_url
                        else:
                            raise
                else:
                    raise
            latency = int((time.perf_counter() - t0) * 1000)
            last_status = status

            if status != 200:
                last_err = f"http_{status}"
                continue

            mime = detect_image_mime(body)
            if not mime:
                snippet = body[:60].decode("utf-8", errors="replace").strip().replace("\n", " ")
                last_err = f"non_image_payload:{snippet[:40]}"
                continue

            min_bytes = 67 if src.is_overlay else 120
            if tile_len < min_bytes:
                last_err = f"tiny_tile_{tile_len}b"
                continue

            # Overlays may be fully transparent; basemaps that are blank at this
            # probe are treated as no-coverage / placeholder and the next point is tried.
            if not overlay_like:
                blank_kind = classify_blank_tile(body)
                if blank_kind:
                    saw_blank_basemap = True
                    last_err = "blank_or_placeholder"
                    continue

            return ProbeResult(
                alive=True,
                latency_ms=latency,
                http_status=status,
                detected_mime=mime,
                tile_bytes=tile_len,
                error="",
                tested_url=url,
                verified_at=now_iso,
            )
        except urllib.error.HTTPError as exc:
            exc.close()
            last_status = exc.code
            last_err = f"http_{exc.code}"
            if exc.code in (401, 403, 410, 429):
                break
        except (TimeoutError, socket.timeout):
            last_err = "timeout"
            if dead_hosts is not None and host_timeouts is not None and sem_lock is not None:
                with sem_lock:
                    host_timeouts[host_key] = host_timeouts.get(host_key, 0) + 1
                    if host_timeouts[host_key] >= _HOST_TIMEOUT_BREAKER:
                        dead_hosts[host_key] = "timeout"
            break
        except Exception as exc:
            msg = str(exc)
            last_err = msg[:80]
            dns_or_refused = any(
                tok in msg
                for tok in (
                    "getaddrinfo failed",
                    "Name or service not known",
                    "actively refused",
                    "Connection refused",
                    "WinError 10061",
                    "WinError 11001",
                )
            )
            if dns_or_refused and dead_hosts is not None and sem_lock is not None:
                with sem_lock:
                    dead_hosts[host_key] = "dns_or_refused"
                break
            if "handshake operation timed out" in msg:
                # Transient TLS handshake timeout: try next target before giving up
                continue
            if "timed out" in msg:
                if dead_hosts is not None and host_timeouts is not None and sem_lock is not None:
                    with sem_lock:
                        host_timeouts[host_key] = host_timeouts.get(host_key, 0) + 1
                        if host_timeouts[host_key] >= _HOST_TIMEOUT_BREAKER:
                            dead_hosts[host_key] = "timeout"
                break
        finally:
            if sem is not None:
                sem.release()

    if saw_blank_basemap:
        last_err = "blank_or_placeholder"
    return ProbeResult(
        alive=False,
        latency_ms=None,
        http_status=last_status,
        error=normalize_probe_error(last_err),
        tested_url=last_url,
        verified_at=now_iso,
    )


def probe_all(
    sources: list[MapSource],
    max_workers: int = 24,
    timeout: float = 8.0,
    max_per_host: int = 2,
    on_progress: Callable[[int, int, MapSource], None] | None = None,
    plan=None,
) -> list[MapSource]:
    """Concurrently verify liveness for all sources, mutating their health fields in-place."""
    host_semaphores: dict[str, threading.Semaphore] = {}
    dead_hosts: dict[str, str] = {}
    host_timeouts: dict[str, int] = {}
    sem_lock = threading.Lock()
    total = len(sources)
    completed = 0

    with ThreadPoolExecutor(max_workers=max(1, max_workers)) as pool:
        from .performance import fair_order
        future_map = {
            (pool.submit(plan.probe, src, timeout) if plan else pool.submit(
                probe_source,
                src,
                timeout,
                host_semaphores,
                sem_lock,
                max_per_host,
                dead_hosts,
                host_timeouts,
            )): src
            for src in fair_order(sources)
        }
        for future in as_completed(future_map):
            src = future_map[future]
            res = future.result()
            src.alive = res.alive
            src.latency_ms = res.latency_ms
            src.http_status = res.http_status
            src.detected_mime = res.detected_mime
            src.tile_bytes = res.tile_bytes
            src.probe_error = normalize_probe_error(res.error)
            src.tested_url = res.tested_url
            src.verified_at = res.verified_at
            completed += 1
            if on_progress is not None:
                on_progress(completed, total, src)

    return sources
