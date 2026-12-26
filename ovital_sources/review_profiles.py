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


def points(s):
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
        if heatmap(s):
            row["preview_limit"] = evidence.get("highest")
        if any("历史版本回退" in v for v in evidence.get("reasons", [])):
            row["archive_warning"] = "部分采样点回退到其他版本，不能据此确认拍摄日期。"
