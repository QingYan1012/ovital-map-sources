"""Generate the README from published snapshots without external requests."""
import json
from collections import Counter
from html import escape
import re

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
.bg{{fill:#f1f6fb}}text{{fill:#102d49;font-family:Arial,"Microsoft YaHei",sans-serif;font-weight:600}}
@media(prefers-color-scheme:dark){{.bg{{fill:#102238}}text{{fill:#eff9ff}}}}
</style>
<rect class="bg" width="640" height="310" rx="18"/>
<rect x="22" y="20" width="6" height="23" rx="3" fill="#18b79d"/>
{text(40,40,title,23)}
{body}
</svg>
'''


def donut(rows):
    total = sum(rows.values())
    body = text(149, 191, total, 43, "middle")
    offset = 0
    for i, (name, n) in enumerate(rows.items()):
        color = COLORS[i % len(COLORS)]
        pct = 100 * n / max(1, total)
        body += (f'<circle cx="149" cy="176" r="91" transform="rotate(-90 149 176)" '
                 f'fill="none" stroke="{color}" stroke-width="33" pathLength="100" '
                 f'stroke-dasharray="{pct} {100-pct}" stroke-dashoffset="{-offset}"/>')
        offset += pct
        y = 176 + (i - (len(rows)-1)/2) * 30
        body += f'<circle cx="316" cy="{y}" r="7" fill="{color}"/>'
        body += text(337, y+7, name) + text(596, y+7, n, 22, "end")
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


def chart_rows(rows, history):
    body = ""
    for i, row in enumerate(ranking(rows, history)):
        y = 89 + i * 44
        value = (f'{hist(row)["rate"]:.1%} / {hist(row)["samples"]} 次' if history
                 else f'{row["health"]["latency_ms"]} ms')
        name = row["name"]
        release = re.search(r"Wayback.*?(\d{4}-\d{2}-\d{2})", name)
        if release:
            name = "Wayback " + release[1]
        elif len(name) > 15:
            name = name[:14] + "…"
        body += text(24, y, row["map_id"], 19) + text(82, y, name, 19)
        body += text(614, y, value, 20, "end")
    return body or text(24, 156, "暂无符合条件的记录")


def trend(points):
    if len(points) < 2:
        return text(24, 156, "等待下一次订阅快照")
    values = list(points.values())
    lo, hi = min(values)-1, max(values)+1
    coords = [(42+554*i/(len(values)-1), 217-125*(v-lo)/(hi-lo)) for i, v in enumerate(values)]
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)
    body = f'<polyline points="{path}" stroke="#18b79d" stroke-width="4" fill="none"/>'
    for i, (x, y) in enumerate(coords):
        body += f'<circle cx="{x}" cy="{y}" r="5" fill="#18b79d"/>'
        if len(coords) <= 10 or i in (0, len(coords)-1):
            body += text(x, y-13, values[i], 19, "middle")
    for x, stamp, anchor in [(24, min(points), "start"), (616, max(points), "end")]:
        body += text(x, 269, stamp[:16].replace("T", " "), 18, anchor)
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
    funnel = ""
    for i, (name, n) in enumerate([("采集", meta["collected_count"]), ("去重", meta["unique_count"]),
                                    ("收录", len(rows))]):
        y = 66 + i * 72
        width = 374 * n / max(meta["collected_count"], 1)
        funnel += f'<rect x="{310-width/2}" y="{y}" width="{width}" height="48" rx="8" fill="{COLORS[i]}"/>'
        funnel += text(27, y+32, name) + text(610, y+32, n, 24, "end")
    charts = {
        "categories": ("图源分类", donut(counts)),
        "routes": ("订阅线路", donut(split)),
        "collection": ("采集与筛选", funnel),
        "trend": ("收录数量 · 按发布批次 / UTC", trend(samples)),
        "history": ("历史可用率 · 至少 5 次", chart_rows(rows, True)),
        "latency": ("海外节点 · 单次延迟", chart_rows(rows, False)),
    }
    for name, parts in charts.items():
        (folder / (name+".svg")).write_text(panel(*parts), encoding="utf8", newline="\n")
