"""Dynamic upstream tile version tracker for Google (kh/v), Bing (g=), and EOX Sentinel-2.

Prevents version-pinned tile endpoints from silently expiring (e.g. Google retiring `kh/v=992`
once `kh/v=1017` rolls out, or Bing bumping `g=` generation numbers) by probing the live
highest valid version on every scheduled build and injecting it into curated & composite packs.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from .models import MapSource
from .prober import DEFAULT_USER_AGENT, detect_image_mime

DEFAULT_GOOGLE_KH_VERSION = 1017
DEFAULT_BING_GENERATION = 15000
DEFAULT_SENTINEL2_YEAR = 2025

_KH_VERSION_RE = re.compile(r"(/kh/v=)(\d+)")
_BING_GEN_RE = re.compile(r"([?&]g=)(\d+)")
_S2_YEAR_PATH_RE = re.compile(r"(s2cloudless-)(\d{4})(_3857)")
_S2_YEAR_NAME_RE = re.compile(r"\(20\d{2}\)")

# Probe function signature: (url, timeout) -> bool (True iff HTTP 200 and valid raster image)
TileProbeFn = Callable[[str, float], bool]


@dataclass(slots=True)
class LiveVersions:
    google_kh_version: int = DEFAULT_GOOGLE_KH_VERSION
    bing_generation: int = DEFAULT_BING_GENERATION
    sentinel2_year: int = DEFAULT_SENTINEL2_YEAR
    checked_at: str = ""
    probed: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "LiveVersions":
        def _pos_int(val: Any, default: int) -> int:
            try:
                n = int(val)
                return n if n > 0 else default
            except (TypeError, ValueError):
                return default

        return cls(
            google_kh_version=_pos_int(data.get("google_kh_version"), DEFAULT_GOOGLE_KH_VERSION),
            bing_generation=_pos_int(data.get("bing_generation"), DEFAULT_BING_GENERATION),
            sentinel2_year=_pos_int(data.get("sentinel2_year"), DEFAULT_SENTINEL2_YEAR),
            checked_at=str(data.get("checked_at", "")),
            probed=bool(data.get("probed", False)),
        )


def _default_tile_alive(url: str, timeout: float = 5.0) -> bool:
    """Return True iff `url` returns HTTP 200 with real raster image magic bytes."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": DEFAULT_USER_AGENT,
            "Accept": "image/jpeg,image/png,image/webp,image/*,*/*;q=0.8",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return False
            chunk = resp.read(256)
            return bool(detect_image_mime(chunk))
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def detect_latest_google_kh_version(
    seed_version: int = DEFAULT_GOOGLE_KH_VERSION,
    timeout: float = 5.0,
    probe_fn: TileProbeFn | None = None,
) -> int:
    """Find the highest currently live Google Earth `kh/v=<N>` tile version."""
    probe = probe_fn or _default_tile_alive
    base_v = max(900, int(seed_version))

    def _is_live(v: int) -> bool:
        return probe(f"https://khms0.google.com/kh/v={v}&x=843&y=388&z=10", timeout)

    # 1. If seed is alive, walk upward linearly (Google keeps ~3 adjacent versions live)
    if _is_live(base_v):
        cur = base_v
        for _ in range(30):
            if _is_live(cur + 1):
                cur += 1
            else:
                break
        return cur

    # 2. Seed was retired: step upward in increments of 3 (within the ~3-version window)
    found: int | None = None
    for step in range(3, 180, 3):
        cand = base_v + step
        if _is_live(cand):
            found = cand
            break

    # 3. Fallback: try slightly below seed in case of temporary rollback
    if found is None:
        for delta in (1, 2, 3, 5):
            if _is_live(base_v - delta):
                return base_v - delta
        return base_v

    # Refine to the top of the discovered window
    cur = found
    for _ in range(10):
        if _is_live(cur + 1):
            cur += 1
        else:
            break
    return cur


def detect_latest_bing_generation(
    seed_gen: int = DEFAULT_BING_GENERATION,
    timeout: float = 5.0,
    probe_fn: TileProbeFn | None = None,
) -> int:
    """Binary-search the highest currently valid Bing Maps `g=<gen>` generation parameter."""
    probe = probe_fn or _default_tile_alive
    base_g = max(10000, int(seed_gen))

    def _is_live(g: int) -> bool:
        return probe(f"https://ecn.t0.tiles.virtualearth.net/tiles/a1321222211.jpeg?g={g}", timeout)

    lo = base_g
    if not _is_live(lo):
        # Fallback anchors in case seed overshot or changed
        for anchor in (14800, 14000, 15000, 15500, 16000):
            if _is_live(anchor):
                lo = anchor
                break
        else:
            return base_g

    # Exponentially bracket the upper bound (Bing returns HTTP 400 past current generation)
    step = 128
    hi = lo + step
    while step <= 4096 and _is_live(hi):
        lo = hi
        step *= 2
        hi = lo + step

    # Binary search [lo, hi) for exact highest valid g
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _is_live(mid):
            lo = mid
        else:
            hi = mid
    return lo


def detect_latest_sentinel2_year(
    seed_year: int = DEFAULT_SENTINEL2_YEAR,
    timeout: float = 5.0,
    probe_fn: TileProbeFn | None = None,
) -> int:
    """Detect the newest live annual EOX Sentinel-2 Cloudless WMTS mosaic year."""
    probe = probe_fn or _default_tile_alive
    cur_year = max(datetime.now(timezone.utc).year, int(seed_year))
    for yr in range(cur_year, 2022, -1):
        url = (
            f"https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-{yr}_3857/"
            "default/GoogleMapsCompatible/10/388/843.jpg"
        )
        if probe(url, timeout):
            return yr
    return int(seed_year)


def load_live_versions(path: Path | None) -> LiveVersions:
    if not path or not path.exists():
        return LiveVersions()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return LiveVersions.from_dict(data) if isinstance(data, dict) else LiveVersions()
    except Exception:
        return LiveVersions()


def save_live_versions(path: Path, versions: LiveVersions) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(versions.to_dict(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def refresh_live_versions(
    seed_path: Path | None = None,
    skip_probe: bool = False,
    timeout: float = 5.0,
    probe_fn: TileProbeFn | None = None,
) -> LiveVersions:
    """Concurrently refresh all upstream version numbers (Google kh/v, Bing g=, Sentinel-2 year)."""
    seed = load_live_versions(seed_path)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if skip_probe:
        seed.checked_at = now_iso
        seed.probed = False
        return seed

    with ThreadPoolExecutor(max_workers=3) as pool:
        f_kh = pool.submit(detect_latest_google_kh_version, seed.google_kh_version, timeout, probe_fn)
        f_bg = pool.submit(detect_latest_bing_generation, seed.bing_generation, timeout, probe_fn)
        f_s2 = pool.submit(detect_latest_sentinel2_year, seed.sentinel2_year, timeout, probe_fn)
        return LiveVersions(
            google_kh_version=f_kh.result(),
            bing_generation=f_bg.result(),
            sentinel2_year=f_s2.result(),
            checked_at=now_iso,
            probed=True,
        )


def apply_live_versions_to_url(host: str, url_path: str, versions: LiveVersions) -> str:
    """Rewrite version parameters in a tile `url_path` to the latest live-verified versions."""
    h_low = host.lower()
    updated = url_path
    if "khms" in h_low or "khm" in h_low:
        updated = _KH_VERSION_RE.sub(rf"\g<1>{versions.google_kh_version}", updated)
    if "virtualearth.net" in h_low:
        updated = _BING_GEN_RE.sub(rf"\g<1>{versions.bing_generation}", updated)
    if "eox.at" in h_low and "s2cloudless-" in updated:
        updated = _S2_YEAR_PATH_RE.sub(rf"\g<1>{versions.sentinel2_year}\g<3>", updated)
    return updated


def apply_live_versions(sources: list[MapSource], versions: LiveVersions) -> int:
    """In-place upgrade Google kh/v, Bing g=, and Sentinel-2 year across a list of MapSources."""
    updated_count = 0
    for src in sources:
        new_path = apply_live_versions_to_url(src.host, src.url_path, versions)
        if new_path != src.url_path:
            src.url_path = new_path
            updated_count += 1
        if "eox.at" in src.host.lower() and "s2cloudless-" in src.url_path:
            new_name = _S2_YEAR_NAME_RE.sub(f"({versions.sentinel2_year})", src.name)
            if new_name != src.name:
                src.name = new_name
    return updated_count
