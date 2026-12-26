"""Derived quality evidence. Missing measurements never count as successes."""
from collections import Counter
from datetime import date, timedelta, datetime, timezone
import json

from .field_checks import endpoint


def record_day(rec, iso, passed):
    today = date.fromisoformat(iso[:10])
    start = (today - timedelta(days=29)).isoformat()
    days = {k: v for k, v in rec.get("days", {}).items() if start <= k <= iso[:10]}
    ok, total = days.get(iso[:10], (0, 0))
    days[iso[:10]] = [ok + int(passed), total + 1]
    rec["days"] = days


def windows(rec, today=None):
    today = today or datetime.now(timezone.utc).date()
    result = {}
    for count in (7, 30):
        days = [v for k, v in rec.get("days", {}).items()
                if 0 <= (today - date.fromisoformat(k)).days < count]
        n = sum(v[1] for v in days)
        if n:
            result[str(count)] = dict(days=len(days), samples=n,
                                      rate=round(sum(v[0] for v in days) / n, 4))
    return result


def grade(row):
    if row["issues"]:
        return "异常"
    rate = row["history"]
    if row["samples"] < 5 or rate is None:
        return "待验证"
    cloud = row["cloud"] or {}
    if (rate >= .99 and row["samples"] >= 10 and cloud.get("active")
            and cloud["success"] >= .95 * cloud["cities"]
            and row["regional"] and all(p["status"] == "pass" for p in row["regional"])):
        return "S"
    return "A" if rate >= .95 else "B" if rate >= .85 else "C"


def enrich(root, report, sources, items, intake=None, local=False):
    path = root / "data/imagery-checks.json"
    checks = json.loads(path.read_text(encoding="utf8")) if path.exists() else {}
    if local:
        latest = max((root / "local-quality").glob("imagery-*.json"), default=None)
        if latest:
            candidate = json.loads(latest.read_text(encoding="utf8"))
            if candidate["time"] > checks.get("time", ""):
                checks = candidate
    hist = {s["map_id"]: s["health"].get("historical_availability") or {} for s in items}
    for row in report["rows"]:
        mid = row["id"]
        src = sources[mid]
        if local:
            for point in checks.get("alignment", []):
                if point["moving"] != mid:
                    continue
                ids = (mid, point["reference"])
                if all(i in sources and checks["endpoints"].get(str(i)) == endpoint(sources[i]) for i in ids):
                    key = ("moving", "reference", "lat", "lon", "z")
                    row["regional"] = [p for p in row["regional"] if any(p[k] != point[k] for k in key)]
                    row["regional"].append(point)
        row.update(grade=grade(row), region=src.region, declared=src.max_zoom,
                   windows=hist[mid].get("windows", {}))
        if checks.get("endpoints", {}).get(str(mid)) == endpoint(src):
            levels = checks["levels"][str(mid)]
            row.update(levels=levels, checked=checks["time"][:10],
                       detail_zoom=max((int(z) for z, v in levels.items()
                                        if v == "detail_candidate"), default=None))
    report["grades"] = dict(Counter(r["grade"] for r in report["rows"]))
    if (intake or {}).get("admission"):
        report["admission"] = intake["admission"]
    report["feeds"] = []
    for name, f in (intake or {}).get("feeds", {}).items():
        total = f["passed"] + f["failed"]
        if total:
            report["feeds"].append(dict(name=name, passed=f["passed"], tested=total,
                                        rate=round(f["passed"] / total, 4)))
    report["feeds"].sort(key=lambda f: (-f["rate"], -f["tested"]))


def review_lines(a):
    if not a:
        return []
    from .readme_guide import safe_name
    title = "最近增量复核与全库配置检查" if a["mode"] == "sample" else "图源准入与轮换抽检"
    p = a["trend"][-1]
    rate = f"{p['passed'] / p['tested']:.1%}" if p["tested"] else "暂无样本"
    lines = ["", "### " + title, "",
             f"深检通过 **{p['passed']}/{p['tested']}**（{rate}） · 待验证 {p['pending']} · 隔离 {p['isolated']}",
             "", " · ".join(f"{k} {v}" for k,v in a["counts"].items()),
             "", "[逐项检测结果和最近 30 轮趋势](dist/admission.json) · 管理页可按首次发现、恢复上线、路径变更和异常原因筛选。", ""]
    for r in a["rows"]:
        if not r.get("daily"):
            continue
        check = r["daily"]
        regions = "、".join(t["region"] for t in check["samples"] if t["requested"] == "default" and t.get("pixels"))
        lines += [f"- {safe_name(r)} · {r['status']} · 默认地址有效区域 {regions or '无'}"
                  f" · 已验证历史对照 {check['recent_date'] or '无'}"]
    lines.append("")
    eligible = [r for r in a["rows"] if r["id"] and r["kind"] != "持续在线"]
    if eligible:
        lines += ["| 图源 | 变动 | 最高通过 | 检测结论 |", "|---|---|---:|---|"]
        for r in eligible[:12]:
            level = "Z" + str(r["highest"]) if r.get("highest") is not None else "—"
            lines.append(f"| {r['id']} {safe_name(r)} | {r['kind']} | {level} | {r['status']} |")
    return lines + ["", "在线深检至少需两块内容不同的有效瓦片。新增和恢复候选还需通过至少半数样本。"
                    "两条 MODIS Aqua 日影像仅在默认地址通过时计为成功，历史对照仅用于诊断。"
                    "最高通过层级仅代表本次抽样。历史日期取自名称或路径，像素变化不能证明实际拍摄时间。", ""]


def overview(report):
    if not report.get("grades"):
        return []
    from .readme_guide import safe_name
    rows = report["rows"]
    extra = []
    if report.get("special"):
        extra = ["", f"### {len(report['special'])} 条图源专项复核", "",
                 "专项记录保留原采样结论。本轮状态随构建更新，常规测活不代表深检通过。", "",
                 "| MapID | 专项日期 | 原结论 | 本轮状态 | 原复核说明 |", "|---|---|---|---|---|"]
        for item in report["special"]:
            extra.append(f"| {item['id']} | {item['checked']} | {item['status']} | "
                         f"{item['current']} | {item['note']} |")
        extra += ["", "[查看专项采样明细](dist/review-15.json)", ""]
    lines = extra + review_lines(report.get("admission")) + ["", "### 图源健康与影像细节", "",
             " · ".join(f"**{k}** {report['grades'].get(k, 0)}" for k in
                        ("S", "A", "B", "C", "待验证", "异常")), "",
             "海外累计通过率 A ≥ 95%，B ≥ 85%，其余为 C。少于 5 次待验证，有风险提示优先标为异常。"
             "S 还要求至少 10 次、通过率 ≥ 99%、近期云测成功率 ≥ 95% 且有配准记录并全部通过。", "",
             "| 北京影像抽样 | 声明上限 | 最高细节候选 | 云测成功城市 |",
             "|---|---:|---:|---:|"]
    for r in sorted(rows, key=lambda r: r["id"]):
        if "levels" not in r:
            continue
        c = r["cloud"]
        cities = f"{c['success']}/{c['cities']}" if c else "—"
        if c and c.get("redirects"):
            cities += f"（跳转 {c['redirects']}）"
        lines.append(f"| {r['id']} {safe_name(r)} | Z{r['declared']} | "
                     f"{'Z'+str(r['detail_zoom']) if r['detail_zoom'] else '—'} | {cities} |")
    lines += ["", "细节候选来自北京单点相邻层级的像素差异，不能证明原生分辨率或全国覆盖。"
              "云测仅统计直接返回图片的城市。跳转需另行验证。", ""]
    ranked = [r for r in rows if r["recommended"] and r["samples"] >= 5 and not r["issues"]]
    ranked.sort(key=lambda r: -(r["score"] or 0))
    if ranked:
        for period in ("7", "30"):
            measured = [r for r in ranked if period in r["windows"]]
            if measured:
                best = max(measured, key=lambda r: (r["windows"][period]["rate"], r["windows"][period]["samples"]))
                window = best["windows"][period]
                lines += [f"精品 {period} 天窗口最高通过率 · {safe_name(best)} "
                          f"{window['rate']:.1%}（采样 {window['days']} 天，共 {window['samples']} 次）", ""]
        lines += ["**精品综合评分前五**　" + " · ".join(
            f"{safe_name(r)} {r['score']}" for r in ranked[:5]), ""]
    feeds = [f for f in report["feeds"] if f["tested"] >= 10]
    if feeds:
        lines += ["**上游通过率**（至少实测 10 条，排除延后复测）　" + " · ".join(
            f"{f['name']} {f['passed']}/{f['tested']}" for f in feeds), ""]
    return lines + ["[逐项质量数据](dist/quality.json) · [影像抽样记录](data/imagery-checks.json)", ""]
