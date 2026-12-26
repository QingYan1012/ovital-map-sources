"""URL canonicalization, smart deduplication, categorization, and deterministic map_id allocation."""

from __future__ import annotations

import json
import re
import urllib.parse
from pathlib import Path
from typing import Any, Iterable

from .models import (
    MAX_CUSTOM_MAP_ID,
    MIN_CUSTOM_MAP_ID,
    MapSource,
)
from .secrets import contains_private_secret, redact_url_secrets, should_exclude_from_live_publish

# Canonical category definitions (ordered for display and .ovmap pack generation)
CATEGORIES: list[tuple[str, str, str]] = [
    ("china-mainstream", "国内主流（高德 / 腾讯 / 百度）", "01-china-mainstream.ovmap"),
    ("satellite-imagery", "高清卫星与遥感影像", "02-satellite-imagery.ovmap"),
    ("outdoor-topo", "户外地形 / 等高线 / 徒步骑行", "03-outdoor-topo.ovmap"),
    ("vector-street", "全球矢量底图 / 暗黑极简", "04-vector-street.ovmap"),
    ("overlays-thematic", "透明叠加图层（路网 / 铁路 / 海图 / 境界）", "05-overlays-thematic.ovmap"),
    ("asia-pacific-official", "港澳台与亚太 / 欧美官方测绘", "06-asia-pacific-official.ovmap"),
    ("tianditu-provincial", "天地图与国内省市政务节点", "07-tianditu-provincial.ovmap"),
    ("historical-imagery", "历史影像图源", "08-historical-imagery.ovmap"),
]

CATEGORY_LABELS: dict[str, str] = {cid: label for cid, label, _ in CATEGORIES}
CATEGORY_FILENAMES: dict[str, str] = {cid: fname for cid, _, fname in CATEGORIES}

_VAR_NORMALIZE_RE = re.compile(
    r"\{\$(?:serverpart)\}|\{s\}|(?<=^[a-zA-Z])[0-7](?=\.)|(?<=^mt)[0-3](?=\.)"
)
_DIGIT_SUBDOMAIN_RE = re.compile(r"^([a-zA-Z_-]+?)(\d+)(\..+)$")
_LETTER_SUBDOMAIN_RE = re.compile(r"^([a-d])(\..+)$")

# Query parameters that are purely cache-busters or benign cosmetic defaults
_VOLATILE_QUERY_KEYS = frozenset({"_ts", "t", "timestamp", "v", "version", "og"})
# Gaode satellite style=6 ignores these extras; style=7/8 do not, so keep them elsewhere.
_GAODE_STYLE6_OPTIONAL_KEYS = frozenset({"lang", "size", "scale"})
_HISTORICAL_PATH_MARKERS = (
    "ort_riku",
    "ort_old",
    "ort_usa",
    "/gazo1/",
    "/gazo2/",
    "/gazo3/",
    "/gazo4/",
    "nendophoto",
    "zeitreihen",
)
_HISTORICAL_NAME_MARKERS = (
    "历史卫星",
    "历史影像",
    "空中写真:19",
    "journeythroughtime",
    "zeitreihen",
)
_DATED_HISTORICAL_YEAR_RE = re.compile(r"(?:19\d{2}|20(?:0\d|1\d|2[0-4]))")


def normalize_host_signature(host: str) -> str:
    """Collapse load-balanced hostnames (mt0/mt1/mt{$serverpart}, a./b./{$serverpart}.) to one canonical key."""
    h = host.strip().lower().rstrip(".")
    h = h.replace("{$serverpart}", "{s}")
    # Collapse well-known equivalent mirror hostnames
    if h == "services.arcgisonline.com":
        h = "server.arcgisonline.com"
    elif h == "{s}.tile.openstreetmap.org":
        h = "tile.openstreetmap.org"
    # Collapse single-letter subdomain a.tile.x -> {s}.tile.x
    m = _LETTER_SUBDOMAIN_RE.match(h)
    if m:
        h = "{s}" + m.group(2)
        if h == "{s}.tile.openstreetmap.org":
            h = "tile.openstreetmap.org"
    else:
        # Collapse numeric prefix subdomain like mt0.google.com, webst01.is.autonavi.com, p2.map.gtimg.com, t3.tianditu.gov.cn
        m2 = _DIGIT_SUBDOMAIN_RE.match(h)
        if m2 and m2.group(1) in {
            "mt", "khm", "khms", "t", "p", "rt", "r", "wprd", "webst", "webrd",
            "online", "maponline", "tile", "tiles", "server", "ecn.t", "s", "a",
        }:
            h = f"{m2.group(1)}{{s}}{m2.group(3)}"
    # Collapse ecn.t0.tiles.virtualearth.net / ecn.dynamic.t{$serverpart}.tiles.virtualearth.net
    h = re.sub(r"\.t(?:\{s\}|\d)\.", ".t{s}.", h)
    # Collapse leading zero in Amap/AutoNavi subdomains: webst0{s} == webst{s}
    h = re.sub(r"^(wprd|webst|webrd)0?\{s\}\.", r"\1{s}.", h)
    return h


def normalize_path_signature(url_path: str, host: str = "") -> str:
    """Normalize tile URL path and query params for semantic duplicate detection."""
    parsed = urllib.parse.urlsplit(url_path.strip())
    path = parsed.path
    # ArcGIS REST paths are case-insensitive on /ArcGIS/ vs /arcgis/
    if "/arcgis/rest/services/" in path.lower():
        path = re.sub(r"(?i)^/arcgis/rest/services/", "/arcgis/rest/services/", path)
    # Normalize variable placeholders to canonical form
    path = (
        path.replace("{$x}", "{x}")
        .replace("{$y}", "{y}")
        .replace("{$y!}", "{-y}")
        .replace("{$z}", "{z}")
        .replace("{$serverpart}", "{s}")
    )
    # Sort query parameters deterministically, stripping non-semantic cache versions
    q_pairs = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    drop_gaode_style6_extras = _is_gaode_style6(host, path, q_pairs)
    filtered = sorted(
        (
            k.lower(),
            v.replace("{$x}", "{x}")
            .replace("{$y}", "{y}")
            .replace("{$y!}", "{-y}")
            .replace("{$z}", "{z}")
            .replace("{$serverpart}", "{s}"),
        )
        for k, v in q_pairs
        if not (k.lower() in _VOLATILE_QUERY_KEYS and k != "T")
        and not (drop_gaode_style6_extras and k.lower() in _GAODE_STYLE6_OPTIONAL_KEYS)
    )
    norm_query = urllib.parse.urlencode(filtered, safe="{}$/-!:")
    return f"{path}?{norm_query}" if norm_query else path


def _is_gaode_style6(host: str, path: str, q_pairs: list[tuple[str, str]]) -> bool:
    """Return True only for AutoNavi satellite style=6 endpoints."""
    hay = f"{host} {path}".lower()
    if "autonavi.com" not in hay and "amap.com" not in hay:
        return False
    return any(k.lower() == "style" and v.strip() == "6" for k, v in q_pairs)


def canonical_key(src: MapSource) -> str:
    """Return a scheme-agnostic canonical deduplication key for a MapSource."""
    host_sig = normalize_host_signature(src.host)
    path_sig = normalize_path_signature(src.url_path, host=src.host)
    default_port = 443 if src.use_https else 80
    port_suffix = "" if src.port == default_port else f":{src.port}"
    return f"{host_sig}{port_suffix}{path_sig}"


def is_historical_imagery(src: MapSource) -> bool:
    """Return True for dated historical satellite / aerial / time-series imagery."""
    hay = f"{src.name} {src.group} {src.host} {src.url_path}".lower()
    if src.category == "historical-imagery":
        return True
    if any(marker in hay for marker in _HISTORICAL_PATH_MARKERS) or any(
        marker in hay for marker in _HISTORICAL_NAME_MARKERS
    ):
        return True
    if "wayback" in hay and "最新" not in src.name:
        return True
    if not (src.is_satellite or any(k in hay for k in ("aerial", "ortho", "imagery", "dop", "航拍", "影像", "空中写真", "orthophoto"))):
        return False
    if any(k in hay for k in ("2025", "2026", "最新", "current", "seamlessphoto", "swissimage")):
        return False
    return bool(_DATED_HISTORICAL_YEAR_RE.search(src.name) or _DATED_HISTORICAL_YEAR_RE.search(src.notes or ""))


def classify_category(src: MapSource) -> str:
    """Assign a consistent, user-friendly category based on host, group, and flags."""
    if src.category in CATEGORY_LABELS and src.origin == "curated":
        return src.category

    hay = f"{src.name} {src.group} {src.host} {src.url_path}".lower()

    if is_historical_imagery(src):
        return "historical-imagery"
    if any(k in hay for k in ("tianditu", "天地图", "ynmap", "xmmap", "数字重庆", "cqmap", "sdmap", "zjmap", "jsmap", "hbmap", "hnmap", "fjmap", "gzmap", "xjmap", "jlmap", "218.2.231.245")):
        return "tianditu-provincial"
    if any(k in hay for k in ("autonavi", "amap", "高德", "gtimg", "map.qq.com", "腾讯", "bdimg", "baidu", "百度")):
        if any(k in hay for k in ("demtiles", "地形")):
            return "outdoor-topo"
        if src.is_overlay or any(k in hay for k in ("注记", "标注", "路网无底", "路网小字体", "label", "style=8")):
            if "webrd" not in hay:
                return "overlays-thematic"
        return "china-mainstream"
    if any(k in hay for k in ("nlsc.gov.tw", "landsd.gov.hk", "gsi.go.jp", "onemap.gov.sg", "swisstopo", "geo.admin.ch", "basemap.at", "geoportail", "kartverket", "ign.es", "台湾", "香港", "日本", "新加坡", "瑞士", "奥地利", "法国")):
        return "asia-pacific-official"
    if any(k in hay for k in ("strava", "heatmap", "reference", "overlay", "注记", "标注", "boundary", "boundaries", "transportation", "navigation_charts", "railway", "openseamap", "waymarked", "seamark", "水系", "地铁", "叠加")):
        return "overlays-thematic"
    if any(k in hay for k in ("topo", "terrain", "physical_map", "shaded_relief", "hillshade", "cyclosm", "cycle", "hiking", "outdoor", "natgeo", "lyrs=p", "lyrs=t", "等高线", "地形", "徒步", "骑行", "山体")):
        return "outdoor-topo"
    if any(k in hay for k in ("canvas", "gray_base", "ocean_base", "street_map", "memomaps", "公共交通", "夜景", "cstl=vbd", "lyrs=m", "dark_all", "light_all", "voyager")):
        return "vector-street"
    if src.is_overlay:
        return "overlays-thematic"
    if src.is_satellite or any(k in hay for k in ("world_imagery", "satellite", "imagery", "aerial", "sate", "lyrs=s", "lyrs=y", "s2maps", "sentinel", "gibs", "earthdata", "digitalglobe", "maxar", "卫星", "影像", "航拍", "正射")):
        return "satellite-imagery"
    return "vector-street"


def _source_quality_score(src: MapSource) -> tuple[int, int, int, int, int]:
    """Higher tuple wins when merging duplicate map sources."""
    return (
        1 if src.origin == "curated" else 0,
        1 if src.use_https else 0,
        1 if src.serverpart_end > 0 else 0,
        1 if any("\u4e00" <= ch <= "\u9fff" for ch in src.name) else 0,
        src.max_zoom,
    )


CHINA_DIRECT_HOST_MARKERS: tuple[str, ...] = (
    "autonavi.com",
    "gtimg.com",
    "map.qq.com",
    "tianditu.gov.cn",
    "arcgisonline.com",
    "arcgis.com",
    "virtualearth.net",
    "geoq.cn",
    "geodata.gov.hk",
    "218.2.231.245",
    "ynmap.cn",
    "bdimg.com",
)


def classify_network_route(src: MapSource) -> str:
    """Classify whether a tile source is directly reachable from mainland China or requires overseas access."""
    host_low = src.host.lower()
    if any(marker in host_low for marker in CHINA_DIRECT_HOST_MARKERS):
        return "china-direct"
    return "overseas"


def _merge_preserve_map_id(winner: MapSource, loser: MapSource) -> None:
    """Keep curated_rank/notes and never drop a previously assigned map_id."""
    winner.curated_rank = min(winner.curated_rank, loser.curated_rank)
    if not winner.notes and loser.notes:
        winner.notes = loser.notes
    if winner.map_id <= 0 and loser.map_id > 0:
        winner.map_id = loser.map_id


def deduplicate_sources(sources: Iterable[MapSource]) -> tuple[list[MapSource], int]:
    """Deduplicate sources by canonical endpoint key, keeping best metadata.

    Also strips any upstream source carrying leaked third-party private secrets (e.g. Mapbox sk.eyJ)
    so they are never probed, tracked in source_health.json, or blocked by GitHub Push Protection.

    Returns (unique_sources, removed_duplicate_count).
    """
    best_by_key: dict[str, MapSource] = {}
    removed = 0

    for src in sources:
        if not src.host or not src.url_path:
            continue
        if contains_private_secret(src.url_path) or contains_private_secret(src.host):
            removed += 1
            continue
        if should_exclude_from_live_publish(src.host, src.url_path, origin=src.origin):
            removed += 1
            continue
        key = canonical_key(src)
        existing = best_by_key.get(key)
        if existing is None:
            best_by_key[key] = src
            continue

        removed += 1
        if _source_quality_score(src) > _source_quality_score(existing):
            _merge_preserve_map_id(src, existing)
            best_by_key[key] = src
        else:
            _merge_preserve_map_id(existing, src)

    unique = list(best_by_key.values())
    for s in unique:
        s.category = classify_category(s)
        s.network_route = classify_network_route(s)

    # Sort deterministically: curated rank -> category order -> name
    cat_order = {cid: idx for idx, (cid, _, _) in enumerate(CATEGORIES)}
    unique.sort(key=lambda s: (cat_order.get(s.category, 99), s.curated_rank, s.name.lower()))
    return unique, removed


def identity_key(src: MapSource) -> str:
    """Stable identity key for map_id persistence (secrets redacted so key rotation does not churn)."""
    return redact_url_secrets(canonical_key(src))


def load_map_id_registry(path: Path | None) -> dict[str, Any]:
    """Load persistent canonical_key -> map_id registry."""
    if not path or not path.exists():
        return {"schema_version": "1.0", "next_id_hint": MIN_CUSTOM_MAP_ID, "ids": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {"schema_version": "1.0", "next_id_hint": MIN_CUSTOM_MAP_ID, "ids": {}}
    if not isinstance(data, dict):
        return {"schema_version": "1.0", "next_id_hint": MIN_CUSTOM_MAP_ID, "ids": {}}
    ids_raw = data.get("ids") or {}
    ids: dict[str, int] = {}
    if isinstance(ids_raw, dict):
        for k, v in ids_raw.items():
            try:
                mid = int(v)
            except Exception:
                continue
            if mid > 0:
                ids[redact_url_secrets(str(k))] = mid
    next_hint = int(data.get("next_id_hint") or MIN_CUSTOM_MAP_ID)
    return {"schema_version": "1.0", "next_id_hint": next_hint, "ids": ids}


def save_map_id_registry(path: Path, registry: dict[str, Any]) -> None:
    """Persist map_id registry. Retired IDs remain in the file and are never reused."""
    path.parent.mkdir(parents=True, exist_ok=True)
    ids = registry.get("ids") or {}
    payload = {
        "schema_version": "1.0",
        "next_id_hint": int(registry.get("next_id_hint") or MIN_CUSTOM_MAP_ID),
        "ids": {str(k): int(v) for k, v in sorted(ids.items(), key=lambda kv: (int(kv[1]), str(kv[0])))},
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def assign_map_ids(
    sources: list[MapSource],
    start_id: int = MIN_CUSTOM_MAP_ID,
    registry: dict[str, Any] | None = None,
    registry_path: Path | None = None,
) -> list[MapSource]:
    """Assign unique OvitalMap custom map IDs with cross-build stability.

    When registry / registry_path is provided, existing canonical keys keep their historical
    IDs forever; new keys receive never-used IDs; retired IDs are not recycled.
    """
    reg = registry if registry is not None else load_map_id_registry(registry_path)
    ids: dict[str, int] = dict(reg.get("ids") or {})
    # Keep date-pinned NASA backups outside the dynamic subscription ID pool.
    from .nasa_latest import PRODUCTS
    used: set[int] = set(int(v) for v in ids.values()) | set(PRODUCTS)
    next_id = max(MIN_CUSTOM_MAP_ID, int(start_id), int(reg.get("next_id_hint") or MIN_CUSTOM_MAP_ID))

    def _alloc() -> int:
        nonlocal next_id
        # Prefer 200-799 so composite pack IDs 800-899 stay reserved.
        candidates = list(range(max(MIN_CUSTOM_MAP_ID, next_id), 800))
        candidates.extend(range(900, MAX_CUSTOM_MAP_ID + 1))
        for cand in candidates:
            if cand not in used:
                used.add(cand)
                next_id = cand + 1
                return cand
        allocated = max(used, default=MAX_CUSTOM_MAP_ID) + 1
        used.add(allocated)
        next_id = allocated + 1
        return allocated

    for src in sources:
        key = identity_key(src)
        if key in ids:
            src.map_id = int(ids[key])
            used.add(src.map_id)
            continue
        preferred = src.map_id
        if MIN_CUSTOM_MAP_ID <= preferred <= MAX_CUSTOM_MAP_ID and preferred not in used:
            src.map_id = preferred
            used.add(preferred)
            ids[key] = preferred
            continue
        src.map_id = _alloc()
        ids[key] = src.map_id

    reg["ids"] = ids
    reg["next_id_hint"] = max(int(reg.get("next_id_hint") or MIN_CUSTOM_MAP_ID), next_id)
    if registry_path is not None:
        save_map_id_registry(registry_path, reg)
    return sources
