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
from .portal import build_portal_html
from .secrets import contains_private_secret, redact_url_secrets

DEFAULT_REPO_SLUG = "QingYan1012/ovital-map-sources"
DEFAULT_BRANCH = "main"

def historical_availability(entry: dict[str, Any] | None) -> dict[str, Any] | None:
    """Return overseas-runner historical availability stats from the health ledger."""
    if not entry:
        return None
    ok = int(entry.get("ok", 0) or 0)
    fail = int(entry.get("fail", 0) or 0)
    samples = ok + fail
    if samples <= 0:
        return None
    return {
        "ok": ok,
        "fail": fail,
        "samples": samples,
        "rate": round(ok / samples, 4),
        "streak_ok": int(entry.get("streak_ok", 0) or 0),
        "last_ok": entry.get("last_ok") or "",
        "note": "GitHub overseas runner probe history; not mainland China availability",
    }


def _pack_count_label(pack: dict[str, Any]) -> str:
    category_count = pack.get("category_count")
    overlay_count = pack.get("overlay_count")
    if category_count is None or overlay_count is None:
        return str(pack.get("count", 0))
    if int(overlay_count) <= 0:
        return str(int(category_count))
    return f"本分类 {int(category_count)} + 绑定叠加 {int(overlay_count)}"


def format_beijing_time(iso_utc: str) -> str:
    """Convert an ISO-8601 UTC timestamp string into human-friendly Beijing Time (UTC+8)."""
    try:
        dt = datetime.strptime(iso_utc.strip(), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        cst = dt.astimezone(timezone(timedelta(hours=8)))
        return cst.strftime("%Y-%m-%d %H:%M (北京时间)")
    except Exception:
        return iso_utc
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

    unique_count = int(meta.get("unique_count") or 0)
    live_count = int(meta.get("live_count") or 0)
    availability = f"{(live_count / unique_count * 100):.1f}%" if unique_count else "n/a"
    ci_badge = f"https://github.com/{repo_slug}/actions/workflows/ci.yml/badge.svg"
    stars_badge = f"https://img.shields.io/github/stars/{repo_slug}?style=flat-square"

    lines = [
        "# 🗺️ 奥维互动地图最新图源订阅源（国内候选 + 国外源双线路）",
        "",
        f"![Live Sources](https://img.shields.io/badge/Live%20Sources-{meta['live_count']}-brightgreen?style=flat-square) "
        f"![Updated](https://img.shields.io/badge/Updated-{meta['generated_date']}-blue?style=flat-square) "
        f"![Native QR](https://img.shields.io/badge/Import-ovobj%3Ft%3D37%20QR%20%7C%20JSON%20%7C%20QGIS-orange?style=flat-square) "
        f"![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square) "
        f"[![CI Tests]({ci_badge})](https://github.com/{repo_slug}/actions/workflows/ci.yml) "
        f"![GitHub stars]({stars_badge})",
        "",
        "全网自动历寻已公开的奥维互动地图（OvitalMap）与标准 XYZ/WMTS/QuadKey 瓦片图源，经过**语义去重**与**真实瓦片图像魔数测活**，按 **🇨🇳 国内候选源（以本地网络实测为准）** 与 **🌍 国外原生高清源（需代理/海外）** 分线路发布官方原生 `ovobj?t=37` 二维码、JSON 订阅源与 QGIS 配置，并通过 GitHub Actions 每日两次（北京时间 09:17 / 21:43）自动测活更新。",
        "",
        "**导航：** [下载与订阅](#download) · [项目特色](#features) · [快速开始](#quick-start) · [导入教程](#import) · [图源清单](#sources) · [测活统计](#status) · [常见问题](#faq) · [免责声明](#disclaimer)",
        "",
        "---",
        "",
        '<a id="download"></a>',
        "",
        "## 📡 一键订阅链接（分国内 / 国外线路）",
        "",
        "| 订阅 / 资源类型 | jsDelivr 国内加速 | GitHub Raw 直连 | 说明 |",
        "| :--- | :--- | :--- | :--- |",
        f"| **🇨🇳 国内候选 JSON 订阅** | `{sub_cn_cdn}` | `{_raw_url(repo_slug, branch, 'dist/subscription-china.json')}` | 按域名分组，实际速度请查看分城市测量记录 |",
        f"| **🌍 国外高清源 JSON 订阅** | `{sub_os_cdn}` | `{_raw_url(repo_slug, branch, 'dist/subscription-overseas.json')}` | 仅含 Google/OSM/OpenTopo/SwissTopo/GSI 等海外源（需代理或海外网络） |",
        f"| **📦 全量合集 JSON 订阅** | `{sub_cdn}` | `{sub_raw}` | 含全部 **{meta['live_count']}** 个存活图源与 `ovobj_qr` 协议串 |",
        f"| **🛰️ 卫星+路网叠加专属 JSON** | `{groad_json_cdn}` | `{_raw_url(repo_slug, branch, 'dist/google-road-overlay.json')}` | 含国内直连（800–804）与国外谷歌（810–822）双线路故障自愈状态 |",
        f"| **QGIS XYZ 图源配置** | [下载 `qgis-xyz-tiles.xml`]({qgis_cdn}) | [GitHub Raw]({_raw_url(repo_slug, branch, 'dist/qgis-xyz-tiles.xml')}) | 可在 QGIS `XYZ Tiles -> Load Connections` 直接导入 |",
        "",
        "### 首选二维码导入",
        "",
        ("[下载精品二维码包](dist/recommended-qr.zip) · " if subscription.get("recommended_qr") else "") +
        "[查看测速和配准记录](docs/quality.html)",
        "",
        "解压后先扫 1-overlays 中的道路，再扫 2-maps 中的底图。每个图层只导入一次。",
        "",
        "### 兼容性有限的 .ovmap 分类包",
        "",
        "Windows 奥维 10.7.7 实测拒绝了脚本生成的精品文件。下列文件仅保留兼容用途，建议先用二维码导入，再从客户端导出。",

        "",
        "| 分类包 | 图源数量 | jsDelivr CDN 下载 | GitHub Raw 下载 |",
        "| :--- | :---: | :--- | :--- |",
    ]

    for p in packs:
        lines.append(
            f"| **{p['label']}** | {_pack_count_label(p)} | [`{p['filename']}`]({p['cdn_url']}) | [Raw]({p['raw_url']}) |"
        )

    lines += [
        "",
        "> 分类包数量可能高于下方清单标题：`.ovmap` 包会附带该分类底图已绑定、但不属于本分类的叠加层。表中写成「本分类 N + 绑定叠加 M」。",
        "",
        "---",
        "",
        '<a id="features"></a>',
        "",
        "## ✨ 项目特色",
        "",
        f"- **{live_count} 个已测活图源**：只发布最近一次真实瓦片测活通过的公开图源，并按国内直连 / 国外线路分开订阅。",
        "- **坐标系已标注**：国内高德、腾讯和已核验的 Google 中国路网使用 GCJ-02，其余全球图源保持 WGS84，减少偏移。",
        "- **分类下载**：卫星、地形、矢量、叠加、官方测绘和历史影像都有独立 `.ovmap` 包。",
        "- **扫码导入**：使用奥维自定义地图管理中的扫描二维码功能。",
        "- **自动更新**：GitHub Actions 每日两次重新发现、去重、测活并刷新本 README。",
        "",
        '<a id="quick-start"></a>',
        "",
        "## 🚀 快速开始",
        "",
        "1. 先看上方 [下载与订阅](#download)，按国内直连或国外线路复制 JSON 订阅，或下载对应 `.ovmap` 包。",
        "2. 更推荐用下方 [导入教程](#import) 里的官方二维码：电脑端扫码，或手机端用奥维「扫一扫」。",
        "3. 需要逐个挑选时，打开 [在线门户](https://qingyan1012.github.io/ovital-map-sources/) 查看图源并扫码。",
        "4. 导入后如发现国内底图偏移，优先选择标注为 **GCJ-02** 的图源；全球无偏移图源选择 **WGS84**。",
        "",
        "---",
        "",
        '<a id="import"></a>',
        "",
        "## 🚀 导入使用教程",
        "",
        "### 1. 官方二维码扫码导入（PC 端 & 手机端通用，最推荐！）",
        "- Windows 奥维 10.7.7 已验证一批 18 个图层的二维码。新版图源和其他客户端仍需实测。",
        "- **💻 电脑端操作**：打开奥维电脑端 → 顶部菜单 **「自定义地图」→「自定义地图管理」→ 左下角「扫描二维码」** → 选择本仓库 `dist/qr/google-road-overlay/*.png` 图片（或在 [在线门户](https://qingyan1012.github.io/ovital-map-sources/) 点击任意图源的 **「📱 扫码」** 按钮直接截屏/扫码导入）。",
        "- **📱 手机端操作**：打开奥维 App → 右上角 **「扫一扫」** 扫描屏幕或相册中的二维码图片即可秒速添加。",
        "",
        "### 🇨🇳 国内候选组二维码（以本地网络实测为准，HTTP 低延迟优化）",
        "",
        "> 建议先扫叠加层（`801` / `803`），再扫对应底图（`800` / `802` / `804`）。",
        "",
        "| `[801]` 高德透明路网（GCJ-02 叠加） | `[800]` 高德卫星+路网（GCJ-02 · ~266ms） | `[803]` 天地图注记（WGS84 叠加·不可用时回退 Esri 境界地名） | `[802]` Esri卫星+注记（WGS84 无偏移） | `[804]` Bing卫星+注记（WGS84 无偏移） |",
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
        "- **支持 AI Agent 一键部署**：复制下面的提示词，发给 Cursor、ChatGPT、Gemini、Claude 等 AI Agent，由它按本仓库的 `workers/google-tile-proxy` 完成部署，并写入自定义域名和 `ACCESS_KEY`。Cloudflare 登录、你自己的域名和密钥需要你提供；不要让 Agent 把密钥写进公开仓库。",
        "",
        "**一键部署提示词（整段复制）：**",
        "",
        "```text",
        "请帮我一键把这个仓库里的自建免费 Cloudflare Workers 谷歌图源反代装入并写入配置，实现国内免代理直连谷歌。",
        "",
        "仓库：https://github.com/QingYan1012/ovital-map-sources",
        "请先阅读并严格按仓库现有说明操作，不要改成开放代理：",
        "- workers/google-tile-proxy/README.md",
        "- workers/google-tile-proxy/worker.js",
        "- workers/google-tile-proxy/wrangler.toml",
        "",
        "1. 使用 workers/google-tile-proxy 里的现有代码，部署到我自己的 Cloudflare 免费账号。需要登录 Cloudflare 时停下来，让我自己完成登录。",
        "2. 不要把 *.workers.dev 当作国内访问地址，这个默认子域名在中国大陆被阻断。请绑定我自己的、已托管在 Cloudflare 的自定义域名。如果我还没提供域名，先问我。",
        "3. 在该 Worker 中设置 Secret：ACCESS_KEY。密钥由我提供；如果我还没提供，先问我。不要把密钥写进仓库、提交记录、README 或任何公开页面。",
        "4. 部署完成后访问 https://我的自定义域名/health 。成功时应返回 {\"ok\":true,\"service\":\"ovital-google-tile-proxy\"}。",
        "5. 然后生成 6 张奥维专属二维码，下面两种方式任选一种：",
        "   - 打开 https://qingyan1012.github.io/ovital-map-sources/#cf-worker ，填入自定义域名和 ACCESS_KEY 后生成；",
        "   - 或在仓库根目录执行：python -m ovital_sources build-proxy-qr --host 我的自定义域名 --key 我的ACCESS_KEY --verify",
        "6. 最后告诉我：是否部署成功、自定义域名、健康检查结果、6 张二维码在哪里，以及在奥维里应先扫叠加层再扫对应底图。不要在回复里重复完整密钥。",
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
        '<a id="status"></a>',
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
        f"- **本轮测活可用率**：`{availability}`（`{live_count}` / `{unique_count}` 个去重候选）",
        f"- **失效/不可达已剔除**：`{meta['dead_count']}`（完整诊断详见 [`dist/report.json`](dist/report.json)）",
        "",
        "---",
        "",
        '<a id="sources"></a>',
        "",
        "## ✅ 已测活可用图源清单",
        "",
        "> 表中「延迟」为 GitHub 海外节点（`ubuntu-latest`）测活耗时，不代表中国大陆访问速度。",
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
        '<a id="faq"></a>',
        "",
        "## ❓ 常见问题",
        "",
        "- Windows 奥维 10.7.7 已验证一批 18 个图层的二维码。新版图源和其他客户端仍需实测。",
        "- **为什么有的图源在国内会偏移？** 国内互联网地图常用 GCJ-02。清单里的坐标系已经标注，GCJ-02 图源可与高德/腾讯路网对齐，WGS84 图源适合无偏移全球底图。",
        "- **表里的延迟能代表国内速度吗？** 不能。延迟来自 GitHub 海外节点 `ubuntu-latest`，不代表中国大陆访问速度。",
        "- **历史影像在哪里？** 见分类包 `08-historical-imagery.ovmap` 和上方「历史影像图源」清单，名称中带发布或拍摄日期。",
        "- **天地图等官方源为什么要自己申请 Key？** 这些服务需要个人免费密钥。仓库只提供占位模板，不内置公共 Key。",
        "",
        "---",
        "",
        "## 📝 更新日志",
        "",
        "每日自动更新的新增 / 下线图源记录在 [`dist/changelog.json`](dist/changelog.json)。完整测活诊断见 [`dist/report.json`](dist/report.json)。",
        "",
        "---",
        "",
        "## 🤝 参与贡献",
        "",
        "发现失效图源、坐标标注错误或希望补充公开图源时，请在本仓库提交 Issue，并附上图源名称、URL 模板和复现说明。地图服务商如需下架或更正收录条目，请提交 takedown Issue，并写明权利依据、涉及 URL 与联系方式。本地构建与测试步骤见下一节。",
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
        "### 🔄 自动历寻与每日两次更新机制",
        "- **多渠道自动发现**：每日两次定时通过 GitHub Search API 检索新更新的 `.ovmap` / QGIS XML / JSON / 瓦片清单仓库，并同步拉取 OpenStreetMap Wiki 瓦片目录与 Esri World Imagery Wayback 最新卫星影像发布。",
        "- **安全与防误删保障**：内置 SSRF 内网地址拦截、私有 Token 自动过滤与脱敏、历史存活池保底回测以及每日增删差异审计（[`dist/changelog.json`](dist/changelog.json)）。",
        "- **自定义发现种子**：编辑 [`data/discovery_seeds.json`](data/discovery_seeds.json) 即可追加自定义 GitHub 检索词或公开网页图源地址。",
        "",
        "---",
        "",
        '<a id="disclaimer"></a>',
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
    health_ledger: dict[str, dict[str, Any]] | None = None,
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

    curated_base = [s for s in live_sources if s.origin == "curated" or s.curated_rank <= 60]
    if not curated_base:
        curated_base = live_sources[:30]
    curated_top = _with_required_overlays(curated_base)
    top_path = ovmap_dir / "curated-top.ovmap"
    top_bytes = write_ovmap_file(top_path, curated_top)
    ovmap_packs.append(
        {
            "id": "curated-top",
            "label": "精选核心高频图源",
            "filename": "curated-top.ovmap",
            "rel_path": "dist/ovmap/curated-top.ovmap",
            "count": len(curated_top),
            "category_count": len(curated_base),
            "overlay_count": max(0, len(curated_top) - len(curated_base)),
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
                "category_count": len(items),
                "overlay_count": max(0, len(pack_items) - len(items)),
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
                "category_count": len(multi_ids),
                "overlay_count": max(0, len(multi_pack_sources) - len(multi_ids)),
                "bytes": mi_bytes,
                "raw_url": _raw_url(repo_slug, branch, "dist/ovmap/multi-imagery.ovmap"),
                "cdn_url": _cdn_url(repo_slug, branch, "dist/ovmap/multi-imagery.ovmap"),
            }
        )

    # 2. Build subscription JSON
    serialized_sources: list[dict[str, Any]] = []
    ledger = health_ledger or {}
    for s in live_sources:
        d = s.to_subscription_dict()
        ov_id = s.overlay_id_2 or s.overlay_id_1
        d["overlay_name"] = by_id[ov_id].name if ov_id > 0 and ov_id in by_id else ""
        avail = historical_availability(ledger.get(redact_url_secrets(canonical_key(s))))
        if ledger.get(redact_url_secrets(canonical_key(s)), {}).get("grace"):
            d["health"]["grace"] = True
        if avail:
            d.setdefault("health", {})["historical_availability"] = avail
        serialized_sources.append(d)

    from .quality import generate
    quality_report = generate(root_dir, live_sources, serialized_sources, render_page=False)
    rel = "dist/ovmap/recommended.ovmap"
    if quality_report["pack_count"]:
        ovmap_packs.append(dict(
            id="recommended", label="质量评分精品包", filename="recommended.ovmap",
            count=quality_report["pack_count"], category_count=quality_report["base_count"],
            overlay_count=quality_report["pack_count"] - quality_report["base_count"],
            rel_path=rel, bytes=(root_dir / rel).stat().st_size,
            raw_url=_raw_url(repo_slug, branch, rel), cdn_url=_cdn_url(repo_slug, branch, rel),
        ))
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

    if quality_report["pack_count"]:
        subscription["recommended_qr"] = {
            "path": "dist/recommended-qr.zip", "count": quality_report["pack_count"],
            "import_order": ["1-overlays", "2-maps"],
            "matches_tested_10_7_7": quality_report["qr_matches_tested"],
        }
    (dist_dir / "subscription.json").write_text(
        json.dumps(subscription, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    # subscription.min.json and multi-imagery.json removed (duplicated subscription.json)

    # Write dedicated China-Direct and Overseas route subscription feeds (compact JSON for lower disk & faster CDN)
    for route_id, fname, title_suffix in (
        ("china-direct", "subscription-china.json", "国内候选版"),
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
    def _availability_for(src: MapSource) -> dict[str, Any] | None:
        return historical_availability(ledger.get(redact_url_secrets(canonical_key(src))))

    report = {
        "meta": {
            **subscription["meta"],
            "historical_availability_note": (
                "historical_availability is measured from GitHub overseas runners "
                "and is not mainland China availability."
            ),
        },
        "live_source_health": [
            {
                "map_id": s.map_id,
                "name": s.name,
                "historical_availability": _availability_for(s),
            }
            for s in live_sources
        ],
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
                **({"historical_availability": avail} if (avail := _availability_for(s)) else {}),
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
    page = build_portal_html(subscription, keyed_templates, repo_slug=repo_slug, branch=branch,
                             report=quality_report, folder=dist_dir, root=root_dir)
    for output in (docs_dir/"index.html", docs_dir/"quality.html", dist_dir/"quality.html"):
        output.write_text(page, encoding="utf-8")
    (root_dir / "README.md").write_text(
        build_readme(subscription, keyed_templates, origin_stats, repo_slug=repo_slug, branch=branch),
        encoding="utf-8",
    )

    return subscription
