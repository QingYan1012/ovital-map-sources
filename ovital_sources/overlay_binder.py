"""Universal road-overlay binding for all satellite & aerial imagery sources.

Guarantees coordinate-system alignment when pairing imagery with transparent road/label overlays:
  - WGS84 (projection 0) imagery  <-> WGS84 road/label overlays (Tianditu cia_w, Esri Transportation, Google h, CartoDB labels)
  - GCJ-02 (projection 1) imagery <-> GCJ-02 road/label overlays (Amap style=8, Tencent styleid=3/2, Google h+gl=cn)
  - LatLon (projection 2) imagery <-> LatLon road/label overlays (Tianditu cia_c, Jiangsu yxzj)

Pre-baked hybrid imagery (e.g. Google lyrs=y, Bing Hybrid) is left unbound by default to avoid
duplicate labels, while the web portal still lets users interactively attach any road overlay.
"""

from __future__ import annotations

import re
from dataclasses import replace
from typing import Any

from .models import (
    PROJ_LATLON,
    PROJ_WEBMERCATOR_CHINA,
    PROJ_WEBMERCATOR_GLOBAL,
    MapSource,
)

_IMAGERY_POSITIVE = (
    "world_imagery",
    "satetiles",
    "style=6",
    "lyrs=s",
    "lyrs=y",
    "/kh/v=",
    "t=img_w",
    "t=img_c",
    "img_w",
    "img_c",
    "yxdt",
    "seamlessphoto",
    "swissimage",
    "photo2",
    "s2cloudless",
    "usgsimagery",
    "/imagery/",
    "/tiles/a",
    "/tiles/h",
    "it=a",
    "卫星",
    "影像",
    "航拍",
    "正射",
    "空中写真",
)

_IMAGERY_EXCLUDE = (
    "矢量",
    "水系",
    "街区",
    "地形",
    "等高线",
    "注记",
    "标注",
    "路网",
    "demtiles",
    "t=vec_",
    "t=cia_",
    "t=cva_",
    "t=ter_",
    "t=ibo_",
)

_HYBRID_MARKERS = (
    "lyrs=y",
    "/tiles/h",
    "it=a,g,l",
    "it=a,l",
    "混合",
    "hybrid",
    "带标注",
    "有字",
)

_OPAQUE_NON_OVERLAY = (
    "demtiles",
    "地形",
    "夜景",
    "植被",
    "海洋专题",
    "水系无注记",
    "cstl=vbd",
    "shading=t",
)

_TRANSPARENT_ROAD_MARKERS = (
    "style=8",
    "lyrs=h",
    "t=cia_",
    "t=cva_",
    "t=ibo_",
    "styleid=3",
    "styleid=2",
    "world_transportation",
    "world_boundaries_and_places",
    "world_reference_overlay",
    "only_labels",
    "/label/",
    "yxzj",
    "seamark",
    "waymarkedtrails",
    "openrailwaymap",
    "protected_areas",
    "unep-wcmc",
    "globalforestwatch",
    "openflightmaps",
    "newaydata",
    "路网",
    "道路",
    "注记",
    "标注",
    "境界",
    "保护区",
    "生态",
    "空域",
    "禁飞",
    "reference",
)


def is_imagery_source(src: MapSource) -> bool:
    """Return True if `src` is a satellite/aerial imagery base layer suitable for road overlays."""
    if src.is_overlay or src.category == "overlays-thematic":
        return False
    hay = f"{src.name} {src.host} {src.url_path}".lower()
    if is_hybrid_imagery(src):
        return True
    if any(ex in hay for ex in _IMAGERY_EXCLUDE):
        return False
    if src.is_satellite or src.category in {"satellite-imagery", "historical-imagery"}:
        return True
    return any(tok in hay for tok in _IMAGERY_POSITIVE)


def is_hybrid_imagery(src: MapSource) -> bool:
    """Return True if an imagery source already has road/label text baked into the tiles."""
    hay = f"{src.name} {src.url_path}".lower()
    return any(tok in hay for tok in _HYBRID_MARKERS)


def is_transparent_road_overlay(src: MapSource) -> bool:
    """Return True if `src` is a genuine transparent road/label/thematic overlay layer."""
    hay = f"{src.name} {src.host} {src.url_path}".lower()
    if any(bad in hay for bad in _OPAQUE_NON_OVERLAY):
        return False
    if "webrd" in hay:
        return False
    if src.is_overlay or src.category == "overlays-thematic":
        return any(tok in hay for tok in _TRANSPARENT_ROAD_MARKERS)
    return False


def _overlay_rank(base: MapSource, ov: MapSource) -> tuple[int, int, int]:
    """Lower tuple = higher priority match for pairing `ov` onto `base`."""
    base_hay = f"{base.name} {base.host} {base.url_path}".lower()
    ov_hay = f"{ov.name} {ov.host} {ov.url_path}".lower()

    if base.projection == PROJ_WEBMERCATOR_CHINA:
        # GCJ-02: Amap style=8 (HTTP fast-lane) > Amap pure road > Tencent labels > Tencent road > Google GCJ-02 h
        if "webst" in ov_hay and "style=8" in ov_hay:
            tier = 0
        elif "wprd" in ov_hay and "style=8" in ov_hay:
            tier = 1
        elif "gtimg" in ov_hay and "styleid=3" in ov_hay:
            tier = 2
        elif "gtimg" in ov_hay and "styleid=2" in ov_hay:
            tier = 3
        elif "google" in ov_hay and "lyrs=h" in ov_hay:
            tier = 4
        else:
            tier = 10
        return (tier, 0 if ov.origin == "curated" else 1, ov.curated_rank)

    if base.projection == PROJ_LATLON:
        if "jiangsu" in base_hay and "jiangsu" in ov_hay:
            tier = 0
        elif "t=cia_c" in ov_hay:
            tier = 1
        elif "t=cva_c" in ov_hay:
            tier = 2
        elif "t=ibo_c" in ov_hay:
            tier = 3
        else:
            tier = 10
        return (tier, 0 if ov.origin == "curated" else 1, ov.curated_rank)

    # PROJ_WEBMERCATOR_GLOBAL (WGS84)
    is_google_base = "google.com" in base_hay or "google.cn" in base_hay or "khms" in base_hay
    is_hk_base = "geodata.gov.hk" in base_hay or "香港" in base_hay

    if is_hk_base and "geodata.gov.hk" in ov_hay:
        tier = 0
    elif is_google_base and "google" in ov_hay and "lyrs=h" in ov_hay and "gl=cn" not in ov_hay:
        tier = 0
    elif "t=cia_w" in ov_hay:
        tier = 1
    elif "world_transportation" in ov_hay:
        tier = 2
    elif "world_boundaries_and_places" in ov_hay and "alternate" not in ov_hay:
        tier = 3
    elif "google" in ov_hay and "lyrs=h" in ov_hay and "gl=cn" not in ov_hay:
        tier = 4
    elif "voyager_only_labels" in ov_hay:
        tier = 5
    elif "dark_only_labels" in ov_hay:
        tier = 6
    else:
        tier = 10
    return (tier, 0 if ov.origin == "curated" else 1, ov.curated_rank)


def select_best_road_overlay(base: MapSource, overlays: list[MapSource]) -> MapSource | None:
    """Return the highest-priority live transparent road overlay matching `base.projection`."""
    same_proj = [ov for ov in overlays if ov.projection == base.projection and ov.map_id != base.map_id
                 and ov.region in ("", "global", base.region)
                 and ov.map_id > 0 and max(ov.min_zoom, base.min_zoom) <= min(ov.max_zoom, base.max_zoom)]
    if not same_proj:
        return None
    same_proj.sort(key=lambda ov: _overlay_rank(base, ov))
    return same_proj[0]


def bind_default_road_overlays(live_sources: list[MapSource]) -> dict[str, Any]:
    """Auto-bind every pure satellite/imagery source to the best same-projection live road overlay.

    Mutates `live_sources` in-place (setting `is_satellite=True` for detected imagery and assigning
    `overlay_id_1` / `overlay_id_2` on pure non-hybrid imagery when a matching live overlay exists).
    """
    overlays = [s for s in live_sources if is_transparent_road_overlay(s) and s.map_id > 0]
    imagery_count = 0
    bound_count = 0
    bindings: list[dict[str, Any]] = []

    for src in live_sources:
        if not is_imagery_source(src):
            continue
        src.is_satellite = True
        imagery_count += 1

        if is_hybrid_imagery(src):
            continue
        if src.overlay_id_1 > 0 or src.overlay_id_2 > 0:
            bound_count += 1
            continue

        best = select_best_road_overlay(src, overlays)
        if best is None:
            continue
        src.overlay_id_1 = best.map_id
        src.overlay_id_2 = best.map_id
        bound_count += 1
        bindings.append(
            {
                "imagery_id": src.map_id,
                "imagery_name": src.name,
                "overlay_id": best.map_id,
                "overlay_name": best.name,
                "projection": src.projection,
            }
        )

    return {
        "imagery_count": imagery_count,
        "bound_count": bound_count,
        "overlay_count": len(overlays),
        "bindings": bindings,
    }


def pair_imagery_with_overlay(base: MapSource, overlay: MapSource) -> tuple[MapSource, MapSource]:
    """Return a non-mutated (overlay, bound_base) pair with native OvitalMap overlay IDs linked."""
    if overlay.map_id <= 0:
        raise ValueError("overlay.map_id must be a positive custom map ID")
    bound_base = replace(
        base,
        overlay_id_1=overlay.map_id,
        overlay_id_2=overlay.map_id,
        is_satellite=True,
    )
    return overlay, bound_base


ROAD_FONT_SIZES = ("small", "normal", "large", "xlarge", "nolabel")
_FONT_SUFFIXES = {
    "small": " [小字]",
    "normal": "",
    "large": " [大字]",
    "xlarge": " [超大字]",
    "nolabel": " [纯路网无字]",
}


def _set_raw_query_param(url_path: str, key: str, value: str | None) -> str:
    """Add, replace, or remove a query parameter while preserving raw Ovital `{$x}` placeholders."""
    if "?" in url_path:
        base, qs = url_path.split("?", 1)
        sep = "?"
    elif "/vt/" in url_path and "=" in url_path:
        # Google `/vt/lyrs=h&hl=zh-CN&x={$x}...` path-style query
        base, qs = url_path.split("/vt/", 1)
        base = base + "/vt/"
        sep = ""
    else:
        base, qs, sep = url_path, "", "?"

    parts = [p for p in qs.split("&") if p] if qs else []
    pat = re.compile(rf"^{re.escape(key)}=", re.IGNORECASE)
    kept = [p for p in parts if not pat.match(p)]
    if value is not None:
        kept.append(f"{key}={value}")
    if not kept:
        return base.rstrip("?")
    return f"{base}{sep}{'&'.join(kept)}"


def apply_road_font_size(overlay: MapSource, font_size: str = "normal") -> MapSource:
    """Return a non-mutated road overlay MapSource tuned for the requested font size.

    Verified native server parameters:
      - Google (`mt0..3` / Worker `/vt`): `scale=1` (256px small), `scale=2` (512px large), `scale=4` (1024px xlarge)
      - Amap (`autonavi.com` `style=8`): `scl=2` (512px crisp small), `scl=1` (256px standard/large),
        `ltype=4` (labels-only xlarge), `ltype=11` (roads-only nolabel)
      - Tencent (`gtimg.com`): `styleid=2` (small/thin roads), `styleid=3` (large labeled roads)
      - Other providers: adjusts `tile_size` (256 vs 512) cleanly.
    """
    mode = font_size.strip().lower()
    if mode not in ROAD_FONT_SIZES:
        raise ValueError(f"Unsupported font_size {font_size!r}; expected one of {ROAD_FONT_SIZES}")

    host_low = overlay.host.lower()
    path = overlay.url_path
    tile_size = overlay.tile_size

    if "google." in host_low or path.startswith("/vt"):
        if mode == "small":
            path = _set_raw_query_param(path, "scale", "1")
            tile_size = 256
        elif mode == "normal":
            path = _set_raw_query_param(path, "scale", None)
            tile_size = 256
        elif mode == "large":
            path = _set_raw_query_param(path, "scale", "2")
            tile_size = 512
        elif mode == "xlarge":
            path = _set_raw_query_param(path, "scale", "4")
            tile_size = 512
        elif mode == "nolabel":
            path = _set_raw_query_param(path, "scale", "1")
            tile_size = 256
    elif "autonavi.com" in host_low:
        path = _set_raw_query_param(path, "ltype", None)
        if mode == "small":
            path = _set_raw_query_param(path, "scl", "2")
            tile_size = 512
        elif mode == "normal":
            path = _set_raw_query_param(path, "scl", "1")
            tile_size = 256
        elif mode == "large":
            path = _set_raw_query_param(path, "scl", "1")
            path = _set_raw_query_param(path, "size", "1")
            tile_size = 256
        elif mode == "xlarge":
            path = _set_raw_query_param(path, "scl", "1")
            path = _set_raw_query_param(path, "ltype", "4")
            tile_size = 256
        elif mode == "nolabel":
            path = _set_raw_query_param(path, "scl", "1")
            path = _set_raw_query_param(path, "ltype", "11")
            tile_size = 256
    elif "gtimg.com" in host_low:
        if mode in ("small", "nolabel"):
            path = _set_raw_query_param(path, "styleid", "2")
            tile_size = 256
        else:
            path = _set_raw_query_param(path, "styleid", "3")
            tile_size = 512 if mode in ("large", "xlarge") else 256
    else:
        tile_size = 512 if mode in ("large", "xlarge") else 256

    clean_name = re.sub(r"\s*\[(?:小字|大字|超大字|纯路网无字)\]$", "", overlay.name)
    return replace(
        overlay,
        name=clean_name + _FONT_SUFFIXES[mode],
        url_path=path,
        tile_size=tile_size,
    )


def build_multi_imagery_groups(live_sources: list[MapSource]) -> list[dict[str, Any]]:
    """Build curated multi-imagery failover & comparison packs from live verified imagery."""
    imagery = [s for s in live_sources if s.is_satellite and not s.is_overlay]
    by_id = {s.map_id: s for s in live_sources if s.map_id > 0}

    def _pick(predicate, limit: int = 8) -> list[MapSource]:
        picked = [s for s in imagery if predicate(s)]
        picked.sort(key=lambda s: (0 if s.origin == "curated" else 1, s.curated_rank, s.name.lower(), s.map_id))
        return picked[:limit]

    specs = [
        (
            "global-wgs84-hd",
            "🌍 全球超清多重卫星组（WGS84 无偏移 · 多源互备）",
            "汇集 Google / Google Earth khms / Bing 动态 / Esri / Sentinel-2，任一源波动秒切备用",
            lambda s: s.projection == PROJ_WEBMERCATOR_GLOBAL
            and not is_hybrid_imagery(s)
            and any(k in (s.host + s.name).lower() for k in ("google", "virtualearth", "arcgisonline", "clarity", "eox.at", "nasa")),
        ),
        (
            "china-gcj02-aligned",
            "🇨🇳 国内精准对齐多重卫星组（GCJ-02 · 免偏移）",
            "高德 HTTP 秒开 + 腾讯高清卫星 + Google 火星卫星三源互备，完美对齐国内路网",
            lambda s: s.projection == PROJ_WEBMERCATOR_CHINA and not is_hybrid_imagery(s),
        ),
        (
            "multi-epoch-wayback",
            "⏳ 时序历史对比多重影像组（多时期变迁对比）",
            "Esri Wayback 历史存档 + 日本历史航拍 + 其他已核验历史影像，适合地形变迁核查",
            lambda s: s.category == "historical-imagery"
            or any(k in (s.name + s.host + s.url_path).lower() for k in ("wayback", "2016", "2018", "1984", "1974", "1961", "1936", "s2cloudless")),
        ),
        (
            "regional-official-ortho",
            "🏛️ 亚太/欧美官方超高分航拍多源组",
            "香港地政 / 台湾 NLSC / 日本国土地理院 / 瑞士 10cm 航拍 / 奥地利 / USGS 官方正射影像",
            lambda s: s.category == "asia-pacific-official" or any(k in s.host.lower() for k in ("geodata.gov.hk", "nlsc.gov.tw", "gsi.go.jp", "geo.admin.ch", "basemap.at", "nationalmap.gov")),
        ),
    ]

    groups: list[dict[str, Any]] = []
    for gid, title, desc, pred in specs:
        members = _pick(pred, limit=8)
        if not members:
            continue
        ov_ids = sorted({m.overlay_id_2 for m in members if m.overlay_id_2 > 0 and m.overlay_id_2 in by_id})
        groups.append(
            {
                "id": gid,
                "title": title,
                "description": desc,
                "count": len(members),
                "imagery_ids": [m.map_id for m in members],
                "overlay_ids": ov_ids,
                "members": [
                    {
                        "map_id": m.map_id,
                        "name": m.name,
                        "network_route": m.network_route,
                        "projection_code": m.projection,
                        "overlay_id": m.overlay_id_2,
                        "latency_ms": (None if m.latency_ms is None else int(round(m.latency_ms / 50.0) * 50)),
                    }
                    for m in members
                ],
            }
        )
    return groups
