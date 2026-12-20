"""Autonomous web & GitHub discovery engine for latest public OvitalMap & XYZ tile sources.

Discovers new map sources dynamically from:
  1. GitHub Search API (newly updated repositories containing .ovmap, QGIS XML, JSON, or tile URLs)
  2. OpenStreetMap Wiki Raster Tile Providers directory
  3. Esri World Imagery Wayback live release feed (automatically tracks newest satellite snapshots)
  4. Curated & discovered web text/Python/XML tile collections
  5. Persisted upstream registry (`data/discovered_upstreams.json`) so productive repos stay tracked

Security & quality invariants:
  - Strict SSRF guard: rejects private/loopback/link-local IPs and placeholder/example domains.
  - Secret hygiene: skips URLs carrying private tokens (e.g. Mapbox sk./pk. tokens) or unresolved key placeholders.
  - Bounded concurrency and crawl budget so daily GitHub Actions finish cleanly within ~2 minutes.
"""

from __future__ import annotations

import ipaddress
import json
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .collector import _http_get, convert_xyz_url_to_ovital
from .models import (
    FMT_JPG,
    FMT_PNG,
    PROJ_LATLON,
    PROJ_WEBMERCATOR_CHINA,
    PROJ_WEBMERCATOR_GLOBAL,
    MapSource,
)
from .ovmap_codec import decode_ovmap

# Patterns for safe extraction of tile URLs from arbitrary Markdown/HTML/Python/JS text
_URL_CANDIDATE_RE = re.compile(
    r"""https?://[^\s"'<>`)\]]+(?:\{(?:\$?[xyz]|s|-y|\$y!|\$serverpart|q)\}|TILEMATRIX)[^\s"'<>`)\]]*""",
    re.IGNORECASE,
)
_BRACKET_RANGE_RE = re.compile(r"\{([0-9a-zA-Z])-([0-9a-zA-Z])\}")
_SWITCH_RE = re.compile(r"\{switch:([^}]+)\}", re.IGNORECASE)
_PRIVATE_SECRET_RE = re.compile(r"\b(?:sk|pk)\.eyJ[A-Za-z0-9._-]+\b", re.IGNORECASE)
_PLACEHOLDER_TOKEN_RE = re.compile(
    r"(?:YOUR_[A-Z0-9_]+|INSERT[_A-Z0-9]*|<[^>\s]+>|xxx+|你的密钥|替换为你|your[-_]?key)",
    re.IGNORECASE,
)

BLOCKED_HOSTS = frozenset(
    {
        "localhost",
        "example.com",
        "example.org",
        "example.net",
        "yourdomain.com",
        "domain.com",
        "tile.example.com",
        "api.example.com",
        "127.0.0.1",
        "0.0.0.0",
        "::1",
    }
)

# File extensions worth inspecting inside discovered GitHub repositories
_INSPECTABLE_TEXT_EXTS = (".xml", ".json", ".py", ".js", ".md", ".txt", ".yaml", ".yml")
_MAX_TEXT_FILE_BYTES = 512 * 1024


def is_safe_public_host(host: str) -> bool:
    """Reject loopback, RFC1918 private IPs, link-local addresses, and placeholder domains."""
    clean = host.strip().lower().rstrip(".")
    if not clean or "." not in clean:
        return False
    # Strip template placeholders before checking host validity
    probe_host = clean.replace("{$serverpart}", "0").replace("{s}", "0")
    if probe_host in BLOCKED_HOSTS or clean in BLOCKED_HOSTS:
        return False
    if any(probe_host.endswith(suf) for suf in (".local", ".localhost", ".internal", ".invalid", ".example", ".test")):
        return False
    # Check if host is a literal IP address
    bare = probe_host.strip("[]")
    try:
        ip = ipaddress.ip_address(bare)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified:
            return False
    except ValueError:
        pass
    return True


def _infer_metadata_from_url(
    url: str,
    hint_name: str = "",
    origin: str = "discovered",
) -> MapSource | None:
    """Parse a raw URL template into a validated, SSRF-safe, secret-free MapSource."""
    raw = url.strip().rstrip(".,;:")
    if not raw or _PRIVATE_SECRET_RE.search(raw) or _PLACEHOLDER_TOKEN_RE.search(raw):
        return None

    # Normalize OSM Editor Layer Index {switch:a,b,c} or {switch:0,1,2,3} syntax
    subdomains: str | None = None
    m_sw = _SWITCH_RE.search(raw)
    if m_sw:
        tokens = [t.strip() for t in m_sw.group(1).split(",") if t.strip()]
        if tokens and all(len(t) == 1 and t.isalnum() for t in tokens):
            subdomains = f"{tokens[0]}-{tokens[-1]}"
            raw = _SWITCH_RE.sub("{s}", raw, count=1)
        elif tokens:
            raw = _SWITCH_RE.sub(tokens[0], raw, count=1)

    # Normalize range shorthand like {0-3}, {1-4}, {a-c} into {s} + subdomain spec
    m_rng = _BRACKET_RANGE_RE.search(raw)
    if m_rng:
        subdomains = f"{m_rng.group(1)}-{m_rng.group(2)}"
        raw = _BRACKET_RANGE_RE.sub("{s}", raw, count=1)

    # Normalize common uppercase XYZ placeholders {X}/{Y}/{Z} and ELI {zoom}
    raw = (
        raw.replace("{zoom}", "{z}")
        .replace("{ZOOM}", "{z}")
        .replace("{X}", "{x}")
        .replace("{Y}", "{y}")
        .replace("{Z}", "{z}")
        .replace("{S}", "{s}")
        .replace("{$X}", "{$x}")
        .replace("{$Y}", "{$y}")
        .replace("{$Z}", "{$z}")
    )

    converted = convert_xyz_url_to_ovital(raw, subdomains=subdomains)
    if not converted:
        return None
    host, port, use_https, path, (sp_s, sp_e) = converted
    if not is_safe_public_host(host):
        return None

    low = f"{hint_name} {host} {path}".lower()
    is_gcj = any(k in low for k in ("autonavi", "gtimg", "map.qq.com", "google.cn", "gl=cn", "geoq"))
    is_latlon = any(k in low for k in ("epsg:4326", "epsg4326", "t=img_c", "t=vec_c", "t=cia_c", "t=cva_c"))
    proj = PROJ_LATLON if is_latlon else (PROJ_WEBMERCATOR_CHINA if is_gcj else PROJ_WEBMERCATOR_GLOBAL)

    is_jpg = any(ext in path.lower() for ext in (".jpg", ".jpeg", "format=image/jpeg", "style=6", "lyrs=s", "lyrs=y"))
    is_sat = any(k in low for k in ("imagery", "satellite", "aerial", "ortho", "photo", "satetiles", "style=6", "lyrs=s", "lyrs=y", "s2cloudless", "wayback"))
    is_overlay = any(k in low for k in ("overlay", "label", "reference", "seamark", "railway", "waymarked", "boundaries", "style=8", "lyrs=h", "cia_", "cva_"))

    name = hint_name.strip()
    if not name or len(name) < 2:
        # Derive a clean, readable name from host + path segment
        host_label = host.replace("{$serverpart}.", "").replace("{$serverpart}", "")
        segs = [s for s in urllib.parse.urlsplit(path).path.split("/") if s and "{" not in s and not s.isdigit()]
        tail = segs[-1] if segs else "tiles"
        name = f"{host_label} / {tail}"

    group = host.replace("{$serverpart}.", "").replace("{$serverpart}", "").split(".")[0].upper() or "自动发现"

    return MapSource(
        name=name[:80],
        host=host,
        url_path=path,
        group=f"自动发现·{group}" if origin.startswith("discover:") else group,
        min_zoom=1,
        max_zoom=18,
        projection=proj,
        image_format=FMT_JPG if is_jpg else FMT_PNG,
        port=port,
        use_https=use_https,
        serverpart_start=sp_s,
        serverpart_end=sp_e,
        is_satellite=is_sat,
        is_overlay=is_overlay,
        origin=origin,
    )


def extract_sources_from_qgis_xml(xml_text: str, origin: str = "discover:qgis-xml") -> list[MapSource]:
    """Parse QGIS XYZ Tiles XML (<xyztiles .../>) into MapSource objects."""
    sources: list[MapSource] = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return sources

    for elem in root.iter():
        if elem.tag.lower().endswith("xyztiles"):
            url = elem.attrib.get("url", "").strip()
            name = elem.attrib.get("name", "").strip()
            src = _infer_metadata_from_url(url, hint_name=name, origin=origin)
            if not src:
                continue
            zmin = elem.attrib.get("zmin", "")
            zmax = elem.attrib.get("zmax", "")
            if zmin.isdigit():
                src.min_zoom = max(0, min(int(zmin), 22))
            if zmax.isdigit():
                src.max_zoom = max(src.min_zoom, min(int(zmax), 22))
            if elem.attrib.get("referer"):
                src.referer = elem.attrib["referer"]
            sources.append(src)
    return sources


def extract_sources_from_text(text: str, origin: str = "discover:text") -> list[MapSource]:
    """Extract tile URL templates from Markdown, Python, JS, HTML, or plain text."""
    sources: list[MapSource] = []
    seen_raw: set[str] = set()

    for line in text.splitlines():
        matches = _URL_CANDIDATE_RE.findall(line)
        if not matches:
            continue
        # Try extracting a nearby human-readable name (e.g. markdown table cell, dict key, or title)
        hint = ""
        m_kv = re.search(r"""['"]([^'"]{2,48})['"]\s*[:=,]\s*['"]?https?://""", line)
        if m_kv:
            hint = m_kv.group(1)
        elif "|" in line:
            cells = [c.strip(" *`") for c in line.split("|") if c.strip()]
            for c in cells:
                if not c.startswith("http") and len(c) >= 2 and len(c) <= 48 and not c.startswith("---"):
                    hint = c
                    break

        for raw_url in matches:
            # Strip trailing HTML entity or markdown punctuation
            clean_url = raw_url.replace("&amp;", "&").rstrip(".,;:)'\"`")
            if clean_url in seen_raw:
                continue
            seen_raw.add(clean_url)
            src = _infer_metadata_from_url(clean_url, hint_name=hint, origin=origin)
            if src:
                sources.append(src)

    return sources


def extract_sources_from_json(json_text: str, origin: str = "discover:json") -> list[MapSource]:
    """Extract tile sources from generic JSON lists/objects containing URL templates."""
    try:
        data = json.loads(json_text)
    except Exception:
        return []

    sources: list[MapSource] = []

    def _walk(node: Any) -> None:
        if isinstance(node, list):
            for item in node:
                _walk(item)
        elif isinstance(node, dict):
            url_val = None
            for k in ("ovital_url", "url_template", "xyz_url", "url", "tile_url"):
                v = node.get(k)
                if isinstance(v, str) and v.startswith(("http://", "https://")):
                    url_val = v
                    break
            if url_val:
                name = str(node.get("name") or node.get("title") or node.get("id") or "")
                src = _infer_metadata_from_url(url_val, hint_name=name, origin=origin)
                if src:
                    if isinstance(node.get("min_zoom"), int):
                        src.min_zoom = max(0, min(node["min_zoom"], 22))
                    if isinstance(node.get("max_zoom"), int):
                        src.max_zoom = max(src.min_zoom, min(node["max_zoom"], 22))
                    sources.append(src)
                return
            for v in node.values():
                if isinstance(v, (dict, list)):
                    _walk(v)

    _walk(data)
    return sources


def _parse_esri_wayback_releases(data: dict[str, Any]) -> list[tuple[str, str, str, str]]:
    """Return Wayback releases as (date, release_id, title, tile_url), newest first."""
    releases: list[tuple[str, str, str, str]] = []
    for rel_id, info in data.items():
        if not isinstance(info, dict):
            continue
        title = str(info.get("itemTitle") or "")
        tile_url = str(info.get("itemURL") or "")
        if not tile_url or "{level}" not in tile_url:
            continue
        m_date = re.search(r"(\d{4}-\d{2}-\d{2})", title)
        date_str = m_date.group(1) if m_date else str(rel_id)
        releases.append((date_str, str(rel_id), title, tile_url))
    releases.sort(key=lambda x: x[0], reverse=True)
    return releases


def _wayback_source_from_release(
    date_str: str,
    tile_url: str,
    *,
    historical: bool,
    rank: int,
) -> MapSource | None:
    ov_url = (
        tile_url.replace("{level}", "{$z}")
        .replace("{row}", "{$y}")
        .replace("{col}", "{$x}")
    )
    if historical:
        hint = f"Esri Wayback 历史卫星影像 ({date_str})"
        notes = f"Esri 官方 Wayback 历史存档影像（发布日期 {date_str}）"
        category = "historical-imagery"
        group = "历史影像"
    else:
        hint = f"Esri Wayback 最新卫星影像 ({date_str})"
        notes = f"Esri 官方自动发现最新 Wayback 存档影像（发布日期 {date_str}）"
        category = "satellite-imagery"
        group = "高清卫星"
    src = _infer_metadata_from_url(
        ov_url,
        hint_name=hint,
        origin="discover:esri-wayback",
    )
    if not src:
        return None
    src.group = group
    src.category = category
    src.is_satellite = True
    src.max_zoom = 19
    src.curated_rank = rank
    src.notes = notes
    src.projection = PROJ_WEBMERCATOR_GLOBAL
    return src


def _load_esri_wayback_config(url: str, timeout: float) -> dict[str, Any] | None:
    try:
        data = json.loads(_http_get(url, timeout=timeout, retries=1).decode("utf-8"))
    except Exception as exc:
        print(f"[warn] Esri Wayback discovery failed: {exc}", file=sys.stderr, flush=True)
        return None
    return data if isinstance(data, dict) else None


def discover_esri_wayback_latest(url: str, max_releases: int = 3, timeout: float = 15.0) -> list[MapSource]:
    """Fetch Esri's official Wayback config JSON and extract the newest World Imagery releases."""
    data = _load_esri_wayback_config(url, timeout)
    if not data:
        return []

    releases = _parse_esri_wayback_releases(data)
    sources: list[MapSource] = []
    for idx, (date_str, _rel_id, _title, tile_url) in enumerate(releases[:max_releases]):
        src = _wayback_source_from_release(date_str, tile_url, historical=False, rank=50 + idx)
        if src:
            sources.append(src)
    return sources


def discover_esri_wayback_historical(
    url: str,
    latest_keep: int = 3,
    timeout: float = 15.0,
) -> list[MapSource]:
    """Extract one older Wayback World Imagery release per calendar year.

    The newest `latest_keep` releases stay in the latest-imagery feed. Historical
    picks are the last dated release of each earlier year, so automatic updates
    keep a stable yearly archive instead of only the current snapshots.
    """
    data = _load_esri_wayback_config(url, timeout)
    if not data:
        return []

    releases = _parse_esri_wayback_releases(data)
    latest_ids = {rel_id for _date, rel_id, _title, _url in releases[:latest_keep]}
    newest_year = releases[0][0][:4] if releases and len(releases[0][0]) >= 4 else ""
    yearly_last: dict[str, tuple[str, str, str, str]] = {}
    for date_str, rel_id, title, tile_url in releases:
        year = date_str[:4]
        if not year.isdigit() or year == newest_year or rel_id in latest_ids:
            continue
        prev = yearly_last.get(year)
        if prev is None or date_str > prev[0]:
            yearly_last[year] = (date_str, rel_id, title, tile_url)

    sources: list[MapSource] = []
    for idx, year in enumerate(sorted(yearly_last)):
        date_str, _rel_id, _title, tile_url = yearly_last[year]
        src = _wayback_source_from_release(date_str, tile_url, historical=True, rank=80 + idx)
        if src:
            sources.append(src)
    return sources


def discover_esri_wayback(url: str, timeout: float = 15.0) -> list[MapSource]:
    """Discover latest Wayback snapshots plus yearly historical releases."""
    return discover_esri_wayback_latest(url, timeout=timeout) + discover_esri_wayback_historical(
        url, timeout=timeout
    )


def discover_osm_wiki_providers(url: str, timeout: float = 15.0) -> list[MapSource]:
    """Fetch OpenStreetMap Wiki Raster Tile Providers page and extract public tile URL templates."""
    try:
        page_html = _http_get(url, timeout=timeout, retries=1).decode("utf-8", errors="replace")
    except Exception as exc:
        print(f"[warn] OSM Wiki discovery failed: {exc}", file=sys.stderr, flush=True)
        return []

    # Strip HTML tags lightly while preserving line boundaries for context-aware extraction
    text = re.sub(r"<(br|/tr|/p|/li|/div|/td)[^>]*>", "\n", page_html, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    return extract_sources_from_text(text, origin="discover:osm-wiki")


_ELI_ALLOWED_COUNTRIES = frozenset({"", "CN", "HK", "TW", "MO", "JP", "SG", "KR", "CH", "AT", "FR", "DE", "GB", "NO", "ES", "US"})


def discover_editor_layer_index(
    url: str,
    max_sources: int = 80,
    timeout: float = 20.0,
) -> list[MapSource]:
    """Extract global & key regional keyless TMS layers from osmlab/editor-layer-index GeoJSON."""
    try:
        data = json.loads(_http_get(url, timeout=timeout, retries=1).decode("utf-8"))
    except Exception as exc:
        print(f"[warn] OSM Editor Layer Index discovery failed: {exc}", file=sys.stderr, flush=True)
        return []

    features = data.get("features", []) if isinstance(data, dict) else []
    sources: list[MapSource] = []
    for feat in features:
        props = feat.get("properties") if isinstance(feat, dict) else None
        if not isinstance(props, dict) or props.get("type") != "tms":
            continue
        cc = str(props.get("country_code") or "").upper()
        if cc not in _ELI_ALLOWED_COUNTRIES:
            continue
        raw_url = str(props.get("url") or "").strip()
        if not raw_url or "{apikey}" in raw_url.lower():
            continue
        name = str(props.get("name") or "").strip()
        if cc:
            name = f"[{cc}] {name}" if not name.startswith("[") else name
        src = _infer_metadata_from_url(raw_url, hint_name=name, origin="discover:osmlab/editor-layer-index")
        if not src:
            continue
        cat = str(props.get("category") or "").lower()
        if cat in ("photo", "historicphoto"):
            src.is_satellite = True
        if props.get("overlay"):
            src.is_overlay = True
        if isinstance(props.get("min_zoom"), int):
            src.min_zoom = max(0, min(props["min_zoom"], 22))
        if isinstance(props.get("max_zoom"), int):
            src.max_zoom = max(src.min_zoom, min(props["max_zoom"], 22))
        src.group = f"OSM-ELI·{cc or 'Global'}"
        src.notes = str(props.get("description") or "")[:90]
        sources.append(src)
        if len(sources) >= max_sources:
            break
    return sources


def discover_nextgis_qms(
    base_url: str,
    queries: list[str] | None = None,
    max_services: int = 36,
    timeout: float = 12.0,
) -> list[MapSource]:
    """Discover verified working EPSG:3857 TMS services from NextGIS QuickMapServices API."""
    search_terms = queries or ["satellite", "road", "topo", "google", "bing", "esri", "osm", "china"]
    candidate_ids: list[tuple[int, str]] = []
    seen_ids: set[int] = set()

    for term in search_terms:
        if len(candidate_ids) >= max_services:
            break
        q_url = (
            f"{base_url.rstrip('/')}/?type=tms&epsg=3857&cumulative_status=works"
            f"&search={urllib.parse.quote(term)}&limit=8"
        )
        try:
            payload = json.loads(_http_get(q_url, timeout=timeout, retries=0).decode("utf-8"))
        except Exception:
            continue
        for item in payload.get("results", []):
            gid = item.get("id")
            gname = str(item.get("name") or "").strip()
            if isinstance(gid, int) and gid not in seen_ids and gname:
                seen_ids.add(gid)
                candidate_ids.append((gid, gname))
                if len(candidate_ids) >= max_services:
                    break

    if not candidate_ids:
        return []

    def _fetch_detail(gid: int, fallback_name: str) -> MapSource | None:
        try:
            det = json.loads(
                _http_get(f"{base_url.rstrip('/')}/{gid}/", timeout=timeout, retries=0).decode("utf-8")
            )
        except Exception:
            return None
        raw_url = str(det.get("url") or "").strip()
        if not raw_url:
            return None
        # Handle TMS inverted Y when y_origin_top is explicitly False
        if det.get("y_origin_top") is False and "{y}" in raw_url and "{-y}" not in raw_url:
            raw_url = raw_url.replace("{y}", "{-y}")
        name = str(det.get("name") or fallback_name).strip()
        src = _infer_metadata_from_url(raw_url, hint_name=name, origin="discover:nextgis-qms")
        if not src:
            return None
        if isinstance(det.get("z_min"), int):
            src.min_zoom = max(0, min(det["z_min"], 22))
        if isinstance(det.get("z_max"), int):
            src.max_zoom = max(src.min_zoom, min(det["z_max"], 22))
        src.group = "NextGIS-QMS"
        return src

    sources: list[MapSource] = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = [pool.submit(_fetch_detail, gid, gname) for gid, gname in candidate_ids]
        for fut in as_completed(futs):
            try:
                src = fut.result()
                if src:
                    sources.append(src)
            except Exception:
                continue
    return sources


def search_github_candidate_repos(
    queries: list[str],
    blocked_repos: set[str],
    per_query: int = 8,
    max_repos: int = 12,
    timeout: float = 12.0,
) -> list[dict[str, Any]]:
    """Query GitHub Search API for recently updated map-source repositories."""
    candidates: dict[str, dict[str, Any]] = {}
    for q in queries:
        enc = urllib.parse.quote(q)
        api_url = f"https://api.github.com/search/repositories?q={enc}&sort=updated&per_page={per_query}"
        try:
            data = json.loads(_http_get(api_url, timeout=timeout, retries=0).decode("utf-8"))
        except Exception as exc:
            print(f"[warn] GitHub search skipped for {q!r}: {exc}", file=sys.stderr, flush=True)
            continue

        for item in data.get("items", []):
            fn = item.get("full_name", "")
            if not fn or fn in blocked_repos or item.get("archived") or item.get("disabled"):
                continue
            # Filter to repos likely containing map tile sources (avoid unrelated software)
            desc = (item.get("description") or "").lower()
            hay = f"{fn.lower()} {desc}"
            if not any(
                kw in hay
                for kw in ("ovmap", "ovital", "奥维", "图源", "tile", "xyz", "basemap", "qgis", "tms", "wmts", "卫星", "地图")
            ):
                continue
            candidates[fn] = {
                "full_name": fn,
                "branch": item.get("default_branch", "main"),
                "stars": item.get("stargazers_count", 0),
                "updated_at": item.get("updated_at", ""),
                "description": item.get("description") or "",
            }

    ranked = sorted(
        candidates.values(),
        key=lambda r: (r.get("stars", 0), r.get("updated_at", "")),
        reverse=True,
    )
    return ranked[:max_repos]


def crawl_github_repo(
    full_name: str,
    branch: str = "main",
    max_files: int = 10,
    timeout: float = 12.0,
) -> list[MapSource]:
    """Inspect a discovered GitHub repo and extract .ovmap, QGIS XML, JSON, or text tile sources."""
    try:
        raw_tree = _http_get(
            f"https://api.github.com/repos/{full_name}/git/trees/{branch}?recursive=1",
            timeout=timeout,
            retries=0,
        )
        tree = json.loads(raw_tree.decode("utf-8")).get("tree", [])
    except Exception:
        return []

    ovmap_files: list[str] = []
    text_files: list[tuple[int, str]] = []
    for item in tree:
        if item.get("type") != "blob":
            continue
        path = item.get("path", "")
        size = int(item.get("size", 0))
        low = path.lower()
        if low.endswith(".ovmap") and size <= 2 * 1024 * 1024:
            ovmap_files.append(path)
        elif low.endswith(_INSPECTABLE_TEXT_EXTS) and size <= _MAX_TEXT_FILE_BYTES:
            # Prioritize files whose names hint at map sources / basemaps / xyz tiles
            score = 0
            if any(k in low for k in ("map", "tile", "xyz", "source", "provider", "ovital", "图源", "basemap")):
                score += 2
            if low.endswith((".xml", ".json")):
                score += 1
            if low == "readme.md":
                score += 1
            if score > 0:
                text_files.append((score, path))

    text_files.sort(key=lambda x: x[0], reverse=True)
    selected_ovmaps = ovmap_files[:max_files]
    selected_texts = [p for _, p in text_files[: max(0, max_files - len(selected_ovmaps))]]

    extracted: list[MapSource] = []

    def _fetch_and_parse(rel_path: str, is_ovmap: bool) -> list[MapSource]:
        raw_url = f"https://raw.githubusercontent.com/{full_name}/{branch}/{urllib.parse.quote(rel_path)}"
        blob = _http_get(raw_url, timeout=timeout, retries=1)
        origin = f"discover:github:{full_name}/{rel_path}"
        if is_ovmap:
            return decode_ovmap(blob, origin=origin)
        text = blob.decode("utf-8", errors="replace")
        low = rel_path.lower()
        if low.endswith(".xml"):
            return extract_sources_from_qgis_xml(text, origin=origin)
        if low.endswith(".json"):
            return extract_sources_from_json(text, origin=origin)
        return extract_sources_from_text(text, origin=origin)

    jobs = [(p, True) for p in selected_ovmaps] + [(p, False) for p in selected_texts]
    if not jobs:
        return []

    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {pool.submit(_fetch_and_parse, p, is_ov): p for p, is_ov in jobs}
        for fut in as_completed(futs):
            try:
                extracted.extend(fut.result())
            except Exception:
                continue

    return extracted


def load_upstream_registry(path: Path) -> dict[str, dict[str, Any]]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_upstream_registry(path: Path, registry: dict[str, dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(registry, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def discover_web_sources(
    seeds_path: Path,
    registry_path: Path,
    max_repos: int = 10,
    max_files_per_repo: int = 8,
    timeout: float = 12.0,
) -> tuple[list[MapSource], dict[str, int]]:
    """Run autonomous multi-channel discovery across web feeds and newly updated GitHub repos."""
    seeds: dict[str, Any] = {}
    if seeds_path.exists():
        seeds = json.loads(seeds_path.read_text(encoding="utf-8"))

    blocked = set(seeds.get("blocked_repos", []))
    queries = list(seeds.get("github_queries", []))
    web_feeds = list(seeds.get("web_feeds", []))
    registry = load_upstream_registry(registry_path)

    discovered: list[MapSource] = []
    stats: dict[str, int] = {}
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1. Crawl structured web feeds in parallel (Esri Wayback latest, OSM Wiki, QGIS basemaps, etc.)
    def _run_feed(feed: dict[str, Any]) -> tuple[str, list[MapSource]]:
        ftype = feed.get("type", "")
        fname = feed.get("name", ftype)
        furl = feed.get("url", "")
        if not furl:
            return fname, []
        if ftype == "esri_wayback":
            return fname, discover_esri_wayback(furl, timeout=timeout)
        if ftype == "osm_wiki":
            return fname, discover_osm_wiki_providers(furl, timeout=timeout)
        if ftype == "editor_layer_index":
            return fname, discover_editor_layer_index(
                furl,
                max_sources=int(feed.get("max_sources", 80)),
                timeout=max(timeout, 20.0),
            )
        if ftype == "nextgis_qms":
            return fname, discover_nextgis_qms(
                furl,
                queries=feed.get("queries"),
                max_services=int(feed.get("max_services", 36)),
                timeout=timeout,
            )
        if ftype == "qgis_xml":
            try:
                txt = _http_get(furl, timeout=timeout, retries=1).decode("utf-8", errors="replace")
                return fname, extract_sources_from_qgis_xml(txt, origin=f"discover:{fname}")
            except Exception:
                return fname, []
        if ftype == "text_urls":
            try:
                txt = _http_get(furl, timeout=timeout, retries=1).decode("utf-8", errors="replace")
                return fname, extract_sources_from_text(txt, origin=f"discover:{fname}")
            except Exception:
                return fname, []
        return fname, []

    if web_feeds:
        with ThreadPoolExecutor(max_workers=min(6, len(web_feeds))) as pool:
            futs = [pool.submit(_run_feed, f) for f in web_feeds]
            for fut in as_completed(futs):
                fname, batch = fut.result()
                discovered.extend(batch)
                stats[f"discover:{fname}"] = len(batch)

    # 2. Search GitHub dynamically + merge with previously productive tracked repos
    fresh_repos = search_github_candidate_repos(
        queries=queries,
        blocked_repos=blocked,
        max_repos=max_repos,
        timeout=timeout,
    )
    repo_targets: dict[str, dict[str, Any]] = {}
    for fn, meta in registry.items():
        if fn not in blocked and meta.get("yield_count", 0) > 0:
            repo_targets[fn] = meta
    for r in fresh_repos:
        repo_targets[r["full_name"]] = r

    # Bound total repos crawled per run.
    # Reserve at least half the slots for freshly searched repos so registered
    # high-yield repos cannot permanently starve newly updated candidates.
    registered = [meta for fn, meta in registry.items() if fn not in blocked and meta.get("yield_count", 0) > 0 and fn in repo_targets]
    fresh = [r for r in fresh_repos if r["full_name"] in repo_targets]
    fresh_slots = max(1, max_repos // 2) if fresh_repos else 0
    registered_slots = max_repos - min(fresh_slots, len(fresh))
    crawl_list = registered[:registered_slots] + fresh[: max_repos - min(registered_slots, len(registered))]
    # De-dupe while preserving order
    seen_crawl: set[str] = set()
    ordered: list[dict[str, Any]] = []
    for item in crawl_list:
        fn = item.get("full_name", "")
        if fn and fn not in seen_crawl:
            seen_crawl.add(fn)
            ordered.append(item)
    crawl_list = ordered[:max_repos]
    gh_total = 0
    if crawl_list:
        with ThreadPoolExecutor(max_workers=4) as pool:
            futs = {
                pool.submit(
                    crawl_github_repo,
                    r["full_name"],
                    r.get("branch", "main"),
                    max_files_per_repo,
                    timeout,
                ): r
                for r in crawl_list
            }
            for fut in as_completed(futs):
                r = futs[fut]
                fn = r["full_name"]
                try:
                    batch = fut.result()
                except Exception:
                    batch = []
                if batch:
                    discovered.extend(batch)
                    gh_total += len(batch)
                    registry[fn] = {
                        "full_name": fn,
                        "branch": r.get("branch", "main"),
                        "stars": r.get("stars", 0),
                        "yield_count": len(batch),
                        "last_crawled_at": now_iso,
                    }

    stats["discover:github-search"] = gh_total
    save_upstream_registry(registry_path, registry)
    return discovered, stats
