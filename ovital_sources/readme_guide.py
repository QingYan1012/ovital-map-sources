"""Reader-facing sections shared by the generated README and local preview."""
from collections import Counter
from html import escape

from .readme_atlas import eligible, hist, ranking


def overview(rows):
    routes = Counter(r.get("network_route") for r in rows)
    return [
        "| 收录图源 | 国内候选 | 海外线路 | 图源分类 |",
        "| ---: | ---: | ---: | ---: |",
        f"| **{len(rows)}** | **{routes['china-direct']}** | **{routes['overseas']}** | **{len({r['category'] for r in rows})}** |",
        "",
    ]


def safe_name(row):
    return escape(row["name"]).replace("|", "&#124;").replace("\n", " ")


def network_guide(rows, report, templates):
    from .network_overlays import available, order

    valid = available(rows, report)

    short = {
        331: "高德路网", 344: "腾讯路网", 342: "高德道路", 343: "腾讯道路",
        345: "Google 路网", 346: "Google 路网", 361: "Google Roads",
        348: "CARTO Voyager", 349: "Esri 地名境界", 350: "Esri 交通", 347: "CARTO Dark",
        480: "Esri 深灰注记（Z0–16）",
        210: "Google 卫星", 213: "Google Earth", 264: "Google Satellite",
        215: "Esri 全球影像", 219: "Bing 卫星", 200: "高德卫星", 203: "腾讯卫星",
    }

    def label(mid):
        return f"{mid} · {short.get(mid) or safe_name(valid[mid])}"

    lines = [
        '<a id="network-overlays"></a>', "", "## 🛣️ 按网络选择叠加层", "",
        "先核对底图坐标系、覆盖范围和缩放层级，再按当前网络选择服务。海外访问中国区域的 GCJ-02 底图时，仍须配 GCJ-02 路网。",
        "", "以下使用**全量订阅编号**。扫码导入请看[常用二维码](#common-qr)，组合包有独立编号。", "",
    ]
    for title, groups in [
        ("海外网络 · 全球 WGS84 底图", [("路网", "global"), ("地名与境界", "labels"), ("夜间注记", "night")]),
        ("国内网络 · 中国区域 GCJ-02 底图", [("道路与地名", "china"), ("无文字路网", "plain")]),
    ]:
        lines += [f"### {title}", "", "| 用途 | 首选 | 备用（按顺序） |", "| --- | --- | --- |"]
        for use, group in groups:
            names = [label(mid) for mid in order(valid, group)]
            lines.append(f'| {use} | {names[0] if names else "暂无可用推荐"} | {"<br>".join(names[1:]) or "—"} |')
        lines.append("")
    extra = order(valid, "china_google")
    if extra:
        lines += [f"海外网络访问中国区域 GCJ-02 底图可选 {label(extra[0])}。", ""]
    lines += [
        "<details><summary>推荐依据与自动替补规则</summary>", "",
        "每次发布排除失效、宽限期和质量异常的图源。海外参考历史检测，国内参考有效城市抽测，缺少国内样本时按服务商顺序选择。"
        "至少 5 个样本且成功率达到 95% 的图层优先。同档全球路网优先 Google，缺失时改用 Esri 或 CARTO。同优先级比较成功率和延迟。路网全部失效时保留纯底图，地名和夜间注记仍可手动选择。注记密度随区域和层级变化，局部瓦片可能完全透明。",
        "", "</details>", "", "### 卫星底图搭配", "",
        "在管理页选择同坐标系的叠加层。以下是手动搭配建议，导入包的原有绑定保持不变。", "",
        "| 底图 | 叠加层 | 层级 |", "| --- | --- | --- |",
    ]
    google = next((mid for mid in (210, 213, 264) if mid in valid), None)
    wayback = max((mid for mid, r in valid.items() if "esri wayback" in r["name"].lower()
                   and r.get("is_satellite") and r.get("projection_code") == 0),
                  key=lambda mid: valid[mid]["name"].split("(")[-1], default=None)
    pairs = [(google, "global", 346), (215, "global", 346), (219, "global", 350),
             (wayback, "global", 346), (958, "global", 346), (200, "china", 331), (203, "china", 344)]
    count = 0
    for mid, group, preferred in pairs:
        base = valid.get(mid)
        if mid == 958:
            template = next((k for k in templates if k.get("map_id") == mid and k.get("provider") == "Mapbox"), None)
            if not template or mid in valid or template.get("projection") != "WGS84 (WebMercator)":
                continue
            base = dict(name="[Mapbox 原生卫星](#mapbox)（自备 Token）", projection_code=0,
                        region="global", min_zoom=template["min_zoom"], max_zoom=template["max_zoom"])
        elif not base or not base.get("is_satellite") or base.get("is_overlay"):
            continue
        choices = order(valid, group, preferred, base)
        if not choices:
            continue
        overlay = valid[choices[0]]
        lo = max(base["min_zoom"], overlay["min_zoom"])
        hi = min(base["max_zoom"], overlay["max_zoom"])
        name = short.get(mid) or safe_name(base)
        if mid == wayback:
            name = name.replace("Esri Wayback 历史卫星影像", "Wayback")
        lines.append(f"| {mid} · {name} | {label(choices[0])} | Z{lo}–{hi} |")
        count += 1
    if not count:
        lines.append("| 暂无符合条件的组合 | — | — |")
    return lines + ["", "历史影像与现行路网的年代可能不同。用于定位前，请在目标区域核对道路交叉口等固定地物。", ""]


def picks(rows, quality, portal, templates=()):
    scores = {r["id"]: r for r in quality.get("rows", [])}
    valid = [r for r in rows if eligible(r) and not scores.get(r["map_id"], {}).get("issues")]
    valid.sort(key=lambda r: (-(scores.get(r["map_id"], {}).get("score") or 0),
                              -hist(r).get("samples", 0), r["map_id"]))
    fastest = ranking([r for r in valid if not r["is_overlay"]], False)
    registered = {r["id"] for r in scores.values()
                  if any(p["status"] == "pass" for p in r["regional"])}
    rules = [
        ("日常浏览", lambda r: scores.get(r["map_id"], {}).get("recommended") and not r["is_overlay"], "入选精品包"),
        ("快速预览", lambda r: fastest and r == fastest[0], "海外单次延迟最低的候选底图"),
        ("卫星影像", lambda r: r["category"] == "satellite-imagery" and r["is_satellite"], "查看地物纹理"),
        ("地物比对", lambda r: r["map_id"] in registered, "有区域相对配准通过记录"),
        ("户外地形", lambda r: r["category"] == "outdoor-topo", "查看地形起伏"),
        ("历史对比", lambda r: r["category"] == "historical-imagery", "按影像日期选择"),
        ("夜间浏览", lambda r: not r["is_overlay"] and any(w in r["name"].lower() for w in ("dark", "暗黑", "夜间")), "暗色底图"),
    ]
    lines = [
        '<a id="picks"></a>', "", "## 🧭 按用途选图", "",
        f"在[在线管理页]({portal})按名称选图。这里使用全量订阅编号。",
        "",
        "| 场景 | 编号与图源 | 选择依据 |", "| --- | --- | --- |",
    ]
    for scene, match, reason in rules:
        row = next((r for r in valid if match(r)), None)
        if row:
            lines.append(f'| {scene} | {row["map_id"]} · {safe_name(row)}<br>{row["projection"]} | {reason} |')
        else:
            lines.append(f"| {scene} | 暂无符合条件的记录 | — |")
    lines += ["", "已排除宽限期和异常图源。除快速预览外，同类优先推荐[评分](dist/quality.json)较高的图源。", ""]
    return lines + network_guide(rows, quality, templates)


def _chart(name, title):
    path = f"docs/readme/{name}.svg"
    return f'<a href="{path}"><img src="{path}" width="396" alt="{title}"></a>'


def _pair(left, right):
    # Inline images wrap as a pair on desktop or individually on narrow screens.
    return f'<p align="center">\n  {_chart(*left)}\n  {_chart(*right)}\n</p>'


def diagnostics(rows, quality, subscription):
    lines = [
        '<a id="quality"></a>', "", "## 📈 质量记录", "",
        "点击图表可查看原图。筛选条以原始采集量为基准，趋势图按发布批次等距排列。", "",
        _pair(("categories", "图源分类"), ("routes", "订阅线路")), "",
        _pair(("collection", "原始采集、去重保留与最终收录"), ("trend", "最近 30 次发布的收录趋势")), "",
        _pair(("history", "历史可用率与样本数"), ("latency", "海外节点单次延迟")), "",
        "两份榜单均排除宽限保留的图源。历史可用率相同时，样本较多的排在前面。", "",
        "[最近 30 份快照](docs/readme/history.json) · [检测报告](dist/report.json) · [返回统计](#status)", "",
        "<details><summary>查看排名明细与健康记录</summary>", "",
    ]
    for historical in (True, False):
        lines.extend(["**历史可用率**" if historical else "**海外节点延迟**", ""])
        for row in ranking(rows, historical):
            h = hist(row)
            measure = (f'{h["rate"]:.1%}（{h["samples"]} 次）' if historical
                       else f'{row["health"]["latency_ms"]} ms')
            lines.append(f'- {row["map_id"]} · {safe_name(row)} — {measure}')
        lines.append("")
    grace = sum(bool(r["health"].get("grace")) for r in rows)
    recovered = [r for r in rows if eligible(r) and hist(r).get("streak_ok") == 1 and hist(r).get("fail", 0)]
    lines += [
        f"宽限期保留 {grace} 条。曾失败且当前连续成功 1 次的图源有 {len(recovered)} 条。"
        "可在[诊断报告](dist/report.json)查看失败原因及上次成功时间。",
        "", "</details>", "", "### 国内城市抽测", "",
        "每行对应一次云端抽测，按成功城市数和延迟中位数阅读。历史记录仅反映采样时的网络。",
        "",
    ]
    samples = [r for r in quality.get("rows", []) if r.get("cloud")]
    if samples:
        lines += ["| 图源 | 日期 UTC | 成功城市 | 中位数 |", "| --- | --- | ---: | ---: |"]
        for row in samples:
            c = row["cloud"]
            ms = c.get("median_ms")
            delay = f"{ms} ms" if ms is not None else "—"
            lines.append(f'| {safe_name(row)} | {c["time"][:10]} | {c["success"]}/{c["cities"]} | {delay} |')
    else:
        lines.append("暂无匹配当前路径的城市抽测记录。")
    lines += ["", '<a id="coordinates"></a>', "", "### 坐标与叠加", "",
              "| 标记 | 选图建议 |", "| --- | --- |",
              "| WGS84 | 先选同标记的全球底图与路网，再核对地物。 |",
              "| GCJ-02 | 高德、腾讯图层优先配同标记底图。 |",
              "| BD-09 | 百度图层需核对专用投影、瓦片编号及客户端支持。 |",
              "", "```mermaid", "flowchart LR", "    A[路网或注记] --> C{坐标与层级一致}",
              "    B[卫星底图] --> C", "    C -->|是| D[叠加后核对多个路口]",
              "    C -->|否| E[更换配套图层]", "```", "",
              "在多个路口检查同方向偏移。若只有局部错位，还需检查拍摄时间与影像拼接。"
              "以下数值是独立验证点的相对配准残差，无法据此确定绝对定位精度或工程放样精度。", ""]
    records = [p for r in quality.get("rows", []) for p in r.get("regional", [])]
    if records:
        passed = sum(p["status"] == "pass" for p in records)
        lines += [f"<details><summary>相对配准 · {passed} 条通过，{len(records)-passed} 条待复核</summary>", ""]
    for p in records:
        status = "通过" if p["status"] == "pass" else "待复核"
        residual = p.get("median_residual_m")
        value = f"{residual:.2f} m" if residual is not None else "暂无"
        lines.append(f'- {p["date"]} · {p["lat"]}, {p["lon"]} · Z{p["z"]} · '
                     f'{p["moving"]} 对照 {p["reference"]} · 中位残差 {value} · {status}')
    if records:
        lines.extend(["", "</details>"])
    else:
        lines.append("暂无匹配当前图源的区域配准记录。")
    qr = subscription.get("recommended_qr", {})
    state = ("当前包与已测试样本一致" if qr.get("matches_tested_10_7_7")
             else "当前包尚未整包复验")
    lines += ["", "### 客户端兼容性", "",
              "| 环境 | 验证范围与建议 |", "| --- | --- |",
              f"| Windows 奥维 10.7.7 | 曾验证 18 个图层的二维码。{state}。 |",
              "| Android | 暂无本轮实机记录。先试扫一组路网与底图。 |",
              "| iOS | 暂无本轮实机记录。先确认扫码或相册读取功能。 |", ""]
    return lines
