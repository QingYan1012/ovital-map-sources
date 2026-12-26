"""Offline recommendations and optional local tile measurements."""
import argparse
import hashlib
import http.client
import json
import math
import statistics
import time
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from .field_checks import observations, qr_bundle
from .collector import load_previous_live_sources
from .ovmap_codec import write_ovmap_file
from .prober import (choose_probe_targets, render_tile_url, latlon_to_xyz,
                     detect_image_mime, classify_blank_tile, DEFAULT_USER_AGENT)

LEVELS = (12, 15, 17, 18, 19, 20, 21, 22)


def offset_m(point):
    """Great-circle separation of reference and observed [lat, lon] in one datum."""
    a, b, c, d = map(math.radians, point)
    if not (abs(a) <= math.pi/2 and abs(c) <= math.pi/2 and
            abs(b) <= math.pi and abs(d) <= math.pi):
        raise ValueError("Invalid control point")
    h = math.sin((c-a)/2)**2 + math.cos(a)*math.cos(c)*math.sin((d-b)/2)**2
    return round(12742000 * math.asin(min(1, math.sqrt(h))), 2)


def issues(src, index):
    warnings = []
    if any(tag in src.name for tag in ("路网偏", "地名偏", "标注偏")):
        warnings.append("图源名称标明偏移风险")
    if src.host.lower().endswith((".autonavi.com", ".map.gtimg.com")) and src.projection != 1:
        warnings.append("国内图源坐标系待复核")
    for mid in dict.fromkeys((src.overlay_id_1, src.overlay_id_2)):
        if not mid:
            continue
        ov = index.get(mid)
        if not ov or mid == src.map_id or not ov.is_overlay:
            warnings.append(f"叠加层 {mid} 缺失或类型错误")
        elif ov.projection != src.projection:
            warnings.append(f"叠加层 {mid} 坐标系不同")
        elif ov.region not in ("", "global", src.region):
            warnings.append(f"叠加层 {mid} 覆盖区域不符")
        elif max(src.min_zoom, ov.min_zoom) > min(src.max_zoom, ov.max_zoom):
            warnings.append(f"叠加层 {mid} 无共同层级")
    return warnings


def tile(src, point, z):
    x, y = latlon_to_xyz(*point, z, src.projection)
    from .review_profiles import secure_tile
    return secure_tile(render_tile_url(src, x, y, z))


def fetch(url, timeout):
    req = urllib.request.Request(url, headers={"User-Agent": DEFAULT_USER_AGENT})
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read(2097153)
        if resp.status != 200 or not 120 <= len(body) <= 2097152:
            raise ValueError("tile_size_or_status")
        if not detect_image_mime(body) or classify_blank_tile(body):
            raise ValueError("blank_or_invalid")
    return body, max(1, round((time.perf_counter()-start)*1000))


def measure(src, point, timeout=5, reader=fetch, pause=0.25):
    """Three adjacent tiles for speed. Two distinct adjacent images per zoom for coverage."""
    z = min(src.max_zoom, max(src.min_zoom, 15))
    levels = sorted({n for n in (*LEVELS, src.max_zoom) if src.min_zoom <= n <= src.max_zoom})
    samples, checks = [], {}
    errors = Counter()
    for level in (sorted(set(levels + [z])) if src.is_satellite else [z]):
        x, y = latlon_to_xyz(*point, level, src.projection)
        images = set()
        for i in range(3 if level == z else 2):
            try:
                url = render_tile_url(src, (x+i) % (1 << level), y, level)
                body, ms = reader(url, timeout)
                images.add(body)
                if level == z:
                    samples.append(ms)
            except (OSError, ValueError, http.client.HTTPException) as exc:
                errors[type(exc).__name__] += 1
            time.sleep(pause)
        if src.is_satellite:
            checks[level] = len(images) >= 2
    return dict(samples_ms=samples, tested_zoom=z, errors=dict(errors),
                median_ms=statistics.median(samples) if samples else None,
                levels=checks, highest=max((k for k,v in checks.items() if v), default=None),
                measured_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))


def score(history, local, cloud=None):
    # Laplace smoothing keeps a single success below a long healthy record.
    parts = {}
    if history and history.get("samples"):
        parts["history"] = (60, (history["ok"]+1)/(history["samples"]+2))
    if local:
        ms = local["median_ms"]
        parts["local"] = (25, len(local["samples_ms"])/3 / (1+ms/500) if ms is not None else 0)
        if local["levels"]:
            parts["coverage"] = (15, sum(local["levels"].values())/len(local["levels"]))
    if cloud and cloud["active"]:
        ms = cloud["median_ms"]
        rate = cloud["success"]/cloud["cities"]
        parts["cloud"] = (25, rate/(1+ms/500) if ms is not None else 0)
    if not parts:
        return None
    return round(100*sum(w*v for w,v in parts.values())/sum(w for w,v in parts.values()), 1)


def generate(root, sources, data, local=None, controls=None, label="", point=None, folder=None, *, subscription=None, render_page=True, intake=None):
    folder = folder or root/"dist"
    packs = folder/"ovmap"
    packs.mkdir(parents=True, exist_ok=True)
    index = {s.map_id:s for s in sources}
    cloud, regions = observations(root, sources, local=folder == root/"local-quality")
    rows = []
    from .review_profiles import describe, polar
    reviews = {r["id"]:r for r in (intake or {}).get("admission", {}).get("rows", []) if r.get("id")}
    if not (intake or {}).get("admission") and (root/"dist/admission.json").is_file():
        from .admission import fingerprint
        previous = json.loads((root/"dist/admission.json").read_text(encoding="utf8"))
        reviews = {r["id"]: r for r in previous["rows"] if r.get("id") in index
                   and r.get("key") == fingerprint(index[r["id"]])}
    flagged = {mid for mid, r in reviews.items() if r["status"] == "存量待复核"}
    for item in data:
        mid = item["map_id"]
        src = index[mid]
        health = item["health"]
        hist = health.get("historical_availability", {})
        result = (local or {}).get(mid)
        warnings = issues(src, index)
        if mid in flagged or polar(src):
            warnings.append("存量深检待复核")
        offsets = [offset_m(p) for p in (controls or {}).get(str(mid), [])]
        if offsets and max(offsets) > 20:
            warnings.append("控制点偏移超过 20 米")
        if result and len(result["samples_ms"]) < 2:
            warnings.append("本机有效测速不足两次")
        if result and result["levels"] and result["highest"] is None:
            warnings.append("未检出有效影像层级")
        if not health.get("alive") or health.get("grace") or src.requires_key or (hist and hist.get("streak_ok") == 0):
            warnings.append("未通过本轮独立验证")
        sample = cloud.get(mid)
        if sample and sample["active"] and sample["success"]*2 < sample["cities"]:
            warnings.append("云端成功率低于一半")
        value = score(hist, result, sample)
        lat, lon, z = choose_probe_targets(src)[0]
        center = point if point and result else (lat, lon)
        z = min(src.max_zoom, max(src.min_zoom, 15 if point and result else z))
        ov = index.get(src.overlay_id_2 or src.overlay_id_1)
        overlay = None
        if ov and not issues(src, index):
            z = max(src.min_zoom, ov.min_zoom, min(z, src.max_zoom, ov.max_zoom))
            overlay = tile(ov, center, z)
        rows.append(dict(id=mid, name=src.name, projection=item["projection"], group=src.group,
                         satellite=src.is_satellite, overlay=src.is_overlay, score=value,
                         history=hist.get("rate"), samples=hist.get("samples",0), local=result,
                         cloud=sample, regional=regions.get(mid, []), issues=warnings, offsets_m=offsets, zoom=z, preview=tile(src, center, z),
                         road=overlay, center=center, host=src.host, recommended=False))
        describe(src, rows[-1], reviews.get(mid))
    def rank(r):
        cohort = 0 if r["local"] else 1 if (r["cloud"] or {}).get("active") else 2
        return (bool(r["issues"]), cohort, -(r["score"] or 0), -r["samples"], r["id"])

    rows.sort(key=rank)
    chosen, counts = {}, Counter()
    # Rank local observations within their own cohort before falling back to history.
    for row in rows:
        src = index[row["id"]]
        if src.region not in ("global", "china") or src.name.startswith("["):
            continue
        if src.group == "历史影像" or src.category == "historical-imagery":
            continue
        if (row["overlay"] or row["issues"] or (row["score"] or 0) < 70 or
                counts[src.host] >= 2 or row["samples"] < 3):
            continue
        deps = [i for i in (src.overlay_id_1, src.overlay_id_2) if i]
        if any(r["issues"] or (index[r["id"]].overlay_id_1 or index[r["id"]].overlay_id_2)
               for r in rows if r["id"] in deps):
            continue
        row["recommended"] = True
        counts[src.host] += 1
        chosen[src.map_id] = src
        for i in deps:
            chosen[i] = index[i]
        if sum(counts.values()) >= 15:
            break
    path = packs/"recommended.ovmap"
    qr_path = folder/"recommended-qr.zip"
    tested = False
    if chosen:
        payload = qr_bundle(chosen.values())
        evidence = root/"data/field-checks.json"
        if evidence.exists():
            known = json.loads(evidence.read_text(encoding="utf-8"))
            tested = hashlib.sha256(payload).hexdigest() == known.get("qr_sha256")
        qr_path.write_bytes(payload)
        write_ovmap_file(path, chosen.values())
    else:
        path.unlink(missing_ok=True)
        qr_path.unlink(missing_ok=True)
    report = dict(qr_matches_tested=tested, network=label, base_count=sum(counts.values()), pack_count=len(chosen), rows=rows)
    from .reliability import enrich
    enrich(root, report, index, data, intake, local=folder == root / "local-quality")
    from . import nasa_latest
    nasa_latest.attach(root, report)
    from .special_review import attach
    attach(root, report, index, folder)
    raw = json.dumps(report, ensure_ascii=False, indent=2)
    (folder/"quality.json").write_text(raw, encoding="utf-8")
    if render_page:
        from .portal import build_portal_html
        sub = subscription or dict(sources=data, meta=dict(
            generated_at="", live_count=len(data), collected_count=len(data), dedup_removed_count=0))
        keys = root/"data/keyed_templates.json"
        keyed = json.loads(keys.read_text(encoding="utf-8")) if keys.exists() else []
        page = build_portal_html(sub, keyed, report=report, folder=folder, root=root)
        (folder/"quality.html").write_text(page, encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--ids", type=int, nargs="+", help="Measure only the listed MapIDs")
    parser.add_argument("--network", default="本机网络")
    parser.add_argument("--point", type=float, nargs=2, metavar=("LAT","LON"))
    parser.add_argument("--controls", type=Path)
    args = parser.parse_args()
    path = args.root/"dist/subscription.json"
    subscription = json.loads(path.read_text(encoding="utf-8"))
    items = subscription["sources"]
    sources = load_previous_live_sources(path)
    from .cli import label_wayback
    label_wayback(sources)
    index = {s.map_id:s for s in sources}
    for row in items:
        s = index[row["map_id"]]
        s.network_route = row.get("network_route", s.network_route)
        s.overlay_id_1, s.overlay_id_2 = row["overlay_id_1"], row["overlay_id_2"]
    controls = json.loads(args.controls.read_text(encoding="utf-8")) if args.controls else {}
    if args.point:
        offset_m(args.point*2)
    if any(str(mid) not in {str(k) for k in index} for mid in controls):
        parser.error("Control points contain an unknown MapID")
    local = {}
    for mid in dict.fromkeys(args.ids or []):
        s = index.get(mid)
        if not s or s.requires_key or s.is_overlay:
            parser.error(f"Invalid base MapID {mid}")
        center = args.point or choose_probe_targets(s)[0][:2]
        local[mid] = measure(s, center)
        print(mid, local[mid], flush=True)
    report = generate(args.root, sources, items, local, controls, args.network if local else "",
                      args.point, args.root/"local-quality", subscription=subscription)
    print("local-quality/quality.html", report["base_count"], "recommended")


if __name__ == "__main__":
    main()
