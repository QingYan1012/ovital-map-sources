"""Post-collect corrections that must survive previous-live reloads.

xyzservices and some upstream .ovmap packs omit China projection or Tencent TMS
Y-axis inversion. Previous live records keep those stored values, so collector
defaults alone cannot fix the next automatic update.
"""

from __future__ import annotations

from .deduplicator import canonical_key
from .models import PROJ_WEBMERCATOR_CHINA, PROJ_WEBMERCATOR_GLOBAL, MapSource
from .secrets import sanitize_tianditu_key

# Exact published names that are safe to replace; later curated names are left alone.
_SAFE_NAME_FIXES: dict[str, str] = {
    "Chian Satellite images": "高德卫星影像（NextGIS）",
    "Gaode.Normal": "高德标准地图（Normal）",
    "Arcgis_Clarity_World_Imagery": "Esri Wayback 历史卫星影像 (2019-05-15)",
}


def infer_known_projection(host: str, url_path: str, current: int = PROJ_WEBMERCATOR_GLOBAL) -> int:
    """Return a confirmed projection for well-known China tile endpoints.

    Google road maps (`lyrs=m`) over China are GCJ-02 even when `gl=cn` does not
    change the tile bytes. Google satellite / hybrid tiles with `gl=cn` are GCJ-02.
    """
    hay = f"{host} {url_path}".lower()
    if any(marker in hay for marker in ("autonavi.com", "amap.com", "gtimg.com", "map.qq.com")):
        return PROJ_WEBMERCATOR_CHINA
    if "google." in hay and _is_google_road_map(hay):
        return PROJ_WEBMERCATOR_CHINA
    if "google." in hay and "gl=cn" in hay and _is_google_imagery_or_hybrid(hay):
        return PROJ_WEBMERCATOR_CHINA
    return current


def _is_google_road_map(hay: str) -> bool:
    return "lyrs=m" in hay


def _is_google_imagery_or_hybrid(hay: str) -> bool:
    return any(token in hay for token in ("lyrs=s", "lyrs=y"))


def rewrite_tencent_y_axis(host: str, url_path: str) -> str:
    """Flip Tencent TMS Y when an upstream template stored uninverted `{$y}`."""
    host_low = host.lower()
    if "gtimg.com" not in host_low and "map.qq.com" not in host_low:
        return url_path
    if "{$y!}" in url_path or "{$y!/" in url_path:
        return url_path
    rewritten = url_path.replace("{$y/16}", "{$y!/16}").replace("{$y}", "{$y!}")
    return rewritten


def normalize_source(src: MapSource) -> tuple[str, str] | None:
    """Apply confirmed projection, Tencent Y-flip, and safe name corrections in place.

    Returns `(old_canonical_key, new_canonical_key)` when the identity key changes.
    """
    old_key = canonical_key(src)
    src.projection = infer_known_projection(src.host, src.url_path, src.projection)
    new_path = rewrite_tencent_y_axis(src.host, src.url_path)
    if new_path != src.url_path:
        src.url_path = new_path
    sanitized_path, keyed = sanitize_tianditu_key(src.url_path)
    if sanitized_path != src.url_path:
        src.url_path = sanitized_path
    if keyed:
        src.requires_key = True
    hay = f"{src.host} {src.url_path} {src.name}".lower()
    if any(tok in hay for tok in ("epsg3031", "epsg3413", "ice_velocity_antarctica", "ice_velocity_greenland")):
        note = "极地投影图层，URL 使用 EPSG:3031/3413，并非 Web Mercator"
        if note not in (src.notes or ""):
            src.notes = f"{src.notes} | {note}" if src.notes else note
    fixed_name = _SAFE_NAME_FIXES.get(src.name)
    if fixed_name:
        src.name = fixed_name
    new_key = canonical_key(src)
    if old_key != new_key:
        return old_key, new_key
    return None


def normalize_sources(sources: list[MapSource]) -> list[tuple[str, str]]:
    """Normalize every collected source and return identity-key rewrites."""
    rewrites: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for src in sources:
        changed = normalize_source(src)
        if changed and changed not in seen:
            seen.add(changed)
            rewrites.append(changed)
    return rewrites


def migrate_identity_map(mapping: dict[str, object], rewrites: list[tuple[str, str]]) -> int:
    """Move registry/ledger entries from pre-correction keys onto rewritten keys."""
    moved = 0
    for old_key, new_key in rewrites:
        if old_key == new_key or old_key not in mapping:
            continue
        if new_key not in mapping:
            mapping[new_key] = mapping[old_key]
            moved += 1
        del mapping[old_key]
    return moved


def flipped_tencent_canonical_key(key: str) -> str:
    """Rewrite a canonical Tencent identity key onto the inverted-Y form."""
    low = key.lower()
    if "gtimg.com" not in low and "map.qq.com" not in low:
        return key
    if "{-y}" in key or "{$y!" in key:
        return key
    return key.replace("{$y/16}", "{$y!/16}").replace("{y}", "{-y}")


def migrate_tencent_canonical_keys(mapping: dict[str, object]) -> int:
    """Move unflipped Tencent registry/ledger keys onto the corrected Y-axis keys."""
    rewrites = []
    for old_key in list(mapping):
        new_key = flipped_tencent_canonical_key(str(old_key))
        if new_key != old_key:
            rewrites.append((str(old_key), new_key))
    return migrate_identity_map(mapping, rewrites)
