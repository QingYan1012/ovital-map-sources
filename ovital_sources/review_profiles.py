"""Source-specific rules are bound to public endpoints, never to reusable labels."""
import re
from urllib.parse import urlsplit, urljoin

ESRI = {"server.arcgisonline.com", "services.arcgisonline.com"}
WAYBACK = "wayback.maptiles.arcgis.com"
HEAT = "heatmap-external-a.strava.com"


def polar(s):
    host, path = s.host.lower(), s.url_path.lower()
    if host in ESRI and path.startswith("/arcgis/rest/services/polar/antarctic_imagery/mapserver/"):
        return 3031
    if host == "gibs.earthdata.nasa.gov":
        match = re.match(r"/wmts/epsg(3031|3413)/", path)
        if match:
            return int(match[1])
    return None


def heatmap(s):
    return s.host.lower() == HEAT and s.url_path.startswith(("/tiles/all/hot/", "/tiles/ride/hot/"))


def tokyo(s):
    return (s.host.lower() == "boiledorange73.sakura.ne.jp"
            and s.url_path.startswith("/ws/tile/Tokyo5000-900913/"))


def secure_tile(url):
    parsed = urlsplit(url)
    if (parsed.scheme == "http" and parsed.netloc.lower() in ESRI
            and parsed.path.lower().startswith("/arcgis/rest/services/")
            and "/mapserver/tile/" in parsed.path.lower()):
        return parsed._replace(scheme="https").geturl()
    return url


def redirect_reason(url, location):
    """Identify an archive fallback without requesting redirect destinations."""
    p = urlsplit(url)
    if p.netloc.lower() == WAYBACK and p.scheme == "https" and location:
        try:
            dest = urlsplit(urljoin(url, location))
        except ValueError:
            return "重定向"
        pattern = r"(.+/mapserver/tile/)([0-9]{1,9})(/[0-9]+/[0-9]+/[0-9]+)"
        a, b = (re.fullmatch(pattern, x.path.lower()) for x in (p, dest))
        if (a and b and p.netloc == dest.netloc and p.scheme == dest.scheme
                and a[1] == b[1] and a[3] == b[3] and a[2] != b[2]):
            return f"历史版本回退 {a[2]} → {b[2]}"
    return "重定向"


# Editor Layer Index footprints. Use separate sites inside each Alpine strip.
ALPINE_POINTS = {
    "S2B_R022_N47_20191026T101029": [(47.1, 12.8, 11), (47.27, 11.4, 11), (46.8, 12.1, 10)],
    "S2A_R065_N47_20160929T102022": [(46.6, 9.3, 11), (46.85, 9.53, 11), (47.1, 9.8, 10)],
    "walps_autumn_2017": [(46.1, 7.1, 11), (46.95, 7.45, 12), (45.8, 6.9, 10)],
}


def alpine_layer(s):
    if s.host.lower() != "imagico.de" or not s.use_https or s.port != 443 or s.projection != 0:
        return None
    for layer in ALPINE_POINTS:
        if s.url_path == "/map/osmim_tiles.php?layer=" + layer + "&z={$z}&x={$x}&y={$y!}":
            return layer
    return None


def clear_map(s):
    return (s.host.lower() == "geoservices.un.org" and s.use_https and s.port == 443
            and s.projection == 0 and s.url_path ==
            "/arcgis/rest/services/ClearMap_WebTopo/MapServer/tile/{$z}/{$y}/{$x}")


def points(s):
    layer = alpine_layer(s)
    if layer:
        return ALPINE_POINTS[layer]
    if s.host.lower() in ESRI:
        path = s.url_path.lower()
        if "/world_terrain_base/mapserver/tile/" in path:
            return [(46.8523, -121.76, 11), (37.7749, -122.4194, 8), (51.5074, -0.1278, 6)]
        if "/canvas/world_light_gray_reference/mapserver/tile/" in path:
            return [(40.7128, -74.006, 13), (37.7749, -122.4194, 8), (48.8566, 2.3522, 9)]
    if tokyo(s):
        return [(35.6812, 139.7671, 14), (35.686, 139.754, 15), (35.693, 139.769, 16)]
    if heatmap(s):
        return [(39.9042, 116.4074, 10), (51.5074, -0.1278, 10),
                (39.9042, 116.4074, 11), (51.5074, -0.1278, 12)]
    if s.host.lower() == WAYBACK:
        return [(39.9042, 116.4074, 10), (51.5074, -0.1278, 13), (40.7128, -74.006, 15)]
    return []

def native_tiles(s):
    """Sample the native polar matrix. These are not Web Mercator XYZ indices."""
    if s.requires_key or not polar(s):
        return []
    if s.host.lower() in ESRI:
        # ArcGIS origin (-33699551, 33699551); Z4 contains the pole in cell 8,8.
        level, col, row = 4, 8, 8
    elif "/500m/" in s.url_path.lower():
        # GIBS 500m WMTS matrix at Z1 is 4 by 4, with 512 px cells.
        level, col, row = 1, 1, 1
    else:
        return []
    if not s.min_zoom <= level <= s.max_zoom:
        return []
    return [(col+i, row+j, level) for j in range(2) for i in range(2)]


def decorate(s, row, evidence):
    from .prober import render_tile_url
    tiles = native_tiles(s)
    if tiles:
        row["native"] = dict(epsg=polar(s), zoom=tiles[0][2],
                             size=256 if s.host.lower() in ESRI else 512,
                             urls=[secure_tile(render_tile_url(s, *t)) for t in tiles])
    reasons = (evidence or {}).get("reasons", [])
    if heatmap(s):
        row["heatmap"] = True
        row["preview_limit"] = min(11, s.max_zoom, (evidence or {}).get("highest") or 11)
    if (s.host.lower().endswith(".basemaps.cartocdn.com") and s.url_path.startswith("/dark_all/")
            and "跨瓦片内容重复" in reasons and (evidence or {}).get("status") == "存量待复核"):
        row.update(preview=None, road=None, repeated=True,
                   preview_blocked="不同位置和层级返回相同像素，已暂停地图预览和本机测速。")
    if s.host.lower() == WAYBACK and any(v.startswith("历史版本回退") for v in reasons):
        row["strict_archive"] = True
        # A redirected image can be useful for context, but cannot verify the selected release.
        row["archive_warning"] = "检测到跨版本回退。仅加载直接返回的瓦片，跳转、跨域受限或缺失时留空。"

def describe(s, row, evidence=None):
    """Decorate previews without changing published endpoint identities."""
    code = polar(s)
    if code:
        row.update(preview=None, road=None, preview_blocked=f"EPSG:{code} 极区网格与当前墨卡托预览不兼容")
    elif row.get("preview"):
        row["preview"] = secure_tile(row["preview"])
    if tokyo(s) or heatmap(s):
        row["focus"] = True
    if evidence:
        row["review"] = {k: evidence[k] for k in ("checked", "highest", "status", "reasons")
                         if k in evidence}
    decorate(s, row, evidence)
