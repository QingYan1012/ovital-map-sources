"""Multi-source collector pulling publicly available OvitalMap & XYZ tile sources across the web.

Upstreams supported:
  1. Local curated 2026 registry (`data/curated_sources.json`)
  2. GitHub `soneverdance/ovital` (native .ovmap files decoded directly)
  3. GitHub `geopandas/xyzservices` (`provider_sources/xyzservices-providers.json`)
  4. GitHub `htoooth/Leaflet.ChineseTmsProviders` (`src/leaflet.ChineseTmsProviders.js`)
  5. Optional additional public .ovmap URLs or local .ovmap files
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from .models import (
    FMT_JPG,
    FMT_PNG,
    PROJ_LATLON,
    PROJ_WEBMERCATOR_CHINA,
    PROJ_WEBMERCATOR_GLOBAL,
    MapSource,
    parse_serverpart_range,
)
from .tile_paths import normalize_template, valid_tokens
from .intake import Intake, reject
from .normalize import infer_known_projection, normalize_sources
from .ovmap_codec import decode_ovmap

UA_HEADERS = {
    "User-Agent": "ovital-map-sources-collector/1.0 (+https://github.com/QingYan1012/ovital-map-sources)",
    "Accept": "application/vnd.github+json,*/*",
}

# Known public .ovmap files in soneverdance/ovital (used as fallback if api.github.com rate-limits)
SONEVERDANCE_REPO = "soneverdance/ovital"
SONEVERDANCE_FALLBACK_FILES: list[str] = [
    "ARCGIS系列32种.ovmap",
    "Bing系列6种.ovmap",
    "Here系列3种.ovmap",
    "MAPBOX系列5种.ovmap",
    "Maxar系列2种.ovmap",
    "OSM系列6种.ovmap",
    "天地图云南分站33种.ovmap",
    "天地图厦门分站29种.ovmap",
    "天地图吉林分站25种.ovmap",
    "天地图国家节点27种.ovmap",
    "天地图山东分站13种.ovmap",
    "天地图新疆分站3种.ovmap",
    "天地图江苏分站8种.ovmap",
    "天地图浙江分站4种.ovmap",
    "天地图湖北分站8种.ovmap",
    "天地图湖南分站8种.ovmap",
    "天地图福建分站10种.ovmap",
    "天地图贵州分站8种.ovmap",
    "数字重庆9种.ovmap",
    "智图系列23种.ovmap",
    "腾讯地图5种.ovmap",
    "高德地图3种.ovmap",
]
XYZSERVICES_RAW_URL = (
    "https://raw.githubusercontent.com/geopandas/xyzservices/main/provider_sources/xyzservices-providers.json"
)
CHINESE_TMS_RAW_URL = (
    "https://raw.githubusercontent.com/htoooth/Leaflet.ChineseTmsProviders/master/src/leaflet.ChineseTmsProviders.js"
)

# Placeholders indicating an API key / token is required from the end user
_KEY_PLACEHOLDER_RE = re.compile(
    r"\{(?:apikey|api_key|accessToken|access_token|token|key|id|app_id|app_code|subscriptionKey|insert[^}]*)\}",
    re.IGNORECASE,
)


def _http_get(url: str, timeout: float = 12.0, retries: int = 1) -> bytes:
    headers = dict(UA_HEADERS)
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"

    # Build candidate URLs: if raw.githubusercontent.com fails, auto-fallback to jsDelivr CDN
    candidates = [url]
    m_raw = re.match(r"^https://raw\.githubusercontent\.com/([^/]+/[^/]+)/([^/]+)/(.+)$", url)
    if m_raw:
        candidates.append(f"https://cdn.jsdelivr.net/gh/{m_raw.group(1)}@{m_raw.group(2)}/{m_raw.group(3)}")

    last_exc: Exception | None = None
    for cand in candidates:
        for attempt in range(retries + 1):
            try:
                req = urllib.request.Request(cand, headers=headers)
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    return resp.read()
            except Exception as exc:
                last_exc = exc
                if attempt < retries:
                    time.sleep(0.4)
    assert last_exc is not None
    raise last_exc


def load_curated_sources(path: Path) -> list[MapSource]:
    """Load curated 2026 mainstream & regional sources from JSON."""
    if not path.exists():
        return []
    raw_list = json.loads(path.read_text(encoding="utf-8"))
    sources: list[MapSource] = []
    for idx, item in enumerate(raw_list):
        sp_s, sp_e = parse_serverpart_range(item.get("serverpart"))
        use_https = bool(item.get("use_https", True))
        port = int(item.get("port", 443 if use_https else 80))
        fmt_str = str(item.get("format", "png")).lower()
        img_fmt = FMT_JPG if fmt_str in ("jpg", "jpeg") else FMT_PNG
        sources.append(
            MapSource(
                name=item["name"],
                host=item["host"],
                url_path=item["url_path"],
                group=item.get("group", "精选图源"),
                category=item.get("category", "vector-street"),
                map_id=int(item.get("map_id", 0)),
                overlay_id_1=int(item.get("overlay_id_1", 0) or 0),
                overlay_id_2=int(item.get("overlay_id_2", 0) or 0),
                min_zoom=int(item.get("min_zoom", 1)),
                max_zoom=int(item.get("max_zoom", 18)),
                projection=int(item.get("projection", PROJ_WEBMERCATOR_GLOBAL)),
                image_format=img_fmt,
                port=port,
                use_https=use_https,
                serverpart_start=sp_s,
                serverpart_end=sp_e,
                tile_size=int(item.get("tile_size", 256)),
                is_satellite=bool(item.get("is_satellite", False)),
                is_overlay=bool(item.get("is_overlay", False)),
                origin="curated",
                region=item.get("region", "global"),
                curated_rank=int(item.get("curated_rank", idx + 1)),
                requires_key=bool(item.get("requires_key", False)),
                notes=item.get("notes", ""),
                referer=item.get("referer", ""),
            )
        )
    return sources


def convert_xyz_url_to_ovital(
    url_template: str,
    subdomains: str | list[str] | None = None,
    variant_vars: dict[str, Any] | None = None,
) -> tuple[str, int, bool, str, tuple[int, int]] | None:
    """Convert a Leaflet/XYZ URL template into Ovital (host, port, use_https, url_path, serverpart)."""
    url = normalize_template(url_template.strip())
    if not url:
        return None
    if url.startswith("//"):
        url = "https:" + url

    # Substitute known provider template vars (e.g. {variant}, {ext}, {time}, {format}, {style}, {r})
    subs = dict(variant_vars or {})
    subs.setdefault("r", "")
    for k, v in subs.items():
        if k in ("x", "y", "z", "s", "q", "-y"):
            continue
        if isinstance(v, (str, int, float)):
            url = url.replace(f"{{{k}}}", str(v))

    # Reject if required API key placeholder remains
    if _KEY_PLACEHOLDER_RE.search(url):
        return None

    if not valid_tokens(url):
        return None

    # Convert placeholders to Ovital syntax
    sp_pair = parse_serverpart_range(subdomains)
    if "{s}" in url:
        if sp_pair == (0, 0):
            sp_pair = (ord("a"), ord("c"))
        url = url.replace("{s}", "{$serverpart}")

    url = (
        url.replace("{x}", "{$x}")
        .replace("{y}", "{$y}")
        .replace("{-y}", "{$y!}")
        .replace("{z}", "{$z}")
        .replace("{q}", "{$x}{$y}{$z}{4}")
    )

    try:
        parsed = urllib.parse.urlsplit(url)
        if parsed.username is not None or parsed.port == 0:
            return None
    except ValueError:
        return None
    if not valid_tokens(normalize_template(parsed.path+"?"+parsed.query)):
        return None
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None

    use_https = parsed.scheme == "https"
    host_only = parsed.netloc
    port = 443 if use_https else 80
    if ":" in host_only and not host_only.endswith("]"):
        h, p_str = host_only.rsplit(":", 1)
        if p_str.isdigit():
            host_only = h
            port = int(p_str)

    path = parsed.path or "/"
    if parsed.query:
        path = f"{path}?{parsed.query}"

    return host_only, port, use_https, path, sp_pair


def collect_github_ovmap_repo(repo: str = SONEVERDANCE_REPO, timeout: float = 12.0) -> list[MapSource]:
    """Fetch and decode all .ovmap files from a public GitHub repository."""
    branch = "main"
    ovmap_paths: list[str] = []
    if repo == SONEVERDANCE_REPO:
        # Try GitHub API quickly once; immediately fall back to curated file manifest if slow/rate-limited
        try:
            raw = _http_get(
                f"https://api.github.com/repos/{repo}/git/trees/main?recursive=1",
                timeout=8.0,
                retries=0,
            )
            tree_data = json.loads(raw.decode("utf-8"))
            ovmap_paths = [
                item["path"]
                for item in tree_data.get("tree", [])
                if item.get("type") == "blob" and item["path"].lower().endswith(".ovmap")
            ]
        except Exception:
            reject("tree_fallback")
            ovmap_paths = list(SONEVERDANCE_FALLBACK_FILES)
    else:
        for candidate_branch in ("main", "master"):
            try:
                raw = _http_get(
                    f"https://api.github.com/repos/{repo}/git/trees/{candidate_branch}?recursive=1",
                    timeout=timeout,
                    retries=0,
                )
                tree_data = json.loads(raw.decode("utf-8"))
                ovmap_paths = [
                    item["path"]
                    for item in tree_data.get("tree", [])
                    if item.get("type") == "blob" and item["path"].lower().endswith(".ovmap")
                ]
                branch = candidate_branch
                break
            except Exception as exc:
                print(f"[warn] GitHub tree API failed for {repo}/{candidate_branch}: {exc}", file=sys.stderr, flush=True)
                continue
    if not ovmap_paths:
        return []

    results: list[MapSource] = []

    def _fetch_one(rel_path: str) -> list[MapSource]:
        raw_url = f"https://raw.githubusercontent.com/{repo}/{branch}/{urllib.parse.quote(rel_path)}"
        blob = _http_get(raw_url, timeout=timeout, retries=1)
        return decode_ovmap(blob, origin=f"github:{repo}/{rel_path}")

    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = {pool.submit(_fetch_one, p): p for p in ovmap_paths}
        for fut in as_completed(futs):
            try:
                results.extend(fut.result())
            except Exception as exc:
                reject("file_read_or_decode")
                print(f"[warn] Failed to fetch {futs[fut]}: {exc}", file=sys.stderr, flush=True)
                continue

    return results


def collect_xyzservices(url: str = XYZSERVICES_RAW_URL, timeout: float = 20.0) -> list[MapSource]:
    """Collect all keyless public tile providers from geopandas/xyzservices."""
    try:
        data = json.loads(_http_get(url, timeout=timeout).decode("utf-8"))
    except Exception:
        reject("upstream_unavailable")
        return []

    sources: list[MapSource] = []

    def _walk(node: dict[str, Any], prefix: str = "", defaults: dict[str, Any] | None = None) -> None:
        merged = dict(defaults or {})
        for k, v in node.items():
            if not isinstance(v, dict):
                merged[k] = v

        # Handle leaflet-providers style "variants" nesting
        if "variants" in node and isinstance(node["variants"], dict):
            base_defaults = {k: v for k, v in merged.items() if k != "variants"}
            for vname, vval in node["variants"].items():
                child_prefix = f"{prefix}.{vname}" if prefix else vname
                if isinstance(vval, str):
                    vdict = dict(base_defaults, variant=vval, name=child_prefix)
                elif isinstance(vval, dict):
                    vdict = dict(base_defaults)
                    vdict.update(vval)
                    vdict.setdefault("name", child_prefix)
                    if "options" in vval and isinstance(vval["options"], dict):
                        vdict.update(vval["options"])
                else:
                    continue
                _walk(vdict, child_prefix, base_defaults)
            return

        if "url" in merged and isinstance(merged["url"], str) and not any(
            isinstance(v, dict) and ("url" in v or "variants" in v) for v in node.values()
        ):
            full_name = merged.get("name") or prefix
            if merged.get("requires_token") or "<insert" in json.dumps(merged).lower():
                reject("requires_key")
                return
            converted = convert_xyz_url_to_ovital(
                merged["url"],
                subdomains=merged.get("subdomains"),
                variant_vars=merged,
            )
            if not converted:
                reject("unsupported_template")
                return
            host, port, use_https, path, (sp_s, sp_e) = converted
            low_path = path.lower()
            is_jpg = any(ext in low_path for ext in (".jpg", ".jpeg", "jpg", "jpeg"))
            is_sat = any(k in (full_name + " " + path).lower() for k in ("imagery", "satellite", "aerial", "ortho", "photo", "s2cloudless"))
            is_overlay = any(k in (full_name + " " + path).lower() for k in ("overlay", "label", "reference", "seamark", "railway", "waymarked", "contours", "hillshade", "boundaries", "only"))
            sources.append(
                MapSource(
                    name=full_name,
                    host=host,
                    url_path=path,
                    group=prefix.split(".")[0] if prefix else "XYZServices",
                    min_zoom=int(merged.get("min_zoom", 1)),
                    max_zoom=int(merged.get("max_zoom", 18)),
                    projection=infer_known_projection(host, path, PROJ_WEBMERCATOR_GLOBAL),
                    image_format=FMT_JPG if is_jpg else FMT_PNG,
                    port=port,
                    use_https=use_https,
                    serverpart_start=sp_s,
                    serverpart_end=sp_e,
                    tile_size=int(merged.get("tile_size", 256)),
                    is_satellite=is_sat,
                    is_overlay=is_overlay,
                    origin="github:geopandas/xyzservices",
                )
            )
            return

        for key, val in node.items():
            if isinstance(val, dict):
                child = f"{prefix}.{key}" if prefix else key
                _walk(val, child, merged)

    _walk(data)
    return sources


def collect_chinese_tms_providers(url: str = CHINESE_TMS_RAW_URL, timeout: float = 20.0) -> list[MapSource]:
    """Extract Chinese tile provider URLs from htoooth/Leaflet.ChineseTmsProviders."""
    try:
        js = _http_get(url, timeout=timeout).decode("utf-8", errors="replace")
    except Exception:
        reject("upstream_unavailable")
        return []

    sources: list[MapSource] = []
    # Match quoted URL templates containing {x}, {y}, {z}
    url_matches = re.findall(r"""['"]((?:https?:)?//[^'"\s]+\{(?:x|z)\}[^'"\s]*)['"]""", js)
    for idx, raw_url in enumerate(url_matches):
        # Skip Tianditu templates with placeholder key or Baidu custom projection
        if "{key}" in raw_url.lower() or "bdimg.com" in raw_url.lower():
            reject("requires_key_or_projection")
            continue
        sub = "1-4" if "autonavi" in raw_url else ("0-3" if "gtimg" in raw_url or "google" in raw_url else "0-7")
        converted = convert_xyz_url_to_ovital(raw_url, subdomains=sub)
        if not converted:
            reject("unsupported_template")
            continue
        host, port, use_https, path, (sp_s, sp_e) = converted
        low = (host + path).lower()
        inferred = infer_known_projection(host, path, PROJ_WEBMERCATOR_GLOBAL)
        is_gcj = inferred == PROJ_WEBMERCATOR_CHINA or "geoq" in low
        is_sat = any(k in low for k in ("style=6", "satetiles", "lyrs=s", "img_w"))
        is_overlay = any(k in low for k in ("style=8", "cia_w", "cva_w"))
        provider = (
            "高德地图" if "autonavi" in low else
            "腾讯地图" if ("gtimg" in low or "qq.com" in low) else
            "智图GeoQ" if "geoq" in low else
            "Google" if "google" in low else
            "天地图" if "tianditu" in low else
            "OSM"
        )
        sources.append(
            MapSource(
                name=f"{provider}_TMS_{idx + 1}",
                host=host,
                url_path=path,
                group=provider,
                min_zoom=1,
                max_zoom=18,
                projection=PROJ_WEBMERCATOR_CHINA if is_gcj else PROJ_WEBMERCATOR_GLOBAL,
                image_format=FMT_JPG if is_sat else FMT_PNG,
                port=port,
                use_https=use_https,
                serverpart_start=sp_s,
                serverpart_end=sp_e,
                is_satellite=is_sat,
                is_overlay=is_overlay,
                origin="github:htoooth/Leaflet.ChineseTmsProviders",
            )
        )
    return sources


def load_previous_live_sources(subscription_path: Path) -> list[MapSource]:
    """Reload previously verified live sources so temporary upstream GitHub outages never drop live tiles."""
    if not subscription_path.exists():
        return []
    try:
        data = json.loads(subscription_path.read_text(encoding="utf-8"))
    except Exception:
        reject("upstream_unavailable")
        return []

    sources: list[MapSource] = []
    for item in data.get("sources", []):
        if not isinstance(item, dict) or not item.get("host") or not item.get("url_path"):
            continue
        sp_s, sp_e = parse_serverpart_range(item.get("serverpart"))
        scheme = str(item.get("scheme", "https")).lower()
        use_https = scheme == "https"
        fmt_str = str(item.get("format", "png")).lower()
        sources.append(
            MapSource(
                name=str(item.get("name", "")),
                host=str(item.get("host", "")),
                url_path=str(item.get("url_path", "")),
                group=str(item.get("group", "综合图源")),
                category=str(item.get("category", "vector-street")),
                map_id=int(item.get("map_id", 0)),
                overlay_id_1=int(item.get("overlay_id_1", 0) or 0),
                overlay_id_2=int(item.get("overlay_id_2", 0) or 0),
                min_zoom=int(item.get("min_zoom", 1)),
                max_zoom=int(item.get("max_zoom", 18)),
                projection=int(item.get("projection_code", PROJ_WEBMERCATOR_GLOBAL)),
                image_format=FMT_JPG if fmt_str in ("jpg", "jpeg") else FMT_PNG,
                port=int(item.get("port", 443 if use_https else 80)),
                use_https=use_https,
                serverpart_start=sp_s,
                serverpart_end=sp_e,
                tile_size=int(item.get("tile_size", 256)),
                is_satellite=bool(item.get("is_satellite", False)),
                is_overlay=bool(item.get("is_overlay", False)),
                origin="previous-live" if str(item.get("origin", "")) == "curated" else str(item.get("origin", "previous-live")),
                region=str(item.get("region", "global")),
                requires_key=bool(item.get("requires_key", False)),
                notes=str(item.get("notes", "")),
            )
        )
    return sources


def collect_all(
    curated_path: Path,
    include_remote: bool = True,
    extra_ovmap_dir: Path | None = None,
    enable_discover: bool = True,
    seeds_path: Path | None = None,
    registry_path: Path | None = None,
    previous_subscription_path: Path | None = None,
    discover_max_repos: int = 10,
    audit: Intake | None = None,
) -> tuple[list[MapSource], dict[str, int]]:
    """Collect sources from local, fixed upstreams, previous live pool, and autonomous web discovery."""
    collected: list[MapSource] = []
    stats: dict[str, int] = {}

    audit = audit or Intake()
    curated = load_curated_sources(curated_path)
    audit.groups["curated_2026"].extend(curated)
    collected.extend(curated)
    stats["curated_2026"] = len(curated)

    if previous_subscription_path and previous_subscription_path.exists():
        prev = load_previous_live_sources(previous_subscription_path)
        audit.groups["previous_live_pool"].extend(prev)
        collected.extend(prev)
        stats["previous_live_pool"] = len(prev)

    if extra_ovmap_dir and extra_ovmap_dir.exists():
        local_ov: list[MapSource] = []
        for p in sorted(extra_ovmap_dir.glob("*.ovmap")):
            try:
                local_ov.extend(decode_ovmap(p.read_bytes(), origin=f"local:{p.name}"))
            except Exception:
                continue
        audit.groups["local_ovmap"].extend(local_ov)
        collected.extend(local_ov)
        stats["local_ovmap"] = len(local_ov)

    if include_remote:
        remote_jobs = {
            "github:soneverdance/ovital": lambda: collect_github_ovmap_repo(SONEVERDANCE_REPO),
            "github:geopandas/xyzservices": lambda: collect_xyzservices(XYZSERVICES_RAW_URL),
            "github:htoooth/Leaflet.ChineseTmsProviders": lambda: collect_chinese_tms_providers(CHINESE_TMS_RAW_URL),
        }
        with ThreadPoolExecutor(max_workers=len(remote_jobs)+1) as pool:
            discovery = None
            if enable_discover and seeds_path and registry_path:
                from .discoverer import discover_web_sources

                discovery = pool.submit(discover_web_sources,
                    seeds_path=seeds_path,
                    registry_path=registry_path,
                    max_repos=discover_max_repos,
                    audit=audit,
                )
            futs = {pool.submit(audit.run, name, fn): name for name, fn in remote_jobs.items()}
            for fut,name in futs.items():
                try:
                    batch = fut.result()
                except Exception as exc:
                    print(f"::warning::{name} failed ({type(exc).__name__})", file=sys.stderr)
                    batch = []
                collected.extend(batch)
                stats[name] = len(batch)

        if discovery:
            disc_batch, disc_stats = discovery.result()
            collected.extend(disc_batch)
            stats.update(disc_stats)

    # Previous-live records keep stored projection/URLs, so correct them here too.
    normalize_sources(collected)
    return collected, stats
