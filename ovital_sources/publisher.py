"""Subscription publisher: builds native .ovmap packs, JSON feeds, QGIS XML, web portal, and README."""

from __future__ import annotations

import html
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .deduplicator import CATEGORIES, CATEGORY_FILENAMES, CATEGORY_LABELS, canonical_key
from .models import FORMAT_NAMES, PROJECTION_NAMES, MapSource
from .overlay_binder import build_multi_imagery_groups
from .ovmap_codec import write_ovmap_file

DEFAULT_REPO_SLUG = "QingYan1012/ovital-map-sources"
DEFAULT_BRANCH = "main"

_SECRET_QUERY_RE = re.compile(
    r"(?i)([?&](?:access_token|token|apikey|api_key|key|app_code|connectId|tk|secret|auth|signature)=)([^&#\s]+)"
)
_PRIVATE_TOKEN_RE = re.compile(
    r"\b(?:(?:sk|pk)\.eyJ[A-Za-z0-9._-]+|AIza[0-9A-Za-z_-]{35}|gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,}|AKIA[0-9A-Z]{16})\b"
)


def contains_private_secret(text: str) -> bool:
    """Return True if `text` contains a known secret token pattern (Mapbox sk/pk, Google AIza, GitHub, AWS)."""
    return bool(text and _PRIVATE_TOKEN_RE.search(text))


def format_beijing_time(iso_utc: str) -> str:
    """Convert an ISO-8601 UTC timestamp string into human-friendly Beijing Time (UTC+8)."""
    try:
        dt = datetime.strptime(iso_utc.strip(), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        cst = dt.astimezone(timezone(timedelta(hours=8)))
        return cst.strftime("%Y-%m-%d %H:%M (北京时间)")
    except Exception:
        return iso_utc


def redact_url_secrets(url: str) -> str:
    """Redact API keys and tokens from diagnostic report URLs so secret scanners never trigger."""
    masked = _SECRET_QUERY_RE.sub(r"\1<REDACTED>", url)
    return _PRIVATE_TOKEN_RE.sub("<REDACTED_TOKEN>", masked)


def build_qgis_xyz_xml(sources: list[MapSource]) -> str:
    """Generate a QGIS-compatible XYZ Tiles Connections XML file."""
    root = ET.Element("qgsXYZTilesConnections", version="1.0")
    for src in sources:
        # Skip QuadKey or Tencent expression URLs that QGIS native XYZ doesn't parse directly
        xyz = src.standard_xyz_url
        if "{q}" in xyz or "{$" in xyz:
            continue
        ET.SubElement(
            root,
            "xyztiles",
            {
                "name": f"[{src.group}] {src.name}",
                "url": xyz,
                "zmin": str(src.min_zoom),
                "zmax": str(src.max_zoom),
                "tilePixelRatio": "2" if src.tile_size == 512 else "1",
                "authcfg": "",
                "password": "",
                "referer": src.referer,
                "username": "",
            },
        )
    ET.indent(root, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def _raw_url(repo_slug: str, branch: str, rel_path: str) -> str:
    return f"https://raw.githubusercontent.com/{repo_slug}/{branch}/{rel_path}"


def _cdn_url(repo_slug: str, branch: str, rel_path: str) -> str:
    return f"https://cdn.jsdelivr.net/gh/{repo_slug}@{branch}/{rel_path}"


def build_portal_html(
    subscription: dict[str, Any],
    keyed_templates: list[dict[str, Any]],
    repo_slug: str = DEFAULT_REPO_SLUG,
    branch: str = DEFAULT_BRANCH,
) -> str:
    """Render a compact, zero-dependency static HTML portal for GitHub Pages."""
    # Slim client-side JSON projection (~50% smaller HTML & faster parsing in China)
    compact_sources = [
        {
            "map_id": s["map_id"],
            "name": s["name"],
            "group": s["group"],
            "category": s["category"],
            "network_route": s.get("network_route", "overseas"),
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
            "notes": s.get("notes", ""),
            "health": {"latency_ms": (s.get("health") or {}).get("latency_ms")},
        }
        for s in subscription["sources"]
    ]
    sources_json = json.dumps(compact_sources, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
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

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>奥维互动地图最新图源订阅中心 · 国内直连 + 国外源双线路</title>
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
    .mi-tag {{ font-size: 11px; padding: 1px 6px; border-radius: 6px; background: rgba(15,23,42,.7); color: #cbd5e1; }}
    .toast {{
      position: fixed; right: 20px; bottom: 20px; background: #0ea5e9; color: #fff;
      padding: 10px 16px; border-radius: 10px; font-size: 13px; font-weight: 600;
      box-shadow: 0 10px 30px rgba(0,0,0,.35); opacity: 0; pointer-events: none; transition: .2s;
    }}
    .toast.show {{ opacity: 1; }}
  </style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>🗺️ 奥维互动地图最新图源订阅中心</h1>
      <div class="subtitle">🇨🇳 国内直连极速 + 🌍 国外原生双线路 · 每日 09:17 / 21:43 自动历寻测活与版本追踪 · 官方 <code>ovobj?t=37</code> 扫码导入 · <span id="updBadge" data-utc="{html.escape(meta["generated_at"])}" title="UTC: {html.escape(meta["generated_at"])}">更新：{html.escape(format_beijing_time(meta["generated_at"]))}</span>{lv_badge}</div>
    </div>
    <div class="btn-row">
      <a class="btn cn" href="#qr-china">🇨🇳 国内直连极速二维码</a>
      <a class="btn primary" href="#qr-overseas">🌍 国外谷歌叠加二维码</a>
      <a class="btn" href="#repos-dir">📚 已接入图源库</a>
      <a class="btn" href="https://github.com/{html.escape(repo_slug)}" target="_blank" rel="noopener">GitHub 仓库</a>
    </div>
  </header>

  <section class="hero-search" id="guide-hero">
    <div class="hero-bar">
      <input id="heroQ" type="search" placeholder="🔍 按 / 随时全库检索（支持中文同义词与多词组合：如 谷歌 卫星 / 必应 动态 / 高德 HTTP / 天地图 注记 / 户外 等高线 / 香港 / 日本）..." />
      <button type="button" class="btn primary" onclick="jumpToCatalog()">立即检索</button>
      <button type="button" class="btn" onclick="resetFilters()">重置</button>
    </div>
    <div class="hot-chips" id="hotChips">
      <span>热门检索：</span>
      <button type="button" class="chip" data-q="谷歌 卫星">谷歌卫星</button>
      <button type="button" class="chip" data-q="必应 动态">必应动态最新版</button>
      <button type="button" class="chip" data-q="高德">高德 HTTP 秒开</button>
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
        <span class="gt">🇨🇳 场景 1｜国内免代理秒开</span>
        <span class="gd">直接扫码导入高德/Esri/Bing 卫星+路网，无需代理毫秒加载</span>
      </button>
      <button type="button" class="guide-card" onclick="applyGuide('cf-worker')">
        <span class="gt">⚡ 场景 2｜国内直连谷歌卫星</span>
        <span class="gd">用自建 Cloudflare Workers 免费每日 10 万次额度生成专属扫码</span>
      </button>
      <button type="button" class="guide-card" onclick="applyGuide('imagery-overlay')">
        <span class="gt">🛣️ 场景 3｜任意影像叠加路网</span>
        <span class="gd">一键筛选全部卫星航拍影像，点击「叠加扫码」自由搭配 27+ 路网</span>
      </button>
      <button type="button" class="guide-card" onclick="applyGuide('repos')">
        <span class="gt">📚 场景 4｜按开源图源库浏览</span>
        <span class="gd">聚合 OSM Editor Layer Index / NextGIS QMS / Leafmap 等 10 大库</span>
      </button>
    </div>
  </section>

  <section class="stats">
    <div class="stat"><div class="val ok">{meta["live_count"]}</div><div class="lbl">真实瓦片测活可用</div></div>
    <div class="stat"><div class="val ok">{cn_count}</div><div class="lbl">🇨🇳 国内直连极速源</div></div>
    <div class="stat"><div class="val os">{os_count}</div><div class="lbl">🌍 国外源（需代理/海外）</div></div>
    <div class="stat"><div class="val">{meta["collected_count"]}</div><div class="lbl">全网采集原始图源</div></div>
    <div class="stat"><div class="val">{meta["dedup_removed_count"]}</div><div class="lbl">自动语义去重</div></div>
  </section>

  <section class="panel" id="qr-china">
    <h2>🇨🇳 国内直连极速组（无需代理 · 毫秒级秒开 · 奥维 PC「扫描二维码」/ 手机「扫一扫」）</h2>
    <p style="font-size:13px;color:#94a3b8;margin-bottom:8px;">
      优先使用 HTTP 低延迟直连节点（实测高德 HTTP ~266ms、天地图注记 ~403ms），彻底解决国内加载转圈问题。先扫叠加层（<code>801</code> / <code>803</code>），再扫卫星底图（<code>800</code> / <code>802</code> / <code>804</code>）。
    </p>
    <div class="qr-grid">
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/801.png" onerror="this.src='{html.escape(qr_base_raw)}/801.png'" alt="801" /><div class="qt">[801] 高德透明路网</div><div class="qs">🇨🇳 国内直连 · GCJ-02 叠加</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/801.png" download="801_china_amap_road.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/800.png" onerror="this.src='{html.escape(qr_base_raw)}/800.png'" alt="800" /><div class="qt">[800] 高德卫星+路网</div><div class="qs">🇨🇳 国内秒开 · 绑定 801</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/800.png" download="800_china_amap_sat.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/803.png" onerror="this.src='{html.escape(qr_base_raw)}/803.png'" alt="803" /><div class="qt">[803] 天地图中文注记</div><div class="qs">🇨🇳 国内直连 · WGS84 叠加</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/803.png" download="803_china_tianditu_cia.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/802.png" onerror="this.src='{html.escape(qr_base_raw)}/802.png'" alt="802" /><div class="qt">[802] Esri卫星+注记</div><div class="qs">🇨🇳 国内直连 · WGS84 绑定803</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/802.png" download="802_china_esri_sat.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/804.png" onerror="this.src='{html.escape(qr_base_raw)}/804.png'" alt="804" /><div class="qt">[804] Bing卫星+注记</div><div class="qs">🇨🇳 国内直连 · WGS84 绑定803</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/804.png" download="804_china_bing_sat.png">下载二维码</a></div>
    </div>
  </section>

  <section class="panel" id="qr-overseas">
    <h2>🌍 国外原生谷歌组（需开启代理 / TUN 模式或在海外使用 · 全球最高清）</h2>
    <p style="font-size:13px;color:#94a3b8;margin-bottom:8px;">
      奥维电脑端若使用本组谷歌图源加载慢，请开启代理软件的 <b>TUN 透明代理</b>，或在奥维菜单「系统 → 代理设置」填入本机代理端口后即可秒开。先扫叠加层（<code>811</code> / <code>821</code>），再扫底图（<code>810</code> / <code>820</code>）。
    </p>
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
    <h2>⚡ 自建 Cloudflare Workers 国内免代理直连谷歌专属二维码生成器（3 分钟免费部署）</h2>
    <p style="font-size:13px;color:#94a3b8;margin-bottom:10px;">
      部署本仓库 <a href="https://github.com/{html.escape(repo_slug)}/tree/{html.escape(branch)}/workers/google-tile-proxy" target="_blank" rel="noopener" style="color:#38bdf8;"><code>workers/google-tile-proxy</code></a> 到 Cloudflare（免费版每日 10 万次请求 + 7 天边缘缓存）并绑定自己的域名后，在下方输入域名即可立即生成 6 张专属奥维扫码二维码（手机/电脑均免代理国内直连谷歌！）。
    </p>
    <div class="controls" style="margin-bottom:10px;">
      <input id="cfHost" type="text" placeholder="你的 Worker 自定义域名，如 tiles.yourdomain.com" />
      <input id="cfKey" type="text" placeholder="可选 ACCESS_KEY 密钥（未设留空）" style="max-width:240px;" />
      <select id="cfFontSize" title="路网字体大小">
        <option value="normal">🔤 路网字号：标准</option>
        <option value="small">🔤 路网字号：小字精细</option>
        <option value="large">🔤 路网字号：大字高清 (2x)</option>
        <option value="xlarge">🔤 路网字号：超大字 (4x/纯字)</option>
        <option value="nolabel">🔤 路网字号：纯路网无字</option>
      </select>
      <button class="btn primary" type="button" onclick="genWorkerQrs()">⚡ 一键生成 6 张专属二维码</button>
    </div>
    <div class="qr-grid" id="cfQrGrid"></div>
  </section>

  <section class="panel" id="multi-imagery">
    <h2>🛰️ 多重影像源互备与对比组（一键生成多卫星 + 统一路网叠加二维码包）</h2>
    <p style="font-size:12.5px;color:#94a3b8;margin-bottom:8px;">
      支持同一地区在奥维内无缝切换多套高清卫星源（Google / Bing / Esri / 高德 / 腾讯 / Wayback 历史影像），且自动共享精准对齐的路网叠加层；也可在下方全库表格勾选任意多个影像自定义组合。
    </p>
    <div class="mi-grid" id="miGrid"></div>
  </section>

  <section class="panel">
    <h2>📡 分线路 JSON 订阅源（国内直连 / 国外源 / 全量）</h2>
    <div class="sub-grid">
      <div class="sub-box">
        <div class="t">🇨🇳 国内直连极速订阅源（{cn_count} 个免代理源）</div>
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
    <h2>✅ 已测活可用图源列表（共 <span id="visibleCount">{meta["live_count"]}</span> / {meta["live_count"]} 个 · 支持同义词检索与任意影像叠加路网）</h2>
    <div class="quick-tabs" id="quickTabs">
      <button type="button" class="tab-btn active" data-preset="all">📋 全部图源</button>
      <button type="button" class="tab-btn" data-preset="imagery">🛰️ 全部影像图源（支持叠加路网）</button>
      <button type="button" class="tab-btn" data-preset="roads">🛣️ 全部路网叠加</button>
      <button type="button" class="tab-btn" data-preset="google">🌐 谷歌最新系列</button>
      <button type="button" class="tab-btn" data-preset="bing">🔷 必应最新系列</button>
      <button type="button" class="tab-btn" data-preset="china">🇨🇳 国内直连极速</button>
    </div>
    <div class="controls">
      <input id="q" type="search" placeholder="搜索图源名称、域名、分类（支持多词空格 AND 及中文同义词）..." />
      <select id="routeFilter">
        <option value="">全部线路（国内+国外）</option>
        <option value="china-direct">🇨🇳 仅国内直连极速</option>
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
      </select>
      <button type="button" class="btn" onclick="resetFilters()">重置筛选</button>
    </div>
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
      <div><strong>🛰️ 多重影像组合：</strong>已勾选 <span id="batchCount">0</span> 个影像源（将自动合并去重共享路网叠加层）</div>
      <div class="btn-row">
        <button type="button" class="btn primary" onclick="openMultiImageryModal(Array.from(selectedImagery))">一键生成多重影像二维码包</button>
        <button type="button" class="btn" onclick="clearBatchSelection()">清空勾选</button>
      </div>
    </div>
  </section>

  <section class="panel" id="repos-dir">
    <h2>📚 已接入的 10 大开源图源库与自动历寻源（点击一键按库筛选）</h2>
    <p style="font-size:12.5px;color:#94a3b8;margin-bottom:8px;">
      每 12 小时自动从以下全球权威 GIS/地图开源库拉取、去重、实时探测最新版本号并真实瓦片测活。
    </p>
    <div class="repo-grid" id="repoGrid"></div>
  </section>

  <section class="panel">
    <h2>🔑 需自备免费 API Key 的官方图源模板（天地图国家节点 / Mapbox / Thunderforest）</h2>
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
      <label for="qrOverlaySelect">🛣️ 叠加路网层（所有影像图源均可自由选择 · 自动按坐标系防偏移推荐）</label>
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
const KEYED = {keyed_json};
const MULTI_GROUPS = {multi_groups_json};
const CAT_LABELS = {json.dumps(CATEGORY_LABELS, ensure_ascii=False, separators=(",", ":"))};
const SOURCE_BY_ID = Object.fromEntries(SOURCES.map(s => [s.map_id, s]));
const ROAD_OVERLAYS = SOURCES.filter(s => s.is_road_overlay);
const selectedImagery = new Set();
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
  navigator.clipboard.writeText(text).then(() => showToast('已复制：' + text.slice(0, 48)));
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
  return 'https://api.qrserver.com/v1/create-qr-code/?size=240x240&margin=10&data=' + encodeURIComponent(payload);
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
  currentModalMultiIds = null;
  currentModalSource = src;
  document.getElementById('qrTitle').textContent = `[${{src.map_id}}] ${{src.name}}`;
  const ovBox = document.getElementById('qrOvBox');
  const sel = document.getElementById('qrOverlaySelect');
  if (src.is_overlay) {{
    ovBox.style.display = 'none';
  }} else {{
    ovBox.style.display = 'flex';
    const sameProj = ROAD_OVERLAYS.filter(o => o.projection_code === src.projection_code && o.map_id !== src.map_id);
    const otherProj = ROAD_OVERLAYS.filter(o => o.projection_code !== src.projection_code && o.map_id !== src.map_id);
    const defaultOv = src.overlay_id_2 || src.overlay_id_1 || 0;
    let htmlOpts = `<option value="0"${{defaultOv === 0 ? ' selected' : ''}}>🚫 不叠加路网（仅纯底图）</option>`;
    if (sameProj.length) {{
      htmlOpts += `<optgroup label="✅ 坐标系精准匹配推荐（${{esc(src.projection)}}·无偏移）">`;
      htmlOpts += sameProj.map(o => `<option value="${{o.map_id}}"${{o.map_id === defaultOv ? ' selected' : ''}}>[${{o.map_id}}] ${{esc(o.name)}} (${{o.network_route === 'china-direct' ? '国内直连' : '国外源'}})</option>`).join('');
      htmlOpts += `</optgroup>`;
    }}
    if (otherProj.length) {{
      htmlOpts += `<optgroup label="⚠️ 其他坐标系路网（跨坐标可能偏移）">`;
      htmlOpts += otherProj.map(o => `<option value="${{o.map_id}}"${{o.map_id === defaultOv ? ' selected' : ''}}>[${{o.map_id}}] ${{esc(o.name)}} (${{esc(o.projection)}})</option>`).join('');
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

function toggleImagerySelect(mapId, checked) {{
  if (checked) selectedImagery.add(mapId);
  else selectedImagery.delete(mapId);
  const bar = document.getElementById('batchBar');
  document.getElementById('batchCount').textContent = selectedImagery.size;
  bar.classList.toggle('show', selectedImagery.size > 0);
}}

function clearBatchSelection() {{
  selectedImagery.clear();
  document.getElementById('batchBar').classList.remove('show');
  render();
}}

document.getElementById('miGrid').innerHTML = MULTI_GROUPS.map(g => `<div class="mi-card">
  <div>
    <div class="mt">${{esc(g.title)}}</div>
    <div class="md">${{esc(g.description)}}</div>
    <div class="mi-tags" style="margin-top:6px;">${{g.members.slice(0, 5).map(m => `<span class="mi-tag">[${{m.map_id}}] ${{esc(m.name.slice(0, 14))}}</span>`).join('')}}</div>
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
  if (!rawHost || rawHost.indexOf('.') < 0) {{ showToast('请输入有效的自定义域名（如 tiles.yourdomain.com）'); return; }}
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
    const imgUrl = 'https://api.qrserver.com/v1/create-qr-code/?size=240x240&margin=10&data=' + encodeURIComponent(ovobj);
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
  {{ key: 'curated', label: '⭐ 本仓库 2026 核心精选库', url: 'https://github.com/{html.escape(repo_slug)}/blob/{html.escape(branch)}/data/curated_sources.json', desc: '高德 HTTP 秒开 / 腾讯 / 天地图 / 最新谷歌 khms / 必应动态 / 全量路网' }},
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
    const alts = SYNONYMS[tok] || [tok];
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
    const hay = `${{s.name}} ${{s.group}} ${{s.host}} ${{s.url_path}} ${{s.notes}} ${{s.projection}} ${{s.network_route}} ${{s.origin}}`.toLowerCase();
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
    if (route && (s.network_route || 'overseas') !== route) return false;
    if (cat && s.category !== cat) return false;
    if (proj !== '' && String(s.projection_code) !== proj) return false;
    if (originKey && originBucket(s.origin) !== originKey) return false;
    if (q && !matchesQuery(hay, q)) return false;
    return true;
  }});
  if (sortMode === 'latency') {{
    rows.sort((a, b) => (a.health.latency_ms ?? 999999) - (b.health.latency_ms ?? 999999));
  }} else if (sortMode === 'zoom') {{
    rows.sort((a, b) => (b.max_zoom || 0) - (a.max_zoom || 0));
  }} else if (sortMode === 'name') {{
    rows.sort((a, b) => a.name.localeCompare(b.name, 'zh-CN'));
  }}
  try {{
    const sp = new URLSearchParams();
    if (q) sp.set('q', q);
    if (activePreset !== 'all') sp.set('preset', activePreset);
    if (originKey) sp.set('origin', originKey);
    const qs = sp.toString();
    history.replaceState(null, '', qs ? '?' + qs : location.pathname + location.hash);
  }} catch (_e) {{}}
  document.getElementById('visibleCount').textContent = rows.length;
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
    const chkCell = s.is_satellite
      ? `<input type="checkbox" aria-label="多选影像" ${{selectedImagery.has(s.map_id) ? 'checked' : ''}} onchange="toggleImagerySelect(${{s.map_id}}, this.checked)" />`
      : '';
    return `<tr>
      <td style="text-align:center;">${{chkCell}}</td>
      <td><code>${{s.map_id}}</code></td>
      <td><strong>${{highlightText(s.name, q)}}</strong><div style="font-size:11.5px;color:#94a3b8">${{highlightText(s.group + (s.notes ? ' · ' + s.notes : ''), q)}}</div>${{ovPill}}</td>
      <td>${{routeBadge}}</td>
      <td><span class="badge b-cat">${{esc(CAT_LABELS[s.category] || s.category)}}</span></td>
      <td>${{esc(s.projection)}}</td>
      <td>Z${{s.min_zoom}}-${{s.max_zoom}}</td>
      <td><span class="badge ${{latCls}}">${{lat}}</span></td>
      <td class="mono">${{highlightText(s.ovital_url, q)}}${{s.serverpart ? `<br><span style="color:#38bdf8">主机编号: ${{esc(s.serverpart)}}</span>` : ''}}</td>
      <td class="op-col">
        <div class="btn-row">
          <button class="btn primary copy-mini" onclick="openSourceQr(${{s.map_id}})">${{qrBtnLabel}}</button>
          <button class="btn copy-mini" onclick='copyText(${{JSON.stringify(s.ovital_url)}})'>复制 URL</button>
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
</body>
</html>
"""


def build_readme(
    subscription: dict[str, Any],
    keyed_templates: list[dict[str, Any]],
    origin_stats: dict[str, int],
    repo_slug: str = DEFAULT_REPO_SLUG,
    branch: str = DEFAULT_BRANCH,
) -> str:
    """Generate a clear, comprehensive README.md with live badges, subscription URLs, and verified table."""
    meta = subscription["meta"]
    live_sources = subscription["sources"]
    packs = subscription["ovmap_packs"]

    sub_raw = _raw_url(repo_slug, branch, "dist/subscription.json")
    sub_cdn = _cdn_url(repo_slug, branch, "dist/subscription.json")
    sub_cn_cdn = _cdn_url(repo_slug, branch, "dist/subscription-china.json")
    sub_os_cdn = _cdn_url(repo_slug, branch, "dist/subscription-overseas.json")
    all_raw = _raw_url(repo_slug, branch, "dist/ovmap/all-live.ovmap")
    all_cdn = _cdn_url(repo_slug, branch, "dist/ovmap/all-live.ovmap")
    top_raw = _raw_url(repo_slug, branch, "dist/ovmap/curated-top.ovmap")
    top_cdn = _cdn_url(repo_slug, branch, "dist/ovmap/curated-top.ovmap")
    groad_raw = _raw_url(repo_slug, branch, "dist/ovmap/google-road-overlay.ovmap")
    groad_cdn = _cdn_url(repo_slug, branch, "dist/ovmap/google-road-overlay.ovmap")
    groad_json_cdn = _cdn_url(repo_slug, branch, "dist/google-road-overlay.json")
    qgis_cdn = _cdn_url(repo_slug, branch, "dist/qgis-xyz-tiles.xml")

    lines = [
        "# 🗺️ 奥维互动地图最新图源订阅源（国内直连极速 + 国外源双线路）",
        "",
        f"![Live Sources](https://img.shields.io/badge/Live%20Sources-{meta['live_count']}-brightgreen?style=flat-square) "
        f"![Updated](https://img.shields.io/badge/Updated-{meta['generated_date']}-blue?style=flat-square) "
        f"![Native QR](https://img.shields.io/badge/Import-ovobj%3Ft%3D37%20QR%20%7C%20JSON%20%7C%20QGIS-orange?style=flat-square) "
        f"![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)",
        "",
        "全网自动历寻已公开的奥维互动地图（OvitalMap）与标准 XYZ/WMTS/QuadKey 瓦片图源，经过**语义去重**与**真实瓦片图像魔数测活**，按 **🇨🇳 国内直连极速源（免代理秒开）** 与 **🌍 国外原生高清源（需代理/海外）** 分线路发布官方原生 `ovobj?t=37` 二维码、JSON 订阅源与 QGIS 配置，并通过 GitHub Actions 每日自动测活更新。",
        "",
        "---",
        "",
        "## 📡 一键订阅链接（分国内 / 国外线路）",
        "",
        "| 订阅 / 资源类型 | jsDelivr 国内加速 | GitHub Raw 直连 | 说明 |",
        "| :--- | :--- | :--- | :--- |",
        f"| **🇨🇳 国内直连极速 JSON 订阅** | `{sub_cn_cdn}` | `{_raw_url(repo_slug, branch, 'dist/subscription-china.json')}` | 仅含国内免代理可直连的高德/腾讯/天地图/Esri/Bing 等图源 |",
        f"| **🌍 国外高清源 JSON 订阅** | `{sub_os_cdn}` | `{_raw_url(repo_slug, branch, 'dist/subscription-overseas.json')}` | 仅含 Google/OSM/OpenTopo/SwissTopo/GSI 等海外源（需代理或海外网络） |",
        f"| **📦 全量合集 JSON 订阅** | `{sub_cdn}` | `{sub_raw}` | 含全部 **{meta['live_count']}** 个存活图源与 `ovobj_qr` 协议串 |",
        f"| **🛰️ 卫星+路网叠加专属 JSON** | `{groad_json_cdn}` | `{_raw_url(repo_slug, branch, 'dist/google-road-overlay.json')}` | 含国内直连（800–804）与国外谷歌（810–822）双线路故障自愈状态 |",
        f"| **QGIS XYZ 图源配置** | [下载 `qgis-xyz-tiles.xml`]({qgis_cdn}) | [GitHub Raw]({_raw_url(repo_slug, branch, 'dist/qgis-xyz-tiles.xml')}) | 可在 QGIS `XYZ Tiles -> Load Connections` 直接导入 |",
        "",
        "### 📦 按分类下载原生 `.ovmap` 包",
        "",
        "| 分类包 | 图源数量 | jsDelivr CDN 下载 | GitHub Raw 下载 |",
        "| :--- | :---: | :--- | :--- |",
    ]

    for p in packs:
        lines.append(
            f"| **{p['label']}** | {p['count']} | [`{p['filename']}`]({p['cdn_url']}) | [Raw]({p['raw_url']}) |"
        )

    lines += [
        "",
        "---",
        "",
        "## 🚀 导入使用教程（100% 原生可用）",
        "",
        "### 1. 官方二维码扫码导入（PC 端 & 手机端通用，最推荐！）",
        "- **为什么优先用二维码？** 奥维新版客户端对 `.ovmap` 二进制文件末尾校验了官方闭源的 16 字节签名（第三方未签名 `.ovmap` 会提示“无效的文件”）；而奥维官方 **`ovobj?t=37` 二维码协议**无需签名，**电脑端与手机端 100% 原生直接识别导入**，且自动携带投影、HTTPS、多服务器轮询及叠加层绑定！",
        "- **PC 端操作**：打开奥维电脑端 → 顶部菜单 **「自定义地图」→「自定义地图管理」→ 左下角「扫描二维码」** → 选择本仓库 `dist/qr/google-road-overlay/*.png` 图片（或在 [在线门户](https://qingyan1012.github.io/ovital-map-sources/) 点击任意图源的 **「📱 扫码」** 按钮直接截屏/扫码导入）。",
        "- **手机端操作**：打开奥维 App → 右上角 **「扫一扫」** 扫描屏幕或相册中的二维码图片即可秒速添加。",
        "",
        "### 🇨🇳 国内直连极速组二维码（免代理秒开，HTTP 低延迟优化）",
        "",
        "> 建议先扫叠加层（`801` / `803`），再扫对应底图（`800` / `802` / `804`）。",
        "",
        "| `[801]` 高德透明路网（GCJ-02 叠加） | `[800]` 高德卫星+路网（GCJ-02 · ~266ms） | `[803]` 天地图注记（WGS84 叠加） | `[802]` Esri卫星+注记（WGS84 无偏移） | `[804]` Bing卫星+注记（WGS84 无偏移） |",
        "| :---: | :---: | :---: | :---: | :---: |",
        "| ![801](dist/qr/google-road-overlay/801.png) | ![800](dist/qr/google-road-overlay/800.png) | ![803](dist/qr/google-road-overlay/803.png) | ![802](dist/qr/google-road-overlay/802.png) | ![804](dist/qr/google-road-overlay/804.png) |",
        "",
        "### 🌍 国外原生谷歌组二维码（需开启 TUN 透明代理 / 奥维代理设置 / 海外网络）",
        "",
        "> 建议先扫叠加层（`811` / `821`），再扫对应卫星底图（`810` / `820`）。如在奥维电脑端直连谷歌加载慢，请开启代理软件的 **TUN 模式** 或在奥维菜单「系统 → 代理设置」填入本机代理地址与端口。",
        "",
        "| `[811]` 谷歌透明路网（WGS84 叠加） | `[810]` 谷歌卫星+谷歌路网（WGS84 无偏移） | `[812]` 谷歌混合（WGS84 单层备用） |",
        "| :---: | :---: | :---: |",
        "| ![811](dist/qr/google-road-overlay/811.png) | ![810](dist/qr/google-road-overlay/810.png) | ![812](dist/qr/google-road-overlay/812.png) |",
        "",
        "| `[821]` 高德透明路网（GCJ-02 极速叠加） | `[820]` 谷歌卫星+高德路网（GCJ-02 对齐） | `[822]` 谷歌混合（GCJ-02 单层备用） |",
        "| :---: | :---: | :---: |",
        "| ![821](dist/qr/google-road-overlay/821.png) | ![820](dist/qr/google-road-overlay/820.png) | ![822](dist/qr/google-road-overlay/822.png) |",
        "",
        "### ⚡ 自建免费 Cloudflare Workers 国内免代理直连谷歌（手机/电脑通用）",
        "- 仓库内置开箱即用的 [`workers/google-tile-proxy/`](workers/google-tile-proxy/README.md)（严格瓦片路径白名单、支持 `ACCESS_KEY` 密钥防盗刷、7 天 Cloudflare 边缘缓存）。",
        "- 部署并绑定自定义域名后，在命令行执行一行即可生成全套 6 张专属国内直连谷歌+路网叠加二维码（也可直接在[在线门户](https://qingyan1012.github.io/ovital-map-sources/#cf-worker)填域名秒出二维码）：",
        "```bash",
        "python -m ovital_sources build-proxy-qr --host tiles.yourdomain.com --key YOUR_ACCESS_KEY --verify",
        "```",
        "",
        "### 2. 自动化订阅（脚本 / 第三方客户端）",
        "直接拉取 JSON 订阅源即可获取全部存活图源的结构化参数及 `ovobj_qr` 官方扫码协议串：",
        "```bash",
        f"curl -sL {sub_cdn} | jq '.meta'",
        "```",
        "",
        "---",
        "",
        "## 📊 最新采集与测活统计",
        "",
        f"- **更新时间**：`{format_beijing_time(meta['generated_at'])}`（UTC `{meta['generated_at']}`）",
        f"- **原始采集总数**：`{meta['collected_count']}`（来源分布："
        + "，".join(f"`{k}`: {v}" for k, v in sorted(origin_stats.items()))
        + "）",
        f"- **语义去重剔除**：`{meta['dedup_removed_count']}`（自动合并 HTTP/HTTPS、多子域与等价参数重复项）",
        f"- **待测活去重总数**：`{meta['unique_count']}`",
        f"- **真实瓦片测活通过**：**`{meta['live_count']}`**（已校验真实 PNG/JPG/WebP/GIF 魔数头，拒绝 200 HTML/JSON 错误页）",
        f"- **失效/不可达已剔除**：`{meta['dead_count']}`（完整诊断详见 [`dist/report.json`](dist/report.json)）",
        "",
        "---",
        "",
        "## ✅ 已测活可用图源清单",
        "",
    ]

    # Group live sources by category for readability
    by_cat: dict[str, list[dict[str, Any]]] = {}
    for s in live_sources:
        by_cat.setdefault(s["category"], []).append(s)

    for cat_id, cat_label, _fname in CATEGORIES:
        items = by_cat.get(cat_id, [])
        if not items:
            continue
        lines += [
            f"### {cat_label}（{len(items)}）",
            "",
            "| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |",
            "| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |",
        ]
        for s in items:
            lat = f"{s['health']['latency_ms']}ms" if s["health"]["latency_ms"] is not None else "-"
            sp = s["serverpart"] or "-"
            url_escaped = s["ovital_url"].replace("|", "\\|")
            name_escaped = s["name"].replace("|", "\\|")
            lines.append(
                f"| `{s['map_id']}` | {name_escaped} | {s['projection']} | Z{s['min_zoom']}-{s['max_zoom']} | {s['format'].upper()} | {lat} | `{url_escaped}` | `{sp}` |"
            )
        lines.append("")

    lines += [
        "---",
        "",
        "## 🔑 需自备免费 API Key 的官方图源（如天地图国家节点）",
        "",
        "出于合规与稳定性考虑，以下需要个人免费申请 `tk` / `apikey` 的图源不硬编码失效公共 Key，请前往官方控制台免费申请后替换模板中的占位符：",
        "",
        "| 图源名称 | 官方免费申请入口 | 坐标系 | 奥维 URL 模板 | 主机编号 |",
        "| :--- | :--- | :--- | :--- | :---: |",
    ]
    for k in keyed_templates:
        sp = k.get("serverpart") or "-"
        tpl = f"https://{k['host']}{k['url_path']}"
        lines.append(
            f"| {k['name']} | [{k['provider']}]({k['apply_url']}) | {k['projection']} | `{tpl}` | `{sp}` |"
        )

    lines += [
        "",
        "---",
        "",
        "## 🛠️ 本地运行与二次开发",
        "",
        "本项目纯 Python 标准库实现，**零第三方运行依赖**，内置原生 `.ovmap` 二进制编解码器、多源采集器、语义去重器与高并发瓦片测活引擎。",
        "",
        "```bash",
        "# 1. 全网自动历寻最新图源 + 去重 + 真实瓦片测活 + 生成全部订阅产物",
        "python -m ovital_sources build",
        "",
        "# 2. 单独预览全网自动发现的候选图源（GitHub 检索 / OSM Wiki / Esri Wayback）",
        "python -m ovital_sources discover --max-repos 12",
        "",
        "# 3. 仅使用本地精选清单快速测活构建",
        "python -m ovital_sources build --no-remote",
        "",
        "# 4. 解析任意 .ovmap 文件并查看内部自定义图源参数",
        "python -m ovital_sources decode dist/ovmap/curated-top.ovmap",
        "",
        "# 5. 运行完整单元测试",
        "python -m unittest discover -s tests -v",
        "```",
        "",
        "### 🔄 自动历寻与每日更新机制",
        "- **多渠道自动发现**：每日定时通过 GitHub Search API 检索新更新的 `.ovmap` / QGIS XML / JSON / 瓦片清单仓库，并同步拉取 OpenStreetMap Wiki 瓦片目录与 Esri World Imagery Wayback 最新卫星影像发布。",
        "- **安全与防误删保障**：内置 SSRF 内网地址拦截、私有 Token 自动过滤与脱敏、历史存活池保底回测以及每日增删差异审计（[`dist/changelog.json`](dist/changelog.json)）。",
        "- **自定义发现种子**：编辑 [`data/discovery_seeds.json`](data/discovery_seeds.json) 即可追加自定义 GitHub 检索词或公开网页图源地址。",
        "",
        "---",
        "",
        "## ⚠️ 免责声明",
        "",
        "- 本仓库仅收录互联网公开可访问的在线瓦片图源地址与开源社区配置，不托管、不代理、不存储任何地图瓦片数据。",
        "- 部分境外图源（如 Google、部分海外节点）受网络环境影响，国内访问速度可能随网络条件变化；请严格遵守各图源服务商的 Terms of Service 及当地测绘法规，仅限个人学习、户外探索与非商业研究用途。",
        "",
    ]
    return "\n".join(lines)


def compute_subscription_diff(
    previous_subscription_path: Path,
    live_sources: list[MapSource],
    generated_at: str,
) -> dict[str, Any]:
    """Compute added/removed live map sources compared to the previous published subscription."""
    prev_by_key: dict[str, dict[str, Any]] = {}
    if previous_subscription_path.exists():
        try:
            prev_data = json.loads(previous_subscription_path.read_text(encoding="utf-8"))
            for item in prev_data.get("sources", []):
                if not isinstance(item, dict) or not item.get("host") or not item.get("url_path"):
                    continue
                dummy = MapSource(
                    name=str(item.get("name", "")),
                    host=str(item.get("host", "")),
                    url_path=str(item.get("url_path", "")),
                    port=int(item.get("port", 443)),
                    use_https=str(item.get("scheme", "https")).lower() == "https",
                )
                prev_by_key[canonical_key(dummy)] = item
        except Exception:
            prev_by_key = {}

    curr_by_key = {canonical_key(s): s for s in live_sources}
    added = [
        {
            "name": s.name,
            "category": s.category,
            "origin": s.origin,
            "ovital_url": redact_url_secrets(s.full_ovital_url),
        }
        for k, s in curr_by_key.items()
        if k not in prev_by_key
    ]
    removed = [
        {
            "name": str(item.get("name", "")),
            "category": str(item.get("category", "")),
            "ovital_url": redact_url_secrets(str(item.get("ovital_url", ""))),
        }
        for k, item in prev_by_key.items()
        if k not in curr_by_key
    ]
    return {
        "generated_at": generated_at,
        "previous_live_count": len(prev_by_key),
        "current_live_count": len(curr_by_key),
        "added_count": len(added),
        "removed_count": len(removed),
        "summary": f"+{len(added)} / -{len(removed)} (total {len(curr_by_key)})",
        "added": added,
        "removed": removed,
    }


def publish_all(
    root_dir: Path,
    live_sources: list[MapSource],
    dead_sources: list[MapSource],
    origin_stats: dict[str, int],
    collected_count: int,
    dedup_removed_count: int,
    keyed_templates_path: Path,
    repo_slug: str = DEFAULT_REPO_SLUG,
    branch: str = DEFAULT_BRANCH,
    extra_packs: list[dict[str, Any]] | None = None,
    live_versions: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Write all dist/ subscription artifacts, docs/index.html portal, changelog, and README.md."""
    dist_dir = root_dir / "dist"
    ovmap_dir = dist_dir / "ovmap"
    by_cat_dir = ovmap_dir / "by-category"
    docs_dir = root_dir / "docs"
    by_cat_dir.mkdir(parents=True, exist_ok=True)
    docs_dir.mkdir(parents=True, exist_ok=True)

    now = datetime.now(timezone.utc)
    generated_at = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    generated_date = now.strftime("%Y-%m-%d")

    # Compute diff against existing subscription.json BEFORE overwriting it
    changelog = compute_subscription_diff(
        dist_dir / "subscription.json",
        live_sources,
        generated_at,
    )

    keyed_templates: list[dict[str, Any]] = []
    if keyed_templates_path.exists():
        keyed_templates = json.loads(keyed_templates_path.read_text(encoding="utf-8"))

    # 1. Write native .ovmap packs
    ovmap_packs: list[dict[str, Any]] = []
    if extra_packs:
        ovmap_packs.extend(extra_packs)

    all_path = ovmap_dir / "all-live.ovmap"
    all_bytes = write_ovmap_file(all_path, live_sources)
    ovmap_packs.append(
        {
            "id": "all-live",
            "label": "全量测活可用合集",
            "filename": "all-live.ovmap",
            "rel_path": "dist/ovmap/all-live.ovmap",
            "count": len(live_sources),
            "bytes": all_bytes,
            "raw_url": _raw_url(repo_slug, branch, "dist/ovmap/all-live.ovmap"),
            "cdn_url": _cdn_url(repo_slug, branch, "dist/ovmap/all-live.ovmap"),
        }
    )

    by_id = {s.map_id: s for s in live_sources if s.map_id > 0}

    def _with_required_overlays(items: list[MapSource]) -> list[MapSource]:
        present = {s.map_id for s in items}
        extras: list[MapSource] = []
        for s in items:
            for ov_id in (s.overlay_id_1, s.overlay_id_2):
                if ov_id > 0 and ov_id not in present and ov_id in by_id:
                    present.add(ov_id)
                    extras.append(by_id[ov_id])
        return [*items, *extras]

    curated_top = [s for s in live_sources if s.origin == "curated" or s.curated_rank <= 60]
    if not curated_top:
        curated_top = live_sources[:30]
    curated_top = _with_required_overlays(curated_top)
    top_path = ovmap_dir / "curated-top.ovmap"
    top_bytes = write_ovmap_file(top_path, curated_top)
    ovmap_packs.append(
        {
            "id": "curated-top",
            "label": "精选核心高频图源",
            "filename": "curated-top.ovmap",
            "rel_path": "dist/ovmap/curated-top.ovmap",
            "count": len(curated_top),
            "bytes": top_bytes,
            "raw_url": _raw_url(repo_slug, branch, "dist/ovmap/curated-top.ovmap"),
            "cdn_url": _cdn_url(repo_slug, branch, "dist/ovmap/curated-top.ovmap"),
        }
    )

    # Categorized .ovmap packs
    by_cat: dict[str, list[MapSource]] = {}
    for src in live_sources:
        by_cat.setdefault(src.category, []).append(src)

    # Clean stale category packs before writing current ones
    for stale in by_cat_dir.glob("*.ovmap"):
        stale.unlink()

    for cat_id, cat_label, fname in CATEGORIES:
        items = by_cat.get(cat_id, [])
        if not items:
            continue
        pack_items = _with_required_overlays(items)
        p = by_cat_dir / fname
        nbytes = write_ovmap_file(p, pack_items)
        rel = f"dist/ovmap/by-category/{fname}"
        ovmap_packs.append(
            {
                "id": cat_id,
                "label": cat_label,
                "filename": fname,
                "rel_path": rel,
                "count": len(pack_items),
                "bytes": nbytes,
                "raw_url": _raw_url(repo_slug, branch, rel),
                "cdn_url": _cdn_url(repo_slug, branch, rel),
            }
        )

    # Build multi-imagery failover/comparison groups and self-contained multi-imagery .ovmap pack
    multi_groups = build_multi_imagery_groups(live_sources)
    multi_ids: list[int] = []
    for g in multi_groups:
        for mid in g["imagery_ids"]:
            if mid not in multi_ids and mid in by_id:
                multi_ids.append(mid)
    if multi_ids:
        multi_pack_sources = _with_required_overlays([by_id[mid] for mid in multi_ids])
        mi_path = ovmap_dir / "multi-imagery.ovmap"
        mi_bytes = write_ovmap_file(mi_path, multi_pack_sources)
        ovmap_packs.append(
            {
                "id": "multi-imagery",
                "label": "多重影像互备与对比合集（含对齐路网）",
                "filename": "multi-imagery.ovmap",
                "rel_path": "dist/ovmap/multi-imagery.ovmap",
                "count": len(multi_pack_sources),
                "bytes": mi_bytes,
                "raw_url": _raw_url(repo_slug, branch, "dist/ovmap/multi-imagery.ovmap"),
                "cdn_url": _cdn_url(repo_slug, branch, "dist/ovmap/multi-imagery.ovmap"),
            }
        )

    # 2. Build subscription JSON
    serialized_sources: list[dict[str, Any]] = []
    for s in live_sources:
        d = s.to_subscription_dict()
        ov_id = s.overlay_id_2 or s.overlay_id_1
        d["overlay_name"] = by_id[ov_id].name if ov_id > 0 and ov_id in by_id else ""
        serialized_sources.append(d)

    subscription: dict[str, Any] = {
        "schema_version": "1.0",
        "meta": {
            "title": "奥维互动地图最新图源订阅源 (OvitalMap Live Sources)",
            "repo": repo_slug,
            "generated_at": generated_at,
            "generated_date": generated_date,
            "collected_count": collected_count,
            "dedup_removed_count": dedup_removed_count,
            "unique_count": len(live_sources) + len(dead_sources),
            "live_count": len(live_sources),
            "dead_count": len(dead_sources),
            "origin_stats": origin_stats,
            "live_versions": live_versions or {},
        },
        "multi_imagery_groups": multi_groups,
        "ovmap_packs": ovmap_packs,
        "sources": serialized_sources,
    }

    (dist_dir / "subscription.json").write_text(
        json.dumps(subscription, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (dist_dir / "subscription.min.json").write_text(
        json.dumps(subscription, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    (dist_dir / "multi-imagery.json").write_text(
        json.dumps(
            {"schema_version": "1.0", "generated_at": generated_at, "groups": multi_groups},
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )

    # Write dedicated China-Direct and Overseas route subscription feeds (compact JSON for lower disk & faster CDN)
    for route_id, fname, title_suffix in (
        ("china-direct", "subscription-china.json", "国内直连极速版"),
        ("overseas", "subscription-overseas.json", "国外高清源版"),
    ):
        route_items = [s for s in subscription["sources"] if s.get("network_route") == route_id]
        route_payload = {
            "schema_version": "1.0",
            "route": route_id,
            "meta": {
                **subscription["meta"],
                "title": f"奥维互动地图订阅源 - {title_suffix}",
                "live_count": len(route_items),
            },
            "sources": route_items,
        }
        (dist_dir / fname).write_text(
            json.dumps(route_payload, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )

    (dist_dir / "keyed-templates.json").write_text(
        json.dumps(keyed_templates, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # 3. Write QGIS XYZ XML
    (dist_dir / "qgis-xyz-tiles.xml").write_text(
        build_qgis_xyz_xml(live_sources),
        encoding="utf-8",
    )

    # 4. Write compact diagnostic report (tokens redacted, omit duplicate tested_url)
    report = {
        "meta": subscription["meta"],
        "dead_sources": [
            {
                "name": s.name,
                "group": s.group,
                "origin": s.origin,
                "ovital_url": redact_url_secrets(s.full_ovital_url),
                **({"tested_url": redact_url_secrets(s.tested_url)} if s.tested_url and s.tested_url != s.full_ovital_url else {}),
                "http_status": s.http_status,
                "error": redact_url_secrets(s.probe_error),
                "verified_at": s.verified_at,
            }
            for s in dead_sources
        ],
    }
    (dist_dir / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    (dist_dir / "changelog.json").write_text(
        json.dumps(changelog, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # 5. Write interactive web portal & README.md
    (docs_dir / "index.html").write_text(
        build_portal_html(subscription, keyed_templates, repo_slug=repo_slug, branch=branch),
        encoding="utf-8",
    )
    (root_dir / "README.md").write_text(
        build_readme(subscription, keyed_templates, origin_stats, repo_slug=repo_slug, branch=branch),
        encoding="utf-8",
    )

    return subscription
