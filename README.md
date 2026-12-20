# 🗺️ 奥维互动地图最新图源订阅源（国内直连极速 + 国外源双线路）

![Live Sources](https://img.shields.io/badge/Live%20Sources-236-brightgreen?style=flat-square) ![Updated](https://img.shields.io/badge/Updated-2026-12-20-blue?style=flat-square) ![Native QR](https://img.shields.io/badge/Import-ovobj%3Ft%3D37%20QR%20%7C%20JSON%20%7C%20QGIS-orange?style=flat-square) ![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square) [![CI Tests](https://github.com/QingYan1012/ovital-map-sources/actions/workflows/ci.yml/badge.svg)](https://github.com/QingYan1012/ovital-map-sources/actions/workflows/ci.yml) ![GitHub stars](https://img.shields.io/github/stars/QingYan1012/ovital-map-sources?style=flat-square)

全网自动历寻已公开的奥维互动地图（OvitalMap）与标准 XYZ/WMTS/QuadKey 瓦片图源，经过**语义去重**与**真实瓦片图像魔数测活**，按 **🇨🇳 国内直连极速源（免代理秒开）** 与 **🌍 国外原生高清源（需代理/海外）** 分线路发布官方原生 `ovobj?t=37` 二维码、JSON 订阅源与 QGIS 配置，并通过 GitHub Actions 每日两次（北京时间 09:17 / 21:43）自动测活更新。

**导航：** [下载与订阅](#download) · [项目特色](#features) · [快速开始](#quick-start) · [导入教程](#import) · [图源清单](#sources) · [测活统计](#status) · [常见问题](#faq) · [免责声明](#disclaimer)

---

<a id="download"></a>

## 📡 一键订阅链接（分国内 / 国外线路）

| 订阅 / 资源类型 | jsDelivr 国内加速 | GitHub Raw 直连 | 说明 |
| :--- | :--- | :--- | :--- |
| **🇨🇳 国内直连极速 JSON 订阅** | `https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription-china.json` | `https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-china.json` | 仅含国内免代理可直连的高德/腾讯/天地图/Esri/Bing 等图源 |
| **🌍 国外高清源 JSON 订阅** | `https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription-overseas.json` | `https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-overseas.json` | 仅含 Google/OSM/OpenTopo/SwissTopo/GSI 等海外源（需代理或海外网络） |
| **📦 全量合集 JSON 订阅** | `https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription.json` | `https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json` | 含全部 **236** 个存活图源与 `ovobj_qr` 协议串 |
| **🛰️ 卫星+路网叠加专属 JSON** | `https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/google-road-overlay.json` | `https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/google-road-overlay.json` | 含国内直连（800–804）与国外谷歌（810–822）双线路故障自愈状态 |
| **QGIS XYZ 图源配置** | [下载 `qgis-xyz-tiles.xml`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/qgis-xyz-tiles.xml) | [GitHub Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml) | 可在 QGIS `XYZ Tiles -> Load Connections` 直接导入 |

### 📦 按分类下载原生 `.ovmap` 包

| 分类包 | 图源数量 | jsDelivr CDN 下载 | GitHub Raw 下载 |
| :--- | :---: | :--- | :--- |
| **谷歌卫星+路网叠加双组合（无偏移+高德对齐）** | 11 | [`google-road-overlay.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/google-road-overlay.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/google-road-overlay.ovmap) |
| **全量测活可用合集** | 236 | [`all-live.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/all-live.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/all-live.ovmap) |
| **精选核心高频图源** | 68 | [`curated-top.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/curated-top.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/curated-top.ovmap) |
| **国内主流（高德 / 腾讯 / 百度）** | 10 | [`01-china-mainstream.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/01-china-mainstream.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/01-china-mainstream.ovmap) |
| **高清卫星与遥感影像** | 47 | [`02-satellite-imagery.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/02-satellite-imagery.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/02-satellite-imagery.ovmap) |
| **户外地形 / 等高线 / 徒步骑行** | 23 | [`03-outdoor-topo.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/03-outdoor-topo.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/03-outdoor-topo.ovmap) |
| **全球矢量底图 / 暗黑极简** | 46 | [`04-vector-street.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/04-vector-street.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/04-vector-street.ovmap) |
| **透明叠加图层（路网 / 铁路 / 海图 / 境界）** | 38 | [`05-overlays-thematic.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/05-overlays-thematic.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/05-overlays-thematic.ovmap) |
| **港澳台与亚太 / 欧美官方测绘** | 31 | [`06-asia-pacific-official.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/06-asia-pacific-official.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/06-asia-pacific-official.ovmap) |
| **历史影像图源** | 49 | [`08-historical-imagery.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/08-historical-imagery.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/08-historical-imagery.ovmap) |
| **多重影像互备与对比合集（含对齐路网）** | 33 | [`multi-imagery.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/multi-imagery.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/multi-imagery.ovmap) |

---

<a id="features"></a>

## ✨ 项目特色

- **236 个已测活图源**：只发布最近一次真实瓦片测活通过的公开图源，并按国内直连 / 国外线路分开订阅。
- **坐标系已标注**：国内高德、腾讯和已核验的 Google 中国路网使用 GCJ-02，其余全球图源保持 WGS84，减少偏移。
- **分类下载**：卫星、地形、矢量、叠加、官方测绘和历史影像都有独立 `.ovmap` 包。
- **原生扫码导入**：提供奥维官方 `ovobj?t=37` 二维码，电脑端和手机端都可以直接导入。
- **自动更新**：GitHub Actions 每日两次重新发现、去重、测活并刷新本 README。

<a id="quick-start"></a>

## 🚀 快速开始

1. 先看上方 [下载与订阅](#download)，按国内直连或国外线路复制 JSON 订阅，或下载对应 `.ovmap` 包。
2. 更推荐用下方 [导入教程](#import) 里的官方二维码：电脑端扫码，或手机端用奥维「扫一扫」。
3. 需要逐个挑选时，打开 [在线门户](https://qingyan1012.github.io/ovital-map-sources/) 查看图源并扫码。
4. 导入后如发现国内底图偏移，优先选择标注为 **GCJ-02** 的图源；全球无偏移图源选择 **WGS84**。

---

<a id="import"></a>

## 🚀 导入使用教程（100% 原生可用）

### 1. 官方二维码扫码导入（PC 端 & 手机端通用，最推荐！）
- **为什么优先用二维码？** 奥维新版客户端对 `.ovmap` 二进制文件末尾校验了官方闭源的 16 字节签名（第三方未签名 `.ovmap` 会提示“无效的文件”）；而奥维官方 **`ovobj?t=37` 二维码协议**无需签名，**电脑端与手机端 100% 原生直接识别导入**，且自动携带投影、HTTPS、多服务器轮询及叠加层绑定！
- **💻 电脑端操作**：打开奥维电脑端 → 顶部菜单 **「自定义地图」→「自定义地图管理」→ 左下角「扫描二维码」** → 选择本仓库 `dist/qr/google-road-overlay/*.png` 图片（或在 [在线门户](https://qingyan1012.github.io/ovital-map-sources/) 点击任意图源的 **「📱 扫码」** 按钮直接截屏/扫码导入）。
- **📱 手机端操作**：打开奥维 App → 右上角 **「扫一扫」** 扫描屏幕或相册中的二维码图片即可秒速添加。

### 🇨🇳 国内直连极速组二维码（免代理秒开，HTTP 低延迟优化）

> 建议先扫叠加层（`801` / `803`），再扫对应底图（`800` / `802` / `804`）。

| `[801]` 高德透明路网（GCJ-02 叠加） | `[800]` 高德卫星+路网（GCJ-02 · ~266ms） | `[803]` 天地图注记（WGS84 叠加·不可用时回退 Esri 境界地名） | `[802]` Esri卫星+注记（WGS84 无偏移） | `[804]` Bing卫星+注记（WGS84 无偏移） |
| :---: | :---: | :---: | :---: | :---: |
| ![801](dist/qr/google-road-overlay/801.png) | ![800](dist/qr/google-road-overlay/800.png) | ![803](dist/qr/google-road-overlay/803.png) | ![802](dist/qr/google-road-overlay/802.png) | ![804](dist/qr/google-road-overlay/804.png) |

### 🌍 国外原生谷歌组二维码（需开启 TUN 透明代理 / 奥维代理设置 / 海外网络）

> 建议先扫叠加层（`811` / `821`），再扫对应卫星底图（`810` / `820`）。如在奥维电脑端直连谷歌加载慢，请开启代理软件的 **TUN 模式** 或在奥维菜单「系统 → 代理设置」填入本机代理地址与端口。

| `[811]` 谷歌透明路网（WGS84 叠加） | `[810]` 谷歌卫星+谷歌路网（WGS84 无偏移） | `[812]` 谷歌混合（WGS84 单层备用） |
| :---: | :---: | :---: |
| ![811](dist/qr/google-road-overlay/811.png) | ![810](dist/qr/google-road-overlay/810.png) | ![812](dist/qr/google-road-overlay/812.png) |

| `[821]` 高德透明路网（GCJ-02 极速叠加） | `[820]` 谷歌卫星+高德路网（GCJ-02 对齐） | `[822]` 谷歌混合（GCJ-02 单层备用） |
| :---: | :---: | :---: |
| ![821](dist/qr/google-road-overlay/821.png) | ![820](dist/qr/google-road-overlay/820.png) | ![822](dist/qr/google-road-overlay/822.png) |

### ⚡ 自建免费 Cloudflare Workers 国内免代理直连谷歌（手机/电脑通用）
- 仓库内置开箱即用的 [`workers/google-tile-proxy/`](workers/google-tile-proxy/README.md)（严格瓦片路径白名单、支持 `ACCESS_KEY` 密钥防盗刷、7 天 Cloudflare 边缘缓存）。
- 部署并绑定自定义域名后，在命令行执行一行即可生成全套 6 张专属国内直连谷歌+路网叠加二维码（也可直接在[在线门户](https://qingyan1012.github.io/ovital-map-sources/#cf-worker)填域名秒出二维码）：
```bash
python -m ovital_sources build-proxy-qr --host tiles.yourdomain.com --key YOUR_ACCESS_KEY --verify
```

- **支持 AI Agent 一键部署**：复制下面的提示词，发给 Cursor、ChatGPT、Gemini、Claude 等 AI Agent，由它按本仓库的 `workers/google-tile-proxy` 完成部署，并写入自定义域名和 `ACCESS_KEY`。Cloudflare 登录、你自己的域名和密钥需要你提供；不要让 Agent 把密钥写进公开仓库。

**一键部署提示词（整段复制）：**

```text
请帮我一键把这个仓库里的自建免费 Cloudflare Workers 谷歌图源反代装入并写入配置，实现国内免代理直连谷歌。

仓库：https://github.com/QingYan1012/ovital-map-sources
请先阅读并严格按仓库现有说明操作，不要改成开放代理：
- workers/google-tile-proxy/README.md
- workers/google-tile-proxy/worker.js
- workers/google-tile-proxy/wrangler.toml

1. 使用 workers/google-tile-proxy 里的现有代码，部署到我自己的 Cloudflare 免费账号。需要登录 Cloudflare 时停下来，让我自己完成登录。
2. 不要把 *.workers.dev 当作国内访问地址，这个默认子域名在中国大陆被阻断。请绑定我自己的、已托管在 Cloudflare 的自定义域名。如果我还没提供域名，先问我。
3. 在该 Worker 中设置 Secret：ACCESS_KEY。密钥由我提供；如果我还没提供，先问我。不要把密钥写进仓库、提交记录、README 或任何公开页面。
4. 部署完成后访问 https://我的自定义域名/health 。成功时应返回 {"ok":true,"service":"ovital-google-tile-proxy"}。
5. 然后生成 6 张奥维专属二维码，下面两种方式任选一种：
   - 打开 https://qingyan1012.github.io/ovital-map-sources/#cf-worker ，填入自定义域名和 ACCESS_KEY 后生成；
   - 或在仓库根目录执行：python -m ovital_sources build-proxy-qr --host 我的自定义域名 --key 我的ACCESS_KEY --verify
6. 最后告诉我：是否部署成功、自定义域名、健康检查结果、6 张二维码在哪里，以及在奥维里应先扫叠加层再扫对应底图。不要在回复里重复完整密钥。
```

### 2. 自动化订阅（脚本 / 第三方客户端）
直接拉取 JSON 订阅源即可获取全部存活图源的结构化参数及 `ovobj_qr` 官方扫码协议串：
```bash
curl -sL https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription.json | jq '.meta'
```

---

<a id="status"></a>

## 📊 最新采集与测活统计

- **更新时间**：`2026-12-20 09:16 (北京时间)`（UTC `2026-12-20T01:16:20Z`）
- **原始采集总数**：`916`（来源分布：`curated_2026`: 68，`discover:esri-wayback-latest`: 15，`discover:github-search`: 109，`discover:leaflet-extras-providers`: 18，`discover:nextgis-quickmapservices`: 34，`discover:opengeos-leafmap-basemaps`: 4，`discover:osm-wiki-raster-tiles`: 52，`discover:osmlab-editor-layer-index`: 80，`discover:qgis-china-xyz-gist`: 1，`github:geopandas/xyzservices`: 29，`github:htoooth/Leaflet.ChineseTmsProviders`: 13，`github:soneverdance/ovital`: 269，`previous_live_pool`: 224）
- **语义去重剔除**：`421`（自动合并 HTTP/HTTPS、多子域与等价参数重复项）
- **待测活去重总数**：`495`
- **真实瓦片测活通过**：**`236`**（已校验真实 PNG/JPG/WebP/GIF 魔数头，拒绝 200 HTML/JSON 错误页）
- **本轮测活可用率**：`47.7%`（`236` / `495` 个去重候选）
- **失效/不可达已剔除**：`259`（完整诊断详见 [`dist/report.json`](dist/report.json)）

---

<a id="sources"></a>

## ✅ 已测活可用图源清单

> 表中「延迟」为 GitHub 海外节点（`ubuntu-latest`）测活耗时，不代表中国大陆访问速度。

### 国内主流（高德 / 腾讯 / 百度）（9）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `200` | 高德卫星影像图 | GCJ-02 (火星墨卡托) | Z1-18 | JPG | 750ms | `http://webst0{$serverpart}.is.autonavi.com/appmaptile?style=6&x={$x}&y={$y}&z={$z}` | `1-4` |
| `201` | 高德矢量电子地图 | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 350ms | `http://webrd0{$serverpart}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={$x}&y={$y}&z={$z}` | `1-4` |
| `202` | 高德标准电子地图（wprd） | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 850ms | `http://wprd0{$serverpart}.is.autonavi.com/appmaptile?x={$x}&y={$y}&z={$z}&lang=zh_cn&size=1&scl=1&style=7` | `1-4` |
| `203` | 腾讯卫星影像图 | GCJ-02 (火星墨卡托) | Z1-18 | JPG | 500ms | `https://p{$serverpart}.map.gtimg.com/sateTiles/{$z}/{$x/16}/{$y!/16}/{$x}_{$y!}.jpg` | `0-3` |
| `204` | 腾讯标准电子地图 | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 300ms | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=0` | `0-3` |
| `205` | 腾讯暗黑电子地图 | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 300ms | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&styleid=4&scene=0` | `0-3` |
| `209` | 腾讯地图 | GCJ-02 (火星墨卡托) | Z1-18 | JPG | 300ms | `http://rt{$serverpart}.map.gtimg.com/realtimerender?z={$z}&x={$x}&y={$y!}&type=vector&style=0` | `0-3` |
| `531` | 高德地图大字体（老版） | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 750ms | `http://webst0{$serverpart}.is.autonavi.com/appmaptile?style=7&x={$x}&y={$y}&z={$z}` | `1-4` |
| `207` | 高德标准地图（Normal） | GCJ-02 (火星墨卡托) | Z1-19 | PNG | 350ms | `http://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=7&x={$x}&y={$y}&z={$z}` | `-` |

### 高清卫星与遥感影像（44）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `210` | Google 卫星影像（无偏移 WGS84） | WGS84 (WebMercator) | Z1-21 | JPG | 200ms | `https://mt{$serverpart}.google.com/vt/lyrs=s&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `211` | Google 卫星混合图（中文标注） | WGS84 (WebMercator) | Z1-21 | JPG | 700ms | `https://mt{$serverpart}.google.com/vt/lyrs=y&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `212` | Google 卫星影像（火星坐标 GCJ-02） | GCJ-02 (火星墨卡托) | Z1-21 | JPG | 600ms | `https://mt{$serverpart}.google.com/vt/lyrs=s&hl=zh-CN&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `213` | Google Earth 超清卫星（khms 自动追踪最新版） | WGS84 (WebMercator) | Z1-21 | JPG | 50ms | `https://khms{$serverpart}.google.com/kh/v=1018&x={$x}&y={$y}&z={$z}` | `0-3` |
| `214` | Google 卫星混合图（火星坐标 GCJ-02） | GCJ-02 (火星墨卡托) | Z1-21 | JPG | 150ms | `https://mt{$serverpart}.google.com/vt/lyrs=y&hl=zh-CN&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `215` | Esri ArcGIS 全球高清卫星影像 | WGS84 (WebMercator) | Z1-19 | JPG | 100ms | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `216` | Esri ArcGIS Clarity 超清卫星影像 | WGS84 (WebMercator) | Z1-19 | JPG | 250ms | `https://clarity.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `217` | Bing 必应高清卫星影像（自动追踪最新版） | WGS84 (WebMercator) | Z1-19 | JPG | 50ms | `https://ecn.t{$serverpart}.tiles.virtualearth.net/tiles/a{$x}{$y}{$z}{4}.jpeg?g=15674` | `0-3` |
| `218` | Bing 必应卫星混合图（中文标注·自动追踪最新版） | WGS84 (WebMercator) | Z1-19 | JPG | 50ms | `https://ecn.t{$serverpart}.tiles.virtualearth.net/tiles/h{$x}{$y}{$z}{4}.jpeg?g=15674&mkt=zh-CN` | `0-3` |
| `219` | Bing 必应最新动态卫星影像（免版本号永不过期） | WGS84 (WebMercator) | Z1-19 | JPG | 50ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=A&n=z` | `0-3` |
| `220` | Bing 必应最新动态卫星混合路网（中文） | WGS84 (WebMercator) | Z1-19 | JPG | 100ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=A,G,L&n=z` | `0-3` |
| `221` | EOX Sentinel-2 无云卫星影像 (2025) | WGS84 (WebMercator) | Z1-15 | JPG | 450ms | `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/GoogleMapsCompatible/{$z}/{$y}/{$x}.jpg` | `-` |
| `222` | USGS 美国国家高清卫星影像 | WGS84 (WebMercator) | Z1-16 | JPG | 50ms | `https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `532` | Esri Wayback 最新卫星影像 (2026-12-17) | WGS84 (WebMercator) | Z1-19 | PNG | 400ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/{$z}/{$y}/{$x}` | `-` |
| `227` | Esri Wayback 最新卫星影像 (2026-11-18) | WGS84 (WebMercator) | Z1-19 | PNG | 400ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/3692/{$z}/{$y}/{$x}` | `-` |
| `226` | Esri Wayback 最新卫星影像 (2026-10-29) | WGS84 (WebMercator) | Z1-19 | PNG | 350ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/43291/{$z}/{$y}/{$x}` | `-` |
| `224` | [AT] Vienna: Orthofoto (aerial image) | WGS84 (WebMercator) | Z10-21 | JPG | 600ms | `https://mapsneu.wien.gv.at/wmts/lb/farbe/google3857/{$z}/{$y}/{$x}.jpeg` | `-` |
| `235` | [CH] Kanton Aargau 20cm (AGIS 2025) | WGS84 (WebMercator) | Z4-20 | PNG | 450ms | `https://mapproxy.osm.ch/tiles/AGIS2025/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `253` | [DE] Berlin/Geoportal DOP20RGB (2025) | WGS84 (WebMercator) | Z1-20 | PNG | 550ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2025-dop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `254` | [DE] Berlin/Geoportal DOP20RGB (2025) Sommer | WGS84 (WebMercator) | Z1-20 | PNG | 600ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2025-truedop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `255` | [DE] Berlin/Geoportal DOP20RGB (2026) | WGS84 (WebMercator) | Z1-20 | PNG | 550ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2026-dop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `467` | Arcgis_World_Imagery_Firefly | WGS84 (WebMercator) | Z1-12 | JPG | 300ms | `http://fly.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Firefly/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `257` | Bing Maps Satellite Imagery | WGS84 (WebMercator) | Z0-19 | JPG | 100ms | `https://t0.tiles.virtualearth.net/tiles/a{$x}{$y}{$z}{4}.jpeg?g=15674&mkt=en-us&n=z` | `-` |
| `258` | Bing卫星中文地名混合图（路网偏） | WGS84 (WebMercator) | Z1-18 | JPG | 50ms | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=A,L&og=1429` | `-` |
| `259` | BING卫星图 | WGS84 (WebMercator) | Z1-18 | JPG | 50ms | `http://ecn.dynamic.t{$serverpart}.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=en-us&it=A&shading=hill&n=z&cb=1` | `0-2` |
| `260` | Bing卫星英文地名混合图（地名偏） | WGS84 (WebMercator) | Z1-18 | JPG | 50ms | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?it=A,L&og=1446&mkt=zh` | `-` |
| `261` | BING卫星路网英文地名混合图（路网偏） | WGS84 (WebMercator) | Z1-18 | JPG | 0ms | `http://ecn.dynamic.t{$serverpart}.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=en-us&it=A,G,L&og=1419&n=z` | `0-2` |
| `225` | Esri Wayback 最新卫星影像 (2026-09-24) | WGS84 (WebMercator) | Z1-19 | PNG | 400ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/63116/{$z}/{$y}/{$x}` | `-` |
| `262` | Esri.AntarcticImagery | WGS84 (WebMercator) | Z1-24 | PNG | 100ms | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Antarctic_Imagery/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `263` | Esri.ArcticImagery | WGS84 (WebMercator) | Z1-24 | PNG | 150ms | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Arctic_Imagery/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `264` | Google Satellite | WGS84 (WebMercator) | Z0-20 | JPG | 650ms | `https://mt1.google.com/vt/lyrs=s&x={$x}&y={$y}&z={$z}` | `-` |
| `265` | Google Satellite Hybrid | WGS84 (WebMercator) | Z0-19 | JPG | 700ms | `https://mt1.google.com/vt/lyrs=y&x={$x}&y={$y}&z={$z}` | `-` |
| `266` | Google_TMS_11 | GCJ-02 (火星墨卡托) | Z1-18 | JPG | 100ms | `https://www.google.cn/maps/vt?lyrs=s@189&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `267` | Google_TMS_12 | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 100ms | `https://www.google.cn/maps/vt?lyrs=y@189&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `268` | NASAGIBS.BlueMarble | WGS84 (WebMercator) | Z1-8 | JPG | 150ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/GoogleMapsCompatible_Level8/{$z}/{$y}/{$x}.jpeg` | `-` |
| `269` | NASAGIBS.MEaSUREsIceVelocity3031 | WGS84 (WebMercator) | Z1-4 | PNG | 100ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3031/best/MEaSUREs_Ice_Velocity_Antarctica/default/500m/{$z}/{$y}/{$x}` | `-` |
| `270` | NASAGIBS.MEaSUREsIceVelocity3413 | WGS84 (WebMercator) | Z1-4 | PNG | 200ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3413/best/MEaSUREs_Ice_Velocity_Greenland/default/500m/{$z}/{$y}/{$x}` | `-` |
| `271` | NASAGIBS.ModisAquaBands721CR | WGS84 (WebMercator) | Z1-9 | JPG | 250ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/MODIS_Aqua_CorrectedReflectance_Bands721/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpg` | `-` |
| `272` | NASAGIBS.ModisAquaTrueColorCR | WGS84 (WebMercator) | Z1-9 | JPG | 200ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/MODIS_Aqua_CorrectedReflectance_TrueColor/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpg` | `-` |
| `273` | NASAGIBS.ModisTerraBands721CR | WGS84 (WebMercator) | Z1-9 | JPG | 100ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/MODIS_Terra_CorrectedReflectance_Bands721/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpg` | `-` |
| `274` | NASAGIBS.ViirsTrueColorCR | WGS84 (WebMercator) | Z1-9 | JPG | 300ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_SNPP_CorrectedReflectance_TrueColor/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpg` | `-` |
| `533` | NIMBO – Free Satellite Basemap | WGS84 (WebMercator) | Z0-19 | PNG | 450ms | `https://prod-data.nimbo.earth/mapcache-free/tms/1.0.0/latest@kermap/{$z}/{$x}/{$y!}.png` | `-` |
| `275` | service.pdok.nl / EPSG:3857 | WGS84 (WebMercator) | Z1-18 | JPG | 300ms | `https://service.pdok.nl/hwh/luchtfotorgb/wmts/v1_0/Actueel_ortho25/EPSG:3857/{$z}/{$x}/{$y}.jpeg` | `-` |
| `276` | 智图北京街区专题图 | GCJ-02 (火星墨卡托) | Z1-15 | PNG | 750ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/Beijing_Block/MapServer/tile/{$z}/{$y}/{$x}` | `-` |

### 户外地形 / 等高线 / 徒步骑行（22）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `277` | 腾讯地形晕渲地图 | GCJ-02 (火星墨卡托) | Z1-14 | JPG | 400ms | `https://p{$serverpart}.map.gtimg.com/demTiles/{$z}/{$x/16}/{$y!/16}/{$x}_{$y!}.jpg` | `0-3` |
| `278` | Google 地形等高线图（中文） | WGS84 (WebMercator) | Z1-16 | JPG | 600ms | `https://mt{$serverpart}.google.com/vt/lyrs=p&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `279` | OpenTopoMap 户外等高线地形图 | WGS84 (WebMercator) | Z1-17 | PNG | 400ms | `https://{$serverpart}.tile.opentopomap.org/{$z}/{$x}/{$y}.png` | `a-c` |
| `280` | CyclOSM 户外骑行与等高线图 | WGS84 (WebMercator) | Z1-20 | PNG | 700ms | `https://{$serverpart}.tile-cyclosm.openstreetmap.fr/cyclosm/{$z}/{$x}/{$y}.png` | `a-c` |
| `281` | Esri World Topo 全球地形图 | WGS84 (WebMercator) | Z1-19 | JPG | 100ms | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `282` | Esri NatGeo 国家地理经典地图 | WGS84 (WebMercator) | Z1-16 | JPG | 100ms | `https://server.arcgisonline.com/ArcGIS/rest/services/NatGeo_World_Map/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `283` | Esri 全球山体阴影（Hillshade） | WGS84 (WebMercator) | Z1-16 | JPG | 50ms | `https://server.arcgisonline.com/ArcGIS/rest/services/Elevation/World_Hillshade/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `284` | USGS 美国国家地形等高线图 | WGS84 (WebMercator) | Z1-16 | JPG | 0ms | `https://basemap.nationalmap.gov/arcgis/rest/services/USGSTopo/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `285` | [CH] Kanton Aargau 50cm DTM/Hillshade | WGS84 (WebMercator) | Z2-19 | PNG | 350ms | `https://mapproxy.osm.ch/tiles/AGIS2014HILLSHADE/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `286` | api.thunderforest.com / cycle | WGS84 (WebMercator) | Z1-18 | PNG | 550ms | `https://api.thunderforest.com/cycle/{$z}/{$x}/{$y}.png` | `-` |
| `287` | api.thunderforest.com / outdoors | WGS84 (WebMercator) | Z1-18 | PNG | 550ms | `https://api.thunderforest.com/outdoors/{$z}/{$x}/{$y}.png` | `-` |
| `490` | Arcgis_World_Physical_Map | WGS84 (WebMercator) | Z1-8 | JPG | 100ms | `http://services.arcgisonline.com/arcgis/rest/services/World_Physical_Map/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `491` | Arcgis_World_Shaded_Relief | WGS84 (WebMercator) | Z1-8 | JPG | 100ms | `http://services.arcgisonline.com/arcgis/rest/services/World_Shaded_Relief/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `492` | Arcgis_World_Terrain_Base | WGS84 (WebMercator) | Z1-13 | JPG | 100ms | `http://services.arcgisonline.com/arcgis/rest/services/World_Terrain_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `288` | Argenmap (topográfico) | WGS84 (WebMercator) | Z0-19 | PNG | 1250ms | `https://wms.ign.gob.ar/geoserver/gwc/service/tms/1.0.0/mapabase_topo@EPSG%3A3857@png/{$z}/{$x}/{$y!}.png` | `-` |
| `289` | Australia - Tasmania LIST Topographic | WGS84 (WebMercator) | Z0-19 | PNG | 1800ms | `https://services.thelist.tas.gov.au/arcgis/rest/services/Basemaps/Topographic/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `290` | Bing地形图 | GCJ-02 (火星墨卡托) | Z1-18 | JPG | 0ms | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,LC,BX,RL&shading=t&n=z&og=1526&cstl=vb&o=webp` | `-` |
| `291` | ESRI National Geographic USA Topo Maps | WGS84 (WebMercator) | Z0-19 | PNG | 100ms | `https://services.arcgisonline.com/arcgis/rest/services/USA_Topo_Maps/MapServer/tile/{$z}/{$y}/{$x}.png` | `-` |
| `292` | FREEMAP SK | WGS84 (WebMercator) | Z0-19 | PNG | 650ms | `https://outdoor.tiles.freemap.sk/{$z}/{$x}/{$y}@2x` | `-` |
| `293` | NASAGIBS.ASTER_GDEM_Greyscale_Shaded_Relief | WGS84 (WebMercator) | Z1-12 | JPG | 550ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/ASTER_GDEM_Greyscale_Shaded_Relief/default/GoogleMapsCompatible_Level12/{$z}/{$y}/{$x}.jpg` | `-` |
| `294` | UN.ClearMap | WGS84 (WebMercator) | Z1-18 | PNG | 1400ms | `https://geoservices.un.org/arcgis/rest/services/ClearMap_WebTopo/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `295` | 智图山体阴影专题图 | WGS84 (WebMercator) | Z1-10 | PNG | 500ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/hillshade/MapServer/tile/{$z}/{$y}/{$x}` | `-` |

### 全球矢量底图 / 暗黑极简（45）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `297` | Google 电子路网地图（中文） | GCJ-02 (火星墨卡托) | Z1-21 | PNG | 600ms | `https://mt{$serverpart}.google.com/vt/lyrs=m&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `298` | Google 经典路网街道图（中文 lyrs=r） | WGS84 (WebMercator) | Z1-21 | PNG | 150ms | `https://mt{$serverpart}.google.com/vt/lyrs=r&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `299` | Bing 必应最新动态中文路网地形（国内直连） | WGS84 (WebMercator) | Z1-19 | JPG | 150ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,L&shading=hill&n=z` | `0-3` |
| `300` | Bing 必应最新暗黑中文路网图（国内直连） | WGS84 (WebMercator) | Z1-19 | PNG | 50ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,L&cstl=vbd&n=z` | `0-3` |
| `301` | Bing 必应最新浅灰极简路网图 | WGS84 (WebMercator) | Z1-19 | PNG | 50ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,L&cstl=vb&n=z` | `0-3` |
| `302` | Bing 必应矢量街道图（中文·自动追踪最新版） | WGS84 (WebMercator) | Z1-19 | PNG | 50ms | `https://ecn.t{$serverpart}.tiles.virtualearth.net/tiles/r{$x}{$y}{$z}{4}.jpeg?g=15674&mkt=zh-CN` | `0-3` |
| `303` | OpenStreetMap 标准矢量图 | WGS84 (WebMercator) | Z1-19 | PNG | 0ms | `https://tile.openstreetmap.org/{$z}/{$x}/{$y}.png` | `-` |
| `304` | OSM Humanitarian 人道主义高清图 | WGS84 (WebMercator) | Z1-19 | PNG | 400ms | `https://{$serverpart}.tile.openstreetmap.fr/hot/{$z}/{$x}/{$y}.png` | `a-c` |
| `305` | CartoDB Voyager 现代彩色底图 | WGS84 (WebMercator) | Z1-20 | PNG | 0ms | `https://{$serverpart}.basemaps.cartocdn.com/rastertiles/voyager/{$z}/{$x}/{$y}.png` | `a-d` |
| `306` | CartoDB Positron 极简浅灰底图 | WGS84 (WebMercator) | Z1-20 | PNG | 0ms | `https://{$serverpart}.basemaps.cartocdn.com/light_all/{$z}/{$x}/{$y}.png` | `a-d` |
| `307` | CartoDB Dark Matter 极简暗黑底图 | WGS84 (WebMercator) | Z1-20 | PNG | 0ms | `https://{$serverpart}.basemaps.cartocdn.com/dark_all/{$z}/{$x}/{$y}.png` | `a-d` |
| `308` | [AT] Vienna: Mehrzweckkarte (general purpose) | WGS84 (WebMercator) | Z10-19 | JPG | 500ms | `https://mapsneu.wien.gv.at/wmts/fmzk/pastell/google3857/{$z}/{$y}/{$x}.jpeg` | `-` |
| `309` | [CH] Stadt Zürich Übersichtsplan | WGS84 (WebMercator) | Z3-21 | PNG | 300ms | `https://mapproxy.osm.ch/tiles/zh_uebersichtsplan/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `310` | [DE] Berlin/Geoportal ALKIS | WGS84 (WebMercator) | Z1-21 | PNG | 600ms | `https://mapproxy.codefor.de/tiles/1.0.0/alkis_30/mercator/{$z}/{$x}/{$y}.png` | `-` |
| `311` | [DE] Berlin/Geoportal Baumbestand, Alkis s/w | WGS84 (WebMercator) | Z1-21 | PNG | 650ms | `https://mapproxy.codefor.de/tiles/1.0.0/baumbestand_0_1_3_4_alkis/mercator/{$z}/{$x}/{$y}.png` | `-` |
| `312` | [DE] Berlin/Geoportal Straßenbefahrung 2014, Alkis | WGS84 (WebMercator) | Z1-21 | PNG | 600ms | `https://mapproxy.codefor.de/tiles/1.0.0/strassenbefahrung_alkis/mercator/{$z}/{$x}/{$y}.png` | `-` |
| `313` | [DE] Offene Regionalkarte Mecklenburg-Vorpommern (ORKa.MV) | WGS84 (WebMercator) | Z12-19 | PNG | 650ms | `https://www.orka-mv.de/geodienste/orkamv/tiles/1.0.0/orkamv/GLOBAL_WEBMERCATOR/{$z}/{$x}/{$y}.png` | `-` |
| `314` | api.thunderforest.com / landscape | WGS84 (WebMercator) | Z1-18 | PNG | 500ms | `https://api.thunderforest.com/landscape/{$z}/{$x}/{$y}.png` | `-` |
| `315` | api.thunderforest.com / transport | WGS84 (WebMercator) | Z1-18 | PNG | 400ms | `https://api.thunderforest.com/transport/{$z}/{$x}/{$y}.png` | `-` |
| `463` | Arcgis_World_Ocean_Base | WGS84 (WebMercator) | Z1-16 | JPG | 100ms | `http://services.arcgisonline.com/arcgis/rest/services/Ocean/World_Ocean_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `476` | Arcgis_World_Street_Map | WGS84 (WebMercator) | Z1-22 | JPG | 100ms | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `316` | Bing Maps | WGS84 (WebMercator) | Z0-19 | PNG | 100ms | `https://ecn.dynamic.t0.tiles.virtualearth.net/comp/CompositionHandler/{$x}{$y}{$z}{4}?mkt=en-us&it=G,VE,BX,L,LA&shading=hill` | `-` |
| `317` | Bing夜景图 | GCJ-02 (火星墨卡托) | Z1-18 | JPG | 100ms | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,LC,BX,RL&n=z&og=1526&cstl=vbd` | `-` |
| `318` | ESRI Gray (dark) | WGS84 (WebMercator) | Z0-16 | PNG | 100ms | `https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `319` | ESRI Gray (light) | WGS84 (WebMercator) | Z1-20 | PNG | 100ms | `https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `320` | Esri.ArcticOceanBase | WGS84 (WebMercator) | Z1-24 | PNG | 100ms | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Arctic_Ocean_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `321` | freemap.sk / T | WGS84 (WebMercator) | Z1-18 | JPG | 600ms | `https://{$serverpart}.freemap.sk/T/{$z}/{$x}/{$y}.jpeg` | `a-c` |
| `322` | Google_TMS_10 | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 150ms | `https://www.google.cn/maps/vt?lyrs=m@189&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `323` | GURS: Road lines | WGS84 (WebMercator) | Z8-19 | PNG | 600ms | `https://wms.openstreetmap.de/tms/GURS-road-lines/{$z}/{$x}/{$y}.png` | `-` |
| `324` | map.atownsend.org.uk / hot | WGS84 (WebMercator) | Z1-18 | PNG | 300ms | `https://map.atownsend.org.uk/hot/{$z}/{$x}/{$y}.png` | `-` |
| `325` | OpenPlanetary Mars Basemap v0.2 | WGS84 (WebMercator) | Z0-19 | PNG | 50ms | `https://cartocdn-gusc.global.ssl.fastly.net/opmbuilder/api/v1/map/named/opm-mars-basemap-v0-2/all/{$z}/{$x}/{$y}.png` | `-` |
| `326` | OSM Veloroad | WGS84 (WebMercator) | Z6-15 | PNG | 300ms | `https://tile.osmz.ru/veloroad/{$z}/{$x}/{$y}.png` | `-` |
| `328` | tile.memomaps.de / tilegen | WGS84 (WebMercator) | Z1-18 | PNG | 450ms | `https://tile.memomaps.de/tilegen/{$z}/{$x}/{$y}.png` | `-` |
| `329` | tile.mtbmap.cz / mtbmap_tiles | WGS84 (WebMercator) | Z1-18 | PNG | 100ms | `http://tile.mtbmap.cz/mtbmap_tiles/{$z}/{$x}/{$y}.png` | `-` |
| `330` | tile.openstreetmap.be / osmbe | WGS84 (WebMercator) | Z1-18 | PNG | 300ms | `https://tile.openstreetmap.be/osmbe/{$z}/{$x}/{$y}.png` | `-` |
| `332` | tile.openstreetmap.bzh / br | WGS84 (WebMercator) | Z1-18 | PNG | 500ms | `https://tile.openstreetmap.bzh/br/{$z}/{$x}/{$y}.png` | `-` |
| `333` | tile.openstreetmap.bzh / ca | WGS84 (WebMercator) | Z1-18 | PNG | 450ms | `https://tile.openstreetmap.bzh/ca/{$z}/{$x}/{$y}.png` | `-` |
| `334` | tile.openstreetmap.de / tiles | WGS84 (WebMercator) | Z1-18 | PNG | 400ms | `https://tile.openstreetmap.de/{$z}/{$x}/{$y}.png` | `-` |
| `335` | tile.openstreetmap.fr / osmfr | WGS84 (WebMercator) | Z1-18 | PNG | 300ms | `https://{$serverpart}.tile.openstreetmap.fr/osmfr/{$z}/{$x}/{$y}.png` | `a-c` |
| `336` | tile.osm.ch / osm-swiss-style | WGS84 (WebMercator) | Z1-18 | PNG | 550ms | `https://tile.osm.ch/osm-swiss-style/{$z}/{$x}/{$y}.png` | `-` |
| `337` | tile.osm.ch / switzerland | WGS84 (WebMercator) | Z1-18 | PNG | 500ms | `https://tile.osm.ch/switzerland/{$z}/{$x}/{$y}.png` | `-` |
| `338` | tileserver.memomaps.de / tilegen | WGS84 (WebMercator) | Z1-18 | PNG | 500ms | `https://tileserver.memomaps.de/tilegen/{$z}/{$x}/{$y}.png` | `-` |
| `339` | 智图GeoQ_TMS_17 | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 950ms | `https://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/WorldHydroMap/MapServer/tile/{$z}/{$y}/{$x}` | `0-7` |
| `340` | 東京図測量原図(農林機構) | WGS84 (WebMercator) | Z0-17 | JPG | 950ms | `https://boiledorange73.sakura.ne.jp/ws/tile/Tokyo5000-900913/{$z}/{$x}/{$y}.jpg` | `-` |
| `341` | 迅速測図(農林機構) | WGS84 (WebMercator) | Z0-17 | JPG | 800ms | `https://boiledorange73.sakura.ne.jp/ws/tile/Kanto_Rapid-900913/{$z}/{$x}/{$y}.jpg` | `-` |

### 透明叠加图层（路网 / 铁路 / 海图 / 境界）（38）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `331` | 高德路网标注（透明叠加） | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 500ms | `http://webst0{$serverpart}.is.autonavi.com/appmaptile?style=8&x={$x}&y={$y}&z={$z}` | `1-4` |
| `342` | 高德纯路网无文字（透明叠加） | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 700ms | `http://wprd0{$serverpart}.is.autonavi.com/appmaptile?x={$x}&y={$y}&z={$z}&lang=zh_cn&size=1&scl=2&style=8` | `1-4` |
| `343` | 腾讯纯道路骨架（透明叠加） | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 0ms | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=2&version=255` | `0-3` |
| `344` | 腾讯路网地名标注（透明叠加） | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 50ms | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=3&version=255` | `0-3` |
| `345` | Google 纯路网地名注记（透明叠加·GCJ-02） | GCJ-02 (火星墨卡托) | Z1-20 | PNG | 150ms | `https://mt{$serverpart}.google.com/vt/lyrs=h&hl=zh-CN&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `346` | Google 纯路网地名注记（透明叠加·WGS84） | WGS84 (WebMercator) | Z1-20 | PNG | 600ms | `https://mt{$serverpart}.google.com/vt/lyrs=h&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `347` | CartoDB Dark 暗黑透明地名注记（叠加层） | WGS84 (WebMercator) | Z1-20 | PNG | 0ms | `https://{$serverpart}.basemaps.cartocdn.com/dark_only_labels/{$z}/{$x}/{$y}.png` | `a-d` |
| `348` | CartoDB Voyager 透明地名路网注记（叠加层） | WGS84 (WebMercator) | Z1-20 | PNG | 0ms | `https://{$serverpart}.basemaps.cartocdn.com/rastertiles/voyager_only_labels/{$z}/{$x}/{$y}.png` | `a-d` |
| `349` | Esri 全球地名与境界标注（透明叠加） | WGS84 (WebMercator) | Z1-19 | PNG | 100ms | `https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `350` | Esri 全球透明交通路网（透明叠加） | WGS84 (WebMercator) | Z1-19 | PNG | 100ms | `https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Transportation/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `351` | OpenSeaMap 全球航海海图（透明叠加） | WGS84 (WebMercator) | Z1-18 | PNG | 600ms | `https://tiles.openseamap.org/seamark/{$z}/{$x}/{$y}.png` | `-` |
| `352` | Waymarked Trails 徒步路线（透明叠加） | WGS84 (WebMercator) | Z1-18 | PNG | 500ms | `https://tile.waymarkedtrails.org/hiking/{$z}/{$x}/{$y}.png` | `-` |
| `353` | Global Forest Watch 森林生态变化监测（透明叠加） | WGS84 (WebMercator) | Z1-12 | PNG | 450ms | `https://tiles.globalforestwatch.org/umd_tree_cover_loss/latest/dynamic/{$z}/{$x}/{$y}.png` | `-` |
| `354` | OpenFlightMaps 航空空域与禁飞/管制区（透明叠加） | WGS84 (WebMercator) | Z4-14 | PNG | 350ms | `https://nwy-tiles-api.prod.newaydata.com/tiles/{$z}/{$x}/{$y}.png?path=latest/aero/latest` | `-` |
| `355` | Waymarked Trails 骑行路线（透明叠加） | WGS84 (WebMercator) | Z1-18 | PNG | 450ms | `https://tile.waymarkedtrails.org/cycling/{$z}/{$x}/{$y}.png` | `-` |
| `356` | WDPA 全球自然保护区与国家公园红线（透明叠加） | WGS84 (WebMercator) | Z1-14 | PNG | 250ms | `https://data-gis.unep-wcmc.org/server/rest/services/ProtectedSites/The_World_Database_of_Protected_Areas/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `358` | [AT] Vienna: Beschriftungen (annotations) | WGS84 (WebMercator) | Z12-19 | PNG | 450ms | `https://mapsneu.wien.gv.at/wmts/beschriftung/normal/google3857/{$z}/{$y}/{$x}.png` | `-` |
| `359` | [CH] Kanton Bern: Gebäudegrundrisse | WGS84 (WebMercator) | Z1-18 | PNG | 300ms | `https://tile.osm.ch/bbe/{$z}/{$x}/{$y}.png` | `-` |
| `462` | Arcgis World_Navigation_Charts | WGS84 (WebMercator) | Z1-12 | PNG | 100ms | `http://services.arcgisonline.com/arcgis/rest/services/Specialty/World_Navigation_Charts/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `485` | Arcgis_World_Boundaries_and_Places_Alternate备用 | WGS84 (WebMercator) | Z1-12 | PNG | 100ms | `http://services.arcgisonline.com/arcgis/rest/services/Reference/World_Boundaries_and_Places_Alternate/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `480` | Arcgis_World_Dark_Gray_Reference | WGS84 (WebMercator) | Z1-18 | PNG | 100ms | `http://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `478` | Arcgis_World_Light_Gray_Reference | WGS84 (WebMercator) | Z1-18 | PNG | 100ms | `http://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Light_Gray_Reference/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `464` | Arcgis_World_Ocean_Reference | WGS84 (WebMercator) | Z1-16 | PNG | 100ms | `http://services.arcgisonline.com/arcgis/rest/services/Ocean/World_Ocean_Reference/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `487` | Arcgis_World_Reference_Overlay | WGS84 (WebMercator) | Z1-13 | PNG | 100ms | `http://services.arcgisonline.com/arcgis/rest/services/Reference/World_Reference_Overlay/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `360` | Esri.ArcticOceanReference | WGS84 (WebMercator) | Z1-24 | PNG | 100ms | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Arctic_Ocean_Reference/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `361` | Google Roads | WGS84 (WebMercator) | Z0-19 | PNG | 650ms | `https://mt1.google.com/vt/lyrs=h&x={$x}&y={$y}&z={$z}` | `-` |
| `362` | Strava.All | WGS84 (WebMercator) | Z1-15 | PNG | 50ms | `https://heatmap-external-a.strava.com/tiles/all/hot/{$z}/{$x}/{$y}.png` | `-` |
| `363` | Strava.Ride | WGS84 (WebMercator) | Z1-15 | PNG | 0ms | `https://heatmap-external-a.strava.com/tiles/ride/hot/{$z}/{$x}/{$y}.png` | `-` |
| `364` | Strava.Run | WGS84 (WebMercator) | Z1-15 | PNG | 0ms | `https://heatmap-external-a.strava.com/tiles/run/bluered/{$z}/{$x}/{$y}.png` | `-` |
| `365` | Strava.Water | WGS84 (WebMercator) | Z1-15 | PNG | 0ms | `https://heatmap-external-a.strava.com/tiles/water/blue/{$z}/{$x}/{$y}.png` | `-` |
| `366` | Strava.Winter | WGS84 (WebMercator) | Z1-15 | PNG | 0ms | `https://heatmap-external-a.strava.com/tiles/winter/hot/{$z}/{$x}/{$y}.png` | `-` |
| `367` | tile.waymarkedtrails.org / riding | WGS84 (WebMercator) | Z1-18 | PNG | 400ms | `https://tile.waymarkedtrails.org/riding/{$z}/{$x}/{$y}.png` | `-` |
| `368` | 智图世界水系无注记专题图 | GCJ-02 (火星墨卡托) | Z1-10 | PNG | 450ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/hydrogrphic_net_symbolonly/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `369` | 智图世界水系标注专题图 | GCJ-02 (火星墨卡托) | Z1-10 | PNG | 450ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/hydrogrphic_net_labelonly/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `370` | 智图植被专题图 | GCJ-02 (火星墨卡托) | Z1-10 | PNG | 450ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/vegetation/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `371` | 智图海洋专题图 | GCJ-02 (火星墨卡托) | Z1-10 | PNG | 450ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/ocean/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `372` | 智图行政区域 | GCJ-02 (火星墨卡托) | Z1-10 | PNG | 250ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/administrative_division_boundaryandlabel/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `373` | 腾讯路网小字体 | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 0ms | `http://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&styleid=2&version=110` | `0-3` |

### 港澳台与亚太 / 欧美官方测绘（30）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `357` | 台湾通用电子地图（NLSC 官方） | WGS84 (WebMercator) | Z1-20 | PNG | 1450ms | `https://wmts.nlsc.gov.tw/wmts/EMAP/default/GoogleMapsCompatible/{$z}/{$y}/{$x}` | `-` |
| `374` | 台湾正射影像卫星图（NLSC 官方） | WGS84 (WebMercator) | Z1-20 | JPG | 1450ms | `https://wmts.nlsc.gov.tw/wmts/PHOTO2/default/GoogleMapsCompatible/{$z}/{$y}/{$x}` | `-` |
| `375` | 香港地政总署矢量底图（LandsD） | WGS84 (WebMercator) | Z1-20 | PNG | 650ms | `https://mapapi.geodata.gov.hk/gs/api/v1.0.0/xyz/basemap/wgs84/{$z}/{$x}/{$y}.png` | `-` |
| `376` | 香港地政总署航拍影像（LandsD） | WGS84 (WebMercator) | Z1-19 | PNG | 650ms | `https://mapapi.geodata.gov.hk/gs/api/v1.0.0/xyz/imagery/wgs84/{$z}/{$x}/{$y}.png` | `-` |
| `377` | 香港地政总署中文标注（透明叠加） | WGS84 (WebMercator) | Z1-20 | PNG | 600ms | `https://mapapi.geodata.gov.hk/gs/api/v1.0.0/xyz/label/hk/tc/wgs84/{$z}/{$x}/{$y}.png` | `-` |
| `378` | 日本国土地理院标准地图（GSI） | WGS84 (WebMercator) | Z2-18 | PNG | 100ms | `https://cyberjapandata.gsi.go.jp/xyz/std/{$z}/{$x}/{$y}.png` | `-` |
| `379` | 日本国土地理院航拍影像（GSI SeamlessPhoto） | WGS84 (WebMercator) | Z2-18 | JPG | 50ms | `https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{$z}/{$x}/{$y}.jpg` | `-` |
| `380` | 日本国土地理院阴影起伏图（GSI Hillshade） | WGS84 (WebMercator) | Z2-16 | PNG | 200ms | `https://cyberjapandata.gsi.go.jp/xyz/hillshademap/{$z}/{$x}/{$y}.png` | `-` |
| `381` | 新加坡 OneMap 官方标准地图 | WGS84 (WebMercator) | Z11-19 | PNG | 850ms | `https://www.onemap.gov.sg/maps/tiles/Default/{$z}/{$x}/{$y}.png` | `-` |
| `382` | 瑞士 SwissTopo 官方地形图 | WGS84 (WebMercator) | Z2-18 | JPG | 250ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.pixelkarte-farbe/default/current/3857/{$z}/{$x}/{$y}.jpeg` | `-` |
| `383` | 瑞士 SwissTopo 官方航拍影像 | WGS84 (WebMercator) | Z2-19 | JPG | 250ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.swissimage/default/current/3857/{$z}/{$x}/{$y}.jpeg` | `-` |
| `385` | [AT] basemap.at | WGS84 (WebMercator) | Z1-20 | PNG | 450ms | `https://mapsneu.wien.gv.at/basemap/geolandbasemap/normal/google3857/{$z}/{$y}/{$x}.png` | `-` |
| `386` | [AT] basemap.at Orthofoto | WGS84 (WebMercator) | Z1-20 | JPG | 450ms | `https://mapsneu.wien.gv.at/basemap/bmaporthofoto30cm/normal/google3857/{$z}/{$y}/{$x}.jpeg` | `-` |
| `387` | [AT] basemap.at Overlay | WGS84 (WebMercator) | Z1-20 | PNG | 450ms | `https://mapsneu.wien.gv.at/basemap/bmapoverlay/normal/google3857/{$z}/{$y}/{$x}.png` | `-` |
| `388` | [AT] basemap.at Surface | WGS84 (WebMercator) | Z1-19 | JPG | 450ms | `https://mapsneu.wien.gv.at/basemap/bmapoberflaeche/grau/google3857/{$z}/{$y}/{$x}.jpeg` | `-` |
| `389` | [AT] basemap.at Terrain | WGS84 (WebMercator) | Z1-19 | JPG | 450ms | `https://mapsneu.wien.gv.at/basemap/bmapgelaende/grau/google3857/{$z}/{$y}/{$x}.jpeg` | `-` |
| `390` | [CH] swisstopo SWISSALTI3D | WGS84 (WebMercator) | Z1-18 | PNG | 200ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.swissalti3d-reliefschattierung/default/current/3857/{$z}/{$x}/{$y}.png` | `-` |
| `391` | [CH] swisstopo swissSURFACE3D | WGS84 (WebMercator) | Z1-18 | PNG | 200ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.swisssurface3d-reliefschattierung-multidirektional/default/current/3857/{$z}/{$x}/{$y}.png` | `-` |
| `392` | [JP] Japan GSI airphoto Imagery | WGS84 (WebMercator) | Z14-18 | PNG | 250ms | `https://cyberjapandata.gsi.go.jp/xyz/airphoto/{$z}/{$x}/{$y}.png` | `-` |
| `394` | [SG] Singapore OneMap Orthophoto | WGS84 (WebMercator) | Z10-18 | PNG | 750ms | `https://www.onemap.gov.sg/maps/tiles/Satellite/{$z}/{$x}/{$y}.png` | `-` |
| `395` | [TW] NLSC General Map with Contour line | WGS84 (WebMercator) | Z1-15 | PNG | 1050ms | `https://wmts.nlsc.gov.tw/wmts/EMAP5_OPENDATA/default/EPSG:3857/{$z}/{$y}/{$x}` | `-` |
| `396` | [TW] Taiwan e-Map Open Data | WGS84 (WebMercator) | Z1-15 | PNG | 600ms | `https://wmts.nlsc.gov.tw/wmts/EMAP6_OPENDATA/default/GoogleMapsCompatible/{$z}/{$y}/{$x}` | `-` |
| `398` | SwissFederalGeoportal.NationalMapGrey | WGS84 (WebMercator) | Z2-18 | JPG | 150ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.pixelkarte-grau/default/current/3857/{$z}/{$x}/{$y}.jpeg` | `-` |
| `399` | 地理院タイル(English) | WGS84 (WebMercator) | Z5-11 | PNG | 200ms | `https://cyberjapandata.gsi.go.jp/xyz/english/{$z}/{$x}/{$y}.png` | `-` |
| `400` | 地理院タイル(土地利用図) | WGS84 (WebMercator) | Z11-14 | PNG | 300ms | `https://cyberjapandata.gsi.go.jp/xyz/lum200k/{$z}/{$x}/{$y}.png` | `-` |
| `401` | 地理院タイル(淡色地図) | WGS84 (WebMercator) | Z2-18 | PNG | 50ms | `https://cyberjapandata.gsi.go.jp/xyz/pale/{$z}/{$x}/{$y}.png` | `-` |
| `402` | 地理院タイル(白地図) | WGS84 (WebMercator) | Z5-14 | PNG | 0ms | `https://cyberjapandata.gsi.go.jp/xyz/blank/{$z}/{$x}/{$y}.png` | `-` |
| `410` | 地理院タイル(空中写真:電子国土基本図) | WGS84 (WebMercator) | Z2-18 | JPG | 200ms | `https://cyberjapandata.gsi.go.jp/xyz/ort/{$z}/{$x}/{$y}.jpg` | `-` |
| `411` | 地理院タイル(色別標高図) | WGS84 (WebMercator) | Z5-15 | PNG | 200ms | `https://cyberjapandata.gsi.go.jp/xyz/relief/{$z}/{$x}/{$y}.png` | `-` |
| `412` | 地理院タイル(都市圏活断層図) | WGS84 (WebMercator) | Z11-16 | PNG | 0ms | `https://cyberjapandata.gsi.go.jp/xyz/afm/{$z}/{$x}/{$y}.png` | `-` |

### 历史影像图源（48）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `534` | Esri Wayback 历史卫星影像 (2014-12-30) | WGS84 (WebMercator) | Z1-19 | PNG | 450ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/5844/{$z}/{$y}/{$x}` | `-` |
| `535` | Esri Wayback 历史卫星影像 (2015-12-16) | WGS84 (WebMercator) | Z1-19 | PNG | 200ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/28163/{$z}/{$y}/{$x}` | `-` |
| `536` | Esri Wayback 历史卫星影像 (2016-12-20) | WGS84 (WebMercator) | Z1-19 | PNG | 400ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/18966/{$z}/{$y}/{$x}` | `-` |
| `537` | Esri Wayback 历史卫星影像 (2017-11-16) | WGS84 (WebMercator) | Z1-19 | PNG | 400ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/25521/{$z}/{$y}/{$x}` | `-` |
| `538` | Esri Wayback 历史卫星影像 (2018-12-14) | WGS84 (WebMercator) | Z1-19 | PNG | 400ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/23448/{$z}/{$y}/{$x}` | `-` |
| `539` | Esri Wayback 历史卫星影像 (2019-12-12) | WGS84 (WebMercator) | Z1-19 | PNG | 450ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/4756/{$z}/{$y}/{$x}` | `-` |
| `540` | Esri Wayback 历史卫星影像 (2020-12-16) | WGS84 (WebMercator) | Z1-19 | PNG | 450ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/29260/{$z}/{$y}/{$x}` | `-` |
| `541` | Esri Wayback 历史卫星影像 (2021-12-21) | WGS84 (WebMercator) | Z1-19 | PNG | 400ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/26120/{$z}/{$y}/{$x}` | `-` |
| `542` | Esri Wayback 历史卫星影像 (2022-12-14) | WGS84 (WebMercator) | Z1-19 | PNG | 400ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/45134/{$z}/{$y}/{$x}` | `-` |
| `543` | Esri Wayback 历史卫星影像 (2023-12-07) | WGS84 (WebMercator) | Z1-19 | PNG | 450ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/56102/{$z}/{$y}/{$x}` | `-` |
| `544` | Esri Wayback 历史卫星影像 (2024-12-12) | WGS84 (WebMercator) | Z1-19 | PNG | 400ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/16453/{$z}/{$y}/{$x}` | `-` |
| `545` | Esri Wayback 历史卫星影像 (2025-12-18) | WGS84 (WebMercator) | Z1-19 | PNG | 350ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/13192/{$z}/{$y}/{$x}` | `-` |
| `223` | [AT] imagico.de: Eastern Alps autumn colors 2019 | WGS84 (WebMercator) | Z1-13 | PNG | 800ms | `https://imagico.de/map/osmim_tiles.php?layer=S2B_R022_N47_20191026T101029&z={$z}&x={$x}&y={$y!}` | `-` |
| `228` | [CH] Canton Fribourg 2016 | WGS84 (WebMercator) | Z3-21 | PNG | 300ms | `https://mapproxy.osm.ch/tiles/fribourg_2016/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `229` | [CH] imagico.de: Central Alps in late September 2016 | WGS84 (WebMercator) | Z1-13 | PNG | 800ms | `https://imagico.de/map/osmim_tiles.php?layer=S2A_R065_N47_20160929T102022&z={$z}&x={$x}&y={$y!}` | `-` |
| `230` | [CH] imagico.de: Western Alps autumn colors 2017 | WGS84 (WebMercator) | Z1-13 | PNG | 800ms | `https://imagico.de/map/osmim_tiles.php?layer=walps_autumn_2017&z={$z}&x={$x}&y={$y!}` | `-` |
| `231` | [CH] Kanton Aargau 20cm (AGIS 2020) | WGS84 (WebMercator) | Z4-20 | PNG | 300ms | `https://mapproxy.osm.ch/tiles/AGIS2020/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `232` | [CH] Kanton Aargau 20cm (AGIS 2021) | WGS84 (WebMercator) | Z4-20 | PNG | 350ms | `https://mapproxy.osm.ch/tiles/AGIS2021/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `233` | [CH] Kanton Aargau 20cm (AGIS 2022) | WGS84 (WebMercator) | Z4-20 | PNG | 300ms | `https://mapproxy.osm.ch/tiles/AGIS2022/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `234` | [CH] Kanton Aargau 20cm (AGIS 2023) | WGS84 (WebMercator) | Z4-20 | PNG | 300ms | `https://mapproxy.osm.ch/tiles/AGIS2023/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `236` | [CH] Kanton Aargau 25cm (AGIS 2014) | WGS84 (WebMercator) | Z8-19 | PNG | 300ms | `https://mapproxy.osm.ch/tiles/AGIS2014/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `237` | [CH] Kanton Aargau 25cm (AGIS 2016) | WGS84 (WebMercator) | Z8-19 | PNG | 800ms | `https://mapproxy.osm.ch/tiles/AGIS2016/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `238` | [CH] Kanton Aargau 25cm (AGIS 2017) | WGS84 (WebMercator) | Z2-19 | PNG | 300ms | `https://mapproxy.osm.ch/tiles/AGIS2017/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `239` | [CH] Kanton Aargau 25cm (AGIS 2019) | WGS84 (WebMercator) | Z4-19 | PNG | 350ms | `https://mapproxy.osm.ch/tiles/AGIS2019/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `240` | [CH] Kanton Basel-Landschaft 10cm (2015) | WGS84 (WebMercator) | Z17-21 | PNG | 300ms | `https://mapproxy.osm.ch/tiles/KTBASELLANDSCHAFT2015/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `241` | [CH] Kanton Basel-Stadt 2015 | WGS84 (WebMercator) | Z8-21 | PNG | 300ms | `https://mapproxy.osm.ch/tiles/KTBASELSTADT2015/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `242` | [CH] Kanton Basel-Stadt 2017 | WGS84 (WebMercator) | Z7-21 | PNG | 300ms | `https://mapproxy.osm.ch/tiles/KTBASELSTADT2017/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `243` | [CH] Stadt Uster Orthophoto 2008 10cm | WGS84 (WebMercator) | Z6-21 | PNG | 300ms | `https://mapproxy.osm.ch/tiles/uster/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `244` | [CH] Stadt Zürich Luftbild 2011 | WGS84 (WebMercator) | Z4-21 | PNG | 300ms | `https://mapproxy.osm.ch/tiles/zh_luftbild2011/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `245` | [DE] Berlin/Geoportal DOP20RGB (2017) | WGS84 (WebMercator) | Z1-20 | PNG | 450ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2017-dop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `246` | [DE] Berlin/Geoportal DOP20RGB (2018) | WGS84 (WebMercator) | Z1-20 | PNG | 450ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2018-dop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `247` | [DE] Berlin/Geoportal DOP20RGB (2019) | WGS84 (WebMercator) | Z1-20 | PNG | 400ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2019-dop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `248` | [DE] Berlin/Geoportal DOP20RGB (2020) | WGS84 (WebMercator) | Z1-20 | PNG | 450ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2020-truedop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `249` | [DE] Berlin/Geoportal DOP20RGB (2021) | WGS84 (WebMercator) | Z1-20 | PNG | 450ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2021-dop20rgbi/{$z}/{$x}/{$y}.png` | `-` |
| `250` | [DE] Berlin/Geoportal DOP20RGB (2022) | WGS84 (WebMercator) | Z1-20 | PNG | 450ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2022-dop20rgbi/{$z}/{$x}/{$y}.png` | `-` |
| `251` | [DE] Berlin/Geoportal DOP20RGB (2023) | WGS84 (WebMercator) | Z1-20 | PNG | 450ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2023-dop20rgbi/{$z}/{$x}/{$y}.png` | `-` |
| `252` | [DE] Berlin/Geoportal DOP20RGB (2024) | WGS84 (WebMercator) | Z1-20 | PNG | 450ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2024-dop20rgbi/{$z}/{$x}/{$y}.png` | `-` |
| `256` | [DE] Berlin/Geoportal TrueDOP20RGB (2020) | WGS84 (WebMercator) | Z1-20 | PNG | 400ms | `https://tiles.codefor.de/berlin-2020-truedop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `393` | [JP] Japan GSI airphoto Imagery/update 2019 | WGS84 (WebMercator) | Z14-18 | PNG | 250ms | `https://cyberjapandata.gsi.go.jp/xyz/nendophoto2019/{$z}/{$x}/{$y}.png` | `-` |
| `468` | Esri Wayback 历史卫星影像 (2019-05-15) | WGS84 (WebMercator) | Z1-20 | JPG | 400ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer/tile/9598/{$z}/{$y}/{$x}` | `-` |
| `397` | SwissFederalGeoportal.JourneyThroughTime | WGS84 (WebMercator) | Z2-18 | PNG | 200ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.zeitreihen/default/18641231/3857/{$z}/{$x}/{$y}.png` | `-` |
| `403` | 地理院タイル(空中写真:1936年～1942年\|東京23区) | WGS84 (WebMercator) | Z13-18 | PNG | 200ms | `https://cyberjapandata.gsi.go.jp/xyz/ort_riku10/{$z}/{$x}/{$y}.png` | `-` |
| `404` | 地理院タイル(空中写真:1945～1950年) | WGS84 (WebMercator) | Z15-17 | PNG | 250ms | `https://cyberjapandata.gsi.go.jp/xyz/ort_USA10/{$z}/{$x}/{$y}.png` | `-` |
| `405` | 地理院タイル(空中写真:1961～1964年) | WGS84 (WebMercator) | Z15-17 | PNG | 200ms | `https://cyberjapandata.gsi.go.jp/xyz/ort_old10/{$z}/{$x}/{$y}.png` | `-` |
| `406` | 地理院タイル(空中写真:1974～1978年) | WGS84 (WebMercator) | Z10-17 | JPG | 200ms | `https://cyberjapandata.gsi.go.jp/xyz/gazo1/{$z}/{$x}/{$y}.jpg` | `-` |
| `407` | 地理院タイル(空中写真:1979～1983年) | WGS84 (WebMercator) | Z15-17 | JPG | 500ms | `https://cyberjapandata.gsi.go.jp/xyz/gazo2/{$z}/{$x}/{$y}.jpg` | `-` |
| `408` | 地理院タイル(空中写真:1984～1986年) | WGS84 (WebMercator) | Z15-17 | JPG | 200ms | `https://cyberjapandata.gsi.go.jp/xyz/gazo3/{$z}/{$x}/{$y}.jpg` | `-` |
| `409` | 地理院タイル(空中写真:1988～1990年) | WGS84 (WebMercator) | Z15-17 | JPG | 200ms | `https://cyberjapandata.gsi.go.jp/xyz/gazo4/{$z}/{$x}/{$y}.jpg` | `-` |

---

## 🔑 需自备免费 API Key 的官方图源（如天地图国家节点）

出于合规与稳定性考虑，以下需要个人免费申请 `tk` / `apikey` 的图源不硬编码失效公共 Key，请前往官方控制台免费申请后替换模板中的占位符：

| 图源名称 | 官方免费申请入口 | 坐标系 | 奥维 URL 模板 | 主机编号 |
| :--- | :--- | :--- | :--- | :---: |
| 天地图国家节点 - 卫星影像底图（球面墨卡托） | [国家地理信息公共服务平台（天地图）](https://console.tianditu.gov.cn/api/key) | WGS84 (WebMercator) | `https://t{$serverpart}.tianditu.gov.cn/DataServer?T=img_w&x={$x}&y={$y}&l={$z}&tk=YOUR_TIANDITU_TK` | `0-7` |
| 天地图国家节点 - 影像中文注记（球面墨卡托，透明叠加） | [国家地理信息公共服务平台（天地图）](https://console.tianditu.gov.cn/api/key) | WGS84 (WebMercator) | `https://t{$serverpart}.tianditu.gov.cn/DataServer?T=cia_w&x={$x}&y={$y}&l={$z}&tk=YOUR_TIANDITU_TK` | `0-7` |
| 天地图国家节点 - 矢量电子底图（球面墨卡托） | [国家地理信息公共服务平台（天地图）](https://console.tianditu.gov.cn/api/key) | WGS84 (WebMercator) | `https://t{$serverpart}.tianditu.gov.cn/DataServer?T=vec_w&x={$x}&y={$y}&l={$z}&tk=YOUR_TIANDITU_TK` | `0-7` |
| 天地图国家节点 - 矢量中文注记（球面墨卡托，透明叠加） | [国家地理信息公共服务平台（天地图）](https://console.tianditu.gov.cn/api/key) | WGS84 (WebMercator) | `https://t{$serverpart}.tianditu.gov.cn/DataServer?T=cva_w&x={$x}&y={$y}&l={$z}&tk=YOUR_TIANDITU_TK` | `0-7` |
| 天地图国家节点 - 地形晕渲底图（球面墨卡托） | [国家地理信息公共服务平台（天地图）](https://console.tianditu.gov.cn/api/key) | WGS84 (WebMercator) | `https://t{$serverpart}.tianditu.gov.cn/DataServer?T=ter_w&x={$x}&y={$y}&l={$z}&tk=YOUR_TIANDITU_TK` | `0-7` |
| 天地图国家节点 - 卫星影像底图（CGCS2000 经纬度） | [国家地理信息公共服务平台（天地图）](https://console.tianditu.gov.cn/api/key) | CGCS2000/WGS84 (经纬度) | `https://t{$serverpart}.tianditu.gov.cn/DataServer?T=img_c&x={$x}&y={$y}&l={$z}&tk=YOUR_TIANDITU_TK` | `0-7` |
| Thunderforest Outdoors 户外专业地形图 | [Thunderforest](https://www.thunderforest.com/pricing/) | WGS84 (WebMercator) | `https://{$serverpart}.tile.thunderforest.com/outdoors/{$z}/{$x}/{$y}.png?apikey=YOUR_THUNDERFOREST_KEY` | `a-c` |
| Mapbox Satellite Streets 高清卫星混合图 | [Mapbox](https://account.mapbox.com/access-tokens/) | WGS84 (WebMercator) | `https://api.mapbox.com/styles/v1/mapbox/satellite-streets-v12/tiles/256/{$z}/{$x}/{$y}?access_token=YOUR_MAPBOX_TOKEN` | `-` |
| OpenAIP 全球航空空域与无人机禁飞/限飞区（含中国机场空域·透明叠加） | [OpenAIP](https://www.openaip.net/users/clients) | WGS84 (WebMercator) | `https://api.tiles.openaip.net/api/data/openaip/{$z}/{$x}/{$y}.png?apiKey=YOUR_OPENAIP_API_KEY` | `-` |

---

<a id="faq"></a>

## ❓ 常见问题

- **为什么优先扫二维码，而不是直接导入 `.ovmap`？** 新版奥维会校验 `.ovmap` 末尾签名；官方 `ovobj?t=37` 二维码无需该签名，电脑端和手机端都能直接导入。
- **为什么有的图源在国内会偏移？** 国内互联网地图常用 GCJ-02。清单里的坐标系已经标注，GCJ-02 图源可与高德/腾讯路网对齐，WGS84 图源适合无偏移全球底图。
- **表里的延迟能代表国内速度吗？** 不能。延迟来自 GitHub 海外节点 `ubuntu-latest`，不代表中国大陆访问速度。
- **历史影像在哪里？** 见分类包 `08-historical-imagery.ovmap` 和上方「历史影像图源」清单，名称中带发布或拍摄日期。
- **天地图等官方源为什么要自己申请 Key？** 这些服务需要个人免费密钥。仓库只提供占位模板，不内置公共 Key。

---

## 📝 更新日志

每日自动更新的新增 / 下线图源记录在 [`dist/changelog.json`](dist/changelog.json)。完整测活诊断见 [`dist/report.json`](dist/report.json)。

---

## 🤝 参与贡献

发现失效图源、坐标标注错误或希望补充公开图源时，请在本仓库提交 Issue，并附上图源名称、URL 模板和复现说明。本地构建与测试步骤见下一节。

---

## 🛠️ 本地运行与二次开发

本项目纯 Python 标准库实现，**零第三方运行依赖**，内置原生 `.ovmap` 二进制编解码器、多源采集器、语义去重器与高并发瓦片测活引擎。

```bash
# 1. 全网自动历寻最新图源 + 去重 + 真实瓦片测活 + 生成全部订阅产物
python -m ovital_sources build

# 2. 单独预览全网自动发现的候选图源（GitHub 检索 / OSM Wiki / Esri Wayback）
python -m ovital_sources discover --max-repos 12

# 3. 仅使用本地精选清单快速测活构建
python -m ovital_sources build --no-remote

# 4. 解析任意 .ovmap 文件并查看内部自定义图源参数
python -m ovital_sources decode dist/ovmap/curated-top.ovmap

# 5. 运行完整单元测试
python -m unittest discover -s tests -v
```

### 🔄 自动历寻与每日两次更新机制
- **多渠道自动发现**：每日两次定时通过 GitHub Search API 检索新更新的 `.ovmap` / QGIS XML / JSON / 瓦片清单仓库，并同步拉取 OpenStreetMap Wiki 瓦片目录与 Esri World Imagery Wayback 最新卫星影像发布。
- **安全与防误删保障**：内置 SSRF 内网地址拦截、私有 Token 自动过滤与脱敏、历史存活池保底回测以及每日增删差异审计（[`dist/changelog.json`](dist/changelog.json)）。
- **自定义发现种子**：编辑 [`data/discovery_seeds.json`](data/discovery_seeds.json) 即可追加自定义 GitHub 检索词或公开网页图源地址。

---

<a id="disclaimer"></a>

## ⚠️ 免责声明

- 本仓库仅收录互联网公开可访问的在线瓦片图源地址与开源社区配置，不托管、不代理、不存储任何地图瓦片数据。
- 部分境外图源（如 Google、部分海外节点）受网络环境影响，国内访问速度可能随网络条件变化；请严格遵守各图源服务商的 Terms of Service 及当地测绘法规，仅限个人学习、户外探索与非商业研究用途。
