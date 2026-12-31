"""Generate the README from published snapshots without external requests."""
import json
from collections import Counter
from html import escape
import re
import unicodedata

COLORS = ["#18b79d", "#5288eb", "#e9a039", "#a58bee", "#ec7883", "#3dbbd4", "#94b65d"]
LABELS = {
    "china-mainstream": "国内主流", "satellite-imagery": "卫星遥感",
    "outdoor-topo": "户外地形", "vector-street": "全球矢量",
    "overlays-thematic": "透明叠加", "asia-pacific-official": "官方测绘",
    "historical-imagery": "历史影像",
}


def text(x, y, value, size=21, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}">'
            f'{escape(str(value))}</text>')


def panel(title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 310" role="img">
<title>{escape(title)}</title>
<style>
text{{font-family:Arial,"Microsoft YaHei","Noto Sans CJK SC",sans-serif;font-weight:600;font-variant-numeric:tabular-nums;fill:#102d49}}
.bg{{fill:#f1f6fb}}.track{{fill:#dce6f0}}.grid{{stroke:#c1d0df}}.line{{stroke:#087d72}}.dot{{fill:#087d72}}
@media(prefers-color-scheme:dark){{
  .bg{{fill:#102238}}text{{fill:#eff9ff}}.track{{fill:#233d56}}.grid{{stroke:#35516b}}
  .line{{stroke:#18b79d}}.dot{{fill:#18b79d}}
}}
</style>
<rect class="bg" width="640" height="310" rx="18"/>
<rect x="22" y="20" width="6" height="23" rx="3" fill="#18b79d"/>
{text(40,40,title,23)}
{body}
</svg>
'''


def donut(rows):
    total = sum(rows.values())
    body = text(149, 191, f"{total:,}", 43, "middle")
    offset = 0
    for i, (name, n) in enumerate(rows.items()):
        color = COLORS[i % len(COLORS)]
        pct = 100 * n / max(1, total)
        body += (f'<circle cx="149" cy="176" r="91" transform="rotate(-90 149 176)" '
                 f'fill="none" stroke="{color}" stroke-width="33" pathLength="100" '
                 f'stroke-dasharray="{pct} {100-pct}" stroke-dashoffset="{-offset}"/>')
        offset += pct
        y = 176 + (i - (len(rows)-1)/2) * min(30, 214 / max(1, len(rows)-1))
        body += f'<circle cx="316" cy="{y}" r="7" fill="{color}"/>'
        body += text(337, y+7, name) + text(614, y+7, f"{n:,}", 22, "end")
    return body


def hist(row):
    return row["health"].get("historical_availability") or {}


def eligible(row):
    health = row["health"]
    return (health.get("alive") and not health.get("grace") and not row.get("requires_key")
            and hist(row).get("streak_ok", 1) > 0)


def ranking(rows, history):
    valid = [r for r in rows if eligible(r)]
    if history:
        valid = [r for r in valid if hist(r).get("samples", 0) >= 5 and hist(r).get("rate") is not None]
        valid.sort(key=lambda r: (-hist(r)["rate"], -hist(r)["samples"], r["map_id"]))
    else:
        valid = [r for r in valid if (r["health"].get("latency_ms") or 0) > 0]
        valid.sort(key=lambda r: (r["health"]["latency_ms"], r["map_id"]))
    return valid[:5]


def compact_name(value, budget=28):
    """Keep a predictable column width for mixed CJK and Latin labels."""
    width = 0
    for index, ch in enumerate(value):
        if unicodedata.combining(ch):
            continue
        width += 2 if unicodedata.east_asian_width(ch) in ("W", "F") or ch in "MW@%" else 1
        if width > budget:
            return value[:index].rstrip() + "…"
    return value


def chart_rows(rows, history):
    body = ""
    for i, row in enumerate(ranking(rows, history)):
        y = 89 + i * 44
        name = row["name"]
        release = re.search(r"Wayback.*?(\d{4}-\d{2}-\d{2})", name)
        label = "Wayback " + release[1] if release else compact_name(name)
        if i:
            body += f'<path class="grid" d="M26 {y-29}H614"/>'
        body += f'<g><title>{escape(name)}</title>'
        body += text(74, y, row["map_id"], 19, "end") + text(98, y, label, 19)
        if history:
            body += text(494, y, f'{hist(row)["rate"]:.1%}', 20, "end")
            body += text(614, y, f'{hist(row)["samples"]:,} 次', 19, "end")
        else:
            body += text(614, y, f'{row["health"]["latency_ms"]:,} ms', 20, "end")
        body += "</g>"
    return body or text(26, 156, "暂无符合条件的记录")


def trend(points):
    if len(points) < 2:
        return text(26, 156, "等待下一次订阅快照")
    ordered = sorted(points.items())
    values = [value for _, value in ordered]
    lo, hi = min(values), max(values)
    if lo == hi:
        lo, hi = max(0, lo-1), hi+1
    coords = [(94+478*i/(len(values)-1), 222-122*(v-lo)/(hi-lo)) for i, v in enumerate(values)]
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)
    body = ""
    for y, value in [(100, hi), (161, (hi+lo)/2), (222, lo)]:
        body += f'<path class="grid" stroke-dasharray="6 5" d="M82 {y}H614"/>'
        if int(value) == value:
            body += text(66, y+6, f"{int(value):,}", 17, "end")
    body += f'<polyline points="{path}" class="line" stroke-width="4" fill="none"/>'
    for i, (x, y) in enumerate(coords):
        endpoint = i in (0, len(coords)-1)
        stamp, n = ordered[i]
        body += (f'<circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="{6 if endpoint else 4}">'
                 f'<title>{escape(stamp)} · {n:,}</title></circle>')
        if endpoint:
            body += text(x, y-15, f"{n:,}", 20, "middle")
    for x, stamp, anchor in [(26, ordered[0][0], "start"), (614, ordered[-1][0], "end")]:
        body += text(x, 273, stamp[:16].replace("T", " "), 18, anchor)
    return body


def collection(collected, unique, live):
    """Use a common zero and scale for all stages, including an empty snapshot."""
    rows = [("原始采集", collected), ("去重保留", unique), ("最终收录", live)]
    body = ""
    for i, (label, count) in enumerate(rows):
        y = 70 + 73*i
        length = 366 * count / max(1, collected)
        body += text(26, y+28, label, 21)
        body += f'<rect class="track" x="142" y="{y}" width="366" height="42" rx="8"/>'
        body += (f'<rect class="bar" x="142" y="{y}" width="{length:.2f}" '
                 f'height="42" rx="8" fill="{COLORS[i]}"/>')
        body += text(614, y+29, f"{count:,}", 24, "end")
    return body


def write_charts(root, subscription):
    folder = root / "docs" / "readme"
    folder.mkdir(parents=True, exist_ok=True)
    meta, rows = subscription["meta"], subscription["sources"]
    counts = Counter(LABELS.get(r["category"], "其他") for r in rows)
    routes = Counter(r.get("network_route") for r in rows)
    split = {"国内候选": routes["china-direct"], "海外图源": routes["overseas"]}
    if sum(split.values()) < len(rows):
        split["未分类"] = len(rows) - sum(split.values())
    history = folder / "history.json"
    samples = json.loads(history.read_text(encoding="utf8")) if history.exists() else {}
    samples[meta["generated_at"]] = len(rows)
    samples = dict(sorted(samples.items())[-30:])
    history.write_text(json.dumps(samples, indent=2)+"\n", encoding="utf8", newline="\n")
    charts = {
        "categories": ("图源分类", donut(counts)),
        "routes": ("订阅线路", donut(split)),
        "collection": ("采集与筛选", collection(meta["collected_count"], meta["unique_count"], len(rows))),
        "trend": ("收录趋势 · 发布批次（UTC）", trend(samples)),
        "history": ("历史可用率 · 至少 5 次", chart_rows(rows, True)),
        "latency": ("海外节点 · 单次延迟", chart_rows(rows, False)),
    }
    for name, parts in charts.items():
        (folder / (name+".svg")).write_text(panel(*parts), encoding="utf8", newline="\n")
