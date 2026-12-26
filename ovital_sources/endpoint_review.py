"""Bounded diagnostics for the three Alpine strips and UN ClearMap."""
from datetime import datetime, timezone
from http.client import HTTPException
import json
import os
import time
import urllib.error
import urllib.request

from . import admission, prober
from .models import ProbeResult
from .review_profiles import alpine_layer, clear_map

LAYERS = {"S2B_R022_N47_20191026T101029": 223, "S2A_R065_N47_20160929T102022": 229,
          "walps_autumn_2017": 230, "UN.ClearMap": 294}
NORMAL = "image/avif,image/webp,image/png,image/jpeg,image/*,*/*;q=0.8"
RASTER = "image/jpeg,image/png,*/*;q=0.5"
AUTH = "requires_api_key"
TEMP = "un_non_image_repeated"
STOP = {AUTH, "http_401", "http_403", "http_410", "http_429", "redirect", "service_error"}


def identify(s):
    return "UN.ClearMap" if clear_map(s) else alpine_layer(s)


def classify(body, un):
    mime = prober.detect_image_mime(body)
    if mime:
        return mime, None, ""
    text = body[:8192].lstrip()
    if text.startswith(b"{"):
        try:
            code = json.loads(text)["error"]["code"]
            if type(code) is not int or not 100 <= code <= 999:
                code = None
        except (UnicodeError, ValueError, KeyError, TypeError, RecursionError):
            code = None
        if code in (401, 403) or (un and code in (498, 499)):
            return "json", code, AUTH
        if code == 429:
            return "json", code, "http_429"
        if code and 400 <= code < 500:
            return "json", code, "service_error"
        return "json", code, "non_image_payload"
    return ("markup" if text.startswith(b"<") else "other"), None, "non_image_payload"


def probe(s, timeout, now):
    un = clear_map(s)
    attempts = []
    errors = []
    profile = "standard"
    url = ""

    def reader(src, x, y, z, limit):
        nonlocal profile, url
        url = prober.render_tile_url(src, x, y, z)
        for _ in range(2):
            headers = {"User-Agent": prober.DEFAULT_USER_AGENT,
                       "Accept": NORMAL if profile == "standard" else RASTER}
            req = urllib.request.Request(url, headers=headers)
            item = dict(x=x, y=y, z=z, profile=profile)
            attempts.append(item)
            start = time.monotonic()
            body = b""
            status = None
            meta = {}
            try:
                status, body, _ = prober._read_probe_tile(req, limit, prober._SSL_STRICT, metadata=meta)
            except urllib.error.HTTPError as exc:
                with exc:
                    status = exc.code
                    meta["type"] = (exc.headers or {}).get("Content-Type", "")
                    try:
                        body = exc.read(8192)
                    except (OSError, HTTPException):
                        pass
            except (OSError, ValueError, HTTPException) as exc:
                error = "timeout" if "timed out" in str(exc).lower() or isinstance(exc, TimeoutError) else "network"
            else:
                error = ""
            actual, code, payload_error = classify(body, un)
            if status is not None:
                if 300 <= status < 400:
                    error = "redirect"
                elif status != 200:
                    error = f"http_{status}"
                else:
                    error = payload_error
                if payload_error == AUTH and status not in (401, 403, 410, 429):
                    error = AUTH
            declared = str(meta.get("type", "")).lower().split(";")[0].strip()
            safe_types = {"image/jpeg", "image/png", "image/webp", "image/gif", "application/json",
                          "text/html", "text/plain", "application/octet-stream"}
            item.update(http=status, declared=declared if declared in safe_types else "other",
                        actual=actual, service_code=code, bytes_read=len(body),
                        ms=max(1, round(1000 * (time.monotonic() - start))), error=error)
            if not un and error == "http_415" and profile == "standard":
                profile = "raster"
                continue
            errors.append(error)
            return body, error

    def stop():
        return (not errors or errors[-1] in STOP or errors[-2:] == ["timeout", "timeout"]
                or errors[-2:] == ["http_415", "http_415"])

    result = admission.check(s, timeout, reader=reader, stop=stop)
    valid = [v for v in result["samples"] if "pixels" in v and not v.get("error")]
    failure = "admission_review"
    if errors and errors[-1] in STOP:
        failure = errors[-1]
        result["accepted"] = False
    elif errors and all(errors) and len(set(errors)) == 1:
        failure = errors[0]
        if un and failure == "non_image_payload" and len(errors) >= 2:
            failure = TEMP
    s.endpoint_check = dict(attempts=attempts, result=result)
    if result["accepted"]:
        ok = valid[0]
        hit = next(t for t in attempts if not t["error"] and
                   (t["x"], t["y"], t["z"]) == (ok["x"], ok["y"], ok["z"]))
        return ProbeResult(alive=True, http_status=200, latency_ms=hit["ms"], detected_mime=hit["actual"],
                           tile_bytes=hit["bytes_read"], verified_at=now,
                           tested_url=prober.render_tile_url(s, ok["x"], ok["y"], ok["z"]))
    return ProbeResult(alive=False, error=failure, http_status=attempts[-1]["http"] if attempts else None,
                       verified_at=now, tested_url=url)


def write_report(path, sources, reviews, live, ledger):
    accepted = {id(s) for s in live}
    rows = {r["key"]: r for r in reviews}
    current = {identify(s): s for s in sources if identify(s)}
    items = []
    for layer, mid in LAYERS.items():
        entry = dict(map_id=mid, layer=layer)
        items.append(entry)
        s = current.get(layer)
        if s is None:
            entry.update(status="本轮未采集")
            continue
        review = rows.get(admission.fingerprint(s), {})
        health = ledger.get(admission.identity(s), {})
        evidence = s.endpoint_check or {}
        entry.update(status=review.get("status", "暂缓检测"), included_in_run=id(s) in accepted,
                     grace=id(s) in accepted and bool(health.get("grace")),
                     last_ok=health.get("last_ok"), failures=health.get("streak_fail", 0),
                     error=s.probe_error, reasons=review.get("reasons", []), **evidence)
    history = json.loads(path.read_text(encoding="utf8"))["runs"] if path.exists() else []
    history.append(dict(checked=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        environment="actions" if os.getenv("GITHUB_ACTIONS") == "true" else "local",
                        rows=items))
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(dict(runs=history[-10:]), ensure_ascii=False, indent=2) + "\n",
                    encoding="utf8", newline="\n")
    write_summary(path, history[-1])


def write_summary(path, run):
    environment = "GitHub Actions" if run["environment"] == "actions" else "本地复测"
    lines = ["# 历史影像与 UN.ClearMap 专项复核", "",
             f"{environment} · {run['checked']}。本表仅反映本轮检测，线上订阅以发布结果为准。", "",
             "| ID | 图层 | 有效样本 | 结论 | 响应诊断 |",
             "|---|---|---:|---|---|"]
    for row in run["rows"]:
        checks = row.get("attempts", [])
        samples = row.get("result", {}).get("samples", [])
        passed = sum("pixels" in s and not s.get("error") for s in samples)
        notes = []
        if any(t["http"] == 415 for t in checks):
            notes.append("出现 HTTP 415")
        if any(t["profile"] == "raster" for t in checks):
            notes.append("已尝试精简 Accept，客户端兼容性待确认")
        if any(t["declared"] != t["actual"] and t["actual"].startswith("image/") for t in checks):
            notes.append("响应头与图片实际格式不同")
        codes = sorted({str(t["service_code"]) for t in checks if t["service_code"]})
        if codes:
            notes.append("服务码 " + ", ".join(codes))
        if row.get("error") == AUTH:
            notes.append("要求鉴权，不予宽限")
        elif row.get("grace"):
            notes.append("仅暂时保留，未计为成功")
        elif row.get("error"):
            notes.append(row["error"])
        note = " · ".join(notes) or "—"
        lines.append(f"| {row['map_id']} | {row['layer']} | {passed}/{len(samples)} "
                     f"| {row['status']} | {note} |")
    lines += ["", "恢复要求至少两块不同的有效影像，且通过比例不低于一半。"
              "已移出订阅的图源不能通过宽限恢复。", "",
              f"[最近 10 轮诊断明细]({path.name})", ""]
    path.with_suffix(".md").write_text("\n".join(lines), encoding="utf8", newline="\n")
