"""Public imagery catalogue. Only small metadata records are retained, never raster data."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from http.client import HTTPException
import base64
import json
from pathlib import Path
import re
from urllib.parse import urlencode
from urllib.request import urlopen

CITIES = [
    ["北京",116.4074,39.9042],
    ["上海",121.4737,31.2304],
    ["广州",113.2644,23.1291],
    ["深圳",114.0579,22.5431],
    ["成都",104.0665,30.5728],
    ["武汉",114.3054,30.5931],
    ["西安",108.94,34.34],
    ["昆明",102.83,24.88],
    ["哈尔滨",126.64,45.76],
    ["乌鲁木齐",87.62,43.82],
    ["拉萨",91.13,29.65],
    ["海口",110.33,20.03],
    ["天津",117.2,39.12],
    ["重庆",106.55,29.56],
    ["石家庄",114.51,38.04],
    ["太原",112.55,37.87],
    ["呼和浩特",111.75,40.84],
    ["沈阳",123.43,41.8],
    ["长春",125.32,43.82],
    ["南京",118.8,32.06],
    ["杭州",120.15,30.27],
    ["合肥",117.23,31.82],
    ["福州",119.3,26.08],
    ["南昌",115.86,28.68],
    ["济南",117.12,36.65],
    ["郑州",113.63,34.75],
    ["长沙",112.94,28.23],
    ["南宁",108.37,22.82],
    ["贵阳",106.63,26.65],
    ["兰州",103.83,36.06],
    ["西宁",101.78,36.62],
    ["银川",106.23,38.49],
    ["香港",114.17,22.32],
    ["澳门",113.54,22.19],
    ["台北",121.56,25.03],
    ["青岛",120.38,36.07],
    ["厦门",118.09,24.48],
    ["苏州",120.59,31.3],
]
STAC = "https://earth-search.aws.element84.com/v1/search"
CONFIG = "https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json"
METADATA = re.compile(r"https://metadata\.maptiles\.arcgis\.com/arcgis/rest/services/World_Imagery_Metadata_\d{4}_r\d+/MapServer", re.I)
PRODUCT = re.compile(r"S2[ABC]_\d{2}[A-Z]{3}_\d{8}_\d+_L2A")


def request(url):
    with urlopen(url, timeout=12) as response:
        return json.loads(response.read(8388608))


def search(point, today, fetch=request):
    name, x, y = point
    start = today - timedelta(days=29)
    query = urlencode(dict(collections="sentinel-2-l2a", intersects=json.dumps(
        dict(type="Point", coordinates=[x,y]), separators=(",", ":")),
        datetime=f"{start}T00:00:00Z/{today}T23:59:59Z", limit=100))
    try:
        result = fetch(STAC + "?" + query)
        items = []
        for feature in result["features"]:
            key, props = feature["id"], feature["properties"]
            cloud, stamp = props.get("eo:cloud_cover"), props["datetime"]
            if not PRODUCT.fullmatch(key) or type(cloud) not in (float, int) or not 0 <= cloud <= 100:
                continue
            if start <= date.fromisoformat(stamp[:10]) <= today and "visual" in feature["assets"]:
                items.append([stamp, cloud, key])
        return dict(name=name, items=sorted(items, key=lambda i:i[0], reverse=True),
                    partial=len(result["features"]) >= 100 and any(v.get("rel")=="next" for v in result.get("links", [])))
    except (HTTPException, OSError, ValueError, KeyError, TypeError, AttributeError):
        return dict(name=name, items=[], unavailable=True)


def refresh(root, sources, today=None, fetch=request, persist=True):
    today = today or datetime.now(timezone.utc).date()
    path = root / "dist/satellite.json"
    old = json.loads(path.read_text(encoding="utf8")) if path.is_file() else {}
    keys = set()
    for s in sources:
        if s.host.lower() == "wayback.maptiles.arcgis.com":
            match = re.search(r"/tile/(\d+)/", s.url_path)
            if match:
                keys.add(match[1])
    versions = {k:v for k,v in old.get("versions", {}).items() if k in keys and METADATA.fullmatch(v)}
    try:
        for key, item in fetch(CONFIG).items():
            value = item.get("metadataLayerUrl", "")
            if key in keys and METADATA.fullmatch(value):
                versions[key] = value
    except (HTTPException, OSError, ValueError, TypeError, AttributeError):
        pass
    with ThreadPoolExecutor(3) as pool:
        cities = list(pool.map(lambda p: search(p, today, fetch), CITIES))
    previous = {c["name"]: c for c in old.get("cities", [])}
    for city in cities:
        prior = previous.get(city["name"], {})
        if city.get("unavailable") and prior.get("items"):
            city.update(items=prior["items"], partial=prior.get("partial", False),
                        cached=prior.get("cached", old.get("date")))
    snapshot = dict(date=today.isoformat(), versions=versions, cities=cities)
    if not persist:
        return snapshot
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(snapshot, ensure_ascii=False, separators=(",",":"))+"\n", encoding="utf8")
    return snapshot


def portal_data(root, report):
    path = Path(root) / "dist/satellite.json" if root else None
    snapshot = json.loads(path.read_text(encoding="utf8")) if path and path.is_file() else {}
    package = path.with_name("satellite-daily.ovmap") if path else None
    if package and package.is_file():
        snapshot["download"] = base64.b64encode(package.read_bytes()).decode("ascii")
    backups = (report or {}).get("nasa_latest", {}).get("sources", [])
    return dict(snapshot, points=CITIES, backups=[{k:r.get(k) for k in
                ("map_id", "imagery_date", "name", "dynamic_id")} for r in backups])


def annotation(s):
    """Keep product date, release date and verification time separate."""
    daily = s.daily_check or {}
    valid = [t for t in daily.get("samples", []) if t.get("requested") == "default" and t.get("pixels")]
    dates = {t.get("actual") for t in valid}
    if len(valid) >= 2 and len(dates) == 1 and None not in dates:
        return dict(product_date=valid[0]["actual"], checked=s.verified_at,
                    regions=[t["region"] for t in valid])
    if s.host.lower() == "wayback.maptiles.arcgis.com":
        match = re.search(r"\d{4}-\d\d-\d\d", s.name)
        if match:
            return dict(release_date=match[0])
    return {}


def write_bundle(root, records, backups, today=None):
    """Pick the freshest verified source per band. Never promote grace or stale results."""
    from .nasa_latest import layer, PRODUCTS
    from .ovmap_codec import encode_ovmap
    from .models import FMT_JPG, MapSource
    from .nasa_daily import matches
    today = today or datetime.now(timezone.utc).date()
    best = {}
    for row in records + backups:
        fixed = row.get("origin") == "nasa-latest"
        stamp = row.get("imagery_date") if fixed else (row.get("imagery") or {}).get("product_date")
        health = row.get("health") or {}
        if not stamp or health.get("grace") or not health.get("alive"):
            continue
        when = date.fromisoformat(stamp)
        if not 0 <= (today - when).days <= 2:
            continue
        if fixed:
            if row["map_id"] not in PRODUCTS:
                continue
            source = layer(row["map_id"], stamp)
        else:
            source = MapSource(**{k:v for k,v in row.items() if k in MapSource.__dataclass_fields__})
            if not matches(source):
                continue
            source.image_format = FMT_JPG
        if row["ovital_url"] != source.full_ovital_url:
            continue
        band = source.url_path.split("CorrectedReflectance_")[1].split("/")[0]
        rank = (when, not fixed, "NOAA21" in source.url_path, "NOAA20" in source.url_path)
        if band not in best or rank > best[band][0]:
            best[band] = rank, source
    folder = root / "dist"
    file = folder / "satellite-daily.ovmap"
    if best:
        file.write_bytes(encode_ovmap([s for _,s in best.values()]))
    else:
        file.unlink(missing_ok=True)
    return [dict(band=band, map_id=s.map_id, day=rank[0].isoformat()) for band,(rank,s) in best.items()]
