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
from .readme_atlas import write_charts
from .readme_guide import diagnostics, overview, picks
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
    changelog: dict[str, Any] | None = None,
    quality: dict[str, Any] | None = None,
) -> str:
    """Generate a clear, comprehensive README.md with live badges, subscription URLs, and verified table."""
    meta = subscription["meta"]
    live_sources = subscription["sources"]
    packs = subscription["ovmap_packs"]

    sub_cdn = _cdn_url(repo_slug, branch, "dist/subscription.json")
    unique_count = int(meta.get("unique_count") or 0)
    live_count = int(meta.get("live_count") or 0)
    availability = f"{(live_count / unique_count * 100):.1f}%" if unique_count else "n/a"
    ci_badge = f"https://github.com/{repo_slug}/actions/workflows/ci.yml/badge.svg"


    owner, _, project = repo_slug.partition("/")
    portal = f"https://{owner.lower()}.github.io/{project}/"
    qr_link = "[下载二维码包](dist/recommended-qr.zip) · " if subscription.get("recommended_qr") else ""
    lines = [
        "![Ovital Map Sources · 奥维互动地图图源订阅](docs/readme/cover.svg)",
        "",
        "# 奥维互动地图图源订阅",
        "",
        f"![收录图源](https://img.shields.io/badge/Sources-{meta['live_count']}-brightgreen?style=flat-square) "
        f"![Updated](https://img.shields.io/badge/Updated-{meta['generated_date']}-blue?style=flat-square) "
        f"[![CI Tests]({ci_badge})](https://github.com/{repo_slug}/actions/workflows/ci.yml) "
        "[![MIT](https://img.shields.io/badge/License-MIT-52657f?style=flat-square)](LICENSE)",
        "",
        "按地区和用途查找卫星影像、路网、地形及历史地图。奥维用户可扫码导入，脚本和 QGIS 用户可直接下载配置。",
        "",
        f"**[在线选图]({portal}) · {qr_link}[订阅地址](#download) · [导入教程](#import)**",
        "",
        "[图源清单](#sources) · [测活统计](#status) · [常见问题](#faq) · [更新日志](#changes)",
        "",
        *overview(live_sources),
        '<a id="quick-start"></a>',
        "",
        "## 🚀 快速开始",
        "",
        f"1. **选图**　打开[在线管理页面]({portal})选取图源，或使用下方的高德组合。",
        "2. **扫码**　先扫路网或注记，再扫配套底图。单层地图只需扫一次。",
        "3. **检查**　在奥维里切换到新底图，放大到熟悉的路口。如有偏移，先核对两层的[坐标系](#faq)。",
        "",
        "[直接查看高德组合二维码 ↓](#import)", "",
        *picks(live_sources, quality or {}, portal),
        '<a id="import"></a>',
        "",
        "## 📱 扫码导入",
        "",
        "- **电脑**　打开「自定义地图 → 自定义地图管理 → 扫描二维码」，选择保存的二维码图片。",
        "- **Android**　用奥维的扫码入口扫描另一台设备上的二维码。若支持相册识别，也可选取已下载的原图。",
        "- **iOS**　先保存二维码原图，使用奥维扫码入口选取图片。若版本不支持相册识别，请改扫另一块屏幕。",
        "",
        "<details><summary>多图层导入顺序与 QGIS 配置</summary>", "",
        "1. 解压二维码包，按编号逐张导入叠加层。只需导入一次共用的路网。",
        "2. 再导入底图，逐个打开检查。编号已经存在时，先核对名称和坐标系。",
        "3. QGIS 用户可从[下载区](#download)取得 XML，在浏览器面板的 XYZ Tiles 连接菜单中导入，再双击图层。",
        "", "</details>", "",
    ]
    if qr_link:
        lines += [
            "使用[二维码包](dist/recommended-qr.zip)时，先导入 `1-overlays`，再导入 `2-maps`。每个图层只导入一次。",
            "",
        ]

    def qr_group(title: str, entries: list[tuple[int, str]]) -> None:
        lines.extend([f"<details><summary>{title}</summary>", ""])
        for map_id, label in entries:
            path = f"dist/qr/google-road-overlay/{map_id}.png"
            lines.extend([f"**{map_id} · {label}**", "", f"[![{map_id} {label}]({path})]({path})", ""])
        lines.extend(["</details>", ""])

    lines += [
        "### 🇨🇳 高德卫星与路网 · GCJ-02",
        "",
        "| 先扫 801 路网 | 再扫 800 卫星 |",
        "| :---: | :---: |",
        '| [<img src="dist/qr/google-road-overlay/801.png" width="132" alt="801 高德路网">](dist/qr/google-road-overlay/801.png) '
        '| [<img src="dist/qr/google-road-overlay/800.png" width="132" alt="800 高德卫星">](dist/qr/google-road-overlay/800.png) |',
        "",
        "点击二维码可查看原图。其他组合请按需展开，境外服务的可用性取决于所在网络。",
        "",
    ]
    qr_group("国内候选 · Esri 或 Bing 卫星与地名注记（WGS84）", [
        (803, "先扫地名注记（天地图或 Esri）"), (802, "底图 A · Esri 卫星"), (804, "底图 B · Bing 卫星"),
    ])
    qr_group("海外 · 谷歌卫星与谷歌路网（WGS84）", [
        (811, "先扫谷歌路网"), (810, "再扫谷歌卫星"), (812, "备用单层 · 谷歌混合"),
    ])
    qr_group("海外 · 谷歌卫星与高德路网（GCJ-02）", [
        (821, "先扫高德路网"), (820, "再扫谷歌卫星"), (822, "备用单层 · 谷歌混合"),
    ])
    lines += [
        '<a id="download"></a>',
        "",
        "## 📡 下载与订阅",
        "",
        "脚本及支持 JSON 的客户端可复制下方链接。QGIS 用户请选择最后一行的 XML 配置。",
        "",
        "| 用途 | jsDelivr | GitHub |",
        "| --- | --- | --- |",
    ]
    addresses = []
    for label, filename in (
        ("国内候选", "subscription-china.json"),
        ("海外图源", "subscription-overseas.json"),
        (f"全部 {live_count} 条", "subscription.json"),
        ("卫星与路网", "google-road-overlay.json"),
        ("QGIS XYZ", "qgis-xyz-tiles.xml"),
    ):
        cdn = _cdn_url(repo_slug, branch, "dist/" + filename)
        raw = _raw_url(repo_slug, branch, "dist/" + filename)
        lines.append(f"| {label} | [{filename.split('.')[-1].upper()}]({cdn}) | [Raw]({raw}) |")
        addresses.extend([f"**{label}** · jsDelivr / GitHub Raw", "", "```text", cdn, raw, "```", ""])
    lines += [
        "",
        "<details><summary>展开复制完整地址（每行一个）</summary>",
        "",
        *addresses,
        "</details>",
        "",
        "<details><summary>按分类下载 .ovmap 包及兼容性说明</summary>",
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
        "> 分类包数量可能高于清单中的分类数量。`.ovmap` 包会附带该分类底图已绑定、但不属于本分类的叠加层。表中写成「本分类 N + 绑定叠加 M」。",
        "",
        "</details>",
        "",
        '<a id="status"></a>',
        "",
        "## 📊 采集与测活统计",
        "",
        f"更新于 **{format_beijing_time(meta['generated_at'])}** · [测活报告](dist/report.json) · [测速与配准](docs/quality.html)",
        "",
        "| 采集 | 去重剔除 | 候选 | 收录 | 未收录 |",
        "| ---: | ---: | ---: | ---: | ---: |",
        f"| {meta['collected_count']} | {meta['dedup_removed_count']} | {unique_count} | {live_count} | {meta['dead_count']} |",
        "",
        f"本轮收录比例为 **{availability}**。部分图源可能因健康记录暂缓检测或在宽限期内保留。",
        "",
        "<details><summary>查看各来源采集数量</summary>",
        "",
        "| 来源 | 数量 |",
        "| --- | ---: |",
        *(f"| `{name}` | {count} |" for name, count in sorted(origin_stats.items())),
        "",
        "</details>",
        "",
        '<a id="changes"></a>',
        "",
        "### 📝 更新日志",
        "",
    ]
    if changelog is not None and changelog.get("generated_at") == meta["generated_at"]:
        lines += [
            f"上轮 {changelog['previous_live_count']} 条，本轮 **新增 {changelog['added_count']} 条**、"
            f"**移除 {changelog['removed_count']} 条**，现收录 {live_count} 条。",
            "",
        ]
    lines += [
        "[查看本轮新增与移除明细](dist/changelog.json)",
        "",
        *diagnostics(live_sources, quality or {}, subscription),
        '<a id="sources"></a>',
        "",
        "## 🗂️ 图源清单",
        "",
        "展开分类查看地图编号、坐标系与瓦片路径。手机上可横向滑动表格。",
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
            f"<details><summary>{cat_label}（{len(items)}）</summary>",
            "",
            "| 编号与名称 | 坐标系与层级 | 格式与延迟 | 奥维 URL 模板与主机编号 |",
            "| --- | --- | --- | --- |",
        ]
        for s in items:
            lat = f"{s['health']['latency_ms']}ms" if s["health"]["latency_ms"] is not None else "-"
            sp = s["serverpart"] or "-"
            url_escaped = s["ovital_url"].replace("|", "\\|")
            name_escaped = s["name"].replace("|", "\\|")
            lines.append(
                f"| `{s['map_id']}`<br>{name_escaped} | {s['projection']}<br>Z{s['min_zoom']}-{s['max_zoom']} "
                f"| {s['format'].upper()}<br>{lat} | `{url_escaped}`<br>主机编号 `{sp}` |"
            )
        lines.extend(["", "</details>", ""])

    lines += [
        "<details><summary>🔑 需要个人 API Key 的图源与申请入口</summary>",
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
        "</details>",
        "",
        '<a id="faq"></a>',
        "",
        "## ❓ 常见问题",
        "",
        "```mermaid",
        "flowchart TD",
        "    A[图层无法使用] --> B{能否导入}",
        "    B -->|否| C[下载二维码原图并检查编号冲突]",
        "    B -->|是| D{底图是否可见}",
        "    D -->|否| E[检查网络与授权并切换缩放级别]",
        "    D -->|是| F[检查叠加层顺序与坐标系]",
        "```", "",
        "<details><summary>白屏、瓦片缺失或扫码失败</summary>", "",
        "先关闭叠加层试载底图。若只有局部空白，检查覆盖范围与缩放层级。"
        "若所有级别均失败，切换到同地区其他来源，并检查是否需要个人密钥。"
        "扫码失败时打开二维码原图，避免使用压缩截图。",
        "", "</details>", "",
        "**导入与显示**",
        "",
        "- **无法导入 .ovmap 怎么办？** 请改用[扫码导入](#import)。Windows 奥维 10.7.7 已验证过一组 18 个图层的二维码，其他版本请先试扫一组。",
        "- **为什么有的图源在国内会偏移？** 国内互联网地图常用 GCJ-02。清单里的坐标系已经标注，GCJ-02 图源可与高德/腾讯路网对齐，WGS84 图源适合无偏移全球底图。",
        "",
        "**速度与图源选择**",
        "",
        "- **表里的延迟能代表国内速度吗？** 不能。延迟来自 GitHub 海外节点 `ubuntu-latest`，不代表中国大陆访问速度。",
        "- **历史影像在哪里？** 见分类包 `08-historical-imagery.ovmap` 和上方「历史影像图源」清单，名称中带发布或拍摄日期。",
        "- **天地图等官方源为什么要自己申请 Key？** 这些服务需要个人免费密钥。仓库只提供占位模板，不内置公共 Key。",
        "",
        '<a id="features"></a>',
        "",
        "## ✨ 项目特色",
        "",
        "```mermaid",
        "flowchart TD",
        "    A[公开图源] --> B[解析路径与去重] --> C[测活与健康记录]",
        "    C --> D[分类及评分]",
        "    D --> E[订阅与地图包]",
        "    D --> F[二维码与质量记录]",
        "    E --> G[README 与统计图]",
        "    F --> G",
        "```",
        "",
        "- 自动发现公开的 XYZ、WMTS 和 QuadKey 瓦片路径，合并重复地址并检查返回的图片。",
        "- 按线路和用途组织图源，保留坐标系、缩放层级与叠加关系。",
        "- GitHub Actions 每日计划运行两次，同步生成订阅、二维码和本页统计。",
        "",
        "[快速开始](#quick-start) · [高级配置](#advanced) · [免责声明](#disclaimer)",
        "",
        '<a id="advanced"></a>',
        "",
        "## 🛠️ 高级配置",
        "",
        "<details><summary>脚本订阅与 JSON 读取</summary>",
        "",
        "直接拉取 JSON 订阅源即可获取全部存活图源的结构化参数及 `ovobj_qr` 官方扫码协议串：",
        "```bash",
        f"curl -sL {sub_cdn} | jq '.meta'",
        "```",
        "",
        "</details>",
        "",
        "<details><summary>Cloudflare Workers 自建代理与二维码生成</summary>",
        "",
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
        "</details>",
        "",
        "<details><summary>本地运行、自动更新与二次开发</summary>",
        "",
        "[查看采集配置与统计说明](DISCOVERY.md)",
        "",
        "本项目纯 Python 标准库实现，**零第三方运行依赖**，内置原生 `.ovmap` 二进制编解码器、多源采集器、语义去重器与高并发瓦片测活引擎。",
        "",
        "```bash",
        "# 1. 全网自动发现最新图源 + 去重 + 真实瓦片测活 + 生成全部订阅产物",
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
        "### 🔄 自动发现与每日两次更新机制",
        "- **多渠道自动发现**：每日两次定时通过 GitHub Search API 检索新更新的 `.ovmap` / QGIS XML / JSON / 瓦片清单仓库，并同步拉取 OpenStreetMap Wiki 瓦片目录与 Esri World Imagery Wayback 最新卫星影像发布。",
        "- **安全与防误删保障**：内置 SSRF 内网地址拦截、私有 Token 自动过滤与脱敏、历史存活池保底回测以及每日增删差异审计（[`dist/changelog.json`](dist/changelog.json)）。",
        "- **自定义发现种子**：编辑 [`data/discovery_seeds.json`](data/discovery_seeds.json) 即可追加自定义 GitHub 检索词或公开网页图源地址。",
        "",
        "</details>",
        "",
        "## 🤝 参与贡献",
        "",
        "发现失效图源、坐标标注错误或希望补充公开图源时，请在本仓库提交 Issue，并附上图源名称、URL 模板和复现说明。地图服务商如需下架或更正收录条目，请提交 takedown Issue，并写明权利依据、涉及 URL 与联系方式。本地构建与测试步骤见下一节。",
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
        "[返回快速开始](#quick-start) · [下载与订阅](#download) · [项目特色](#features)",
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
    write_charts(root_dir, subscription)
    (root_dir / "README.md").write_text(
        build_readme(subscription, keyed_templates, origin_stats, repo_slug=repo_slug, branch=branch,
                     changelog=changelog, quality=quality_report),
        encoding="utf-8",
    )

    return subscription
