"""Decode raster templates without decoding unrelated URL parameters."""
import re
import urllib.parse as url
from .intake import reject

QUAD = "{$x}{$y}{$z}{4}"
ALIASES = {
    "tilematrix": "z", "tilecol": "x", "tilerow": "y", "zoom": "z",
    "level": "z", "row": "y", "col": "x", "quadkey": "q", "quad": "q",
    "x": "x", "y": "y", "z": "z", "s": "s", "q": "q", "-y": "-y",
}
_ENCODED = re.compile(r"%7b([a-z0-9_!$+*/:,-]|%(?!7d)[0-9a-f]{2}){1,48}%7d", re.I)
_EXPR = re.compile(r"\$(?:x|y!?|z)(?:[+*-]\d{1,3}|/[1-9]\d{0,2})")


def normalize_template(raw):
    raw = _ENCODED.sub(lambda m: url.unquote(m[0]), raw)
    def alias(m):
        token = m[1].lower()
        if token in ALIASES:
            return "{"+ALIASES[token]+"}"
        if token in {"$x","$y","$z","$y!","$serverpart"} or _EXPR.fullmatch(token):
            return "{"+token+"}"
        return m[0]
    return re.sub(r"\{([^{}]+)\}", alias, raw).replace(QUAD, "{q}").replace("{x}{y}{z}{4}", "{q}")


def valid_tokens(raw):
    tokens = set(re.findall(r"\{([^{}]+)\}", raw))
    allowed = {"x","y","z","s","-y","q","$x","$y","$z","$y!","$serverpart"}
    if any(not _EXPR.fullmatch(t) for t in tokens-allowed):
        return False
    if re.search(r"[{}]", re.sub(r"\{[^{}]+\}", "", raw)):
        return False
    axes = {t.lstrip("$-")[0] for t in tokens if t.lstrip("$-")}
    return "q" in tokens or {"x","y","z"} <= axes


def zoom_bounds(node, lo=1, hi=18):
    def bound(keys, fallback):
        for k in keys:
            v = node.get(k)
            if type(v) is int or (isinstance(v,str) and v.isascii() and v.isdigit() and len(v)<=2):
                return min(24,max(0,int(v)))
        return fallback
    low = bound(("min_zoom","minzoom","minZoom","zmin"),lo)
    return low, max(low,bound(("max_zoom","maxzoom","maxZoom","zmax"),hi))


def _standard_origin(x, y):
    try:
        return abs(float(x) + 20037508.342789) < 1 and abs(float(y) - 20037508.342789) < 1
    except (TypeError, ValueError, OverflowError):
        return False


def arcgis_record(data, address):
    """Only cached tiles on the standard Web Mercator grid are usable here."""
    info = data.get("tileInfo")
    if not isinstance(info,dict) or data.get("singleFusedMapCache") is False:
        return
    ref = info.get("spatialReference") or data.get("spatialReference") or {}
    if not isinstance(ref,dict) or str(ref.get("latestWkid") or ref.get("wkid")) not in ("3857","102100","102113","900913"):
        reject("arcgis_grid")
        return
    size = info.get("cols",256)
    if size not in (256,512) or info.get("rows",size)!=size:
        reject("arcgis_grid")
        return
    base = url.urlsplit(address)
    if not base.path.rstrip("/").lower().endswith("/mapserver"):
        reject("arcgis_base")
        return
    fmt = str(info.get("format","")).lower()
    if not fmt.startswith(("jpg","jpeg","png","mixed")):
        reject("arcgis_format")
        return
    if not isinstance(info.get("lods"), list):
        reject("arcgis_lods")
        return
    levels = [v["level"] for v in info["lods"] if isinstance(v,dict) and type(v.get("level")) is int]
    origin = info.get("origin")
    if origin is not None and (not isinstance(origin, dict)
                               or not _standard_origin(origin.get("x"), origin.get("y"))):
        reject("arcgis_grid")
        return
    if not levels or min(levels) < 0 or max(levels) > 24 or set(levels) != set(range(min(levels), max(levels)+1)):
        reject("arcgis_lods")
        return
    path = base.path.rstrip("/")
    yield dict(url=base._replace(path=path+"/tile/{z}/{y}/{x}",query="",fragment="").geturl(),
               name=data.get("mapName") if data.get("mapName") not in (None,"Layers") else path.split("/")[-2],
               minzoom=min(levels),maxzoom=max(levels),tile_size=size,format=fmt)


def wmts_records(root, layers=None):
    """Consume capabilities locally, never follow linked service documents."""
    contents = root.find("{*}Contents")
    if contents is None:
        reject("wmts_contents")
        return
    grids = {}
    for matrix_set in contents.findall("{*}TileMatrixSet"):
        crs = matrix_set.findtext("{*}SupportedCRS","").strip()
        if not re.search(r"(?:[:/]|^)3857$",crs):
            continue
        grid = matrix_set.findtext("{*}Identifier","")
        levels = []
        for m in matrix_set.findall("{*}TileMatrix"):
            ident = m.findtext("{*}Identifier","")
            prefix, _, suffix = ident.rpartition(":")
            if not re.fullmatch(r"\d{1,2}",suffix):
                continue
            z = int(suffix)
            if z>24 or str(z)!=suffix:
                continue
            if any(m.findtext("{*}"+key,str(1<<z))!=str(1<<z) for key in ("MatrixWidth","MatrixHeight")):
                continue
            size=m.findtext("{*}TileWidth","256")
            if size not in ("256","512") or m.findtext("{*}TileHeight",size)!=size:
                continue
            corner = m.findtext("{*}TopLeftCorner")
            if corner is not None:
                coords = corner.split()
                if len(coords) != 2 or not _standard_origin(*coords):
                    continue
            levels.append((z, prefix+":" if prefix else "", int(size)))
        if (levels and len({x[1:] for x in levels}) == 1
                and len({x[0] for x in levels}) == max(levels)[0] - min(levels)[0] + 1):
            grids[grid]=(min(levels)[0],max(levels)[0],*levels[0][1:])
    kvp = None
    for op in root.findall(".//{*}Operation"):
        if op.get("name") == "GetTile":
            for get in op.findall(".//{*}Get"):
                modes = [v.text for v in get.findall(".//{*}Value")]
                if modes and "KVP" not in modes:
                    continue
                kvp = get.get("{http://www.w3.org/1999/xlink}href")
                if kvp:
                    break
    for layer in contents.findall("{*}Layer"):
        if layers and layer.findtext("{*}Identifier", "") not in layers:
            continue
        grids_for_layer = [n.text for n in layer.findall("{*}TileMatrixSetLink/{*}TileMatrixSet") if n.text in grids]
        if not grids_for_layer:
            reject("wmts_grid")
            continue
        grid=grids_for_layer[0]
        lo,hi,prefix,size=grids[grid]
        styles=layer.findall("{*}Style")
        styles.sort(key=lambda x:x.get("isDefault","").lower() not in ("true","1"))
        values={"Style":styles[0].findtext("{*}Identifier","default") if styles else "default",
                "TileMatrixSet":grid,"Layer":layer.findtext("{*}Identifier","")}
        for dim in layer.findall("{*}Dimension"):
            key=dim.findtext("{*}Identifier")
            value=dim.findtext("{*}Default")
            if key and value:
                values[key]=value
        resources=layer.findall("{*}ResourceURL")
        for res in resources:
            fmt=res.get("format","").lower()
            if res.get("resourceType")!="tile" or fmt not in ("image/png","image/jpeg","image/jpg"):
                continue
            path=res.get("template","")
            for key,value in values.items():
                path=re.sub(re.escape("{"+key+"}"),lambda m:url.quote(value,safe=":,_-"),path,flags=re.I)
            path=re.sub(r"\{TileMatrix\}",lambda m:prefix+"{z}",path,flags=re.I)
            yield dict(layer_id=values["Layer"], name=layer.findtext("{*}Title") or values["Layer"],url=path,
                       minzoom=lo,maxzoom=hi,tile_size=size,format=fmt)
            break
        else:
            fmt=next((n.text for n in layer.findall("{*}Format")
                      if n.text in ("image/png","image/jpeg","image/jpg")), None)
            if not kvp or not fmt:
                reject("wmts_no_raster_template")
                continue
            params = dict(SERVICE="WMTS",REQUEST="GetTile",VERSION="1.0.0",FORMAT=fmt,**values)
            path = kvp.rstrip("?&")
            path += ("&" if "?" in path else "?")+url.urlencode(params)
            path += "&TileMatrix="+url.quote(prefix,safe=":")+"{z}&TileRow={y}&TileCol={x}"
            yield dict(layer_id=values["Layer"], name=layer.findtext("{*}Title") or values["Layer"],
                       url=path,minzoom=lo,maxzoom=hi,tile_size=size,format=fmt)
