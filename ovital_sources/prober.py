"""High-concurrency tile liveness verifier with real image magic-byte validation.

Handles:
  - Standard XYZ ({$z}/{$x}/{$y}), TMS inverted Y ({$y!}), arithmetic expressions ({$z-1}, {$x/16}, {$y/16})
  - Bing QuadKey ({$x}{$y}{$z}{4})
  - EPSG:4326 / CGCS2000 Equirectangular tiles (projection == 2)
  - Region-aware probe coordinates so regional official tiles (Taiwan, HK, Japan,
    Yunnan, Xiamen, Europe, US, etc.) are tested inside their real coverage bbox.
  - Real image signature validation (PNG, JPEG, WebP, GIF) so HTTP 200 HTML/JSON/XML
    error pages and blank 0-byte tiles are accurately rejected.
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
# Only read first 4 KB per probe (64x less RAM/bandwidth vs 256 KB; magic bytes live in first 12 B)
_PROBE_READ_BYTES = 4096
_HOST_TIMEOUT_BREAKER = 2

# Module-level cached SSLContext singletons (avoids reloading OS root CA store per request)
_SSL_STRICT = ssl.create_default_context()
_SSL_RELAXED = ssl.create_default_context()
_SSL_RELAXED.check_hostname = False
_SSL_RELAXED.verify_mode = ssl.CERT_NONE

# Regional test coordinates: (lat, lon, candidate zooms)
REGIONAL_PROBES: list[tuple[tuple[str, ...], tuple[float, float, tuple[int, ...]]]] = [
    (("云南", "ynmap"), (25.0389, 102.7183, (10, 8, 12))),
    (("厦门", "xmmap", "222.76.242.138"), (24.4798, 118.0894, (11, 10, 12))),
    (("福建", "fjmap"), (26.0745, 119.2965, (10, 8, 12))),
    (("吉林", "jlmap"), (43.8171, 125.3235, (10, 8, 12))),
    (("山东", "sdmap"), (36.6512, 117.1201, (10, 8, 12))),
    (("新疆", "xjmap"), (43.8256, 87.6168, (10, 8, 12))),
    (("江苏", "jsmap"), (32.0603, 118.7969, (10, 8, 12))),
    (("浙江", "zjmap"), (30.2741, 120.1551, (10, 8, 12))),
    (("湖北", "hbmap"), (30.5928, 114.3055, (10, 8, 12))),
    (("湖南", "hnmap"), (28.2282, 112.9388, (10, 8, 12))),
    (("贵州", "gzmap"), (26.6470, 106.6302, (10, 8, 12))),
    (("重庆", "cqmap", "数字重庆"), (29.5630, 106.5516, (11, 10, 12))),
    (("台湾", "nlsc.gov.tw", "taiwan"), (25.0330, 121.5654, (11, 10, 12))),
    (("香港", "landsd.gov.hk", "hong kong", "hongkong"), (22.3193, 114.1694, (12, 11, 13))),
    (("日本", "gsi.go.jp", "japan"), (35.6762, 139.6503, (10, 8, 12))),
    (("新加坡", "onemap.gov.sg", "singapore"), (1.3521, 103.8198, (12, 11, 13))),
    (("瑞士", "swisstopo", "geo.admin.ch"), (46.9480, 7.4474, (10, 8, 12))),
    (("奥地利", "basemap.at", "wien.gv.at"), (48.2082, 16.3738, (10, 8, 12))),
    (("法国", "geoportail", "ign.fr", "geopf.fr"), (48.8566, 2.3522, (10, 8, 12))),
    (("挪威", "kartverket", "norgeskart"), (59.9139, 10.7522, (10, 8, 12))),
    (("西班牙", "ign.es"), (40.4168, -3.7038, (10, 8, 12))),
    (("波兰", "geoportal.gov.pl"), (52.2297, 21.0122, (10, 8, 12))),
    (("usgs", "nationalmap", "us_"), (38.9072, -77.0369, (10, 8, 6))),
    (("ordnance", "os.uk", "nls.uk"), (51.5074, -0.1278, (10, 8, 6))),
    (("germany", "openstreetmap.de", "bkg.bund.de", "basemap.de"), (52.5200, 13.4050, (10, 8, 12))),
    (("nl.", "pdok.nl", "netherlands"), (52.3676, 4.9041, (10, 8, 12))),
    (("openflightmaps", "newaydata.com"), (48.8566, 2.3522, (8, 7, 9))),
    (("wdpa", "unep-wcmc.org", "globalforestwatch"), (39.9042, 116.4074, (6, 5, 7))),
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


def choose_probe_targets(src: MapSource) -> list[tuple[float, float, int]]:
    """Select up to 3 (lat, lon, zoom) probe targets tailored to the source's coverage & zoom range."""
    hay = f"{src.name} {src.group} {src.host} {src.url_path} {src.region}".lower()
    targets: list[tuple[float, float, int]] = []

    def _clamp_z(z: int) -> int:
        return max(src.min_zoom, min(src.max_zoom, z))

    for keywords, (lat, lon, zooms) in REGIONAL_PROBES:
        if any(k in hay for k in keywords):
            for z in zooms:
                cz = _clamp_z(z)
                if (lat, lon, cz) not in targets:
                    targets.append((lat, lon, cz))
            return targets[:3]

    # Non-regional: test Beijing first (covers China + Global), then London/Europe (covers EU/Global)
    for lat, lon, zooms in DEFAULT_PROBE_COORDS:
        for z in zooms:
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
) -> tuple[int, bytes, int]:
    """Fetch tile status + first 4 KB bytes + reported/measured byte size."""
    with urllib.request.urlopen(req, timeout=timeout, context=context) as resp:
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
) -> ProbeResult:
    """Verify live tile availability for a single MapSource by fetching a real raster tile."""
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if src.requires_key:
        return ProbeResult(alive=False, error="requires_api_key", verified_at=now_iso)

    host_key = src.host.lower()
    if dead_hosts is not None and sem_lock is not None:
        with sem_lock:
            cached_err = dead_hosts.get(host_key)
        if cached_err:
            return ProbeResult(alive=False, error=f"host_unreachable:{cached_err}", verified_at=now_iso)

    targets = choose_probe_targets(src)
    last_err = "no_targets"
    last_status: int | None = None
    last_url = ""

    # Acquire per-host semaphore to avoid tripping tile-server rate limits
    sem: threading.Semaphore | None = None
    if host_semaphores is not None and sem_lock is not None:
        with sem_lock:
            sem = host_semaphores.get(host_key)
            if sem is None:
                sem = threading.Semaphore(max_per_host)
                host_semaphores[host_key] = sem

    ssl_strict = _SSL_STRICT
    ssl_relaxed = _SSL_RELAXED

    for lat, lon, z in targets:
        x, y = latlon_to_xyz(lat, lon, z, src.projection)
        url = render_tile_url(src, x, y, z)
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
                status, body, tile_len = _read_probe_tile(req, timeout, ssl_strict)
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
            last_status = exc.code
            last_err = f"http_{exc.code}"
            # 401/403/410 won't succeed at another zoom/coordinate — fail fast
            if exc.code in (401, 403, 410):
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
) -> list[MapSource]:
    """Concurrently verify liveness for all sources, mutating their health fields in-place."""
    host_semaphores: dict[str, threading.Semaphore] = {}
    dead_hosts: dict[str, str] = {}
    host_timeouts: dict[str, int] = {}
    sem_lock = threading.Lock()
    total = len(sources)
    completed = 0

    with ThreadPoolExecutor(max_workers=max(1, max_workers)) as pool:
        future_map = {
            pool.submit(
                probe_source,
                src,
                timeout,
                host_semaphores,
                sem_lock,
                max_per_host,
                dead_hosts,
                host_timeouts,
            ): src
            for src in sources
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
