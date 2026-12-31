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
from .nasa_latest import guide as nasa_guide
from .reliability import windows, overview as quality_overview
from .readme_qr import gallery, gallery_files
from .readme_guide import diagnostics, overview, picks, safe_name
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
        **({"windows": windows(entry)} if entry.get("days") else {}),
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
    qr_images: dict | None = None,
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
    common_link = "[常用二维码](#common-qr) · " if qr_images else ""
    from .i18n import navigation
    lines = [
        '<a id="top"></a>', "",
        "![Ovital Map Sources · 奥维互动地图图源订阅](docs/readme/cover.svg)",
        "",
        "# 奥维互动地图图源订阅",
        "",
        f'<a href="#sources"><img alt="收录图源" src="https://img.shields.io/badge/Sources-{live_count}-16836c?style=flat-square"></a> '
        f'<a href="#changes"><img alt="最后更新" src="https://img.shields.io/badge/Updated-{meta["generated_date"]}-2869c4?style=flat-square"></a> '
        f'<a href="https://github.com/{repo_slug}/actions/workflows/ci.yml"><img alt="CI Tests" src="{ci_badge}"></a> '
        '<a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/License-MIT-52657f?style=flat-square"></a>',
        "",
        "🌐 " + navigation(),
        "",
        "扫码导入卫星影像、路网和地形图，或下载 JSON 订阅与 QGIS 配置。",
        "",
        f"**{common_link}[⚡ 直连部署](#direct-deploy) · {qr_link}[下载与订阅](#download) · [在线选图]({portal})**",
        "",
        "[导入教程](#import) · [质量记录](#quality) · [网络与叠加层](#network-overlays) · [场景推荐](#picks) · [图源清单](#sources) · [常见问题](#faq)",
        "",
        *overview(live_sources),
        '<a id="quick-start"></a>',
        "",
        "## 🚀 快速开始",
        "",
        f"1. **选图**　打开[在线管理页面]({portal})选取图源。",
        "2. **扫码**　先扫路网或注记，再扫配套底图。",
        "3. **检查**　在奥维里切换到新底图，放大到熟悉的路口。如有偏移，先核对两层的[坐标系](#coordinates)。",
        "",
        *(gallery(qr_images) if qr_images else []),
        '<a id="direct-deploy"></a>',
        "",
        "## ⚡ 直连部署 · Cloudflare Workers",
        "",
        f"**[打开专属二维码生成器]({portal}#cf-worker)** · [部署目录](workers/google-tile-proxy/) · [手动部署详解](workers/google-tile-proxy/README.md)",
        "",
        "已有 Worker 的用户可直接打开生成器。首次配置请准备自己的 Cloudflare 账户与域名，并确认有权使用对应图源。可用性、速度和费用取决于网络与账户方案。",
        "",
        "### 手动部署",
        "",
        "1. 在 [Workers 控制台](https://dash.cloudflare.com/) 创建 Worker，使用仓库的 [worker.js](workers/google-tile-proxy/worker.js)。保留路径白名单与访问校验。",
        "2. 在 Settings → Variables and Secrets 中添加 [Secret](https://developers.cloudflare.com/workers/configuration/secrets/) `ACCESS_KEY`，由自己设置随机值并保存部署。不要把密钥贴进聊天、仓库或截图。",
        "3. 在 Settings → Domains & Routes 添加[自定义域名](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/)，例如 `tiles.example.com`。等待 DNS 与 HTTPS 证书生效。",
        '4. 打开 `https://tiles.example.com/health`，将示例域名换成自己的域名。返回 `{"ok":true,"service":"ovital-google-tile-proxy"}` 表示服务已响应。还需检查实际瓦片是否能显示。',
        f"5. 在[生成器]({portal}#cf-worker)输入域名和密钥，生成 6 张专属二维码。WGS84 先扫 831 再扫 830，GCJ-02 先扫 841 再扫 840。832 和 842 可单独使用。二维码含个人配置，请勿公开分享。",
        "",
        "```mermaid",
        "flowchart LR",
        "    A[创建 Worker] --> B[配置密钥] --> C[绑定域名] --> D[健康检查] --> E[生成二维码并试载]",
        "```",
        "",
        "### AI 一键部署提示词",
        "",
        "使用代码块右上角的复制按钮，交给有权操作该账户的助手。复制文本不会自动执行部署。",
        "",
        "```text",
        f"请先检查 https://github.com/{repo_slug}/tree/{branch}/workers/google-tile-proxy 的 README.md、worker.js 和 wrangler.toml。",
        "向我说明计划，等我确认部署后再操作我的 Cloudflare Worker。保留路径白名单和访问校验。",
        "登录和设置 ACCESS_KEY 由我在控制台完成。不要索取或输出密钥。确认我的自定义域名后再绑定。",
        "验证 HTTPS 和 /health，说明如何生成 6 张专属二维码、按顺序导入并验证瓦片。不要上传二维码。",
        "```",
        "",
        "**排查**　域名打不开时检查 DNS 和证书。健康检查成功但瓦片被拒绝时，核对密钥和域名后重新生成。地图空白时，检查图源授权、覆盖区域、网络及缩放级别。",
        "",
        "命令行用户可在仓库根目录运行 `python -m ovital_sources build-proxy-qr --help`，查看本地生成与验证选项。",
        "",
        *picks(live_sources, quality or {}, portal, keyed_templates),
        *nasa_guide((quality or {}).get("nasa_latest")),
        "### 最新卫星影像", "",
        "管理页支持每日产品日、Esri 点位拍摄日期、历史分屏及 Sentinel-2 低云检索。"
        "详见[影像查询与奥维切片说明](SATELLITE.md)。", "",
        *quality_overview(quality or {}),
        '<a id="import"></a>',
        "",
        "## 📲 扫码导入",
        "",
        "- **电脑**　打开「自定义地图 → 自定义地图管理 → 扫描二维码」，选择保存的二维码图片。",
        "- **Android / iOS**　用奥维扫描另一台设备上的二维码。若当前版本支持相册识别，也可选取已保存的原图。",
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
        "## 📊 采集与测活统计", "",
        "[更新日志](#changes) · [质量记录](#quality) · [坐标与叠加](#coordinates)",
        "",
        f"更新于 **{format_beijing_time(meta['generated_at'])}** · [测活报告](dist/report.json) · [测速与配准](docs/quality.html)",
        "",
        "| 原始采集 | 去重及排除 | 去重保留 | 最终收录 | 未收录 |",
        "| ---: | ---: | ---: | ---: | ---: |",
        f"| {meta['collected_count']:,} | {meta['dedup_removed_count']:,} | {unique_count:,} | {live_count:,} | {meta['dead_count']:,} |",
        "",
        f"去重后保留 **{unique_count:,}** 条候选，最终收录 **{live_count:,}** 条，收录率 **{availability}**。部分图源可能延期检测或处于宽限期。",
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
        "按分类展开查看参数和瓦片地址。每组最多显示 20 条，点击分类末尾的链接可返回目录。",
        "",
        "> 表中「延迟」为 GitHub 海外节点（`ubuntu-latest`）测活耗时，不代表中国大陆访问速度。",
        "",
    ]

    # Group live sources by category for readability
    by_cat: dict[str, list[dict[str, Any]]] = {}
    for s in live_sources:
        by_cat.setdefault(s["category"], []).append(s)

    sections = [(key, label, by_cat[key]) for key, label, _ in CATEGORIES if by_cat.get(key)]
    lines += [" · ".join(f"[{label.split('（')[0].split(' / ')[0]}](#maps-{key})"
                       for key, label, _ in sections), ""]
    for key, label, items in sections:
        lines += [f'<a id="maps-{key}"></a>', "",
                  f"<details><summary><strong>{label}</strong> · {len(items)} 条</summary>", ""]
        for offset in range(0, len(items), 20):
            group = items[offset:offset+20]
            if len(items) > 20:
                lines += [f"<details><summary>第 {offset+1}–{offset+len(group)} 条 · "
                          f"{safe_name(group[0])} 等</summary>", ""]
            lines += ["| 编号与名称 | 坐标系与层级 | 格式与延迟 |", "| --- | --- | ---: |"]
            paths = []
            for item in group:
                mid = item["map_id"]
                latency = item["health"]["latency_ms"]
                lat = f"{latency:,} ms" if latency is not None else "—"
                url = item["ovital_url"].replace("|", "\\|")
                lines.append(f"| `{mid}`<br>{safe_name(item)} | {item['projection']}<br>"
                             f"Z{item['min_zoom']}–{item['max_zoom']} | {item['format'].upper()}<br>{lat} |")
                paths.append(f"| `{mid}` | `{url}` | `{item['serverpart'] or '-'}` |")
            lines.extend(["", "<details><summary>瓦片地址与主机编号</summary>", "",
                          "| 编号 | 奥维 URL 模板 | 主机编号 |", "| --- | --- | --- |",
                          *paths, "", "</details>", ""])
            if len(items) > 20:
                lines += ["</details>", ""]
        lines += ["[↑ 返回分类目录](#sources)", "", "</details>", ""]

    lines += [
        '<a id="mapbox"></a>',
        "",
        "### Mapbox · 自备 Token",
        "",
        f"[打开 Mapbox 工具]({portal}#mapbox) · [申请公开令牌](https://account.mapbox.com/access-tokens/) · [计费](https://www.mapbox.com/pricing/) · [署名要求](https://docs.mapbox.com/help/dive-deeper/attribution/)",
        "",
        "8 款经典样式及原生卫星 1×、2× 单独提供，不计入主订阅。2× 输出 512 像素瓦片，仅提供文件导入，不代表拍摄分辨率提高。",
        "",
        "使用专用的 `pk.` 公开令牌。单点检测和多城抽测从当前设备发起，分屏浏览会继续请求瓦片，均可能计费。导出文件和二维码含令牌，请勿公开分享。",
        "",
        "<details><summary>🔑 需要个人 API Key 的图源与申请入口</summary>",
        "",
        "出于合规与稳定性考虑，以下需要个人申请 `tk` / `apikey` 的图源不硬编码失效公共 Key，请前往官方控制台申请后替换模板中的占位符：",
        "",
        "| 图源名称 | 官方申请入口 | 坐标系 | 奥维 URL 模板 | 主机编号 |",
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
        "## ✨ 项目特色", "",
        "<details><summary>查看采集与发布流程</summary>",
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
        "</details>", "",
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
        "<details><summary>本地运行、自动更新与二次开发</summary>",
        "",
        "[查看采集配置与统计说明](DISCOVERY.md)",
        "",
        "在线构建使用 Pillow 解码抽检瓦片。离线构建及订阅导出可使用 Python 标准库。项目内置原生 `.ovmap` 二进制编解码器、多源采集器、语义去重器与高并发瓦片测活引擎。",
        "",
        "```bash",
        "# 1. 全网自动发现最新图源 + 去重 + 真实瓦片测活 + 生成全部订阅产物",
        'python -m pip install "Pillow>=11.3"',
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
        "发现失效图源、坐标标注错误或希望补充公开图源时，请在本仓库提交 Issue，并附上图源名称、URL 模板和复现说明。地图服务商如需下架或更正收录条目，请提交 takedown Issue，并写明权利依据、涉及 URL 与联系方式。[查看本地构建与测试步骤](#advanced)。",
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
        "[↑ 返回顶部](#top) · [快速开始](#quick-start) · [下载与订阅](#download) · [测活统计](#status) · [项目特色](#features)",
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
    intake: dict | None = None,
    health_ledger: dict[str, dict[str, Any]] | None = None,
    performance=None,
) -> dict[str, Any]:
    """Write all dist/ subscription artifacts, docs/index.html portal, changelog, and README.md."""
    dist_dir = root_dir / "dist"
    ovmap_dir = dist_dir / "ovmap"
    by_cat_dir = ovmap_dir / "by-category"
    docs_dir = root_dir / "docs"
    by_cat_dir.mkdir(parents=True, exist_ok=True)
    docs_dir.mkdir(parents=True, exist_ok=True)
    from .i18n import write_packs
    write_packs(docs_dir)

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
        from .satellite import annotation
        stamp = annotation(s)
        if stamp:
            d["imagery"] = stamp
        ov_id = s.overlay_id_2 or s.overlay_id_1
        d["overlay_name"] = by_id[ov_id].name if ov_id > 0 and ov_id in by_id else ""
        avail = historical_availability(ledger.get(redact_url_secrets(canonical_key(s))))
        if ledger.get(redact_url_secrets(canonical_key(s)), {}).get("grace"):
            d["health"]["grace"] = True
        if avail:
            d.setdefault("health", {})["historical_availability"] = avail
        serialized_sources.append(d)

    from .quality import generate
    quality_report = generate(root_dir, live_sources, serialized_sources, render_page=False, intake=intake)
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

    # 5. Refresh shared QR assets before embedding them in the portal and README.
    qr_images = gallery_files(root_dir, subscription)
    from .performance import record
    if performance:
        record(dist_dir / "performance.json", *performance, intake, changelog, dedup_removed_count)
    page = build_portal_html(subscription, keyed_templates, repo_slug=repo_slug, branch=branch,
                             report=quality_report, folder=dist_dir, root=root_dir)
    for output in (docs_dir/"index.html", docs_dir/"quality.html", dist_dir/"quality.html"):
        if not output.exists() or output.read_bytes() != page.encode("utf8"):
            output.write_text(page, encoding="utf-8")
    write_charts(root_dir, subscription)
    (root_dir / "README.md").write_text(
        build_readme(subscription, keyed_templates, origin_stats, repo_slug=repo_slug, branch=branch,
                     changelog=changelog, quality=quality_report,
                     qr_images=qr_images),
        encoding="utf-8",
    )

    return subscription
