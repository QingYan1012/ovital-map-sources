"""Independent, date-pinned NASA backup layers. Never feed these into live health."""
from datetime import datetime, timedelta, timezone
import json
import time

from .models import FMT_JPG, MapSource
from .nasa_daily import HOST, POINTS, inspect, read_tile
from .prober import latlon_to_xyz, render_tile_url

PRODUCTS = {
    581: (271, "Bands721", "假彩色 7-2-1"),
    582: (272, "TrueColor", "真彩色"),
}
DAYS = 7


def layer(mid, day):
    original, product, label = PRODUCTS[mid]
    path = (f"/wmts/epsg3857/best/MODIS_Aqua_CorrectedReflectance_{product}/default/"
            f"{day}/GoogleMapsCompatible_Level9/" + "{$z}/{$y}/{$x}.jpeg")
    return MapSource(name=f"NASA Aqua {label.split()[0]}备用 {day}", host=HOST, url_path=path,
                     group="NASA 日期备用", category="satellite-imagery", map_id=mid,
                     min_zoom=1, max_zoom=9, image_format=FMT_JPG, is_satellite=True,
                     origin="nasa-latest", notes=f"对应动态源 {original}，影像日期 {day} UTC，固定日期")


def select(mid, now, timeout=6, reader=read_tile):
    """Find the most recent confirmed date within a bounded check window."""
    today = now.astimezone(timezone.utc).date()
    trials = []
    failures = 0
    for age in range(DAYS):
        day = (today - timedelta(days=age)).isoformat()
        s = layer(mid, day)
        checks = []
        trials.append(dict(date=day, checks=checks))
        seen = set()
        for region, lat, lon, z in POINTS:
            x, y = latlon_to_xyz(lat, lon, z)
            url = render_tile_url(s, x, y, z)
            start = time.monotonic()
            status, body, actual = reader(url, timeout)
            elapsed = max(1, round((time.monotonic()-start)*1000))
            check = dict(region=region, z=z, x=x, y=y, http=status)
            checks.append(check)
            if status in (401, 403, 410, 429):
                check["result"] = "access_limited"
                return None, trials
            if not status or status >= 500:
                failures += 1
                check["result"] = "network"
                if failures >= 2:
                    return None, trials
                continue
            if status != 200:
                check["result"] = "unavailable"
                continue
            state, pixels = inspect(body)
            check["result"] = state
            if state != "image":
                continue
            if actual != day:
                check["result"] = "date_mismatch"
                continue
            if pixels in seen:
                check["result"] = "duplicate"
                continue
            seen.add(pixels)
            check.update(actual=actual, pixels=pixels)
            if len(seen) >= 2:
                s.alive = True
                s.verified_at = now.isoformat(timespec="seconds")
                s.http_status, s.detected_mime = 200, "image/jpeg"
                s.tile_bytes, s.latency_ms = len(body), elapsed
                row = s.to_subscription_dict()
                row.update(imagery_date=day, dynamic_id=PRODUCTS[mid][0],
                           regions=[c["region"] for c in checks if "pixels" in c],
                           preview=url)
                return row, trials
    return None, trials


def scan(timeout=6, now=None, reader=read_tile):
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    report = dict(meta=dict(checked=now.isoformat(timespec="seconds"), days=DAYS,
                            timezone="UTC"), sources=[], checks={})
    for mid in PRODUCTS:
        row, trials = select(mid, now, timeout, reader)
        report["checks"][str(mid)] = trials
        if row:
            report["sources"].append(row)
        if trials[-1]["checks"][-1]["http"] == 429:
            break
    return report

def write_outputs(root, report):
    from .qr_codec import render_qr_png
    from .field_checks import qr_bundle
    from .ovmap_codec import encode_ovmap
    folder = root / "dist/nasa-latest"
    folder.mkdir(parents=True, exist_ok=True)
    sources = []
    outputs = {}
    for row in report["sources"]:
        s = layer(row["map_id"], row["imagery_date"])
        if row["ovital_url"] != s.full_ovital_url or row["ovobj_qr"] != s.to_subscription_dict()["ovobj_qr"]:
            raise ValueError("Inconsistent NASA snapshot")
        outputs[f"{s.map_id}.png"] = render_qr_png(row["ovobj_qr"])
        sources.append(s)
    if sources:
        outputs["maps.ovmap"] = encode_ovmap(sources)
        outputs["qr.zip"] = qr_bundle(sources)
    for name in ("581.png", "582.png", "maps.ovmap", "qr.zip"):
        target = folder / name
        if name in outputs:
            target.write_bytes(outputs[name])
        else:
            target.unlink(missing_ok=True)
    (root / "dist/nasa-latest.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def attach(root, report):
    path = root / "dist/nasa-latest.json"
    if not path.is_file():
        return
    snapshot = json.loads(path.read_text(encoding="utf8"))
    report["nasa_latest"] = dict(meta=snapshot["meta"], sources=snapshot["sources"])


def portal_data(snapshot):
    """Embed local QR images and the independent JSON for offline use."""
    import base64
    from .qr_codec import render_qr_png
    entries = []
    for row in snapshot["sources"]:
        image = base64.b64encode(render_qr_png(row["ovobj_qr"])).decode("ascii")
        entries.append(dict(row, png="data:image/png;base64," + image))
    return dict(snapshot, sources=entries)


def guide(snapshot):
    if not snapshot:
        return []
    stamp = snapshot["meta"]["checked"][:16].replace("T", " ")
    lines = ["", "### NASA Aqua 最近有效日期备用图源", "",
             f"检测时间 {stamp} UTC。每次在线构建按产品独立回查最近 {DAYS} 天。"
             "每个日期至少需要两个地区返回日期吻合、内容不同的有效瓦片。抽样不代表全球覆盖。", "",
             "备用源单独导入，不替换动态源 271、272。导入后日期固定，需要更新时重新下载。", ""]
    rows = {row["map_id"]:row for row in snapshot["sources"]}
    for mid, (original, _, label) in PRODUCTS.items():
        row = rows.get(mid)
        if not row:
            lines += [f"- {mid} {label} · 本轮未确认有效日期，暂停提供。"]
            continue
        day = row["imagery_date"]
        lines += [f"- **{mid} {label} · {day} UTC**（对应 {original}）"
                  f" · [下载二维码](dist/nasa-latest/{mid}.png) · 已验证{'、'.join(row['regions'])}"]
    lines += ["", "[独立 JSON 及检测明细](dist/nasa-latest.json)"]
    if rows:
        lines[-1] += " · [二维码包](dist/nasa-latest/qr.zip) · [兼容导入包](dist/nasa-latest/maps.ovmap)"
    return lines + [""]
