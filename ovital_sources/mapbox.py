"""Prepare token-free Ovital records for the browser's private Mapbox export."""
import base64

from .models import FMT_JPG, FMT_PNG, MapSource
from .ovmap_codec import encode_record
from .qr_codec import encode_ovobj_qr


def mapbox_records(templates, sources):
    used = {s["map_id"] for s in sources}
    records = []
    for k in templates:
        if k.get("provider") != "Mapbox" or not k.get("map_id"):
            continue
        path = k["url_path"]
        if (k["map_id"] in used or k["host"] != "api.mapbox.com"
                or not path.startswith(("/styles/v1/mapbox/", "/v4/mapbox.satellite/"))
                or not path.endswith("?access_token=YOUR_MAPBOX_TOKEN")):
            continue
        used.add(k["map_id"])
        src = MapSource(name=k["name"], group="Mapbox", host=k["host"], url_path=path,
                        map_id=k["map_id"], min_zoom=k["min_zoom"], max_zoom=k["max_zoom"],
                        tile_size=k["tile_size"], is_satellite="satellite" in path,
                        image_format=FMT_JPG if k["format"] == "jpg" else FMT_PNG)
        # The QR format has no tile-size field. Export 512 px only as .ovmap.
        records.append(dict(id=src.map_id, record=base64.b64encode(encode_record(src)).decode(),
                            qr=encode_ovobj_qr(src).split("&ul=")[0] if src.tile_size == 256 else None))
    return records
