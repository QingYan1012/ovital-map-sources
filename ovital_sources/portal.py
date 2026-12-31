"""GitHub Pages portal HTML/JS renderer (split out of publisher for maintainability)."""

from __future__ import annotations

import html
import base64
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .deduplicator import CATEGORIES, CATEGORY_LABELS

def _load_qr_js() -> str:
    path = Path(__file__).resolve().parent / "templates" / "qrcode-generator.js"
    return path.read_text(encoding="utf-8")


DEFAULT_REPO_SLUG = "QingYan1012/ovital-map-sources"
DEFAULT_BRANCH = "main"


def format_beijing_time(iso_utc: str) -> str:
    try:
        dt = datetime.strptime(iso_utc.strip(), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        cst = dt.astimezone(timezone(timedelta(hours=8)))
        return cst.strftime("%Y-%m-%d %H:%M (北京时间)")
    except Exception:
        return iso_utc


def _raw_url(repo_slug: str, branch: str, rel_path: str) -> str:
    return f"https://raw.githubusercontent.com/{repo_slug}/{branch}/{rel_path}"


def _cdn_url(repo_slug: str, branch: str, rel_path: str) -> str:
    return f"https://cdn.jsdelivr.net/gh/{repo_slug}@{branch}/{rel_path}"


def build_portal_html(
    subscription: dict[str, Any],
    keyed_templates: list[dict[str, Any]],
    repo_slug: str = DEFAULT_REPO_SLUG,
    branch: str = DEFAULT_BRANCH,
    *, report=None, folder=None, root=None,
) -> str:
    """Render a compact, zero-dependency static HTML portal for GitHub Pages."""
    from .search_aliases import romanize

    from .performance import panel
    stats_path = folder / "performance.json" if folder else None
    stats = panel(json.loads(stats_path.read_text(encoding="utf8")) if stats_path and stats_path.is_file() else [])

    def fragment(name):
        return (Path(__file__).with_name("templates") / name).read_text(encoding="utf8")

    # Slim client-side JSON projection (~50% smaller HTML & faster parsing in China)
    compact_sources = [
        {
            "map_id": s["map_id"],
            "name": s["name"],
            "pinyin": romanize(s["name"]),
            "group": s["group"],
            "category": s["category"],
            "network_route": s.get("network_route", "overseas"),
            "region": s.get("region","global"),
            "host": s["host"],
            "url_path": s["url_path"],
            "ovital_url": s["ovital_url"],
            "ovobj_qr": s["ovobj_qr"],
            "serverpart": s.get("serverpart", ""),
            "projection": s["projection"],
            "projection_code": s["projection_code"],
            "min_zoom": s["min_zoom"],
            "max_zoom": s["max_zoom"],
            "overlay_id_1": s.get("overlay_id_1", 0),
            "overlay_id_2": s.get("overlay_id_2", 0),
            "overlay_name": s.get("overlay_name", ""),
            "is_satellite": bool(s.get("is_satellite")),
            "is_overlay": bool(s.get("is_overlay")),
            "is_road_overlay": bool(s.get("is_road_overlay")),
            "origin": s.get("origin", ""),
            "imagery": s.get("imagery"),
            "notes": s.get("notes", ""),
            "health": {"latency_ms": (s.get("health") or {}).get("latency_ms"), "grace": (s.get("health") or {}).get("grace", False)},
        }
        for s in subscription["sources"]
    ]
    sources_json = json.dumps(compact_sources, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    sources_json = sources_json.replace("<", "\\u003c")
    qr_js = _load_qr_js()
    from .network_overlays import overlay_plan
    road_plan = json.dumps(overlay_plan(subscription["sources"], report))
    from .mapbox import mapbox_records
    mb_records = json.dumps(mapbox_records(keyed_templates, subscription["sources"]))
    keyed_json = json.dumps(keyed_templates, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    multi_groups_json = json.dumps(
        subscription.get("multi_imagery_groups", []), ensure_ascii=False, separators=(",", ":")
    ).replace("</", "<\\/")
    meta = subscription["meta"]

    sub_raw = _raw_url(repo_slug, branch, "dist/subscription.json")
    sub_cdn = _cdn_url(repo_slug, branch, "dist/subscription.json")
    sub_cn_cdn = _cdn_url(repo_slug, branch, "dist/subscription-china.json")
    sub_os_cdn = _cdn_url(repo_slug, branch, "dist/subscription-overseas.json")
    all_ovmap_cdn = _cdn_url(repo_slug, branch, "dist/ovmap/all-live.ovmap")
    top_ovmap_cdn = _cdn_url(repo_slug, branch, "dist/ovmap/curated-top.ovmap")
    qr_base_cdn = _cdn_url(repo_slug, branch, "dist/qr/google-road-overlay")
    qr_base_raw = _raw_url(repo_slug, branch, "dist/qr/google-road-overlay")

    cn_count = sum(1 for s in subscription["sources"] if s.get("network_route") == "china-direct")
    os_count = len(subscription["sources"]) - cn_count
    lv = meta.get("live_versions") or {}
    lv_badge = ""
    if lv:
        lv_badge = (
            f" · 自动追踪版本: Google kh/v={html.escape(str(lv.get('google_kh_version', '-')))} / "
            f"Bing g={html.escape(str(lv.get('bing_generation', '-')))} / "
            f"Sentinel-2 {html.escape(str(lv.get('sentinel2_year', '-')))}"
        )

    from .satellite import portal_data as satellite_data
    sat_json = json.dumps(satellite_data(root, report), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    tools = buttons = options = tabs = ""
    if report is not None:
        from .field_checks import embed_archive
        template = Path(__file__).with_name("templates") / "quality.html"
        if report.get("nasa_latest"):
            from .nasa_latest import portal_data
            report = dict(report, nasa_latest=portal_data(report["nasa_latest"]))
            buttons += '<button class="btn" onclick="qualityTools.nasa()">NASA 日期备用</button>'
        payload = json.dumps(report, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
        tools = template.read_text(encoding="utf-8").replace("/*DATA*/", payload)
        if report["pack_count"]:
            buttons += embed_archive(
                '<a class="btn cn" href="recommended-qr.zip" download>下载精品二维码</a>',
                (folder/"recommended-qr.zip").read_bytes())
        buttons += '<button class="btn" onclick="qualityTools.summary()">测速与配准</button>'
        for key, label in [("quality","综合评分"),("cloud","云端速度"),("local","本机速度"),("tested","实测层级")]:
            options += f'<option value="{key}">排序：{label}</option>'
        if report.get("admission") or report.get("special"):
            buttons += '<button class="btn" onclick="qualityTools.review()">准入与复测</button>'
        for key, label in [("featured","精品推荐"),("cloud","云端已测"),("regional","配准记录"),("local","本机已测"),("review","待复核")]:
            tabs += f'<button type="button" class="tab-btn" data-preset="{key}">{label}</button>'

    common = ""
    if root is not None and (root / "dist/qr/common/201.png").is_file():
        if any(s["map_id"] == 201 and "高德" in s["name"] for s in compact_sources):
            uri = "data:image/png;base64," + base64.b64encode((root / "dist/qr/common/201.png").read_bytes()).decode()
            common = (f'<div class="qr-card"><img src="{uri}" alt="201" />'
                      '<div class="qt">[201] 高德电子地图</div><div class="qs">GCJ-02 · 单层导入</div>'
                      f'<a class="btn copy-mini" href="{uri}" download="201.png">下载二维码</a></div>')

    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>奥维互动地图图源订阅中心 · 国内直连 + 国外源双线路</title>
  <style>
    :root {{
      --bg: #0b1120; --surface: #111827; --surface-2: #1e293b; --border: rgba(148,163,184,.18);
      --text: #f1f5f9; --dim: #94a3b8; --accent: #38bdf8; --green: #22c55e; --amber: #f59e0b; --purple: #a78bfa;
      --radius: 12px; --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
      background: radial-gradient(1200px 600px at 50% -120px, #172554 0%, var(--bg) 65%);
      color: var(--text); line-height: 1.6; min-height: 100vh;
    }}
    .wrap {{ max-width: 1360px; margin: 0 auto; padding: 28px 18px 64px; }}
    header {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px; margin-bottom: 24px; }}
    h1 {{ font-size: clamp(22px, 3.6vw, 32px); font-weight: 800; letter-spacing: -.4px; }}
    .subtitle {{ color: var(--dim); font-size: 14px; margin-top: 4px; }}
    .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 22px; }}
    .stat {{ background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 14px 16px; }}
    .stat .val {{ font-size: 26px; font-weight: 800; color: var(--accent); }}
    .stat .val.ok {{ color: var(--green); }}
    .stat .val.os {{ color: var(--purple); }}
    .stat .lbl {{ font-size: 12px; color: var(--dim); }}
    .panel {{ background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 18px; margin-bottom: 22px; }}
    .panel h2 {{ font-size: 16px; margin-bottom: 10px; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .route-h {{ font-size: 13.5px; font-weight: 700; margin: 14px 0 8px; display: flex; align-items: center; gap: 8px; }}
    .qr-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(168px, 1fr)); gap: 12px; margin-top: 8px; }}
    .qr-card {{ background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 12px; text-align: center; }}
    .qr-card img {{ width: 146px; height: 146px; background: #fff; padding: 6px; border-radius: 8px; image-rendering: pixelated; }}
    .qr-card .qt {{ font-size: 12.5px; font-weight: 700; margin-top: 8px; }}
    .qr-card .qs {{ font-size: 11px; color: var(--dim); margin: 2px 0 8px; }}
    .sub-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px; }}
    .sub-box {{ background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 12px; display: flex; flex-direction: column; gap: 8px; }}
    .sub-box .t {{ font-size: 13px; font-weight: 700; }}
    .sub-box code {{ font-family: var(--mono); font-size: 11.5px; color: #cbd5e1; word-break: break-all; background: rgba(15,23,42,.6); padding: 6px 8px; border-radius: 6px; }}
    .btn-row {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .btn {{
      display: inline-flex; align-items: center; gap: 6px; border: 1px solid var(--border);
      background: #1e293b; color: var(--text); border-radius: 8px; padding: 6px 12px;
      font-size: 12.5px; font-weight: 600; cursor: pointer; text-decoration: none; transition: .15s;
    }}
    .btn:hover {{ border-color: var(--accent); color: var(--accent); }}
    .btn.primary {{ background: #0284c7; border-color: #0284c7; color: #fff; }}
    .btn.primary:hover {{ background: #0369a1; color: #fff; }}
    .btn.cn {{ background: #15803d; border-color: #15803d; color: #fff; }}
    .btn.cn:hover {{ background: #166534; color: #fff; }}
    .controls {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }}
    .controls input, .controls select {{
      background: var(--surface-2); border: 1px solid var(--border); color: var(--text);
      border-radius: 8px; padding: 8px 12px; font-size: 13.5px; outline: none;
    }}
    .controls input {{ flex: 1 1 240px; }}
    .controls input:focus, .controls select:focus {{ border-color: var(--accent); }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{ padding: 9px 8px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: middle; }}
    th {{ color: var(--dim); font-weight: 600; font-size: 12px; white-space: nowrap; }}
    tr:hover td {{ background: rgba(56,189,248,.05); }}
    .badge {{ display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 11px; font-weight: 600; white-space: nowrap; }}
    .b-ok {{ background: rgba(34,197,94,.16); color: #4ade80; }}
    .b-warn {{ background: rgba(245,158,11,.16); color: #fbbf24; }}
    .b-cat {{ background: rgba(56,189,248,.14); color: #7dd3fc; }}
    .b-cn {{ background: rgba(34,197,94,.18); color: #86efac; }}
    .b-os {{ background: rgba(167,139,250,.18); color: #c4b5fd; }}
    .mono {{ font-family: var(--mono); font-size: 11px; color: #cbd5e1; max-width: 260px; word-break: break-all; }}
    .op-col {{ white-space: nowrap; width: 1%; }}
    .op-col .btn-row {{ flex-wrap: nowrap; gap: 6px; }}
    .quick-tabs {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }}
    .tab-btn {{
      background: var(--surface-2); border: 1px solid var(--border); color: var(--dim);
      border-radius: 999px; padding: 5px 12px; font-size: 12px; font-weight: 600; cursor: pointer; transition: .15s;
    }}
    .tab-btn:hover, .tab-btn.active {{ border-color: var(--accent); color: #fff; background: rgba(2,132,199,.32); }}
    .copy-mini {{ padding: 4px 9px; font-size: 11.5px; white-space: nowrap; }}
    .modal-bg {{
      position: fixed; inset: 0; background: rgba(2,6,23,.78); display: none;
      align-items: center; justify-content: center; z-index: 90; padding: 16px;
    }}
    .modal-bg.show {{ display: flex; }}
    .modal {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
      padding: 20px; max-width: 620px; width: 100%; text-align: center; max-height: 92vh; overflow-y: auto;
    }}
    .modal-ov-row {{
      margin: 12px 0 8px; display: flex; flex-direction: column; gap: 6px; text-align: left;
      background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 10px 12px;
    }}
    .modal-ov-row label {{ font-size: 12px; font-weight: 700; color: #7dd3fc; }}
    .modal-ov-row select {{
      width: 100%; background: var(--bg); border: 1px solid var(--border); color: var(--text);
      border-radius: 8px; padding: 7px 10px; font-size: 12.5px; outline: none;
    }}
    .modal-ov-warn {{ font-size: 11.5px; color: #fbbf24; display: none; }}
    .modal-qr-pair {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin: 12px 0; }}
    .modal-qr-box {{
      background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 12px;
      display: flex; flex-direction: column; align-items: center; gap: 6px;
    }}
    .modal-qr-box .step {{ font-size: 12px; font-weight: 700; color: var(--accent); }}
    .modal-qr-box .qname {{ font-size: 12px; font-weight: 600; color: var(--text); }}
    .modal-qr-box img {{ width: 210px; height: 210px; background: #fff; padding: 6px; border-radius: 8px; display: block; }}
    .ov-pill {{
      display: inline-block; margin-top: 3px; padding: 1px 7px; border-radius: 999px;
      font-size: 11px; background: rgba(56,189,248,.12); color: #7dd3fc; border: 1px solid rgba(56,189,248,.25);
    }}
    .hero-search {{
      background: linear-gradient(135deg, rgba(14,165,233,.14), rgba(99,102,241,.10));
      border: 1px solid rgba(56,189,248,.32); border-radius: 14px; padding: 18px; margin-bottom: 20px;
    }}
    .hero-bar {{ display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }}
    .hero-bar input {{
      flex: 1 1 320px; background: rgba(15,23,42,.88); border: 1px solid rgba(56,189,248,.4);
      color: var(--text); border-radius: 10px; padding: 11px 14px; font-size: 14.5px; outline: none;
    }}
    .hero-bar input:focus {{ border-color: var(--accent); box-shadow: 0 0 0 3px rgba(56,189,248,.18); }}
    .hot-chips {{ display: flex; flex-wrap: wrap; gap: 7px; margin-top: 10px; align-items: center; font-size: 12px; color: var(--dim); }}
    .chip {{
      background: rgba(30,41,59,.9); border: 1px solid var(--border); color: #cbd5e1;
      border-radius: 999px; padding: 3px 10px; font-size: 11.5px; cursor: pointer; transition: .15s;
    }}
    .chip:hover {{ border-color: var(--accent); color: #fff; background: rgba(2,132,199,.35); }}
    .guide-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 10px; margin-top: 14px; }}
    .guide-card {{
      background: rgba(15,23,42,.72); border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px;
      cursor: pointer; transition: .15s; text-align: left; color: var(--text); display: flex; flex-direction: column; gap: 4px;
    }}
    .guide-card:hover {{ border-color: var(--accent); transform: translateY(-1px); background: rgba(30,41,59,.9); }}
    .guide-card .gt {{ font-size: 13.5px; font-weight: 700; }}
    .guide-card .gd {{ font-size: 11.5px; color: var(--dim); line-height: 1.45; }}
    .repo-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 10px; margin-top: 8px; }}
    .repo-card {{
      background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 11px 13px;
      display: flex; flex-direction: column; justify-content: space-between; gap: 8px;
    }}
    .repo-card .rt {{ font-size: 13px; font-weight: 700; display: flex; align-items: center; justify-content: space-between; gap: 6px; }}
    .repo-card .rd {{ font-size: 11.5px; color: var(--dim); }}
    mark {{ background: rgba(250,204,21,.28); color: #fef08a; border-radius: 3px; padding: 0 2px; }}
    .font-bar {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }}
    .font-btn {{
      background: var(--bg); border: 1px solid var(--border); color: var(--dim);
      border-radius: 8px; padding: 4px 9px; font-size: 11.5px; font-weight: 600; cursor: pointer; transition: .15s;
    }}
    .font-btn:hover, .font-btn.active {{ border-color: var(--accent); color: #fff; background: rgba(2,132,199,.38); }}
    .font-hint {{ font-size: 11px; color: #94a3b8; margin-top: 4px; }}
    .batch-bar {{
      position: sticky; bottom: 14px; z-index: 50; display: none; align-items: center; justify-content: space-between;
      gap: 10px; flex-wrap: wrap; background: rgba(15,23,42,.96); border: 1px solid var(--accent);
      border-radius: 12px; padding: 10px 14px; margin-top: 12px; box-shadow: 0 12px 32px rgba(0,0,0,.5);
    }}
    .batch-bar.show {{ display: flex; }}
    .mi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px; margin-top: 8px; }}
    .mi-card {{
      background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px;
      display: flex; flex-direction: column; justify-content: space-between; gap: 8px;
    }}
    .mi-card .mt {{ font-size: 13.5px; font-weight: 700; }}
    .mi-card .md {{ font-size: 11.5px; color: var(--dim); }}
    .mi-tags {{ display: flex; flex-wrap: wrap; gap: 5px; }}
    .mi-tag {{ max-width: min(100%, 18em); overflow:hidden; text-overflow:ellipsis; white-space:nowrap; font-size: 11px; padding: 1px 6px; border-radius: 6px; background: rgba(15,23,42,.7); color: #cbd5e1; }}
    .toast {{
      position: fixed; right: 20px; bottom: 128px; background: #0ea5e9; color: #fff;
      padding: 10px 16px; border-radius: 10px; font-size: 13px; font-weight: 600;
      box-shadow: 0 10px 30px rgba(0,0,0,.35); opacity: 0; pointer-events: none; transition: .2s; z-index: 80;
    }}
    .toast.show {{ opacity: 1; }}
  {fragment("workspace.css")}
  {fragment("satellite.css")}
  {fragment("language.css")}
  </style>
</head>
<body id="home">
{fragment("workspace.html")}
<script>{fragment("language.js")}</script>
{fragment("satellite.html")}
<dialog class="atlasDialog" id="perfDialog" aria-labelledby="perfHeading">
  <form method="dialog"><button class="btn">关闭</button></form>
  <h2 id="perfHeading">搜源统计</h2>
  <!--perf-->{stats}<!--/perf-->
</dialog>
<div class="wrap">
  <header>
    <h1>奥维互动地图图源订阅中心</h1>
    <div class="btn-row">
      <a class="btn primary" href="#downloads">订阅下载</a>
      {buttons}
      <button class="btn" id="satLaunch">最新卫星影像</button>
      <button class="btn" id="perfLaunch" onclick="document.getElementById('perfDialog').showModal()">搜源统计</button>
      <a class="btn" href="https://github.com/{html.escape(repo_slug)}" target="_blank" rel="noopener">GitHub ↗</a>
    </div>
    <div class="subtitle">
      <span id="updBadge" data-utc="{html.escape(meta["generated_at"])}" title="UTC: {html.escape(meta["generated_at"])}">更新于 {html.escape(format_beijing_time(meta["generated_at"]))}</span>
      <span>北京时间 09:17 / 21:43 计划更新{lv_badge}</span>
    </div>
  </header>

  <section class="hero-search" id="guide-hero">
    <div class="hero-bar">
      <input id="heroQ" type="search" placeholder="搜索名称、拼音或编号，例如 gaode weixing、谷歌 卫星、215" />
      <button type="button" class="btn primary" onclick="jumpToCatalog()">立即检索</button>
      <button type="button" class="btn" onclick="resetFilters()">重置</button>
    </div>
    <div class="hot-chips" id="hotChips">
      <span>热门检索：</span>
      <button type="button" class="chip" data-q="谷歌 卫星">谷歌卫星</button>
      <button type="button" class="chip" data-q="必应 动态">必应动态</button>
      <button type="button" class="chip" data-q="高德">高德地图</button>
      <button type="button" class="chip" data-q="天地图 注记">天地图中文注记</button>
      <button type="button" class="chip" data-q="wayback">Esri Wayback 历史卫星</button>
      <button type="button" class="chip" data-q="路网 叠加">全部透明路网</button>
      <button type="button" class="chip" data-q="等高线 户外">户外徒步等高线</button>
      <button type="button" class="chip" data-q="生态">生态保护区/红线</button>
      <button type="button" class="chip" data-q="空域">航空空域/禁飞区</button>
      <button type="button" class="chip" data-q="香港">香港/台湾/日本官图</button>
    </div>
    <div class="guide-grid">
      <button type="button" class="guide-card" onclick="applyGuide('china-qr')">
        <span class="gt">🇨🇳 国内常用图源</span>
        <span class="gd">高德、Esri、Bing 卫星与路网组合</span>
      </button>
      <button type="button" class="guide-card" onclick="applyGuide('cf-worker')">
        <span class="gt">⚡ 国内直连谷歌卫星</span>
        <span class="gd">用自建 Worker 域名生成 6 张专属二维码</span>
      </button>
      <button type="button" class="guide-card" onclick="applyGuide('imagery-overlay')">
        <span class="gt">🛣️ 任意影像叠加路网</span>
        <span class="gd">按坐标系选择底图与路网，组合扫码</span>
      </button>
      <button type="button" class="guide-card" onclick="applyGuide('repos')">
        <span class="gt">📚 按开源图源库浏览</span>
        <span class="gd">查看来源和数量，按库筛选图源</span>
      </button>
    </div>
  </section>

  <section class="stats">
    <div class="stat"><div class="val ok">{meta["live_count"]}</div><div class="lbl">本轮收录</div></div>
    <div class="stat"><div class="val ok">{cn_count}</div><div class="lbl">🇨🇳 国内候选</div></div>
    <div class="stat"><div class="val os">{os_count}</div><div class="lbl">🌍 国外源（需代理/海外）</div></div>
    <div class="stat"><div class="val">{meta["collected_count"]}</div><div class="lbl">全网采集原始图源</div></div>
    <div class="stat"><div class="val">{meta["dedup_removed_count"]}</div><div class="lbl">自动语义去重</div></div>
  </section>

  {fragment("shelf.html")}
  <section class="panel" id="qr-china">
    <h2>🇨🇳 国内常用二维码 <a class="btn" href="#qr-overseas">谷歌二维码 ↓</a></h2>
    <p class="small">点击放大或保存。高德先扫 801，再扫 800。Esri 与 Bing 共用 803，再扫 802 或 804。201 可单独导入。</p>
    <div class="qr-grid">
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/801.png" onerror="this.src='{html.escape(qr_base_raw)}/801.png'" alt="801" /><div class="qt">[801] 高德透明路网</div><div class="qs">🇨🇳 国内直连 · GCJ-02 叠加</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/801.png" download="801_china_amap_road.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/800.png" onerror="this.src='{html.escape(qr_base_raw)}/800.png'" alt="800" /><div class="qt">[800] 高德卫星+路网</div><div class="qs">🇨🇳 国内候选 · 绑定 801</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/800.png" download="800_china_amap_sat.png">下载二维码</a></div>
      {common}
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/803.png" onerror="this.src='{html.escape(qr_base_raw)}/803.png'" alt="803" /><div class="qt">[803] 地名注记（天地图或 Esri）</div><div class="qs">🇨🇳 国内直连 · WGS84 叠加</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/803.png" download="803_china_tianditu_cia.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/802.png" onerror="this.src='{html.escape(qr_base_raw)}/802.png'" alt="802" /><div class="qt">[802] Esri卫星+注记</div><div class="qs">🇨🇳 国内直连 · WGS84 绑定803</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/802.png" download="802_china_esri_sat.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/804.png" onerror="this.src='{html.escape(qr_base_raw)}/804.png'" alt="804" /><div class="qt">[804] Bing卫星+注记</div><div class="qs">🇨🇳 国内直连 · WGS84 绑定803</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/804.png" download="804_china_bing_sat.png">下载二维码</a></div>
    </div>
  </section>

  <section class="panel" id="qr-overseas">
    <h2>🌍 谷歌卫星与路网</h2>
    <p class="small">WGS84 先扫 811 再扫 810，GCJ-02 先扫 821 再扫 820。812、822 是单层备用。请按所在网络选择可用线路。</p>
    <div class="qr-grid">
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/811.png" onerror="this.src='{html.escape(qr_base_raw)}/811.png'" alt="811" /><div class="qt">[811] 谷歌透明路网</div><div class="qs">🌍 国外源 · WGS84 叠加</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/811.png" download="811_google_road_wgs84.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/810.png" onerror="this.src='{html.escape(qr_base_raw)}/810.png'" alt="810" /><div class="qt">[810] 谷歌卫星+谷歌路网</div><div class="qs">🌍 国外源 · WGS84 绑定811</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/810.png" download="810_google_sat_wgs84.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/812.png" onerror="this.src='{html.escape(qr_base_raw)}/812.png'" alt="812" /><div class="qt">[812] 谷歌卫星混合</div><div class="qs">🌍 国外源 · WGS84 单层</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/812.png" download="812_google_hybrid_wgs84.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/821.png" onerror="this.src='{html.escape(qr_base_raw)}/821.png'" alt="821" /><div class="qt">[821] 高德透明路网</div><div class="qs">🇨🇳 国内极速 · 配合 820</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/821.png" download="821_amap_road_gcj02.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/820.png" onerror="this.src='{html.escape(qr_base_raw)}/820.png'" alt="820" /><div class="qt">[820] 谷歌卫星+高德路网</div><div class="qs">🌍 国外源 · GCJ-02 绑定821</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/820.png" download="820_google_sat_gcj02.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/822.png" onerror="this.src='{html.escape(qr_base_raw)}/822.png'" alt="822" /><div class="qt">[822] 谷歌卫星混合</div><div class="qs">🌍 国外源 · GCJ-02 单层</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/822.png" download="822_google_hybrid_gcj02.png">下载二维码</a></div>
    </div>
  </section>

  <section class="panel" id="cf-worker">
    <h2>⚡ 直连部署 · Cloudflare Workers</h2>
    <div class="steps">
      <span><b>01</b> 创建 Worker 并配置 ACCESS_KEY</span>
      <span><b>02</b> 绑定域名并检查 /health</span>
      <span><b>03</b> 在本机生成专属二维码</span>
    </div>
    <div class="btn-row">
      <a class="btn" href="https://github.com/{html.escape(repo_slug)}/tree/{html.escape(branch)}/workers/google-tile-proxy" target="_blank" rel="noopener">手动部署教程 ↗</a>
      <a class="btn" href="https://github.com/{html.escape(repo_slug)}#direct-deploy" target="_blank" rel="noopener">AI 部署提示词 ↗</a>
    </div>
    <p class="small">此处只生成二维码，不会替你部署。请使用自己的域名和密钥。二维码及协议串包含个人配置，请勿公开分享。</p>
    <div class="controls" style="margin-bottom:10px;">
      <input id="cfHost" type="text" placeholder="你的 Worker 自定义域名，如 tiles.yourdomain.com" />
      <input id="cfKey" type="password" autocomplete="off" placeholder="ACCESS_KEY（必填；Worker 未配置密钥时拒绝服务）" style="max-width:240px;" />
      <select id="cfFontSize" title="路网字体大小">
        <option value="normal">🔤 路网字号：标准</option>
        <option value="small">🔤 路网字号：小字精细</option>
        <option value="large">🔤 路网字号：大字高清 (2x)</option>
        <option value="xlarge">🔤 路网字号：超大字 (4x/纯字)</option>
        <option value="nolabel">🔤 路网字号：纯路网无字</option>
      </select>
      <button class="btn primary" type="button" onclick="genWorkerQrs()">⚡ 一键生成 6 张专属二维码</button>
    </div>
    <button type="button" class="btn" id="clearKey">清除密钥与专属二维码</button>
    <div class="qr-grid" id="cfQrGrid"></div>
  </section>

  <section class="panel" id="multi-imagery">
    <h2>🛰️ 多重影像源互备与对比组（一键生成多卫星 + 统一路网叠加二维码包）</h2>
    <p style="font-size:12.5px;color:#94a3b8;margin-bottom:8px;">
      支持同一地区在奥维内无缝切换多套高清卫星源（Google / Bing / Esri / 高德 / 腾讯 / Wayback 历史影像），且自动共享精准对齐的路网叠加层；也可在下方全库表格勾选任意图源，导出自定义 JSON 列表或二维码协议串列表。浏览器不生成 `.ovmap`，因为新版奥维会校验文件签名。
    </p>
    <div class="mi-grid" id="miGrid"></div>
  </section>

  <section class="panel" id="downloads">
    <h2>📡 分线路 JSON 订阅源（国内直连 / 国外源 / 全量）</h2>
    <div class="sub-grid">
      <div class="sub-box">
        <div class="t">🇨🇳 国内候选订阅源（{cn_count} 个免代理源）</div>
        <code>{html.escape(sub_cn_cdn)}</code>
        <div class="btn-row"><button class="btn copy-mini" onclick="copyText('{html.escape(sub_cn_cdn)}')">复制国内订阅</button></div>
      </div>
      <div class="sub-box">
        <div class="t">🌍 国外源订阅源（{os_count} 个海外高清源）</div>
        <code>{html.escape(sub_os_cdn)}</code>
        <div class="btn-row"><button class="btn copy-mini" onclick="copyText('{html.escape(sub_os_cdn)}')">复制国外订阅</button></div>
      </div>
      <div class="sub-box">
        <div class="t">📦 全量合集订阅源（jsDelivr 国内加速）</div>
        <code>{html.escape(sub_cdn)}</code>
        <div class="btn-row"><button class="btn copy-mini" onclick="copyText('{html.escape(sub_cdn)}')">复制全量订阅</button></div>
      </div>
    </div>
  </section>

  <section class="panel" id="catalog">
    <h2>图源库（共 <span id="visibleCount">{meta["live_count"]}</span> / {meta["live_count"]} 个）</h2>
    <div class="quick-tabs" id="quickTabs">
      <button type="button" class="tab-btn active" data-preset="all">📋 全部图源</button>
      <button type="button" class="tab-btn" data-preset="imagery">🛰️ 全部影像图源（支持叠加路网）</button>
      <button type="button" class="tab-btn" data-preset="roads">🛣️ 全部路网叠加</button>
      <button type="button" class="tab-btn" data-preset="google">🌐 谷歌最新系列</button>
      <button type="button" class="tab-btn" data-preset="bing">🔷 必应最新系列</button>
      <button type="button" class="tab-btn" data-preset="china">🇨🇳 国内候选</button>
      {tabs}
    </div>
    <div class="controls">
      <input id="q" type="search" placeholder="搜索图源名称、域名、分类（支持多词空格 AND 及中文同义词）..." />
      <select id="routeFilter">
        <option value="">全部线路（国内+国外）</option>
        <option value="china-direct">🇨🇳 仅国内候选</option>
        <option value="overseas">🌍 仅国外源（需代理）</option>
      </select>
      <select id="catFilter"><option value="">全部分类</option></select>
      <select id="projFilter">
        <option value="">全部坐标系</option>
        <option value="0">WGS84 (WebMercator)</option>
        <option value="1">GCJ-02 (火星墨卡托)</option>
        <option value="2">CGCS2000/WGS84 (经纬度)</option>
      </select>
      <select id="originFilter"><option value="">全部来源库</option></select>
      <select id="sortFilter">
        <option value="default">排序：默认推荐</option>
        <option value="latency">排序：延迟最快优先</option>
        <option value="zoom">排序：最大级别优先</option>
        <option value="name">排序：名称 A-Z</option>
        {options}
        <option value="history">排序：历史可用率</option>
        <option value="device">排序：本次测速</option>
      </select>
      <button type="button" class="btn" onclick="resetFilters()">重置筛选</button>
    </div>
    <p style="font-size:12.5px;color:#94a3b8;margin:0 0 10px;">延迟为 GitHub 海外节点（ubuntu-latest）测活耗时，不代表中国大陆访问速度。</p>
    {fragment("library.html")}
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>多选</th><th>ID</th><th>名称 / 分组</th><th>线路</th><th>分类</th><th>坐标系</th><th>级别</th><th>延迟</th><th>奥维 Host + URL 模板</th><th>操作</th>
          </tr>
        </thead>
        <tbody id="tbody"></tbody>
      </table>
    </div>
    <div class="batch-bar" id="batchBar">
      <div><strong>自定义组合：</strong>已勾选 <span id="batchCount">0</span> 个图源。可导出 JSON / 二维码列表；卫星影像仍可生成多重影像二维码包。浏览器不生成 `.ovmap`。</div>
      <div class="btn-row">
        <button type="button" class="btn primary" onclick="exportSelectedJson()">导出 JSON 列表</button>
        <button type="button" class="btn primary" onclick="exportSelectedQrList()">导出二维码列表</button>
        <button type="button" class="btn" onclick="openSelectedImageryQrPack()">卫星影像二维码包</button>
        <button type="button" class="btn" onclick="clearBatchSelection()">清空勾选</button>
      </div>
    </div>
  </section>

  <section class="panel" id="repos-dir">
    <h2>📚 已接入的 10 大开源图源库与自动历寻源（点击一键按库筛选）</h2>
    <p style="font-size:12.5px;color:#94a3b8;margin-bottom:8px;">
      按计划采集、去重和测活。查看来源说明，或选择一个库筛选下方图源。
    </p>
    <div class="repo-grid" id="repoGrid"></div>
  </section>

  <section class="panel">
    <h2>🔑 需自备 API Key 的官方图源模板（天地图国家节点 / Mapbox / Thunderforest）</h2>
    {fragment("mapbox.html")}
    <div class="table-wrap">
      <table>
        <thead>
          <tr><th>名称</th><th>服务商</th><th>坐标系</th><th>奥维 URL 模板</th><th>操作</th></tr>
        </thead>
        <tbody id="keyedBody"></tbody>
      </table>
    </div>
  </section>
</div>
<div class="modal-bg" id="qrModal" onclick="if(event.target===this)this.classList.remove('show')">
  <div class="modal">
    <h3 id="qrTitle" style="font-size:15px;"></h3>
    <div id="qrSub" style="font-size:12px;color:#94a3b8;margin-top:4px;">奥维电脑端「扫描二维码」或手机端「扫一扫」直接导入</div>
    <div class="modal-ov-row" id="qrOvBox">
      <label for="qrOverlaySelect">🛣️ 叠加路网层（所有影像图源均可自由选择 · 优先匹配相同坐标系）</label>
      <select id="qrOverlaySelect"></select>
      <div class="modal-ov-warn" id="qrOvWarn"></div>
    </div>
    <div class="modal-ov-row" id="qrFontBox">
      <label>🔤 路网字体大小调节（实时改写 Google scale=1/2/4 · 高德 scl=1/2 &amp; ltype · 腾讯 styleid）</label>
      <div class="font-bar" id="qrFontBar">
        <button type="button" class="font-btn" data-fs="small">小字精细</button>
        <button type="button" class="font-btn active" data-fs="normal">标准默认</button>
        <button type="button" class="font-btn" data-fs="large">大字高清 (2x)</button>
        <button type="button" class="font-btn" data-fs="xlarge">超大字 (4x/纯字)</button>
        <button type="button" class="font-btn" data-fs="nolabel">纯路网无字</button>
      </div>
      <div class="font-hint" id="qrFontHint"></div>
    </div>
    <div class="modal-qr-pair" id="qrPair"></div>
    <div class="btn-row" style="justify-content:center;">
      <button class="btn" onclick="document.getElementById('qrModal').classList.remove('show')">关闭</button>
    </div>
  </div>
</div>
<div class="toast" id="toast">已复制到剪贴板</div>
<script>
const SOURCES = {sources_json};
{qr_js}
const KEYED = {keyed_json};
const MULTI_GROUPS = {multi_groups_json};
const CAT_LABELS = {json.dumps(CATEGORY_LABELS, ensure_ascii=False, separators=(",", ":"))};
const SOURCE_BY_ID = Object.fromEntries(SOURCES.map(s => [s.map_id, s]));
const ROAD_OVERLAYS = SOURCES.filter(s => s.is_road_overlay);
const ROAD_PLAN = {road_plan};
// Keep manual choices available after the health-checked candidates.
function orderRoads(rows, base) {{
  const route = document.getElementById('routeFilter').value;
  const p = ROAD_PLAN;
  let ids = [];
  if (base.projection_code === 0) {{
    const roads = base.map_id === 219 ? p.bing : p.global;
    ids = [...roads, ...p.labels, ...p.night];
    if (route === 'china-direct') ids = ids.filter(id => SOURCE_BY_ID[id].network_route === route);
  }} else if (base.projection_code === 1 && base.region === 'china') {{
    const roads = base.map_id === 203 ? p.tencent : p.china;
    ids = route === 'overseas' ? [...p.china_google, ...roads, ...p.plain] : [...roads, ...p.plain];
  }}
  const rank = row => ids.includes(row.map_id) ? ids.indexOf(row.map_id) : Infinity;
  rows.sort((a,b) => rank(a) - rank(b));
  return rows.find(row => ids.includes(row.map_id))?.map_id || 0;
}}
const selectedSources = new Set();
let currentModalSource = null;
let currentModalMultiIds = null;
let currentFontSize = 'normal';

function showToast(msg) {{
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(window.__tt);
  window.__tt = setTimeout(() => t.classList.remove('show'), 1800);
}}

function copyText(text) {{
  if (!navigator.clipboard) {{showToast('浏览器不支持复制，请改用 HTTPS');return;}}
  navigator.clipboard.writeText(text).then(() => showToast('已复制'),()=>showToast('复制失败，请检查浏览器权限'));
}}

function ovB64Dec(tok) {{
  let s = tok.replace(/_/g, '+').replace(/-/g, '/');
  while (s.length % 4) s += '=';
  const bin = atob(s);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return new TextDecoder().decode(bytes);
}}

function setRawParam(path, key, val) {{
  let base = path, qs = '', sep = '?';
  const qIdx = path.indexOf('?');
  if (qIdx >= 0) {{ base = path.slice(0, qIdx); qs = path.slice(qIdx + 1); sep = '?'; }}
  else if (path.includes('/vt/') && path.includes('=')) {{
    const vi = path.indexOf('/vt/') + 4;
    base = path.slice(0, vi); qs = path.slice(vi); sep = '';
  }}
  const re = new RegExp('^' + key + '=', 'i');
  const kept = (qs ? qs.split('&') : []).filter(p => p && !re.test(p));
  if (val !== null) kept.push(key + '=' + val);
  return kept.length ? base + sep + kept.join('&') : base;
}}

function tuneRoadOverlay(ov, fontSize) {{
  const labels = {{ small: ' [小字]', normal: '', large: ' [大字]', xlarge: ' [超大字]', nolabel: ' [纯路网无字]' }};
  const h = (ov.host || '').toLowerCase();
  let path = ov.url_path || '/';
  let hint = '通用路网层：已按所选档位生成叠加二维码';
  if (h.includes('google.') || path.startsWith('/vt')) {{
    if (fontSize === 'small') {{ path = setRawParam(path, 'scale', '1'); hint = 'Google 原生参数：scale=1（256px 紧凑小字）'; }}
    else if (fontSize === 'large') {{ path = setRawParam(path, 'scale', '2'); hint = 'Google 原生参数：scale=2（512px 2x 高清大字）'; }}
    else if (fontSize === 'xlarge') {{ path = setRawParam(path, 'scale', '4'); hint = 'Google 原生参数：scale=4（1024px 4x 超大字）'; }}
    else if (fontSize === 'nolabel') {{ path = setRawParam(path, 'scale', '1'); hint = 'Google 紧凑路网：scale=1'; }}
    else {{ path = setRawParam(path, 'scale', null); hint = 'Google 默认标准字号（256px）'; }}
  }} else if (h.includes('autonavi.com')) {{
    path = setRawParam(path, 'ltype', null);
    if (fontSize === 'small') {{ path = setRawParam(path, 'scl', '2'); hint = '高德原生参数：scl=2（512px 高清小字不遮挡影像）'; }}
    else if (fontSize === 'large') {{ path = setRawParam(path, 'scl', '1'); path = setRawParam(path, 'size', '1'); hint = '高德原生参数：scl=1&size=1（256px 标准大字）'; }}
    else if (fontSize === 'xlarge') {{ path = setRawParam(path, 'scl', '1'); path = setRawParam(path, 'ltype', '4'); hint = '高德原生参数：ltype=4（纯地名大字标注）'; }}
    else if (fontSize === 'nolabel') {{ path = setRawParam(path, 'scl', '1'); path = setRawParam(path, 'ltype', '11'); hint = '高德原生参数：ltype=11（纯道路网无文字）'; }}
    else {{ path = setRawParam(path, 'scl', '1'); hint = '高德默认标准字号（scl=1）'; }}
  }} else if (h.includes('gtimg.com')) {{
    if (fontSize === 'small' || fontSize === 'nolabel') {{ path = setRawParam(path, 'styleid', '2'); hint = '腾讯原生参数：styleid=2（小字细路网）'; }}
    else {{ path = setRawParam(path, 'styleid', '3'); hint = '腾讯原生参数：styleid=3（大字完整路网注记）'; }}
  }}
  const qs = (ov.ovobj_qr || '').replace(/^ovobj\\?/, '');
  const parts = qs.split('&').map(kv => {{
    if (kv.startsWith('ul=')) return 'ul=' + ovB64(path);
    if (kv.startsWith('na=')) {{
      const cleanName = ov.name.replace(/\\s*\\[(?:小字|大字|超大字|纯路网无字)\\]$/, '');
      return 'na=' + ovB64(cleanName + (labels[fontSize] || ''));
    }}
    return kv;
  }});
  return {{ payload: 'ovobj?' + parts.join('&'), name: ov.name + (labels[fontSize] || ''), hint }};
}}

function withOverlayOnOvobj(ovobj, overlayId) {{
  const qs = ovobj.startsWith('ovobj?') ? ovobj.slice(6) : ovobj;
  const parts = qs.split('&').filter(kv => !kv.startsWith('oy=') && !kv.startsWith('df='));
  if (overlayId > 0) {{
    const hnIdx = parts.findIndex(kv => kv.startsWith('hn='));
    const ovParts = ['oy=1', 'df=' + overlayId + ',16777215,' + overlayId + ',16777215'];
    if (hnIdx >= 0) parts.splice(hnIdx, 0, ...ovParts);
    else parts.push(...ovParts);
  }}
  return 'ovobj?' + parts.join('&');
}}

function qrApiUrl(payload) {{
  // Local QR generation — never send ovobj / ACCESS_KEY payloads to third-party QR APIs.
  const qr = qrcode(0, 'M');
  qr.addData(payload);
  qr.make();
  return qr.createDataURL(4, 8);
}}

function renderModalQr() {{
  const pair = document.getElementById('qrPair');
  const hintEl = document.getElementById('qrFontHint');
  const fontBox = document.getElementById('qrFontBox');
  if (currentModalMultiIds && currentModalMultiIds.length) {{
    fontBox.style.display = 'flex';
    const items = currentModalMultiIds.map(id => SOURCE_BY_ID[id]).filter(Boolean);
    const neededOvIds = [...new Set(items.map(s => s.overlay_id_2 || s.overlay_id_1).filter(id => id > 0 && SOURCE_BY_ID[id]))];
    const cards = [];
    let lastHint = '所有共享路网已同步应用当前字号档位';
    neededOvIds.forEach(ovId => {{
      const ov = SOURCE_BY_ID[ovId];
      const tuned = tuneRoadOverlay(ov, currentFontSize);
      lastHint = tuned.hint;
      cards.push(`<div class="modal-qr-box"><div class="step">① 先扫共享路网 [${{ov.map_id}}]</div><div class="qname">${{esc(tuned.name)}}</div><img src="${{qrApiUrl(tuned.payload)}}" alt="ov" /><button class="btn copy-mini" onclick='copyText(${{JSON.stringify(tuned.payload)}})'>复制路网协议串</button></div>`);
    }});
    items.forEach((s, idx) => {{
      const ovId = s.overlay_id_2 || s.overlay_id_1 || 0;
      const bp = withOverlayOnOvobj(s.ovobj_qr, ovId);
      cards.push(`<div class="modal-qr-box"><div class="step">② 影像 #${{idx + 1}} [${{s.map_id}}]${{ovId ? ' → 绑 ' + ovId : ''}}</div><div class="qname">${{esc(s.name)}}</div><img src="${{qrApiUrl(bp)}}" alt="sat" /><button class="btn primary copy-mini" onclick='copyText(${{JSON.stringify(bp)}})'>复制影像协议串</button></div>`);
    }});
    hintEl.textContent = lastHint;
    pair.innerHTML = cards.join('');
    return;
  }}

  const src = currentModalSource;
  if (!src) return;
  const sel = document.getElementById('qrOverlaySelect');
  const ovId = (!src.is_overlay && sel && sel.value) ? Number(sel.value) : 0;
  const ov = ovId > 0 ? SOURCE_BY_ID[ovId] : null;
  const warn = document.getElementById('qrOvWarn');
  if (ov && ov.projection_code !== src.projection_code) {{
    warn.textContent = `⚠️ 注意：当前底图为 ${{src.projection}}，所选路网为 ${{ov.projection}}，跨坐标系叠加可能产生 300～600 米偏移。`;
    warn.style.display = 'block';
  }} else {{
    warn.style.display = 'none';
  }}
  const boundPayload = withOverlayOnOvobj(src.ovobj_qr, ov ? ov.map_id : 0);
  if (ov) {{
    fontBox.style.display = 'flex';
    const tuned = tuneRoadOverlay(ov, currentFontSize);
    hintEl.textContent = tuned.hint;
    pair.innerHTML = `
      <div class="modal-qr-box">
        <div class="step">① 先扫：路网叠加层</div>
        <div class="qname">[${{ov.map_id}}] ${{esc(tuned.name)}}</div>
        <img src="${{qrApiUrl(tuned.payload)}}" alt="overlay qr" />
        <button class="btn copy-mini" onclick='copyText(${{JSON.stringify(tuned.payload)}})'>复制路网协议串</button>
      </div>
      <div class="modal-qr-box">
        <div class="step">② 再扫：影像底图（已绑定 ${{ov.map_id}}）</div>
        <div class="qname">[${{src.map_id}}] ${{esc(src.name)}}</div>
        <img src="${{qrApiUrl(boundPayload)}}" alt="base qr" />
        <button class="btn primary copy-mini" onclick='copyText(${{JSON.stringify(boundPayload)}})'>复制带叠加底图协议串</button>
      </div>`;
  }} else if (src.is_road_overlay) {{
    fontBox.style.display = 'flex';
    const tuned = tuneRoadOverlay(src, currentFontSize);
    hintEl.textContent = tuned.hint;
    pair.innerHTML = `
      <div class="modal-qr-box">
        <div class="step">透明路网叠加层（支持调节字号）</div>
        <div class="qname">[${{src.map_id}}] ${{esc(tuned.name)}}</div>
        <img src="${{qrApiUrl(tuned.payload)}}" alt="road qr" />
        <button class="btn primary copy-mini" onclick='copyText(${{JSON.stringify(tuned.payload)}})'>复制路网协议串</button>
      </div>`;
  }} else {{
    fontBox.style.display = 'none';
    pair.innerHTML = `
      <div class="modal-qr-box">
        <div class="step">${{src.is_overlay ? '透明叠加图层' : '纯底图（无叠加）'}}</div>
        <div class="qname">[${{src.map_id}}] ${{esc(src.name)}}</div>
        <img src="${{qrApiUrl(boundPayload)}}" alt="single qr" />
        <button class="btn primary copy-mini" onclick='copyText(${{JSON.stringify(boundPayload)}})'>复制 ovobj 协议串</button>
      </div>`;
  }}
}}

function openSourceQr(mapId) {{
  const src = SOURCE_BY_ID[mapId];
  if (!src) return;
  window.atlas?.remember(mapId);
  currentModalMultiIds = null;
  currentModalSource = src;
  document.getElementById('qrTitle').textContent = `[${{src.map_id}}] ${{src.name}}`;
  const ovBox = document.getElementById('qrOvBox');
  const sel = document.getElementById('qrOverlaySelect');
  if (src.is_overlay) {{
    ovBox.style.display = 'none';
  }} else {{
    ovBox.style.display = 'flex';
    const sameProj = ROAD_OVERLAYS.filter(o => o.projection_code === src.projection_code &&
      o.map_id !== src.map_id && ['global',src.region].includes(o.region) &&
      Math.max(o.min_zoom,src.min_zoom)<=Math.min(o.max_zoom,src.max_zoom));

    const first = orderRoads(sameProj, src);
    const bound = src.overlay_id_2 || src.overlay_id_1 || 0;
    const route = document.getElementById('routeFilter').value;
    const defaultOv = route && src.is_satellite && bound && first ? first : bound;
    let htmlOpts = `<option value="0"${{defaultOv === 0 ? ' selected' : ''}}>🚫 不叠加路网（仅纯底图）</option>`;
    if (sameProj.length) {{
      htmlOpts += `<optgroup label="✅ 相同坐标系推荐（${{esc(src.projection)}}）">`;
      htmlOpts += sameProj.map(o => `<option value="${{o.map_id}}"${{o.map_id === defaultOv ? ' selected' : ''}}>[${{o.map_id}}] ${{esc(o.name)}} (${{o.network_route === 'china-direct' ? '国内直连' : '国外源'}})</option>`).join('');
      htmlOpts += `</optgroup>`;
    }}
    sel.innerHTML = htmlOpts;
  }}
  renderModalQr();
  document.getElementById('qrModal').classList.add('show');
}}

function openMultiImageryModal(ids, title) {{
  if (!ids || !ids.length) {{ showToast('请先勾选至少 1 个影像源'); return; }}
  currentModalSource = null;
  currentModalMultiIds = ids.slice(0, 8);
  document.getElementById('qrTitle').textContent = title || `🛰️ 多重影像组合包（${{currentModalMultiIds.length}} 套影像 + 共享路网）`;
  document.getElementById('qrOvBox').style.display = 'none';
  renderModalQr();
  document.getElementById('qrModal').classList.add('show');
}}

document.getElementById('qrOverlaySelect').addEventListener('change', renderModalQr);
document.querySelectorAll('#qrFontBar .font-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    currentFontSize = btn.dataset.fs || 'normal';
    document.querySelectorAll('#qrFontBar .font-btn').forEach(b => b.classList.toggle('active', b === btn));
    renderModalQr();
  }});
}});

function toggleSourceSelect(mapId, checked) {{
  if (checked) selectedSources.add(mapId);
  else selectedSources.delete(mapId);
  const bar = document.getElementById('batchBar');
  document.getElementById('batchCount').textContent = selectedSources.size;
  bar.classList.toggle('show', selectedSources.size > 0);
}}

function selectedSourceList() {{
  return Array.from(selectedSources).map(id => SOURCE_BY_ID[id]).filter(Boolean);
}}

function downloadTextFile(filename, text, mime) {{
  const blob = new Blob([text], {{ type: mime || 'application/json;charset=utf-8' }});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}}

function exportSelectedJson() {{
  const items = selectedSourceList();
  if (!items.length) {{ showToast('请先勾选至少 1 个图源'); return; }}
  const payload = {{
    generated_from: 'ovital-map-sources-portal',
    note: 'JSON list only. Browser does not generate .ovmap because new Ovital clients verify a file signature.',
    count: items.length,
    sources: items.map(s => ({{
      map_id: s.map_id,
      name: s.name,
      group: s.group,
      category: s.category,
      host: s.host,
      url_path: s.url_path,
      ovital_url: s.ovital_url,
      ovobj_qr: s.ovobj_qr,
      projection: s.projection,
      min_zoom: s.min_zoom,
      max_zoom: s.max_zoom,
      overlay_id_1: s.overlay_id_1,
      overlay_id_2: s.overlay_id_2,
      is_overlay: s.is_overlay
    }}))
  }};
  downloadTextFile('ovital-custom-sources.json', JSON.stringify(payload, null, 2));
  showToast('已导出 JSON 列表');
}}

function exportSelectedQrList() {{
  const items = selectedSourceList();
  if (!items.length) {{ showToast('请先勾选至少 1 个图源'); return; }}
  const payload = {{
    generated_from: 'ovital-map-sources-portal',
    note: 'Scan each ovobj_qr with Ovital. Browser does not generate .ovmap.',
    count: items.length,
    qr_list: items.map(s => ({{ map_id: s.map_id, name: s.name, ovobj_qr: s.ovobj_qr }}))
  }};
  downloadTextFile('ovital-custom-qr-list.json', JSON.stringify(payload, null, 2));
  showToast('已导出二维码协议串列表');
}}

function openSelectedImageryQrPack() {{
  const ids = selectedSourceList().filter(s => s.is_satellite).map(s => s.map_id);
  if (!ids.length) {{ showToast('请至少勾选 1 个卫星影像源以生成二维码包'); return; }}
  openMultiImageryModal(ids);
}}

function clearBatchSelection() {{
  selectedSources.clear();
  document.getElementById('batchCount').textContent = '0';
  document.getElementById('batchBar').classList.remove('show');
  render();
}}

document.getElementById('miGrid').innerHTML = MULTI_GROUPS.map(g => `<div class="mi-card">
  <div>
    <div class="mt">${{esc(g.title)}}</div>
    <div class="md">${{esc(g.description)}}</div>
    <div class="mi-tags" style="margin-top:6px;">${{g.members.slice(0, 5).map(m => `<span class="mi-tag">[${{m.map_id}}] ${{esc(m.name)}}</span>`).join('')}}</div>
  </div>
  <div class="btn-row">
    <button type="button" class="btn primary copy-mini" onclick='openMultiImageryModal(${{JSON.stringify(g.imagery_ids)}}, ${{JSON.stringify(g.title)}})'>🛰️ 一键生成组合二维码 (${{g.count}})</button>
  </div>
</div>`).join('');

function ovB64(str) {{
  const bytes = new TextEncoder().encode(str);
  let bin = '';
  bytes.forEach(b => bin += String.fromCharCode(b));
  return btoa(bin).replace(/=+$/, '').replace(/\\+/g, '_').replace(/\\//g, '-');
}}

function makeOvobj(o) {{
  const p = ['t=37', 'id=' + o.id, 'na=' + ovB64(o.name), 'po=' + (o.https ? 1 : 0)];
  if (o.pn) p.push('pn=' + o.pn);
  if (o.ml && o.ml !== 18) p.push('ml=' + o.ml);
  if (!o.overlay) p.push('mt=1');
  if (o.jpg) p.push('mf=3');
  if (o.https) p.push('pt=443');
  if (o.hs) p.push('hs=' + o.hs);
  if (o.he) p.push('he=' + o.he);
  if (o.ov) p.push('oy=1', 'df=' + o.ov + ',16777215,' + o.ov + ',16777215');
  p.push('hn=' + ovB64(o.host), 'ul=' + ovB64(o.path));
  return 'ovobj?' + p.join('&');
}}

function genWorkerQrs() {{
  const rawHost = document.getElementById('cfHost').value.trim().replace(/^https?:\\/\\//i, '').replace(/\\/+$/, '');
  const key = document.getElementById('cfKey').value.trim();
  const fs = (document.getElementById('cfFontSize') || {{ value: 'normal' }}).value;
  if (!key) {{ showToast('请在本机填写 ACCESS_KEY'); return; }}
  if (!/^(?:[a-z0-9](?:[a-z0-9-]{{0,61}}[a-z0-9])?\\.)+[a-z]{{2,63}}$/i.test(rawHost)) {{ showToast('请输入有效的自定义域名（如 tiles.yourdomain.com）'); return; }}
  const ks = key ? '&k=' + encodeURIComponent(key) : '';
  const gScale = fs === 'small' ? '&scale=1' : (fs === 'large' ? '&scale=2' : (fs === 'xlarge' ? '&scale=4' : ''));
  const amapPath = fs === 'small'
    ? '/appmaptile?style=8&scl=2&x={{$x}}&y={{$y}}&z={{$z}}'
    : (fs === 'xlarge'
      ? '/appmaptile?style=8&scl=1&ltype=4&x={{$x}}&y={{$y}}&z={{$z}}'
      : (fs === 'nolabel'
        ? '/appmaptile?style=8&scl=1&ltype=11&x={{$x}}&y={{$y}}&z={{$z}}'
        : '/appmaptile?style=8&scl=1&x={{$x}}&y={{$y}}&z={{$z}}'));
  const fsTag = {{ small: '[小字]', normal: '', large: '[大字]', xlarge: '[超大字]', nolabel: '[无字]' }}[fs] || '';
  const specs = [
    {{ id: 831, name: '【自建直连】谷歌透明路网(WGS84)' + fsTag, sub: '先扫 · WGS84 叠加层', host: rawHost, path: '/vt?lyrs=h&hl=zh-CN' + gScale + '&x={{$x}}&y={{$y}}&z={{$z}}' + ks, https: true, pn: 0, ml: 20, overlay: true, jpg: false }},
    {{ id: 830, name: '【自建直连】谷歌卫星+路网(WGS84)', sub: '再扫 · 无偏移 绑定831', host: rawHost, path: '/vt?lyrs=s&hl=zh-CN&x={{$x}}&y={{$y}}&z={{$z}}' + ks, https: true, pn: 0, ml: 21, overlay: false, jpg: true, ov: 831 }},
    {{ id: 832, name: '【自建直连】谷歌卫星混合(WGS84)', sub: 'WGS84 单层省额度', host: rawHost, path: '/vt?lyrs=y&hl=zh-CN' + gScale + '&x={{$x}}&y={{$y}}&z={{$z}}' + ks, https: true, pn: 0, ml: 21, overlay: false, jpg: true }},
    {{ id: 841, name: '【国内直连】高德透明路网(配合840)' + fsTag, sub: '先扫 · 直连高德省额度', host: 'webst0{{$serverpart}}.is.autonavi.com', path: amapPath, https: false, pn: 1, ml: 18, overlay: true, jpg: false, hs: 1, he: 4 }},
    {{ id: 840, name: '【自建直连】谷歌卫星+高德路网(GCJ02)', sub: '再扫 · 国内对齐 绑定841', host: rawHost, path: '/vt?lyrs=s&hl=zh-CN&gl=cn&x={{$x}}&y={{$y}}&z={{$z}}' + ks, https: true, pn: 1, ml: 21, overlay: false, jpg: true, ov: 841 }},
    {{ id: 842, name: '【自建直连】谷歌卫星混合(GCJ02)', sub: 'GCJ-02 单层省额度', host: rawHost, path: '/vt?lyrs=y&hl=zh-CN&gl=cn' + gScale + '&x={{$x}}&y={{$y}}&z={{$z}}' + ks, https: true, pn: 1, ml: 21, overlay: false, jpg: true }},
  ];
  const grid = document.getElementById('cfQrGrid');
  grid.innerHTML = specs.map(s => {{
    const ovobj = makeOvobj(s);
    const imgUrl = qrApiUrl(ovobj);
    return `<div class="qr-card"><img src="${{imgUrl}}" alt="${{s.id}}" /><div class="qt">[${{s.id}}] ${{esc(s.name)}}</div><div class="qs">${{esc(s.sub)}}</div><button class="btn copy-mini" onclick='copyText(${{JSON.stringify(ovobj)}})'>复制协议串</button></div>`;
  }}).join('');
  showToast('已生成 6 张专属国内直连谷歌二维码！');
}}

const catSel = document.getElementById('catFilter');
Object.entries(CAT_LABELS).forEach(([k, v]) => {{
  const opt = document.createElement('option');
  opt.value = k; opt.textContent = v;
  catSel.appendChild(opt);
}});

const UPSTREAM_REPOS = [
  {{ key: 'curated', label: '⭐ 本仓库 2026 核心精选库', url: 'https://github.com/{html.escape(repo_slug)}/blob/{html.escape(branch)}/data/curated_sources.json', desc: '高德地图 / 腾讯 / 天地图 / 最新谷歌 khms / 必应动态 / 全量路网' }},
  {{ key: 'soneverdance/ovital', label: '🗺️ soneverdance/ovital', url: 'https://github.com/soneverdance/ovital', desc: '奥维原生 .ovmap 社区合集（含全国各省市天地图、智图、ArcGIS、Bing）' }},
  {{ key: 'osmlab/editor-layer-index', label: '🛰️ OSM Editor Layer Index', url: 'https://github.com/osmlab/editor-layer-index', desc: 'OpenStreetMap iD/JOSM 官方 1780+ 全球航拍正射与政府测绘注册表' }},
  {{ key: 'nextgis-qms', label: '🧭 NextGIS QuickMapServices', url: 'https://qms.nextgis.com/', desc: 'QGIS 装机量第一插件官方 API（944+ 已测活 EPSG:3857 TMS 图源）' }},
  {{ key: 'geopandas/xyzservices', label: '🌐 geopandas/xyzservices', url: 'https://github.com/geopandas/xyzservices', desc: 'GeoPandas 维护的全球开源 XYZ 图源标准目录' }},
  {{ key: 'opengeos-leafmap', label: '🌿 opengeos/leafmap', url: 'https://github.com/opengeos/leafmap', desc: '遥感地理空间库 Leafmap 精选卫星与全球底图集合' }},
  {{ key: 'leaflet-extras', label: '🍃 leaflet-extras/leaflet-providers', url: 'https://github.com/leaflet-extras/leaflet-providers', desc: 'Leaflet 官方生态经典开源瓦片服务商目录' }},
  {{ key: 'Leaflet.ChineseTmsProviders', label: '🇨🇳 Leaflet.ChineseTmsProviders', url: 'https://github.com/htoooth/Leaflet.ChineseTmsProviders', desc: '国内主流高德/腾讯/天地图/谷歌 TMS 配置库' }},
  {{ key: 'esri-wayback', label: '⏳ Esri World Imagery Wayback', url: 'https://livingatlas.arcgis.com/wayback/', desc: 'Esri 官方最新历史卫星影像快照自动追踪流' }},
  {{ key: 'osm-wiki', label: '📖 OSM Wiki & GitHub 自动历寻', url: 'https://wiki.openstreetmap.org/wiki/Raster_tile_providers', desc: 'OSM Wiki 光栅图源表 + klakar/QGIS_resources + GitHub 全网每日新库' }},
];

function originBucket(origin) {{
  const o = String(origin || '').toLowerCase();
  if (o === 'curated' || o === 'previous-live') return 'curated';
  if (o.includes('soneverdance/ovital')) return 'soneverdance/ovital';
  if (o.includes('editor-layer-index')) return 'osmlab/editor-layer-index';
  if (o.includes('nextgis-qms') || o.includes('quickmapservices')) return 'nextgis-qms';
  if (o.includes('xyzservices')) return 'geopandas/xyzservices';
  if (o.includes('leafmap')) return 'opengeos-leafmap';
  if (o.includes('leaflet-extras') || o.includes('leaflet-providers')) return 'leaflet-extras';
  if (o.includes('chinesetmsproviders')) return 'Leaflet.ChineseTmsProviders';
  if (o.includes('esri-wayback')) return 'esri-wayback';
  return 'osm-wiki';
}}

const originCounts = {{}};
SOURCES.forEach(s => {{
  const b = originBucket(s.origin);
  originCounts[b] = (originCounts[b] || 0) + 1;
}});

const originSel = document.getElementById('originFilter');
UPSTREAM_REPOS.forEach(r => {{
  const cnt = originCounts[r.key] || 0;
  const opt = document.createElement('option');
  opt.value = r.key;
  opt.textContent = `${{r.label}} (${{cnt}})`;
  originSel.appendChild(opt);
}});

document.getElementById('repoGrid').innerHTML = UPSTREAM_REPOS.map(r => {{
  const cnt = originCounts[r.key] || 0;
  return `<div class="repo-card">
    <div>
      <div class="rt"><span>${{esc(r.label)}}</span><span class="badge ${{cnt > 0 ? 'b-ok' : 'b-cat'}}">${{cnt}} 可用</span></div>
      <div class="rd">${{esc(r.desc)}}</div>
    </div>
    <div class="btn-row">
      <button type="button" class="btn primary copy-mini" onclick="filterByOrigin('${{r.key}}')">筛选该库</button>
      <a class="btn copy-mini" href="${{r.url}}" target="_blank" rel="noopener">查看上游</a>
    </div>
  </div>`;
}}).join('');

function esc(s) {{
  return String(s).replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
}}

const SYNONYMS = {{
  'gaode': ['高德','amap','autonavi'], 'guge':['谷歌','google'], 'weixing':['卫星','影像','satellite'],
  'tengxun':['腾讯','gtimg'], 'tianditu':['天地图'], 'luwang':['路网','road'], 'dixing':['地形','topo'],
  'biying':['必应','bing'], 'lishi':['历史','wayback'], 'yingxiang':['影像','imagery'],
  'denggaoxian':['等高线','topo'], 'huwai':['户外','outdoor'], 'zhuji':['注记','label'],
  '谷歌': ['google', '谷歌', 'khms', 'mt0'],
  'google': ['google', '谷歌', 'khms'],
  '必应': ['bing', '必应', 'virtualearth'],
  'bing': ['bing', '必应', 'virtualearth'],
  '高德': ['高德', 'autonavi', 'amap', 'gaode'],
  '腾讯': ['腾讯', 'gtimg', 'qq'],
  '天地图': ['天地图', 'tianditu'],
  '卫星': ['卫星', '影像', '航拍', 'satellite', 'imagery', 'photo', 'ortho', 'aerial', 'wayback', 's2cloudless'],
  '影像': ['卫星', '影像', '航拍', 'satellite', 'imagery', 'photo', 'ortho', 'aerial', 'wayback'],
  '航拍': ['航拍', '正射', 'photo', 'ortho', 'aerial', 'seamlessphoto', 'swissimage'],
  '路网': ['路网', '道路', '标注', '注记', 'overlay', 'road', 'transport', 'label', 'style=8', 'lyrs=h'],
  '叠加': ['叠加', '透明', '注记', '标注', 'overlay', 'label', 'reference'],
  '注记': ['注记', '标注', 'label', 'cia_', 'cva_', 'boundaries'],
  '等高线': ['等高线', '地形', 'topo', 'terrain', 'hillshade', 'cyclosm'],
  '户外': ['户外', '徒步', '骑行', '等高线', '地形', 'topo', 'hiking', 'cycling', 'cyclosm'],
  '无偏移': ['wgs84', '无偏移'],
  '火星': ['gcj', '火星'],
  '国内': ['china-direct', '国内', '高德', '腾讯', '天地图'],
  '国外': ['overseas', '国外', 'google'],
  '动态': ['dynamic', '动态', 'comp/ch'],
  '生态': ['生态', '保护区', '红线', '森林', 'wdpa', 'unep-wcmc', 'globalforestwatch'],
  '红线': ['红线', '保护区', '生态', 'wdpa', 'unep-wcmc'],
  '保护区': ['保护区', '国家公园', '红线', 'wdpa', 'unep-wcmc'],
  '空域': ['空域', '禁飞', '航空', '无人机', 'openflightmaps', 'openaip', 'aero'],
  '禁飞': ['禁飞', '空域', '航空', '无人机', 'openflightmaps', 'openaip'],
  '无人机': ['无人机', '禁飞', '空域', 'openflightmaps', 'openaip'],
}};

function matchesQuery(hay, rawQ) {{
  const tokens = rawQ.split(/\\s+/).filter(Boolean);
  if (!tokens.length) return true;
  return tokens.every(tok => {{
    const alts = Object.hasOwn(SYNONYMS,tok) ? SYNONYMS[tok] : [tok];
    return alts.some(a => hay.includes(a));
  }});
}}

function highlightText(text, rawQ) {{
  const safe = esc(text);
  const tokens = rawQ.split(/\\s+/).filter(t => t.length >= 2);
  if (!tokens.length) return safe;
  const escaped = tokens.map(t => t.replace(/[.*+?^${{}}()|[\\]\\\\]/g, '\\\\$&'));
  return safe.replace(new RegExp('(' + escaped.join('|') + ')', 'gi'), '<mark>$1</mark>');
}}

let activePreset = 'all';
function setPreset(p) {{
  activePreset = p || 'all';
  document.querySelectorAll('#quickTabs .tab-btn').forEach(b => b.classList.toggle('active', b.dataset.preset === activePreset));
}}
document.querySelectorAll('#quickTabs .tab-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    setPreset(btn.dataset.preset || 'all');
    render();
  }});
}});

function syncQuery(val) {{
  document.getElementById('q').value = val;
  document.getElementById('heroQ').value = val;
}}

function jumpToCatalog() {{
  render();
  document.getElementById('catalog').scrollIntoView({{ behavior: 'smooth', block: 'start' }});
}}

function filterByOrigin(key) {{
  resetFilters(true);
  originSel.value = key;
  jumpToCatalog();
}}

function resetFilters(silent) {{
  window.atlas?.reset();
  syncQuery('');
  setPreset('all');
  document.getElementById('routeFilter').value = '';
  catSel.value = '';
  document.getElementById('projFilter').value = '';
  originSel.value = '';
  document.getElementById('sortFilter').value = 'default';
  if (!silent) render();
}}

function applyGuide(mode) {{
  if (mode === 'china-qr') {{
    document.getElementById('qr-china').scrollIntoView({{ behavior: 'smooth' }});
    resetFilters(true); setPreset('china'); render();
  }} else if (mode === 'cf-worker') {{
    document.getElementById('cf-worker').scrollIntoView({{ behavior: 'smooth' }});
  }} else if (mode === 'imagery-overlay') {{
    resetFilters(true); setPreset('imagery'); jumpToCatalog();
  }} else if (mode === 'repos') {{
    document.getElementById('repos-dir').scrollIntoView({{ behavior: 'smooth' }});
  }}
}}

document.querySelectorAll('#hotChips .chip').forEach(c => {{
  c.addEventListener('click', () => {{
    resetFilters(true);
    syncQuery(c.dataset.q || '');
    jumpToCatalog();
  }});
}});

function render() {{
  const q = document.getElementById('q').value.trim().toLowerCase();
  const route = document.getElementById('routeFilter').value;
  const cat = catSel.value;
  const proj = document.getElementById('projFilter').value;
  const originKey = originSel.value;
  const sortMode = document.getElementById('sortFilter').value;
  const rows = SOURCES.filter(s => {{
    if (window.atlas && !atlas.accept(s)) return false;
    const hay = `${{s.map_id}} ${{s.pinyin}} ${{s.name}} ${{ovitalText(s.name)}} ${{ovitalText(s.group)}} ${{s.group}} ${{s.host}} ${{s.url_path}} ${{s.notes}} ${{s.projection}} ${{s.network_route}} ${{s.origin}}`.toLowerCase();
    if (activePreset === 'imagery') {{
      if (!s.is_satellite) return false;
    }} else if (activePreset === 'roads') {{
      if (!(s.is_road_overlay || s.is_overlay || s.category === 'overlays-thematic' || /路网|道路|注记|标注|transport|railway|boundaries/.test(hay))) return false;
    }} else if (activePreset === 'google') {{
      if (!/google\\.com|google\\.cn|谷歌/.test(hay)) return false;
    }} else if (activePreset === 'bing') {{
      if (!/virtualearth\\.net|bing|必应/.test(hay)) return false;
    }} else if (activePreset === 'china') {{
      if ((s.network_route || 'overseas') !== 'china-direct') return false;
    }}
    if (window.qualityTools && !qualityTools.accept(s.map_id, activePreset)) return false;
    if (route && (s.network_route || 'overseas') !== route) return false;
    if (cat && s.category !== cat) return false;
    if (proj !== '' && String(s.projection_code) !== proj) return false;
    if (originKey && originBucket(s.origin) !== originKey) return false;
    if (q && !matchesQuery(hay, q)) return false;
    return true;
  }});
  window.qualityTools?.sort(rows, sortMode);
  if (sortMode === 'latency') {{
    rows.sort((a, b) => (a.health.latency_ms ?? 999999) - (b.health.latency_ms ?? 999999));
  }} else if (sortMode === 'zoom') {{
    rows.sort((a, b) => (b.max_zoom || 0) - (a.max_zoom || 0));
  }} else if (sortMode === 'name') {{
    rows.sort((a, b) => a.name.localeCompare(b.name, 'zh-CN'));
  }}
  try {{
    const sp = new URLSearchParams();
    const locale = new URLSearchParams(location.search).get("lang");
    if (locale) sp.set("lang",locale);
    if (q) sp.set('q', q);
    if (activePreset !== 'all') sp.set('preset', activePreset);
    if (originKey) sp.set('origin', originKey);
    const qs = sp.toString();
    history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + location.hash);
  }} catch (_e) {{}}
  document.getElementById('visibleCount').textContent = rows.length;
  window.atlas?.sort(rows,sortMode);
  window.atlas?.draw(rows);
  const tbody = document.getElementById('tbody');
  tbody.innerHTML = rows.map(s => {{
    const lat = s.health.latency_ms != null ? `${{s.health.latency_ms}}ms` : '-';
    const latCls = s.health.latency_ms != null && s.health.latency_ms < 800 ? 'b-ok' : 'b-warn';
    const isCn = (s.network_route || 'overseas') === 'china-direct';
    const routeBadge = isCn ? '<span class="badge b-cn">🇨🇳 国内直连</span>' : '<span class="badge b-os">🌍 国外源</span>';
    const ovPill = s.overlay_name
      ? `<div class="ov-pill">🛣️ 默认叠加 [${{s.overlay_id_2}}] ${{esc(s.overlay_name)}}</div>`
      : (s.is_satellite ? `<div class="ov-pill">🛣️ 支持自选叠加路网</div>` : '');
    const qrBtnLabel = s.is_satellite ? '🛣️ 叠加扫码' : (s.is_road_overlay ? '🔤 调字扫码' : '📱 扫码');
    const chkCell = `<input type="checkbox" aria-label="多选图源" ${{selectedSources.has(s.map_id) ? 'checked' : ''}} onchange="toggleSourceSelect(${{s.map_id}}, this.checked)" />`;
    return `<tr>
      <td style="text-align:center;">${{chkCell}}</td>
      <td><code>${{s.map_id}}</code></td>
      <td><strong translate="no" title="${{esc(s.name)}}">${{highlightText(ovitalText(s.name), q)}}</strong>${{s.imagery?.release_date ? ' · 发布版' : s.imagery?.product_date ? ' · 产品日 '+esc(s.imagery.product_date)+(Date.now()-Date.parse(s.imagery.product_date)>=259200000?' ⚠ 滞后':'') : ''}}<div style="font-size:11.5px;color:#94a3b8">${{highlightText(s.group + (s.notes ? ' · ' + s.notes : ''), q)}}</div>${{ovPill}}</td>
      <td>${{routeBadge}}</td>
      <td><span class="badge b-cat">${{esc(CAT_LABELS[s.category] || s.category)}}</span></td>
      <td>${{esc(s.projection)}}</td>
      <td>Z${{s.min_zoom}}-${{s.max_zoom}}</td>
      <td><span class="badge ${{latCls}}">${{lat}}</span>${{window.qualityTools?.link(s.map_id) || ''}}</td>
      <td class="mono">${{highlightText(s.ovital_url, q)}}${{s.serverpart ? `<br><span style="color:#38bdf8">主机编号: ${{esc(s.serverpart)}}</span>` : ''}}</td>
      <td class="op-col">
        <div class="btn-row">
          <button class="btn primary copy-mini" onclick="openSourceQr(${{s.map_id}})">${{qrBtnLabel}}</button>
          <button class="btn copy-mini" data-tool="copy" data-id="${{s.map_id}}">复制 URL</button>
          <button class="btn copy-mini" data-tool="star" data-id="${{s.map_id}}">${{window.atlas?.isStar(s.map_id)?'★ 已收藏':'☆ 收藏'}}</button>
          ${{window.atlas?.mappable(s)&&!s.is_overlay?' <button class="btn copy-mini" data-tool="map" data-id="'+s.map_id+'">地图</button>':''}}
        </div>
      </td>
    </tr>`;
  }}).join('');
}}

document.getElementById('keyedBody').innerHTML = KEYED.map(k => `<tr>
  <td><strong>${{esc(k.name)}}</strong><div style="font-size:11.5px;color:#94a3b8">${{esc(k.notes || '')}}</div></td>
  <td><a href="${{esc(k.apply_url)}}" target="_blank" rel="noopener" style="color:#38bdf8">${{esc(k.provider)}}</a></td>
  <td>${{esc(k.projection)}}</td>
  <td class="mono">https://${{esc(k.host)}}${{esc(k.url_path)}}</td>
  <td><button class="btn copy-mini" onclick='copyText(${{JSON.stringify("https://" + k.host + k.url_path)}})'>复制模板</button></td>
</tr>`).join('');

let __deb = null;
function renderDebounced() {{
  clearTimeout(__deb);
  __deb = setTimeout(render, 80);
}}

document.getElementById('heroQ').addEventListener('input', e => {{
  document.getElementById('q').value = e.target.value;
  renderDebounced();
}});
document.getElementById('heroQ').addEventListener('keydown', e => {{
  if (e.key === 'Enter') jumpToCatalog();
}});
document.getElementById('q').addEventListener('input', e => {{
  document.getElementById('heroQ').value = e.target.value;
  renderDebounced();
}});
document.getElementById('routeFilter').addEventListener('change', render);
catSel.addEventListener('change', render);
document.getElementById('projFilter').addEventListener('change', render);
originSel.addEventListener('change', render);
document.getElementById('sortFilter').addEventListener('change', render);
document.addEventListener('keydown', e => {{
  if (document.querySelector('dialog[open]')) return;
  if (e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) {{
    e.preventDefault();
    document.getElementById('heroQ').focus();
  }} else if (e.key === 'Escape') {{
    const modal = document.getElementById('qrModal');
    if (modal.classList.contains('show')) modal.classList.remove('show');
    else if (document.getElementById('q').value) resetFilters();
  }}
}});

try {{
  const initP = new URLSearchParams(location.search);
  if (initP.get('q')) syncQuery(initP.get('q'));
  if (initP.get('preset')) setPreset(initP.get('preset'));
  if (initP.get('origin')) originSel.value = initP.get('origin');
}} catch (_e) {{}}
render();
(function updateRelativeTime() {{
  const el = document.getElementById("updBadge");
  if (!el) return;
  const t = Date.parse(el.dataset.utc || "");
  if (!Number.isFinite(t)) return;
  const mins = Math.max(0, Math.floor((Date.now() - t) / 60000));
  const rel = mins < 2 ? "刚刚" : mins < 60 ? `${{mins}} 分钟前` : mins < 1440 ? `${{Math.floor(mins / 60)}} 小时前` : `${{Math.floor(mins / 1440)}} 天前`;
  el.textContent += ` · ${{rel}}`;
}})();
</script>
{tools}
<script>const satelliteIndex={sat_json};
{fragment("satellite.js")}
{fragment("workspace.js")}
{fragment("mapbox.js")}
mountMapbox({mb_records});</script>
</body>
</html>
"""
    if root is not None:
        for png in (root/"dist/qr/google-road-overlay").glob("*.png"):
            if png.stem.isdigit():
                uri = "data:image/png;base64," + base64.b64encode(png.read_bytes()).decode()
                page = page.replace(f'"{qr_base_cdn}/{png.name}"', f'"{uri}"')
    return page
