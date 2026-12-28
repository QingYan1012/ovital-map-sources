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
from contextvars import copy_context
import json
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .intake import Intake, reject
from .tile_paths import arcgis_record, normalize_template, wmts_records, zoom_bounds
from .secrets import has_embedded_api_key_query, contains_private_secret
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
    r"""(?<![:/\w])(?:https?:)?//[^\s"'<>^)\x60\]|]+""", re.IGNORECASE,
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
_INSPECTABLE_TEXT_EXTS = (".xml", ".json", ".geojson", ".tilejson", ".qgs", ".py", ".js", ".mjs", ".ts", ".html", ".md", ".txt", ".yaml", ".yml")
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
    subdomains: str | list[str] | None = None,
) -> MapSource | None:
    """Parse a raw URL template into a validated, SSRF-safe, secret-free MapSource."""
    raw = normalize_template(url.strip().rstrip(".,;:"))
    if (not raw or contains_private_secret(raw) or _PLACEHOLDER_TOKEN_RE.search(raw)
            or has_embedded_api_key_query(raw)):
        reject("key_or_placeholder")
        return None

    # Normalize OSM Editor Layer Index {switch:a,b,c} or {switch:0,1,2,3} syntax
    m_sw = _SWITCH_RE.search(raw)
    if m_sw:
        tokens = [t.strip() for t in m_sw.group(1).split(",") if t.strip()]
        if (len(tokens)>1 and all(len(t)==1 and t.isascii() and t.isalnum() for t in tokens)
                and all(ord(b)==ord(a)+1 for a,b in zip(tokens,tokens[1:]))):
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
        reject("unsupported_template")
        return None
    host, port, use_https, path, (sp_s, sp_e) = converted
    if not is_safe_public_host(host):
        reject("non_public_host")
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
        reject("invalid_xml")
        return sources
    if root.tag.endswith("Capabilities"):
        return extract_wmts(xml_text,origin)

    for elem in root.iter():
        if elem.tag.lower().endswith("xyztiles") or elem.tag.lower().endswith("datasource"):
            if elem.tag.lower().endswith("datasource"):
                fields = dict(urllib.parse.parse_qsl(elem.text or ""))
                if fields.get("type") != "xyz":
                    continue
                elem.attrib.update(fields)
            url = elem.attrib.get("url", "").strip()
            name = elem.attrib.get("name", "").strip()
            src = _infer_metadata_from_url(url, hint_name=name, origin=origin)
            if not src:
                continue
            src.min_zoom,src.max_zoom = zoom_bounds(elem.attrib)
            if elem.attrib.get("referer"):
                src.referer = elem.attrib["referer"]
            sources.append(src)
    return sources


def extract_sources_from_text(text: str, origin: str = "discover:text") -> list[MapSource]:
    """Extract tile URL templates from Markdown, Python, JS, HTML, or plain text."""
    sources: list[MapSource] = []
    seen_raw: set[str] = set()

    text = re.sub(r"\$\{([xyz])\}", r"{\1}", text)
    text = re.sub(r"""['"]\s*\+\s*([xyz])\s*\+\s*['"]""", r"{\1}", text)
    for line in text.replace(r"\/","/").splitlines():
        matches = _URL_CANDIDATE_RE.findall(line)
        if not matches:
            continue
        # Some QGIS lists are literal JSON arrays in a Python file. Never run the file.
        if "connections-xyz" in line and "[" in line:
            try:
                row,_ = json.JSONDecoder().raw_decode(line[line.index("["):])
            except ValueError:
                row = None
            if isinstance(row,list) and len(row)>=9 and row[0]=="connections-xyz":
                if any(row[i] for i in (2,3,6)) or "subscription" in str(row[4]).lower():
                    reject("restricted_qgis_entry")
                    continue
                record = dict(name=row[1],zmax=row[7],zmin=row[8])
                src = _record_source(record,row[5],origin)
                if src:
                    sources.append(src)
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
            if re.search(r"(?i)[?&]service=wms(?:&|$)|[?&]bbox=", raw_url):
                reject("wms_requires_bbox")
                continue
            # Strip trailing HTML entity or markdown punctuation
            clean_url = raw_url.replace("&amp;", "&").rstrip(".,;:)'\"`")
            if "{" not in clean_url and "%7b" not in clean_url.lower():
                continue
            if clean_url in seen_raw:
                continue
            seen_raw.add(clean_url)
            src = _infer_metadata_from_url(clean_url, hint_name=hint, origin=origin)
            if src:
                sources.append(src)

    return sources


def _record_source(node, raw_url, origin, preserve_ids=False):
    if not isinstance(raw_url, str):
        reject("invalid_url")
        return None
    path = normalize_template(raw_url.strip())
    if node.get("requires_key") or node.get("requires_token"):
        reject("requires_key")
        return None
    if re.search(r"\.(?:pbf|mvt|vector\.pbf)(?:\?|$)", path, re.I):
        reject("vector_tile")
        return None
    if str(node.get("scheme","")).lower()=="tms" or node.get("y_origin_top") is False:
        path = path.replace("{y}", "{-y}").replace("{$y}", "{$y!}")
    name = str(node.get("name") or node.get("title") or node.get("id") or "")
    spec = node.get("serverpart") or node.get("subdomains")
    if not isinstance(spec,(list,str)):
        spec = None
    src = _infer_metadata_from_url(path, hint_name=name, origin=origin, subdomains=spec)
    if not src:
        return None
    src.min_zoom,src.max_zoom = zoom_bounds(node)
    if node.get("projection_code") in (0,1,2):
        src.projection = int(node["projection_code"])
    if str(node.get("format","")).lower() in ("jpeg","jpg","image/jpeg","image/jpg"):
        src.image_format = FMT_JPG
    elif str(node.get("format","")).lower() in ("png","image/png","png32","png8"):
        src.image_format = FMT_PNG
    size = node.get("tile_size",node.get("tileSize"))
    if size in (256,512):
        src.tile_size = size
    if isinstance(node.get("group"),str) and node["group"]:
        src.group = node["group"]
    for key in ("is_satellite","is_overlay"):
        if isinstance(node.get(key),bool):
            setattr(src,key,node[key])
    if node.get("overlay") is True:
        src.is_overlay = True
    if preserve_ids:
        for key in ("map_id","overlay_id_1","overlay_id_2"):
            if type(node.get(key)) is int and 0 <= node[key] <= 999:
                setattr(src,key,node[key])
    return src


def extract_sources_from_json(json_text: str, origin: str = "discover:json", *,
                              service_url: str = "", preserve_ids: bool = False) -> list[MapSource]:
    """Read JSON, TileJSON, GeoJSON, and cached MapServer metadata."""
    try:
        data = json.loads(json_text.lstrip("\ufeff"))
    except (ValueError,RecursionError):
        reject("invalid_json")
        return []
    sources = []

    def walk(node, depth=0):
        if depth > 48:
            reject("nesting_limit")
            return
        if isinstance(node,list):
            for item in node:
                if isinstance(item,str) and item.startswith(("https://","http://","//")):
                    walk({"url":item},depth+1)
                elif isinstance(item,(list,dict)):
                    walk(item,depth+1)
            return
        if not isinstance(node,dict):
            return
        if isinstance(node.get("tileInfo"),dict):
            address = service_url or node.get("url")
            if not isinstance(address,str) or not address:
                reject("arcgis_base")
                return
            for record in arcgis_record(node,address):
                walk(record,depth+1)
            return
        if (node.get("type") in ("vector", "raster-dem") or node.get("vector_layers")
                or str(node.get("format", "")).lower() in ("mvt", "pbf", "vector.pbf")):
            reject("vector_tile")
            return
        for key in ("ovital_url","url_template","xyz_url","tile_url","url"):
            val = node.get(key)
            if isinstance(val,str) and val.startswith(("http://","https://","//")):
                if "{" not in val and "%7b" not in val.lower():
                    continue
                src = _record_source(node,val,origin,preserve_ids)
                if src:
                    sources.append(src)
                    break
        tiles = node.get("tiles")
        if isinstance(tiles,list):
            for val in tiles:
                if isinstance(val,str):
                    src = _record_source(node,val,origin,preserve_ids)
                    if src:
                        sources.append(src)
                elif isinstance(val,dict):
                    walk(val,depth+1)
        for key, child in node.items():
            if key in ("tiles","geometry","coordinates","bounds","bbox","center"):
                continue
            if isinstance(child,(dict,list)):
                walk(child,depth+1)

    walk(data)
    return sources


def extract_wmts(xml_text, origin="discover:wmts", max_sources=80, layers=None):
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        reject("invalid_xml")
        return []
    sources = []
    for record in wmts_records(root, layers):
        src = _record_source(record,record["url"],origin)
        if src:
            sources.append(src)
            if len(sources) >= max_sources:
                break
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
        reject("wayback_unavailable")
        print(f"[warn] Esri Wayback discovery failed: {exc}", file=sys.stderr, flush=True)
        return None
    return data if isinstance(data, dict) else None


def discover_esri_wayback_latest(url: str, max_releases: int = 3, timeout: float = 15.0) -> list[MapSource]:
    """Fetch Esri's official Wayback config JSON and extract the newest World Imagery releases."""
    data = _load_esri_wayback_config(url, timeout)
    if not data:
        return []
    return _latest_releases(_parse_esri_wayback_releases(data),max_releases)


def _latest_releases(releases,max_releases):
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

    return _historical_releases(_parse_esri_wayback_releases(data),latest_keep)


def _historical_releases(releases,latest_keep):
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
    data = _load_esri_wayback_config(url, timeout)
    if not data:
        return []
    releases = _parse_esri_wayback_releases(data)
    return _latest_releases(releases,3) + _historical_releases(releases,3)


def discover_osm_wiki_providers(url: str, timeout: float = 15.0) -> list[MapSource]:
    """Fetch OpenStreetMap Wiki Raster Tile Providers page and extract public tile URL templates."""
    try:
        page_html = _http_get(url, timeout=timeout, retries=1).decode("utf-8", errors="replace")
    except Exception as exc:
        reject("upstream_unavailable")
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
        reject("upstream_unavailable")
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
            reject("qms_search_error")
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
            reject("qms_detail_error")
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
        futs = [pool.submit(copy_context().run, _fetch_detail, gid, gname) for gid, gname in candidate_ids]
        for fut in as_completed(futs):
            try:
                src = fut.result()
                if src:
                    sources.append(src)
            except Exception:
                continue
    return sources


def search_window(queries, slot, limit):
    """Mix broad tile-provider searches with rotating specialist queries."""
    if not queries or limit <= 0:
        return []
    anchors = ["ovmap", "奥维 图源", "xyz tiles", "qgis basemaps", "wmts tiles", "raster tiles"]
    budget = 4 if limit <= 6 else 10
    start = slot * 7 % len(queries)
    rotated = queries[start:] + queries[:start]
    fixed = anchors[:2 if budget == 4 else 5]
    return list(dict.fromkeys(fixed + rotated + anchors))[:budget]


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
            if not fn or fn.casefold() in {x.casefold() for x in blocked_repos} or item.get("private") or item.get("archived") or item.get("disabled"):
                continue
            # Filter to repos likely containing map tile sources (avoid unrelated software)
            desc = (item.get("description") or "").lower()
            hay = f"{fn.lower()} {desc} " + " ".join(item.get("topics") or []).lower()
            if not any(
                kw in hay
                for kw in ("ovmap", "ovital", "奥维", "图源", "tile", "xyz", "basemap", "qgis", "tms", "wmts", "wms", "arcgis", "imagery", "卫星", "地图")
            ):
                continue
            candidates[fn.casefold()] = {
                "license_hint": (item.get("license") or {}).get("spdx_id") or "unknown",
                "full_name": fn,
                "branch": item.get("default_branch", "main"),
                "stars": item.get("stargazers_count", 0),
                "updated_at": item.get("updated_at", ""),
                "description": item.get("description") or "",
            }

    ranked = sorted(
        candidates.values(),
        key=lambda r: (r.get("updated_at", ""), r.get("stars", 0)),
        reverse=True,
    )
    return ranked[:max_repos]


def crawl_github_repo(
    full_name: str,
    branch: str = "main",
    max_files: int = 10,
    timeout: float = 12.0,
    cache=None,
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
        reject("repository_tree_error")
        return []

    revisions = {item.get("path"): item.get("sha") for item in tree}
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
            if low.endswith((".xml", ".json", ".geojson", ".tilejson", ".qgs")):
                score += 1
            if low == "readme.md":
                score += 1
            if low.endswith((".js", ".mjs", ".ts")) and any(
                    name in low for name in ("layer", "baselayer", "leaflet", "wmts", "tms")):
                score += 2
            if score > 0:
                text_files.append((score, path))

    text_files.sort(key=lambda x: x[0], reverse=True)
    text_slots = min(len(text_files), max(1, max_files // 3)) if max_files>1 else 0
    selected_ovmaps = sorted(ovmap_files)[:max_files-text_slots]
    selected_texts = [p for _, p in text_files[: max(0, max_files - len(selected_ovmaps))]]

    extracted: list[MapSource] = []

    def _fetch_and_parse(rel_path: str, is_ovmap: bool) -> list[MapSource]:
        raw_url = f"https://raw.githubusercontent.com/{full_name}/{branch}/{urllib.parse.quote(rel_path)}"
        origin = f"discover:github:{full_name}/{rel_path}"

        def fetch():
            return _http_get(raw_url, timeout=timeout, retries=1)

        def parse(blob):
            return _parse(blob, origin, rel_path, is_ovmap)

        if cache:
            return cache.parse(origin, revisions.get(rel_path), fetch, parse)
        return parse(fetch())

    def _parse(blob, origin, rel_path, is_ovmap):
        if is_ovmap:
            return decode_ovmap(blob, origin=origin)
        text = blob.decode("utf-8", errors="replace")
        low = rel_path.lower()
        if low.endswith((".xml",".qgs")):
            if "WMS_Capabilities" in text or "WMT_MS_Capabilities" in text:
                reject("wms_requires_bbox")
                return []
            if "TileMatrixSet" in text and "Capabilities" in text:
                return extract_wmts(text, origin=origin)
            return extract_sources_from_qgis_xml(text, origin=origin)
        if low.endswith((".json",".geojson",".tilejson")):
            return extract_sources_from_json(text, origin=origin)
        return extract_sources_from_text(text, origin=origin)

    jobs = [(p, True) for p in selected_ovmaps] + [(p, False) for p in selected_texts]
    if not jobs:
        reject("no_matching_files")
        return []

    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {pool.submit(copy_context().run, _fetch_and_parse, p, is_ov): p for p, is_ov in jobs}
        for fut in futs:
            try:
                extracted.extend(fut.result())
            except Exception:
                reject("file_read_or_decode")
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


def select_repositories(registry, fresh, blocked, limit, slot=0):
    """Alternate new and least-recently attempted sources, refilling empty slots."""
    if limit <= 0:
        return []
    excluded = {x.casefold() for x in blocked}
    candidates = {r["full_name"].casefold():r for r in fresh
                  if r.get("full_name") and r["full_name"].casefold() not in excluded}
    old = sorted((r for r in registry.values() if r.get("yield_count",0)>0 and r.get("full_name")
                  and r["full_name"].casefold() not in excluded),
                 key=lambda r:(r.get("last_crawled_at",""), -r.get("yield_count", 0), r["full_name"]))
    unique = {}
    for repo in old:
        unique.setdefault(repo["full_name"].casefold(), repo)
    old = list(unique.values())
    known = [candidates.pop(r["full_name"].casefold(),r) for r in old]
    new = list(candidates.values())
    queues = [new,known] if slot%2==0 else [known,new]
    result = []
    for i in range(max(len(new),len(known))):
        for queue in queues:
            if i<len(queue):
                result.append(queue[i])
                if len(result)==limit:
                    return result
    return result


def discover_web_sources(
    seeds_path: Path,
    registry_path: Path,
    max_repos: int = 10,
    max_files_per_repo: int = 8,
    timeout: float = 12.0,
    audit: Intake | None = None,
) -> tuple[list[MapSource], dict[str, int]]:
    """Run autonomous multi-channel discovery across web feeds and newly updated GitHub repos."""
    seeds: dict[str, Any] = {}
    if seeds_path.exists():
        seeds = json.loads(seeds_path.read_text(encoding="utf-8"))

    blocked = set(seeds.get("blocked_repos", []))
    queries = list(dict.fromkeys(q.strip() for q in seeds.get("github_queries", []) if q.strip()))
    web_feeds = list(seeds.get("web_feeds", []))
    registry = load_upstream_registry(registry_path)

    discovered: list[MapSource] = []
    stats: dict[str, int] = {}
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    audit = audit or Intake()
    # 1. Crawl structured web feeds in parallel (Esri Wayback latest, OSM Wiki, QGIS basemaps, etc.)
    def _run_feed(feed: dict[str, Any]) -> list[MapSource]:
        ftype = feed.get("type", "")
        fname = feed.get("name", ftype)
        furl = feed.get("url", "")
        if not furl:
            return []
        if ftype == "esri_wayback":
            return discover_esri_wayback(furl, timeout=timeout)
        if ftype == "osm_wiki":
            return discover_osm_wiki_providers(furl, timeout=timeout)
        if ftype == "editor_layer_index":
            return discover_editor_layer_index(
                furl,
                max_sources=int(feed.get("max_sources", 80)),
                timeout=max(timeout, 20.0),
            )
        if ftype == "nextgis_qms":
            return discover_nextgis_qms(
                furl,
                queries=feed.get("queries"),
                max_services=int(feed.get("max_services", 36)),
                timeout=timeout,
            )
        if ftype in ("text_urls","qgis_xml","wmts","arcgis","tilejson","geojson","json"):
            txt = _http_get(furl,timeout=timeout,retries=1).decode("utf-8-sig", errors="replace")
            origin = "discover:"+fname
            limit = max(1,int(feed.get("max_sources",80)))
            if ftype=="text_urls":
                return extract_sources_from_text(txt,origin=origin)
            if ftype=="qgis_xml":
                return extract_sources_from_qgis_xml(txt,origin=origin)
            if ftype=="wmts":
                return extract_wmts(txt,origin,limit,feed.get("layers"))
            return extract_sources_from_json(txt,origin,service_url=furl if ftype=="arcgis" else "")[:limit]
        reject("unsupported_feed")
        return []

    def _github():
        # 2. Search GitHub dynamically + merge with previously productive tracked repos
        # Rotate the query window within the existing request budget.
        if queries and max_repos > 0:
            slot = int(datetime.now(timezone.utc).timestamp() // 43200)
            window = search_window(queries, slot, max_repos)
            fresh_repos = search_github_candidate_repos(
                queries=window, blocked_repos=blocked, max_repos=max_repos+len(registry),
                per_query=min(50, max(12, max_repos)), timeout=timeout)
        else:
            slot, fresh_repos = 0, []
        crawl_list = select_repositories(registry, fresh_repos, blocked, max_repos, slot)
        cache = getattr(audit, "cache", None)
        if cache:
            cache.plan.counts.update(repo_limit=max_repos, search_candidates=len(fresh_repos))
        github_sources = []
        if crawl_list:
            with ThreadPoolExecutor(max_workers=4) as pool:
                futs = {
                    pool.submit(
                        audit.run, "discover:github:"+r["full_name"], crawl_github_repo,
                        r["full_name"],
                        r.get("branch", "main"),
                        max_files_per_repo,
                        timeout,
                        **({"cache": audit.cache} if getattr(audit, "cache", None) else {}),
                    ): r
                    for r in crawl_list
                }
                for fut,r in futs.items():
                    fn = r["full_name"]
                    try:
                        batch = fut.result()
                    except Exception:
                        batch = []
                    if fn in registry:
                        registry[fn]["last_crawled_at"] = now_iso
                    if batch:
                        github_sources.extend(batch)
                        registry[fn] = {
                            "full_name": fn,
                            "branch": r.get("branch", "main"),
                            "stars": r.get("stars", 0),
                            "yield_count": len(batch),
                            "license_hint": r.get("license_hint", "unknown"),
                            "tile_rights": "review_required",
                            "last_crawled_at": now_iso,
                        }

        return github_sources

    with ThreadPoolExecutor(max_workers=1+min(6, len(web_feeds))) as pool:
        github = pool.submit(_github)
        tasks = {}
        for feed in web_feeds:
            key = "discover:"+feed.get("name",feed.get("type","unknown"))
            tasks[key] = pool.submit(audit.run,key,_run_feed,feed)
        for key,task in tasks.items():
            batch = task.result()
            discovered.extend(batch)
            stats[key] = len(batch)
        github_sources = github.result()
        discovered.extend(github_sources)
        stats["discover:github-search"] = len(github_sources)
    save_upstream_registry(registry_path, registry)
    return discovered, stats
