"""Field observations, opt-in Globalping refresh and reproducible QR exports."""
import argparse
import base64
import hashlib
import io
import json
import math
import statistics
import time
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from .qr_codec import encode_ovobj_qr, render_qr_png

API = "https://api.globalping.io/v1/"
MAX_AGE_DAYS = 7
MIN_CITIES = 5
# Only these public, credential-free requests are eligible for cloud submission.
TARGETS = {
    200: "http://webst01.is.autonavi.com/appmaptile?style=6&x=26979&y=12416&z=15",
    201: "http://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x=26979&y=12416&z=15",
    203: "https://p0.map.gtimg.com/sateTiles/15/1686/1271/26979_20351.jpg",
    216: "https://clarity.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer/tile/15/12416/26979",
    219: "https://t0.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/132100121100011?mkt=zh-CN&it=A&n=z",
    350: "https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Transportation/MapServer/tile/15/12416/26979",
    215: "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/15/12416/26979",
}


def qr_bundle(sources):
    """Stable bytes for unchanged selections. Overlay folders sort before bases."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        for src in sorted(sources, key=lambda s: (not s.is_overlay, s.map_id)):
            group = "1-overlays" if src.is_overlay else "2-maps"
            entry = zipfile.ZipInfo(f"{group}/{src.map_id}.png")
            entry.create_system = 0
            archive.writestr(entry, render_qr_png(encode_ovobj_qr(src)))
    return buf.getvalue()


def embed_archive(page, payload):
    return page.replace('href="recommended-qr.zip" download',
                        'href="data:application/zip;base64,' + base64.b64encode(payload).decode()
                        + '" download="recommended-qr.zip"', 1)


def summarize(record, mid):
    target = urlsplit(TARGETS[mid])
    opts = record["measurementOptions"]
    req = opts["request"]
    if (record["status"] != "finished" or record["target"] != target.hostname
            or opts.get("protocol", "HTTPS").lower() != target.scheme
            or req["method"] != "GET" or req["path"] != target.path
            or req.get("query", "") != target.query):
        raise ValueError("Cloud response does not match the expected tile")
    samples = {}
    redirects = 0
    for item in record["results"]:
        p, r = item["probe"], item["result"]
        if p["country"] != "CN" or not p.get("city") or p["city"] in samples:
            continue
        redirects += int(r.get("statusCode") in (301, 302, 303, 307, 308))
        ms = r.get("timings", {}).get("total")
        ok = (r.get("statusCode") == 200
              and r.get("headers", {}).get("content-type", "").lower().startswith("image/")
              and isinstance(ms, (int, float)) and math.isfinite(ms) and ms >= 0)
        samples[p["city"]] = ms if ok else None
    if not samples:
        raise ValueError("No eligible cloud samples")
    good = sorted(ms for ms in samples.values() if ms is not None)
    return dict(time=record["createdAt"], measurement=record["id"], cities=len(samples),
                redirects=redirects, success=len(good), median_ms=statistics.median(good) if good else None,
                p95_ms=good[math.ceil(len(good)*.95)-1] if good else None,
                failed=sorted(k for k,v in samples.items() if v is None))


def recent(utc, now, days):
    then = datetime.fromisoformat(utc.replace("Z", "+00:00"))
    return 0 <= (now-then).total_seconds() <= days*86400


def endpoint(s):
    return [s.full_ovital_url, s.serverpart_spec, s.projection, s.min_zoom, s.max_zoom]


def observations(root, sources, now=None, local=False):
    now = now or datetime.now(timezone.utc)
    path = root / "data/field-checks.json"
    if not path.exists():
        return {}, {}
    data = json.loads(path.read_text(encoding="utf-8"))
    valid = {s.map_id for s in sources if data["endpoints"].get(str(s.map_id)) == endpoint(s)}
    cloud = {}
    private = root / "local-quality/cloud.json"
    if local and private.exists():
        data["cloud"].update(json.loads(private.read_text(encoding="utf-8")))
    for key, row in data["cloud"].items():
        mid = int(key)
        if mid in valid:
            row["active"] = row.get("redirects", 0) < row["cities"] and row["cities"] >= MIN_CITIES and recent(row["time"], now, MAX_AGE_DAYS)
            cloud[mid] = row
    regions = {}
    for row in data["alignment"]:
        if {row["reference"], row["moving"]} <= valid:
            regions.setdefault(row["moving"], []).append(row)
    return cloud, regions


def api(route, payload=None):
    request = urllib.request.Request(API+route,
        data=json.dumps(payload).encode() if payload else None,
        headers={"Content-Type":"application/json", "User-Agent":"OvitalQuality/1.1"})
    with urllib.request.urlopen(request, timeout=35) as response:
        return json.load(response)


def refresh(root):
    cities = sorted({p["location"]["city"] for p in api("probes")
                     if p["location"]["country"] == "CN" and p["location"].get("city")})[:30]
    if not cities:
        raise ValueError("No CN probes available")
    locations = [dict(country="CN", city=c, limit=1) for c in cities]
    summaries = {}
    for mid, url in TARGETS.items():
        t = urlsplit(url)
        request = dict(method="GET", path=t.path)
        if t.query:
            request["query"] = t.query
        job = api("measurements", dict(type="http", target=t.hostname, locations=locations,
                  measurementOptions=dict(protocol=t.scheme.upper(), request=request)))
        for _ in range(20):
            time.sleep(3)
            response = api("measurements/"+job["id"])
            if response["status"] == "finished":
                break
        summaries[mid] = summarize(response, mid)
    dest = root/"local-quality/cloud.json"
    dest.parent.mkdir(exist_ok=True)
    temp = dest.with_suffix(".tmp")
    temp.write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    temp.replace(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--refresh", action="store_true", help="Submit allowlisted public sample tiles to Globalping")
    group.add_argument("--verify-client", type=Path, help="Compare with the tested Windows 10.7.7 export")
    args = parser.parse_args()
    root = Path.cwd()
    if args.refresh:
        refresh(root)
        print("Updated local-quality/cloud.json. Run python -m ovital_sources.quality to rebuild.")
    else:
        known = json.loads((root/"data/field-checks.json").read_text(encoding="utf-8"))
        if hashlib.sha256(args.verify_client.read_bytes()).hexdigest() != known["client_sha256"]:
            raise SystemExit("Unknown file. Import into a clean Ovital profile to check compatibility.")
        print("Exact match with the tested Ovital Windows 10.7.7 export (18 layers).")


if __name__ == "__main__":
    main()
