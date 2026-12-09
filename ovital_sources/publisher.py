"""Subscription publisher: builds native .ovmap packs, JSON feeds, QGIS XML, web portal, and README."""

from __future__ import annotations

import html
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .deduplicator import CATEGORIES, CATEGORY_FILENAMES, CATEGORY_LABELS, canonical_key
from .models import FORMAT_NAMES, PROJECTION_NAMES, MapSource
from .ovmap_codec import write_ovmap_file

DEFAULT_REPO_SLUG = "QingYan1012/ovital-map-sources"
DEFAULT_BRANCH = "main"

_SECRET_QUERY_RE = re.compile(
    r"(?i)([?&](?:access_token|token|apikey|api_key|key|app_code|connectId|tk)=)([^&#\s]+)"
)
_MAPBOX_TOKEN_RE = re.compile(r"\b(?:sk|pk)\.eyJ[A-Za-z0-9._-]+\b")


def redact_url_secrets(url: str) -> str:
    """Redact API keys and tokens from diagnostic report URLs so secret scanners never trigger."""
    masked = _SECRET_QUERY_RE.sub(r"\1<REDACTED>", url)
    return _MAPBOX_TOKEN_RE.sub("<REDACTED_MAPBOX_TOKEN>", masked)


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
    """Render a sleek, zero-dependency static HTML subscription portal for GitHub Pages."""
    sources_json = json.dumps(subscription["sources"], ensure_ascii=False).replace("</", "<\\/")
    keyed_json = json.dumps(keyed_templates, ensure_ascii=False).replace("</", "<\\/")
    packs_json = json.dumps(subscription["ovmap_packs"], ensure_ascii=False).replace("</", "<\\/")
    meta = subscription["meta"]

    sub_raw = _raw_url(repo_slug, branch, "dist/subscription.json")
    sub_cdn = _cdn_url(repo_slug, branch, "dist/subscription.json")
    all_ovmap_cdn = _cdn_url(repo_slug, branch, "dist/ovmap/all-live.ovmap")
    top_ovmap_cdn = _cdn_url(repo_slug, branch, "dist/ovmap/curated-top.ovmap")
    qr_base_cdn = _cdn_url(repo_slug, branch, "dist/qr/google-road-overlay")

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>奥维互动地图最新图源订阅中心 · OvitalMap Live Sources</title>
  <style>
    :root {{
      --bg: #0b1120; --surface: #111827; --surface-2: #1e293b; --border: rgba(148,163,184,.18);
      --text: #f1f5f9; --dim: #94a3b8; --accent: #38bdf8; --green: #22c55e; --amber: #f59e0b;
      --radius: 12px; --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
      background: radial-gradient(1200px 600px at 50% -120px, #172554 0%, var(--bg) 65%);
      color: var(--text); line-height: 1.6; min-height: 100vh;
    }}
    .wrap {{ max-width: 1200px; margin: 0 auto; padding: 28px 18px 64px; }}
    header {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px; margin-bottom: 24px; }}
    h1 {{ font-size: clamp(22px, 3.6vw, 32px); font-weight: 800; letter-spacing: -.4px; }}
    .subtitle {{ color: var(--dim); font-size: 14px; margin-top: 4px; }}
    .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; margin-bottom: 22px; }}
    .stat {{ background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 14px 16px; }}
    .stat .val {{ font-size: 26px; font-weight: 800; color: var(--accent); }}
    .stat .val.ok {{ color: var(--green); }}
    .stat .lbl {{ font-size: 12px; color: var(--dim); }}
    .panel {{ background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 18px; margin-bottom: 22px; }}
    .panel h2 {{ font-size: 16px; margin-bottom: 12px; display: flex; align-items: center; gap: 8px; }}
    .qr-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin-top: 10px; }}
    .qr-card {{ background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 12px; text-align: center; }}
    .qr-card img {{ width: 148px; height: 148px; background: #fff; padding: 6px; border-radius: 8px; image-rendering: pixelated; }}
    .qr-card .qt {{ font-size: 12.5px; font-weight: 700; margin-top: 8px; }}
    .qr-card .qs {{ font-size: 11px; color: var(--dim); margin: 2px 0 8px; }}
    .sub-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 10px; }}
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
    .controls {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }}
    .controls input, .controls select {{
      background: var(--surface-2); border: 1px solid var(--border); color: var(--text);
      border-radius: 8px; padding: 8px 12px; font-size: 13.5px; outline: none;
    }}
    .controls input {{ flex: 1 1 260px; }}
    .controls input:focus, .controls select:focus {{ border-color: var(--accent); }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{ padding: 10px 10px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: middle; }}
    th {{ color: var(--dim); font-weight: 600; font-size: 12px; white-space: nowrap; }}
    tr:hover td {{ background: rgba(56,189,248,.05); }}
    .badge {{ display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 11px; font-weight: 600; white-space: nowrap; }}
    .b-ok {{ background: rgba(34,197,94,.16); color: #4ade80; }}
    .b-warn {{ background: rgba(245,158,11,.16); color: #fbbf24; }}
    .b-cat {{ background: rgba(56,189,248,.14); color: #7dd3fc; }}
    .mono {{ font-family: var(--mono); font-size: 11.5px; color: #cbd5e1; max-width: 340px; word-break: break-all; }}
    .copy-mini {{ padding: 3px 8px; font-size: 11.5px; }}
    .modal-bg {{
      position: fixed; inset: 0; background: rgba(2,6,23,.78); display: none;
      align-items: center; justify-content: center; z-index: 90; padding: 16px;
    }}
    .modal-bg.show {{ display: flex; }}
    .modal {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
      padding: 20px; max-width: 380px; width: 100%; text-align: center;
    }}
    .modal img {{ width: 240px; height: 240px; background: #fff; padding: 8px; border-radius: 10px; margin: 12px auto; display: block; }}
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
      <div class="subtitle">全网自动历寻 · 语义去重 · 真实瓦片魔数测活 · 官方 <code>ovobj?t=37</code> 扫码原生导入 · 最后验证：{html.escape(meta["generated_at"])}</div>
    </div>
    <div class="btn-row">
      <a class="btn primary" href="#google-qr">📱 谷歌+路网叠加二维码</a>
      <a class="btn" href="{html.escape(sub_cdn)}" target="_blank" rel="noopener">📡 JSON 订阅源</a>
      <a class="btn" href="https://github.com/{html.escape(repo_slug)}" target="_blank" rel="noopener">GitHub 仓库</a>
    </div>
  </header>

  <section class="stats">
    <div class="stat"><div class="val ok">{meta["live_count"]}</div><div class="lbl">真实瓦片测活可用</div></div>
    <div class="stat"><div class="val">{meta["collected_count"]}</div><div class="lbl">全网采集原始图源</div></div>
    <div class="stat"><div class="val">{meta["dedup_removed_count"]}</div><div class="lbl">自动语义去重</div></div>
    <div class="stat"><div class="val">{meta["dead_count"]}</div><div class="lbl">失效/非图像已剔除</div></div>
  </section>

  <section class="panel" id="google-qr">
    <h2>🛰️ 谷歌卫星 + 透明路网叠加专属二维码（奥维 PC「扫描二维码」/ 手机「扫一扫」原生导入）</h2>
    <p style="font-size:13px;color:#94a3b8;margin-bottom:8px;">
      导入顺序：先扫叠加层（<code>811</code> / <code>821</code>），再扫底图（<code>810</code> / <code>820</code>），底图已内置绑定对应透明路网叠加 ID，PC 端可直接下载图片后点击「自定义地图管理 → 扫描二维码」选中导入。每日自动测活并在节点异常时自动故障切换！
    </p>
    <div class="qr-grid">
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/811.png" alt="811" /><div class="qt">[811] 谷歌透明路网</div><div class="qs">WGS84 无偏移 · 叠加层</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/811.png" download="811_google_road_wgs84.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/810.png" alt="810" /><div class="qt">[810] 谷歌卫星+谷歌路网</div><div class="qs">WGS84 无偏移 · 绑定 811</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/810.png" download="810_google_sat_wgs84.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/812.png" alt="812" /><div class="qt">[812] 谷歌卫星混合</div><div class="qs">WGS84 无偏移 · 单层备用</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/812.png" download="812_google_hybrid_wgs84.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/821.png" alt="821" /><div class="qt">[821] 高德透明路网</div><div class="qs">GCJ-02 对齐 · 叠加层</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/821.png" download="821_amap_road_gcj02.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/820.png" alt="820" /><div class="qt">[820] 谷歌卫星+高德路网</div><div class="qs">GCJ-02 对齐 · 绑定 821</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/820.png" download="820_google_sat_gcj02.png">下载二维码</a></div>
      <div class="qr-card"><img src="{html.escape(qr_base_cdn)}/822.png" alt="822" /><div class="qt">[822] 谷歌卫星混合</div><div class="qs">GCJ-02 对齐 · 单层备用</div><a class="btn copy-mini" href="{html.escape(qr_base_cdn)}/822.png" download="822_google_hybrid_gcj02.png">下载二维码</a></div>
    </div>
  </section>

  <section class="panel">
    <h2>📡 JSON 订阅源（支持 GitHub Raw / jsDelivr CDN）</h2>
    <div class="sub-grid">
      <div class="sub-box">
        <div class="t">JSON 订阅源（jsDelivr 国内加速，含全部 <code>ovobj?t=37</code> 二维码串）</div>
        <code>{html.escape(sub_cdn)}</code>
        <div class="btn-row"><button class="btn copy-mini" onclick="copyText('{html.escape(sub_cdn)}')">复制订阅链接</button></div>
      </div>
      <div class="sub-box">
        <div class="t">JSON 订阅源（GitHub Raw 官方直连）</div>
        <code>{html.escape(sub_raw)}</code>
        <div class="btn-row"><button class="btn copy-mini" onclick="copyText('{html.escape(sub_raw)}')">复制订阅链接</button></div>
      </div>
    </div>
    <div class="btn-row" id="packButtons" style="margin-top:12px;"></div>
  </section>

  <section class="panel">
    <h2>✅ 已测活可用图源列表（共 <span id="visibleCount">{meta["live_count"]}</span> 个，每条均可一键弹出奥维扫码二维码）</h2>
    <div class="controls">
      <input id="q" type="search" placeholder="搜索图源名称、域名、分类（如：高德 / 谷歌 / Esri / 卫星 / 等高线 / 香港 / 日本）..." />
      <select id="catFilter"><option value="">全部分类</option></select>
      <select id="projFilter">
        <option value="">全部坐标系</option>
        <option value="0">WGS84 (WebMercator)</option>
        <option value="1">GCJ-02 (火星墨卡托)</option>
        <option value="2">CGCS2000/WGS84 (经纬度)</option>
      </select>
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th><th>名称 / 分组</th><th>分类</th><th>坐标系</th><th>级别</th><th>延迟</th><th>奥维 Host + URL 模板</th><th>操作</th>
          </tr>
        </thead>
        <tbody id="tbody"></tbody>
      </table>
    </div>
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
    <img id="qrImg" alt="OvitalMap QR" />
    <div class="btn-row" style="justify-content:center;">
      <button class="btn primary" id="qrCopyBtn">复制 ovobj 协议串</button>
      <button class="btn" onclick="document.getElementById('qrModal').classList.remove('show')">关闭</button>
    </div>
  </div>
</div>
<div class="toast" id="toast">已复制到剪贴板</div>
<script>
const SOURCES = {sources_json};
const KEYED = {keyed_json};
const PACKS = {packs_json};
const CAT_LABELS = {json.dumps(CATEGORY_LABELS, ensure_ascii=False)};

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

function showQr(name, ovobj) {{
  document.getElementById('qrTitle').textContent = name;
  document.getElementById('qrImg').src = 'https://api.qrserver.com/v1/create-qr-code/?size=280x280&margin=12&data=' + encodeURIComponent(ovobj);
  document.getElementById('qrCopyBtn').onclick = () => copyText(ovobj);
  document.getElementById('qrModal').classList.add('show');
}}

const packRow = document.getElementById('packButtons');
PACKS.forEach(p => {{
  const a = document.createElement('a');
  a.className = 'btn';
  a.href = p.cdn_url;
  a.download = p.filename;
  a.textContent = `📦 ${{p.label}} (${{p.count}})`;
  packRow.appendChild(a);
}});

const catSel = document.getElementById('catFilter');
Object.entries(CAT_LABELS).forEach(([k, v]) => {{
  const opt = document.createElement('option');
  opt.value = k; opt.textContent = v;
  catSel.appendChild(opt);
}});

function esc(s) {{
  return String(s).replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
}}

function render() {{
  const q = document.getElementById('q').value.trim().toLowerCase();
  const cat = catSel.value;
  const proj = document.getElementById('projFilter').value;
  const rows = SOURCES.filter(s => {{
    if (cat && s.category !== cat) return false;
    if (proj !== '' && String(s.projection_code) !== proj) return false;
    if (q) {{
      const hay = `${{s.name}} ${{s.group}} ${{s.host}} ${{s.url_path}} ${{s.notes}}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }});
  document.getElementById('visibleCount').textContent = rows.length;
  const tbody = document.getElementById('tbody');
  tbody.innerHTML = rows.map(s => {{
    const lat = s.health.latency_ms != null ? `${{s.health.latency_ms}}ms` : '-';
    const latCls = s.health.latency_ms != null && s.health.latency_ms < 800 ? 'b-ok' : 'b-warn';
    return `<tr>
      <td><code>${{s.map_id}}</code></td>
      <td><strong>${{esc(s.name)}}</strong><div style="font-size:11.5px;color:#94a3b8">${{esc(s.group)}}${{s.notes ? ' · ' + esc(s.notes) : ''}}</div></td>
      <td><span class="badge b-cat">${{esc(CAT_LABELS[s.category] || s.category)}}</span></td>
      <td>${{esc(s.projection)}}</td>
      <td>Z${{s.min_zoom}}-${{s.max_zoom}}</td>
      <td><span class="badge ${{latCls}}">${{lat}}</span></td>
      <td class="mono">${{esc(s.ovital_url)}}${{s.serverpart ? `<br><span style="color:#38bdf8">主机编号: ${{esc(s.serverpart)}}</span>` : ''}}</td>
      <td>
        <div class="btn-row">
          <button class="btn primary copy-mini" onclick='showQr(${{JSON.stringify(s.name)}}, ${{JSON.stringify(s.ovobj_qr)}})'>📱 扫码</button>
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

document.getElementById('q').addEventListener('input', render);
catSel.addEventListener('change', render);
document.getElementById('projFilter').addEventListener('change', render);
render();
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
    all_raw = _raw_url(repo_slug, branch, "dist/ovmap/all-live.ovmap")
    all_cdn = _cdn_url(repo_slug, branch, "dist/ovmap/all-live.ovmap")
    top_raw = _raw_url(repo_slug, branch, "dist/ovmap/curated-top.ovmap")
    top_cdn = _cdn_url(repo_slug, branch, "dist/ovmap/curated-top.ovmap")
    groad_raw = _raw_url(repo_slug, branch, "dist/ovmap/google-road-overlay.ovmap")
    groad_cdn = _cdn_url(repo_slug, branch, "dist/ovmap/google-road-overlay.ovmap")
    groad_json_cdn = _cdn_url(repo_slug, branch, "dist/google-road-overlay.json")
    qgis_cdn = _cdn_url(repo_slug, branch, "dist/qgis-xyz-tiles.xml")

    lines = [
        "# 🗺️ 奥维互动地图最新图源订阅源（OvitalMap Live Map Sources）",
        "",
        f"![Live Sources](https://img.shields.io/badge/Live%20Sources-{meta['live_count']}-brightgreen?style=flat-square) "
        f"![Updated](https://img.shields.io/badge/Updated-{meta['generated_date']}-blue?style=flat-square) "
        f"![Native .ovmap](https://img.shields.io/badge/Format-.ovmap%20%7C%20JSON%20%7C%20QGIS%20XML-orange?style=flat-square) "
        f"![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)",
        "",
        "全网自动收集已公开的奥维互动地图（OvitalMap）与标准 XYZ/WMTS/QuadKey 瓦片图源，经过**语义去重**与**真实瓦片图像魔数测活**（验证 HTTP 200 且返回有效 PNG/JPG/WebP 瓦片，自动剔除失效、过期 Token 与错误页面），生成**原生 `.ovmap` 图源包**、**JSON 订阅源**、**QGIS XYZ 配置**与**在线浏览门户**，并通过 GitHub Actions 定期自动更新测活。",
        "",
        "---",
        "",
        "## 📡 一键订阅与下载",
        "",
        "| 订阅 / 资源类型 | 国内加速（jsDelivr CDN） | GitHub Raw 直连 | 说明 |",
        "| :--- | :--- | :--- | :--- |",
        f"| **谷歌卫星+路网叠加专属包（双组合）** | [下载 `google-road-overlay.ovmap`]({groad_cdn}) | [GitHub Raw]({groad_raw}) | 含 **WGS84 无偏移(谷歌+谷歌路网)** 与 **GCJ-02 对齐(谷歌+高德路网)**，已绑定叠加 ID 并支持每日故障自愈切换（JSON: `{groad_json_cdn}`） |",
        f"| **精选核心图源包（推荐）** | [下载 `curated-top.ovmap`]({top_cdn}) | [GitHub Raw]({top_raw}) | 精选高德/腾讯/谷歌/必应/Esri/OSM/等高线/港澳台日等高频稳定图源 |",
        f"| **全量测活可用图源包** | [下载 `all-live.ovmap`]({all_cdn}) | [GitHub Raw]({all_raw}) | 包含全部 **{meta['live_count']}** 个实测可用图源，一键导入奥维 |",
        f"| **JSON 订阅源（标准版）** | `{sub_cdn}` | `{sub_raw}` | 含 Host、URL 模板、坐标系、级别、延迟与健康状态 |",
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
        "### 🛰️ 谷歌卫星 + 透明路网叠加专属二维码（直接扫码导入）",
        "",
        "> 建议先导入透明叠加层（`811` / `821`），再导入对应卫星底图（`810` / `820`），底图已自动绑定透明路网叠加 ID。",
        "",
        "| `[811]` 谷歌透明路网（WGS84 叠加） | `[810]` 谷歌卫星+谷歌路网（WGS84 无偏移） | `[812]` 谷歌混合（WGS84 单层备用） |",
        "| :---: | :---: | :---: |",
        "| ![811](dist/qr/google-road-overlay/811.png) | ![810](dist/qr/google-road-overlay/810.png) | ![812](dist/qr/google-road-overlay/812.png) |",
        "",
        "| `[821]` 高德透明路网（GCJ-02 叠加） | `[820]` 谷歌卫星+高德路网（GCJ-02 对齐） | `[822]` 谷歌混合（GCJ-02 单层备用） |",
        "| :---: | :---: | :---: |",
        "| ![821](dist/qr/google-road-overlay/821.png) | ![820](dist/qr/google-road-overlay/820.png) | ![822](dist/qr/google-road-overlay/822.png) |",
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
        f"- **更新时间（UTC）**：`{meta['generated_at']}`",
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

    curated_top = [s for s in live_sources if s.origin == "curated" or s.curated_rank <= 60]
    if not curated_top:
        curated_top = live_sources[:30]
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
        p = by_cat_dir / fname
        nbytes = write_ovmap_file(p, items)
        rel = f"dist/ovmap/by-category/{fname}"
        ovmap_packs.append(
            {
                "id": cat_id,
                "label": cat_label,
                "filename": fname,
                "rel_path": rel,
                "count": len(items),
                "bytes": nbytes,
                "raw_url": _raw_url(repo_slug, branch, rel),
                "cdn_url": _cdn_url(repo_slug, branch, rel),
            }
        )

    # 2. Build subscription JSON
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
        },
        "ovmap_packs": ovmap_packs,
        "sources": [s.to_subscription_dict() for s in live_sources],
    }

    (dist_dir / "subscription.json").write_text(
        json.dumps(subscription, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (dist_dir / "subscription.min.json").write_text(
        json.dumps(subscription, ensure_ascii=False, separators=(",", ":")),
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

    # 4. Write full diagnostic report (live + dead with reasons, tokens redacted)
    report = {
        "meta": subscription["meta"],
        "dead_sources": [
            {
                "name": s.name,
                "group": s.group,
                "origin": s.origin,
                "ovital_url": redact_url_secrets(s.full_ovital_url),
                "tested_url": redact_url_secrets(s.tested_url),
                "http_status": s.http_status,
                "error": s.probe_error,
                "verified_at": s.verified_at,
            }
            for s in dead_sources
        ],
    }
    (dist_dir / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (dist_dir / "changelog.json").write_text(
        json.dumps(changelog, ensure_ascii=False, indent=2) + "\n",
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
