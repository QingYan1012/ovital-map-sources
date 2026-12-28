"""Evidence for new and returning map endpoints. No URLs or tile bodies in reports."""
from __future__ import annotations

import hashlib
import io
import json
import re
import ssl
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from urllib.parse import urlsplit

from . import nasa_daily
from . import review_profiles as profiles
from .deduplicator import canonical_key
from .discoverer import is_safe_public_host
from .prober import (DEFAULT_USER_AGENT, choose_probe_targets, latlon_to_xyz,
                     render_tile_url)
from .secrets import redact_url_secrets


def identity(src):
    return redact_url_secrets(canonical_key(src))


def fingerprint(s):
    fields = (s.full_ovital_url, s.serverpart_spec, s.projection, s.min_zoom,
              s.max_zoom, s.tile_size, s.is_overlay)
    return hashlib.sha256(repr(fields).encode()).hexdigest()


def classify(s, prior, ledger, registry):
    key = identity(s)
    mid = registry.get(key)
    old = prior.get(key)
    if old:
        return "持续在线" if fingerprint(old) == fingerprint(s) else "路径或配置变更"
    if mid and any(p.map_id == mid for p in prior.values()):
        return "路径或配置变更"
    if mid or ledger.get(key, {}).get("ok"):
        return "恢复候选"
    if any(p.name == s.name and p.host == s.host for p in prior.values()):
        return "疑似路径变更"
    return "首次发现"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(s, x, y, z, timeout):
    url = profiles.secure_tile(render_tile_url(s, x, y, z))
    p = urlsplit(url)
    if (s.requires_key or p.scheme not in ("http", "https") or p.username is not None
            or not p.hostname or not is_safe_public_host(p.hostname) or "{" in url or "}" in url):
        return None, "地址或模板不符"
    headers = {"User-Agent": DEFAULT_USER_AGENT}
    if s.referer:
        headers["Referer"] = s.referer
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=timeout) as response:
            body = response.read(2097153)
            if response.status != 200 or not 0 < len(body) <= 2097152:
                return None, "响应异常"
            return body, ""
    except urllib.error.HTTPError as error:
        if 300 <= error.code < 400:
            return None, profiles.redirect_reason(url, error.headers.get("Location"))
        return None, "限流" if error.code == 429 else f"HTTP {error.code}"
    except (OSError, ValueError) as error:
        reason = getattr(error, "reason", error)
        if isinstance(reason, ssl.SSLError):
            return None, "证书或 TLS 异常"
        return None, "超时" if isinstance(reason, TimeoutError) else "网络异常"


def grid_issue(s):
    if s.requires_key:
        return "需密钥"
    if s.projection not in (0, 1, 2) or not 0 <= s.min_zoom <= s.max_zoom <= 30:
        return "投影或层级不支持"
    code = profiles.polar(s)
    if code:
        return f"极区投影 EPSG:{code} 不支持"
    path = s.url_path.lower()
    if re.search(r"(?:epsg[:/_-]?)?(?:3031|3413)(?:/|$)", path) and "epsg" in path:
        return "极区投影不支持"
    if (("epsg3857" in path and s.projection != 0)
            or ("epsg4326" in path and s.projection != 2)
            or (s.host.lower().endswith((".autonavi.com", ".map.gtimg.com")) and s.projection != 1)):
        return "坐标系不符"
    return ""


def targets(s):
    if profiles.native_tiles(s):
        return profiles.native_tiles(s)
    points = choose_probe_targets(s)
    if s.host.lower().endswith((".autonavi.com", ".map.gtimg.com")):
        points = [(39.9042, 116.4074, 15), (31.2304, 121.4737, 15), (23.1291, 113.2644, 17)]
    elif s.host.lower() == "gibs.earthdata.nasa.gov" and s.projection == 0:
        points = [(39.9042, 116.4074, 8), (31.2304, 121.4737, 9), (23.1291, 113.2644, 9)]
    lat, lon, _ = points[0]
    result = []
    probes = points if profiles.heatmap(s) else points[:3] + [(lat, lon, s.max_zoom - 1), (lat, lon, s.max_zoom)]
    for a, b, level in probes:
        z = min(s.max_zoom, max(s.min_zoom, level))
        x, y = latlon_to_xyz(a, b, z, s.projection)
        if (x, y, z) not in result:
            result.append((x, y, z))
    return result

def decode(body, s):
    from PIL import Image
    try:
        with Image.open(io.BytesIO(body), formats=("JPEG", "PNG", "WEBP", "GIF")) as image:
            retina = profiles.heatmap(s) and s.tile_size == 256 and image.size == (512, 512)
            if not retina and (image.size != (s.tile_size, s.tile_size) or image.width not in (128, 256, 512, 1024)):
                return None, "瓦片尺寸不符"
            rgba = image.convert("RGBA")
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        return None, "图片损坏或不支持"
    lo, hi = rgba.getchannel("A").getextrema()
    if hi <= 8:
        return None, "全透明"
    if s.is_overlay or profiles.heatmap(s):
        if lo >= 250:
            return None, "叠加层不透明"
    elif all(b - a < 3 for a, b in rgba.getextrema()[:3]):
        return None, "纯色或低纹理"
    return rgba, ""


def check(s, timeout=6, reader=fetch, *, stop=None):
    from PIL import Image, ImageChops, ImageStat
    result = dict(samples=[], accepted=False, reasons=[], highest=None, detail="未验证")
    issue = grid_issue(s)
    if issue:
        result["reasons"].append(issue)
        return result
    seen = {}
    pixels = {}
    for x, y, z in targets(s):
        item = dict(x=x, y=y, z=z)
        result["samples"].append(item)
        try:
            body, error = reader(s, x, y, z, timeout)
            if error == "超时":
                item["retry"] = error
                body, error = reader(s, x, y, z, timeout)
            if not error:
                im, error = decode(body, s)
        except (OSError, ValueError, OverflowError):
            error = "地址或响应异常"
        if error:
            item["error"] = error
            if error == "限流" or (stop and stop()):
                break
            continue
        item["size"] = im.width
        digest = hashlib.sha256(im.tobytes()).hexdigest()
        item["pixels"] = digest
        if digest in seen:
            item["error"] = "跨瓦片内容重复"
            continue
        seen[digest] = z
        pixels[x, y, z] = im
    result["reasons"] = list(dict.fromkeys(t["error"] for t in result["samples"] if "error" in t))
    result["highest"] = max(seen.values(), default=None)
    for (x, y, z), im in pixels.items():
        parent = pixels.get((x // 2, y // 2, z - 1))
        if parent is None or z != s.max_zoom or s.is_overlay:
            continue
        w = parent.width // 2
        a, b = x % 2 * w, y % 2 * w
        enlarged = parent.crop((a, b, a+w, b+w)).resize(im.size, Image.Resampling.BICUBIC)
        delta = ImageStat.Stat(ImageChops.difference(im.convert("RGB"), enlarged.convert("RGB")))
        result["detail"] = "疑似放大" if sum(delta.mean) < 9 else "细节候选"
    result["accepted"] = len(seen) >= 2 and len(seen) * 2 >= len(result["samples"])
    if profiles.heatmap(s) and any(t.get("size") == 512 for t in result["samples"]):
        result["reasons"].append("512 像素热力瓦片，按 256 网格预览，客户端兼容性待确认")
        result["accepted"] = False
    if any(reason.startswith("历史版本回退") for reason in result["reasons"]):
        result["accepted"] = False
    if not result["accepted"] and not result["reasons"]:
        result["reasons"].append("独立样本不足")
    return result

def freshness(s, today):
    dates = re.findall(r"(?<!\d)(\d{4}-\d\d-\d\d)(?!\d)", s.name + " " + s.url_path)
    for value in dates:
        try:
            if date.fromisoformat(value) > today:
                return "日期在未来"
        except ValueError:
            return "无效日期"
    if s.category == "historical-imagery":
        return "历史日期可识别" if dates or re.search(r"(?:18|19|20)\d\d", s.name) else "年代未标明"
    return "日期可识别" if dates else "未声明"


def signatures(row):
    return {(row["projection"], t["z"], t["x"], t["y"], t["pixels"])
            for t in row.get("samples", []) if "pixels" in t and "error" not in t}


def compare_sources(rows, previous):
    index = defaultdict(set)
    for row in previous + rows:
        for sig in signatures(row):
            index[sig].add(row["key"])
    for row in rows:
        matches = Counter(k for sig in signatures(row) for k in index[sig] if k != row["key"])
        row["duplicates"] = sorted(k for k, count in matches.items() if count >= 2)


def assess(sources, previous, ledger, registry, last, timeout, workers=4, checker=check, today=None, deep=False, plan=None):
    today = today or datetime.now(timezone.utc).date()
    prior = {identity(s): s for s in previous}
    known = {r["key"]: r for r in last.get("rows", [])}
    rows = []
    jobs = defaultdict(list)
    for s in sources:
        kind = classify(s, prior, ledger, registry)
        key = fingerprint(s)
        old = known.get(key, {})
        row = dict(key=key, name=redact_url_secrets(s.name), projection=s.projection,
                   kind=kind, status="通过", reasons=[], date_check=freshness(s, today))
        rows.append(row)
        if s.daily_check and nasa_daily.matches(s):
            old_source = prior.get(identity(s))
            s.daily_check["previous_live"] = bool(old_source and fingerprint(old_source) == key)
            row["daily"] = s.daily_check
            row["date_check"] = "产品日 · UTC " + (s.daily_check.get("product_date") or "未核实")
        if not s.alive:
            if s.probe_error == nasa_daily.WAIT and row.get("daily", {}).get("recent_date"):
                row["date_check"] = "默认日期覆盖不足，最近有效对照 · UTC " + row["daily"]["recent_date"]
            reason = {nasa_daily.WAIT: "默认日期覆盖不足，近期影像有效",
                      nasa_daily.BLANK: "默认日期与历史对照均未通过"}.get(s.probe_error, s.probe_error)
            row.update(status="初检失败", reasons=[reason or "连接失败"])
            continue
        issue = grid_issue(s)
        if issue or row["date_check"] in ("日期在未来", "无效日期"):
            row.update(status="隔离", reasons=[issue or row["date_check"]])
            continue
        if row.get("daily"):
            # Reuse the exact, date-checked default samples, never historical controls.
            samples = [t for t in row["daily"]["samples"] if t["requested"] == "default"]
            valid = [t for t in samples if t.get("pixels")]
            passed = len(valid) >= 2 and (kind == "持续在线" or len(valid)*2 >= len(samples))
            row.update(samples=samples, accepted=passed, checked=today.isoformat(),
                       highest=max((t["z"] for t in valid), default=None))
            if not passed:
                row.update(status="待验证", reasons=["有效区域不足，等待下一轮"])
            continue
        if s.endpoint_check:
            # Already decoded at the probe stage. Still run cross-source duplicate checks below.
            row.update(s.endpoint_check["result"], checked=today.isoformat())
            continue
        # Rotate established sources weekly. New, changed and returning paths always run.
        if not deep and kind == "持续在线" and int(key[:8], 16) % 7 != today.toordinal() % 7:
            row["status"] = "常规测活"
            if old.get("status") == "存量待复核":
                row.update(status="存量待复核", reasons=old.get("reasons", []))
            for field in ("samples", "highest", "detail", "checked"):
                if field in old:
                    row[field] = old[field]
            continue
        jobs[s.host.lower()].append((s, row, old))

    def run(group):
        for s, row, old in group:
            if plan:
                result = plan.review(checker, s, timeout)
            else:
                result = checker(s, timeout)
            row.update(result, checked=today.isoformat())
            past = {(t["x"], t["y"], t["z"]): t["pixels"] for t in old.get("samples", [])
                    if "pixels" in t and "error" not in t}
            same = [(t["x"], t["y"], t["z"]) in past and past[t["x"], t["y"], t["z"]] == t["pixels"]
                    for t in result["samples"] if "pixels" in t and "error" not in t
                    and (t["x"], t["y"], t["z"]) in past]
            row["change"] = ("无可比样本" if not same else "样本未变" if all(same) else "像素已变化")
            if not result["accepted"]:
                errors = set(result["reasons"])
                hard = {"图片损坏或不支持", "地址或模板不符", "瓦片尺寸不符", "叠加层不透明"}
                row["status"] = "隔离" if errors and errors <= hard else "待验证"

    groups = []
    for host, group in jobs.items():
        lanes = min(2, plan.limit(host), len(group)) if plan else 1
        groups.extend(group[i::lanes] for i in range(lanes))
    with ThreadPoolExecutor(max_workers=max(1, min(10 if plan else 6, workers))) as pool:
        list(pool.map(run, sorted(groups, key=len, reverse=True)))
    compare_sources(rows, list(known.values()))
    for s, row in zip(sources, rows):
        if row["duplicates"] and row["status"] == "通过":
            row["reasons"].append("同网格至少两块与其他路径完全相同")
            row["status"] = "待验证"
        if row["status"] not in ("待验证", "隔离"):
            continue
        if row["kind"] == "持续在线":
            row["status"] = "存量待复核"
        else:
            s.alive = False
            s.probe_error = "admission_review"
    return rows


def report(sources, rows, live, previous, mode="live"):
    admitted = {id(s) for s in live}
    for s, row in zip(sources, rows, strict=True):
        row["id"] = s.map_id if id(s) in admitted else None
        if row["id"] and row["kind"] == "恢复候选":
            row["kind"] = "恢复上线"
        if row["id"] and row["status"] == "初检失败":
            row["status"] = "宽限保留"
    counts = dict(Counter(r["status"] for r in rows))
    checked = [r for r in rows if "accepted" in r]
    point = dict(time=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 tested=len(checked), passed=sum(r["status"] == "通过" for r in checked),
                 pending=counts.get("待验证", 0), isolated=counts.get("隔离", 0))
    return dict(mode=mode, counts=counts, rows=rows,
                trend=previous.get("trend", [])[-29:] + [point])


def summary(result):
    fields = ("id", "name", "kind", "status", "highest", "detail", "date_check",
              "checked", "change", "reasons", "daily")
    return dict(mode=result["mode"], trend=result["trend"], counts=result["counts"],
                rows=[{k: r[k] for k in fields if k in r} for r in result["rows"]
                      if r["status"] != "常规测活"])


def guard_retention(previous, live):
    old = {s.map_id for s in previous if s.map_id}
    current = {s.map_id for s in live if s.map_id}
    if old and len(old & current) * 5 < len(old) * 4:
        raise ValueError(f"Publication blocked: lost {len(old-current)} of {len(old)} prior MapIDs")
