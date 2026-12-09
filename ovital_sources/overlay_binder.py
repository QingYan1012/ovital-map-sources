"""Universal road-overlay binding for all satellite & aerial imagery sources.

Guarantees coordinate-system alignment when pairing imagery with transparent road/label overlays:
  - WGS84 (projection 0) imagery  <-> WGS84 road/label overlays (Tianditu cia_w, Esri Transportation, Google h, CartoDB labels)
  - GCJ-02 (projection 1) imagery <-> GCJ-02 road/label overlays (Amap style=8, Tencent styleid=3/2, Google h+gl=cn)
  - LatLon (projection 2) imagery <-> LatLon road/label overlays (Tianditu cia_c, Jiangsu yxzj)

Pre-baked hybrid imagery (e.g. Google lyrs=y, Bing Hybrid) is left unbound by default to avoid
duplicate labels, while the web portal still lets users interactively attach any road overlay.
"""

from __future__ import annotations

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
    "路网",
    "道路",
    "注记",
    "标注",
    "境界",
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
    if src.is_satellite or src.category == "satellite-imagery":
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
    same_proj = [ov for ov in overlays if ov.projection == base.projection and ov.map_id != base.map_id and ov.map_id > 0]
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
