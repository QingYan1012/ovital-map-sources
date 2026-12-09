# 🗺️ 奥维互动地图最新图源订阅源（国内直连极速 + 国外源双线路）

![Live Sources](https://img.shields.io/badge/Live%20Sources-167-brightgreen?style=flat-square) ![Updated](https://img.shields.io/badge/Updated-2026-12-09-blue?style=flat-square) ![Native QR](https://img.shields.io/badge/Import-ovobj%3Ft%3D37%20QR%20%7C%20JSON%20%7C%20QGIS-orange?style=flat-square) ![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)

全网自动历寻已公开的奥维互动地图（OvitalMap）与标准 XYZ/WMTS/QuadKey 瓦片图源，经过**语义去重**与**真实瓦片图像魔数测活**，按 **🇨🇳 国内直连极速源（免代理秒开）** 与 **🌍 国外原生高清源（需代理/海外）** 分线路发布官方原生 `ovobj?t=37` 二维码、JSON 订阅源与 QGIS 配置，并通过 GitHub Actions 每日自动测活更新。

---

## 📡 一键订阅链接（分国内 / 国外线路）

| 订阅 / 资源类型 | jsDelivr 国内加速 | GitHub Raw 直连 | 说明 |
| :--- | :--- | :--- | :--- |
| **🇨🇳 国内直连极速 JSON 订阅** | `https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription-china.json` | `https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-china.json` | 仅含国内免代理可直连的高德/腾讯/天地图/Esri/Bing 等图源 |
| **🌍 国外高清源 JSON 订阅** | `https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription-overseas.json` | `https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-overseas.json` | 仅含 Google/OSM/OpenTopo/SwissTopo/GSI 等海外源（需代理或海外网络） |
| **📦 全量合集 JSON 订阅** | `https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription.json` | `https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json` | 含全部 **167** 个存活图源与 `ovobj_qr` 协议串 |
| **🛰️ 卫星+路网叠加专属 JSON** | `https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/google-road-overlay.json` | `https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/google-road-overlay.json` | 含国内直连（800–804）与国外谷歌（810–822）双线路故障自愈状态 |
| **QGIS XYZ 图源配置** | [下载 `qgis-xyz-tiles.xml`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/qgis-xyz-tiles.xml) | [GitHub Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml) | 可在 QGIS `XYZ Tiles -> Load Connections` 直接导入 |

### 📦 按分类下载原生 `.ovmap` 包

| 分类包 | 图源数量 | jsDelivr CDN 下载 | GitHub Raw 下载 |
| :--- | :---: | :--- | :--- |
| **谷歌卫星+路网叠加双组合（无偏移+高德对齐）** | 11 | [`google-road-overlay.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/google-road-overlay.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/google-road-overlay.ovmap) |
| **全量测活可用合集** | 167 | [`all-live.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/all-live.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/all-live.ovmap) |
| **精选核心高频图源** | 63 | [`curated-top.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/curated-top.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/curated-top.ovmap) |
| **国内主流（高德 / 腾讯 / 百度）** | 11 | [`01-china-mainstream.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/01-china-mainstream.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/01-china-mainstream.ovmap) |
| **高清卫星与遥感影像** | 37 | [`02-satellite-imagery.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/02-satellite-imagery.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/02-satellite-imagery.ovmap) |
| **户外地形 / 等高线 / 徒步骑行** | 19 | [`03-outdoor-topo.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/03-outdoor-topo.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/03-outdoor-topo.ovmap) |
| **全球矢量底图 / 暗黑极简** | 32 | [`04-vector-street.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/04-vector-street.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/04-vector-street.ovmap) |
| **透明叠加图层（路网 / 铁路 / 海图 / 境界）** | 33 | [`05-overlays-thematic.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/05-overlays-thematic.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/05-overlays-thematic.ovmap) |
| **港澳台与亚太 / 欧美官方测绘** | 28 | [`06-asia-pacific-official.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/06-asia-pacific-official.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/06-asia-pacific-official.ovmap) |
| **天地图与国内省市政务节点** | 15 | [`07-tianditu-provincial.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/07-tianditu-provincial.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/07-tianditu-provincial.ovmap) |

---

## 🚀 导入使用教程（100% 原生可用）

### 1. 官方二维码扫码导入（PC 端 & 手机端通用，最推荐！）
- **为什么优先用二维码？** 奥维新版客户端对 `.ovmap` 二进制文件末尾校验了官方闭源的 16 字节签名（第三方未签名 `.ovmap` 会提示“无效的文件”）；而奥维官方 **`ovobj?t=37` 二维码协议**无需签名，**电脑端与手机端 100% 原生直接识别导入**，且自动携带投影、HTTPS、多服务器轮询及叠加层绑定！
- **PC 端操作**：打开奥维电脑端 → 顶部菜单 **「自定义地图」→「自定义地图管理」→ 左下角「扫描二维码」** → 选择本仓库 `dist/qr/google-road-overlay/*.png` 图片（或在 [在线门户](https://qingyan1012.github.io/ovital-map-sources/) 点击任意图源的 **「📱 扫码」** 按钮直接截屏/扫码导入）。
- **手机端操作**：打开奥维 App → 右上角 **「扫一扫」** 扫描屏幕或相册中的二维码图片即可秒速添加。

### 🇨🇳 国内直连极速组二维码（免代理秒开，HTTP 低延迟优化）

> 建议先扫叠加层（`801` / `803`），再扫对应底图（`800` / `802` / `804`）。

| `[801]` 高德透明路网（GCJ-02 叠加） | `[800]` 高德卫星+路网（GCJ-02 · ~266ms） | `[803]` 天地图注记（WGS84 叠加） | `[802]` Esri卫星+注记（WGS84 无偏移） | `[804]` Bing卫星+注记（WGS84 无偏移） |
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

### 2. 自动化订阅（脚本 / 第三方客户端）
直接拉取 JSON 订阅源即可获取全部存活图源的结构化参数及 `ovobj_qr` 官方扫码协议串：
```bash
curl -sL https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription.json | jq '.meta'
```

---

## 📊 最新采集与测活统计

- **更新时间（UTC）**：`2026-12-09T11:05:42Z`
- **原始采集总数**：`220`（来源分布：`curated_2026`: 65，`previous_live_pool`: 155）
- **语义去重剔除**：`52`（自动合并 HTTP/HTTPS、多子域与等价参数重复项）
- **待测活去重总数**：`168`
- **真实瓦片测活通过**：**`167`**（已校验真实 PNG/JPG/WebP/GIF 魔数头，拒绝 200 HTML/JSON 错误页）
- **失效/不可达已剔除**：`1`（完整诊断详见 [`dist/report.json`](dist/report.json)）

---

## ✅ 已测活可用图源清单

### 国内主流（高德 / 腾讯 / 百度）（10）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `200` | 高德卫星影像图 | GCJ-02 (火星墨卡托) | Z1-18 | JPG | 11733ms | `http://webst0{$serverpart}.is.autonavi.com/appmaptile?style=6&x={$x}&y={$y}&z={$z}` | `1-4` |
| `201` | 高德矢量电子地图 | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 5289ms | `http://webrd0{$serverpart}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={$x}&y={$y}&z={$z}` | `1-4` |
| `202` | 高德标准电子地图（wprd） | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 11429ms | `http://wprd0{$serverpart}.is.autonavi.com/appmaptile?x={$x}&y={$y}&z={$z}&lang=zh_cn&size=1&scl=1&style=7` | `1-4` |
| `203` | 腾讯卫星影像图 | GCJ-02 (火星墨卡托) | Z1-18 | JPG | 2416ms | `https://p{$serverpart}.map.gtimg.com/sateTiles/{$z}/{$x/16}/{$y!/16}/{$x}_{$y!}.jpg` | `0-3` |
| `204` | 腾讯标准电子地图 | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 2401ms | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=0` | `0-3` |
| `205` | 腾讯暗黑电子地图 | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 2431ms | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&styleid=4&scene=0` | `0-3` |
| `206` | Gaode.Normal | WGS84 (WebMercator) | Z1-19 | PNG | 5171ms | `http://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=7&x={$x}&y={$y}&z={$z}` | `-` |
| `207` | 腾讯卫星地图 | GCJ-02 (火星墨卡托) | Z1-18 | JPG | 2286ms | `http://p{$serverpart}.map.gtimg.com/sateTiles/{$z}/{$x/16}/{$y/16}/{$x}_{$y}.jpg` | `0-3` |
| `209` | 腾讯地图 | GCJ-02 (火星墨卡托) | Z1-18 | JPG | 358ms | `http://rt{$serverpart}.map.gtimg.com/realtimerender?z={$z}&x={$x}&y={$y}&type=vector&style=0` | `0-3` |
| `531` | 高德地图大字体（老版） | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 9171ms | `http://webst0{$serverpart}.is.autonavi.com/appmaptile?style=7&x={$x}&y={$y}&z={$z}` | `1-4` |

### 高清卫星与遥感影像（34）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `208` | Google 卫星影像（无偏移 WGS84） | WGS84 (WebMercator) | Z1-21 | JPG | 1561ms | `https://mt{$serverpart}.google.com/vt/lyrs=s&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `210` | Google 卫星混合图（中文标注） | WGS84 (WebMercator) | Z1-21 | JPG | 1715ms | `https://mt{$serverpart}.google.com/vt/lyrs=y&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `211` | Google 卫星影像（火星坐标 GCJ-02） | GCJ-02 (火星墨卡托) | Z1-21 | JPG | 1594ms | `https://mt{$serverpart}.google.com/vt/lyrs=s&hl=zh-CN&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `212` | Google Earth 超清卫星（khms 自动追踪最新版） | WGS84 (WebMercator) | Z1-21 | JPG | 1691ms | `https://khms{$serverpart}.google.com/kh/v=1017&x={$x}&y={$y}&z={$z}` | `0-3` |
| `213` | Google 卫星混合图（火星坐标 GCJ-02） | GCJ-02 (火星墨卡托) | Z1-21 | JPG | 1644ms | `https://mt{$serverpart}.google.com/vt/lyrs=y&hl=zh-CN&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `214` | Esri ArcGIS 全球高清卫星影像 | WGS84 (WebMercator) | Z1-19 | JPG | 1563ms | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `215` | Esri ArcGIS Clarity 超清卫星影像 | WGS84 (WebMercator) | Z1-19 | JPG | 1648ms | `https://clarity.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `216` | Bing 必应高清卫星影像（自动追踪最新版） | WGS84 (WebMercator) | Z1-19 | JPG | 1816ms | `https://ecn.t{$serverpart}.tiles.virtualearth.net/tiles/a{$x}{$y}{$z}{4}.jpeg?g=15664` | `0-3` |
| `217` | Bing 必应卫星混合图（中文标注·自动追踪最新版） | WGS84 (WebMercator) | Z1-19 | JPG | 1737ms | `https://ecn.t{$serverpart}.tiles.virtualearth.net/tiles/h{$x}{$y}{$z}{4}.jpeg?g=15664&mkt=zh-CN` | `0-3` |
| `218` | Bing 必应最新动态卫星影像（免版本号永不过期） | WGS84 (WebMercator) | Z1-19 | JPG | 1802ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=A&n=z` | `0-3` |
| `219` | Bing 必应最新动态卫星混合路网（中文） | WGS84 (WebMercator) | Z1-19 | JPG | 1655ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=A,G,L&n=z` | `0-3` |
| `220` | EOX Sentinel-2 无云卫星影像 (2025) | WGS84 (WebMercator) | Z1-15 | JPG | 1973ms | `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/GoogleMapsCompatible/{$z}/{$y}/{$x}.jpg` | `-` |
| `221` | USGS 美国国家高清卫星影像 | WGS84 (WebMercator) | Z1-16 | JPG | 1640ms | `https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `468` | Arcgis_Clarity_World_Imagery | WGS84 (WebMercator) | Z1-20 | JPG | 3571ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer/tile/9598/{$z}/{$y}/{$x}` | `-` |
| `467` | Arcgis_World_Imagery_Firefly | WGS84 (WebMercator) | Z1-12 | JPG | 1180ms | `http://fly.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Firefly/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `222` | Bing卫星中文地名混合图（路网偏） | WGS84 (WebMercator) | Z1-18 | JPG | 1322ms | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=A,L&og=1429` | `-` |
| `237` | BING卫星图 | WGS84 (WebMercator) | Z1-18 | JPG | 1385ms | `http://ecn.dynamic.t{$serverpart}.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=en-us&it=A&shading=hill&n=z&cb=1` | `0-2` |
| `224` | Bing卫星英文地名混合图（地名偏） | WGS84 (WebMercator) | Z1-18 | JPG | 1417ms | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?it=A,L&og=1446&mkt=zh` | `-` |
| `223` | BING卫星路网英文地名混合图（路网偏） | WGS84 (WebMercator) | Z1-18 | JPG | 1398ms | `http://ecn.dynamic.t{$serverpart}.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=en-us&it=A,G,L&og=1419&n=z` | `0-2` |
| `225` | Esri Wayback 最新卫星影像 (2026-09-24) | WGS84 (WebMercator) | Z1-19 | PNG | 4019ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/63116/{$z}/{$y}/{$x}` | `-` |
| `226` | Esri Wayback 最新卫星影像 (2026-10-29) | WGS84 (WebMercator) | Z1-19 | PNG | 4128ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/43291/{$z}/{$y}/{$x}` | `-` |
| `227` | Esri Wayback 最新卫星影像 (2026-11-18) | WGS84 (WebMercator) | Z1-19 | PNG | 3242ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/3692/{$z}/{$y}/{$x}` | `-` |
| `228` | Esri.AntarcticImagery | WGS84 (WebMercator) | Z1-24 | PNG | 3261ms | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Antarctic_Imagery/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `229` | Esri.ArcticImagery | WGS84 (WebMercator) | Z1-24 | PNG | 2933ms | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Arctic_Imagery/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `230` | Google_TMS_11 | WGS84 (WebMercator) | Z1-18 | JPG | 3327ms | `https://www.google.cn/maps/vt?lyrs=s@189&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `231` | Google_TMS_12 | WGS84 (WebMercator) | Z1-18 | PNG | 3621ms | `https://www.google.cn/maps/vt?lyrs=y@189&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `232` | NASAGIBS.BlueMarble | WGS84 (WebMercator) | Z1-8 | JPG | 2265ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/GoogleMapsCompatible_Level8/{$z}/{$y}/{$x}.jpeg` | `-` |
| `233` | NASAGIBS.MEaSUREsIceVelocity3031 | WGS84 (WebMercator) | Z1-4 | PNG | 1403ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3031/best/MEaSUREs_Ice_Velocity_Antarctica/default/500m/{$z}/{$y}/{$x}` | `-` |
| `234` | NASAGIBS.MEaSUREsIceVelocity3413 | WGS84 (WebMercator) | Z1-4 | PNG | 1477ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3413/best/MEaSUREs_Ice_Velocity_Greenland/default/500m/{$z}/{$y}/{$x}` | `-` |
| `235` | NASAGIBS.ModisAquaBands721CR | WGS84 (WebMercator) | Z1-9 | JPG | 1370ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/MODIS_Aqua_CorrectedReflectance_Bands721/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpg` | `-` |
| `236` | NASAGIBS.ModisAquaTrueColorCR | WGS84 (WebMercator) | Z1-9 | JPG | 1445ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/MODIS_Aqua_CorrectedReflectance_TrueColor/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpg` | `-` |
| `238` | NASAGIBS.ModisTerraBands721CR | WGS84 (WebMercator) | Z1-9 | JPG | 1451ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/MODIS_Terra_CorrectedReflectance_Bands721/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpg` | `-` |
| `239` | NASAGIBS.ViirsTrueColorCR | WGS84 (WebMercator) | Z1-9 | JPG | 1744ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_SNPP_CorrectedReflectance_TrueColor/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpg` | `-` |
| `273` | 智图北京街区专题图 | GCJ-02 (火星墨卡托) | Z1-15 | PNG | 5519ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/Beijing_Block/MapServer/tile/{$z}/{$y}/{$x}` | `-` |

### 户外地形 / 等高线 / 徒步骑行（18）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `240` | 腾讯地形晕渲地图 | GCJ-02 (火星墨卡托) | Z1-14 | JPG | 1548ms | `https://p{$serverpart}.map.gtimg.com/demTiles/{$z}/{$x/16}/{$y!/16}/{$x}_{$y!}.jpg` | `0-3` |
| `241` | Google 地形等高线图（中文） | WGS84 (WebMercator) | Z1-16 | JPG | 1499ms | `https://mt{$serverpart}.google.com/vt/lyrs=p&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `242` | OpenTopoMap 户外等高线地形图 | WGS84 (WebMercator) | Z1-17 | PNG | 2230ms | `https://{$serverpart}.tile.opentopomap.org/{$z}/{$x}/{$y}.png` | `a-c` |
| `243` | CyclOSM 户外骑行与等高线图 | WGS84 (WebMercator) | Z1-20 | PNG | 2203ms | `https://{$serverpart}.tile-cyclosm.openstreetmap.fr/cyclosm/{$z}/{$x}/{$y}.png` | `a-c` |
| `244` | Esri World Topo 全球地形图 | WGS84 (WebMercator) | Z1-19 | JPG | 1417ms | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `245` | Esri NatGeo 国家地理经典地图 | WGS84 (WebMercator) | Z1-16 | JPG | 1483ms | `https://server.arcgisonline.com/ArcGIS/rest/services/NatGeo_World_Map/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `246` | Esri 全球山体阴影（Hillshade） | WGS84 (WebMercator) | Z1-16 | JPG | 1633ms | `https://server.arcgisonline.com/ArcGIS/rest/services/Elevation/World_Hillshade/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `247` | USGS 美国国家地形等高线图 | WGS84 (WebMercator) | Z1-16 | JPG | 2077ms | `https://basemap.nationalmap.gov/arcgis/rest/services/USGSTopo/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `248` | api.thunderforest.com / cycle | WGS84 (WebMercator) | Z1-18 | PNG | 2628ms | `https://api.thunderforest.com/cycle/{$z}/{$x}/{$y}.png` | `-` |
| `249` | api.thunderforest.com / outdoors | WGS84 (WebMercator) | Z1-18 | PNG | 2562ms | `https://api.thunderforest.com/outdoors/{$z}/{$x}/{$y}.png` | `-` |
| `490` | Arcgis_World_Physical_Map | WGS84 (WebMercator) | Z1-8 | JPG | 3180ms | `http://services.arcgisonline.com/arcgis/rest/services/World_Physical_Map/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `491` | Arcgis_World_Shaded_Relief | WGS84 (WebMercator) | Z1-8 | JPG | 3111ms | `http://services.arcgisonline.com/arcgis/rest/services/World_Shaded_Relief/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `492` | Arcgis_World_Terrain_Base | WGS84 (WebMercator) | Z1-13 | JPG | 2502ms | `http://services.arcgisonline.com/arcgis/rest/services/World_Terrain_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `250` | Bing地形图 | GCJ-02 (火星墨卡托) | Z1-18 | JPG | 1558ms | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,LC,BX,RL&shading=t&n=z&og=1526&cstl=vb&o=webp` | `-` |
| `251` | NASAGIBS.ASTER_GDEM_Greyscale_Shaded_Relief | WGS84 (WebMercator) | Z1-12 | JPG | 2296ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/ASTER_GDEM_Greyscale_Shaded_Relief/default/GoogleMapsCompatible_Level12/{$z}/{$y}/{$x}.jpg` | `-` |
| `252` | UN.ClearMap | WGS84 (WebMercator) | Z1-18 | PNG | 2740ms | `https://geoservices.un.org/arcgis/rest/services/ClearMap_WebTopo/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `270` | 智图山体阴影专题图 | WGS84 (WebMercator) | Z1-10 | PNG | 512ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/hillshade/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `253` | 腾讯地形图 | GCJ-02 (火星墨卡托) | Z1-18 | JPG | 194ms | `http://p{$serverpart}.map.gtimg.com/demTiles/{$z}/{$x/16}/{$y/16}/{$x}_{$y}.jpg` | `0-3` |

### 全球矢量底图 / 暗黑极简（31）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `254` | Google 电子路网地图（中文） | WGS84 (WebMercator) | Z1-21 | PNG | 1800ms | `https://mt{$serverpart}.google.com/vt/lyrs=m&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `255` | Google 经典路网街道图（中文 lyrs=r） | WGS84 (WebMercator) | Z1-21 | PNG | 1820ms | `https://mt{$serverpart}.google.com/vt/lyrs=r&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `256` | Bing 必应最新动态中文路网地形（国内直连） | WGS84 (WebMercator) | Z1-19 | JPG | 1554ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,L&shading=hill&n=z` | `0-3` |
| `257` | Bing 必应最新暗黑中文路网图（国内直连） | WGS84 (WebMercator) | Z1-19 | PNG | 1729ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,L&cstl=vbd&n=z` | `0-3` |
| `258` | Bing 必应最新浅灰极简路网图 | WGS84 (WebMercator) | Z1-19 | PNG | 2124ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,L&cstl=vb&n=z` | `0-3` |
| `259` | Bing 必应矢量街道图（中文·自动追踪最新版） | WGS84 (WebMercator) | Z1-19 | PNG | 1918ms | `https://ecn.t{$serverpart}.tiles.virtualearth.net/tiles/r{$x}{$y}{$z}{4}.jpeg?g=15664&mkt=zh-CN` | `0-3` |
| `260` | OpenStreetMap 标准矢量图 | WGS84 (WebMercator) | Z1-19 | PNG | 1675ms | `https://tile.openstreetmap.org/{$z}/{$x}/{$y}.png` | `-` |
| `261` | OSM Humanitarian 人道主义高清图 | WGS84 (WebMercator) | Z1-19 | PNG | 2493ms | `https://{$serverpart}.tile.openstreetmap.fr/hot/{$z}/{$x}/{$y}.png` | `a-c` |
| `262` | CartoDB Voyager 现代彩色底图 | WGS84 (WebMercator) | Z1-20 | PNG | 1636ms | `https://{$serverpart}.basemaps.cartocdn.com/rastertiles/voyager/{$z}/{$x}/{$y}.png` | `a-d` |
| `263` | CartoDB Positron 极简浅灰底图 | WGS84 (WebMercator) | Z1-20 | PNG | 1572ms | `https://{$serverpart}.basemaps.cartocdn.com/light_all/{$z}/{$x}/{$y}.png` | `a-d` |
| `264` | CartoDB Dark Matter 极简暗黑底图 | WGS84 (WebMercator) | Z1-20 | PNG | 1462ms | `https://{$serverpart}.basemaps.cartocdn.com/dark_all/{$z}/{$x}/{$y}.png` | `a-d` |
| `265` | api.thunderforest.com / landscape | WGS84 (WebMercator) | Z1-18 | PNG | 2334ms | `https://api.thunderforest.com/landscape/{$z}/{$x}/{$y}.png` | `-` |
| `266` | api.thunderforest.com / transport | WGS84 (WebMercator) | Z1-18 | PNG | 2106ms | `https://api.thunderforest.com/transport/{$z}/{$x}/{$y}.png` | `-` |
| `479` | Arcgis_World_Dark_Gray_Base | WGS84 (WebMercator) | Z1-16 | JPG | 2547ms | `http://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `477` | Arcgis_World_Light_Gray_Base | WGS84 (WebMercator) | Z1-18 | JPG | 2454ms | `http://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `463` | Arcgis_World_Ocean_Base | WGS84 (WebMercator) | Z1-16 | JPG | 2496ms | `http://services.arcgisonline.com/arcgis/rest/services/Ocean/World_Ocean_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `476` | Arcgis_World_Street_Map | WGS84 (WebMercator) | Z1-22 | JPG | 1644ms | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `267` | Bing夜景图 | GCJ-02 (火星墨卡托) | Z1-18 | JPG | 1268ms | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,LC,BX,RL&n=z&og=1526&cstl=vbd` | `-` |
| `268` | Esri.ArcticOceanBase | WGS84 (WebMercator) | Z1-24 | PNG | 2592ms | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Arctic_Ocean_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `269` | Google_TMS_10 | WGS84 (WebMercator) | Z1-18 | PNG | 2724ms | `https://www.google.cn/maps/vt?lyrs=m@189&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `271` | map.atownsend.org.uk / hot | WGS84 (WebMercator) | Z1-18 | PNG | 1741ms | `https://map.atownsend.org.uk/hot/{$z}/{$x}/{$y}.png` | `-` |
| `272` | OpenStreetMap公共交通地图 | WGS84 (WebMercator) | Z1-19 | PNG | 3357ms | `http://tileserver.memomaps.de/tilegen/{$z}/{$x}/{$y}.png` | `-` |
| `274` | tile.memomaps.de / tilegen | WGS84 (WebMercator) | Z1-18 | PNG | 2121ms | `https://tile.memomaps.de/tilegen/{$z}/{$x}/{$y}.png` | `-` |
| `275` | tile.openstreetmap.be / osmbe | WGS84 (WebMercator) | Z1-18 | PNG | 1713ms | `https://tile.openstreetmap.be/osmbe/{$z}/{$x}/{$y}.png` | `-` |
| `276` | tile.openstreetmap.de / tiles | WGS84 (WebMercator) | Z1-18 | PNG | 2146ms | `https://tile.openstreetmap.de/{$z}/{$x}/{$y}.png` | `-` |
| `277` | tile.openstreetmap.fr / osmfr | WGS84 (WebMercator) | Z1-18 | PNG | 2026ms | `https://{$serverpart}.tile.openstreetmap.fr/osmfr/{$z}/{$x}/{$y}.png` | `a-c` |
| `278` | tile.osm.ch / osm-swiss-style | WGS84 (WebMercator) | Z1-18 | PNG | 2225ms | `https://tile.osm.ch/osm-swiss-style/{$z}/{$x}/{$y}.png` | `-` |
| `279` | tile.osm.ch / switzerland | WGS84 (WebMercator) | Z1-18 | PNG | 2179ms | `https://tile.osm.ch/switzerland/{$z}/{$x}/{$y}.png` | `-` |
| `280` | 智图GeoQ_TMS_17 | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 5626ms | `https://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/WorldHydroMap/MapServer/tile/{$z}/{$y}/{$x}` | `0-7` |
| `281` | 東京図測量原図(農林機構) | WGS84 (WebMercator) | Z0-17 | JPG | 2141ms | `https://boiledorange73.sakura.ne.jp/ws/tile/Tokyo5000-900913/{$z}/{$x}/{$y}.jpg` | `-` |
| `282` | 迅速測図(農林機構) | WGS84 (WebMercator) | Z0-17 | JPG | 2030ms | `https://boiledorange73.sakura.ne.jp/ws/tile/Kanto_Rapid-900913/{$z}/{$x}/{$y}.jpg` | `-` |

### 透明叠加图层（路网 / 铁路 / 海图 / 境界）（33）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `283` | 高德路网标注（透明叠加） | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 3398ms | `http://webst0{$serverpart}.is.autonavi.com/appmaptile?style=8&x={$x}&y={$y}&z={$z}` | `1-4` |
| `284` | 高德纯路网无文字（透明叠加） | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 5476ms | `http://wprd0{$serverpart}.is.autonavi.com/appmaptile?x={$x}&y={$y}&z={$z}&lang=zh_cn&size=1&scl=2&style=8` | `1-4` |
| `285` | 天地图影像中文注记（透明叠加·WGS84） | WGS84 (WebMercator) | Z1-18 | PNG | 5394ms | `http://t{$serverpart}.tianditu.gov.cn/DataServer?T=cia_w&tk=915de993ea6873664830bf5d8217723c&x={$x}&y={$y}&l={$z}` | `0-7` |
| `286` | 腾讯纯道路骨架（透明叠加） | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 1427ms | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=2&version=255` | `0-3` |
| `287` | 腾讯路网地名标注（透明叠加） | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 1214ms | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=3&version=255` | `0-3` |
| `288` | Google 纯路网地名注记（透明叠加·GCJ-02） | GCJ-02 (火星墨卡托) | Z1-20 | PNG | 1469ms | `https://mt{$serverpart}.google.com/vt/lyrs=h&hl=zh-CN&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `289` | Google 纯路网地名注记（透明叠加·WGS84） | WGS84 (WebMercator) | Z1-20 | PNG | 1577ms | `https://mt{$serverpart}.google.com/vt/lyrs=h&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `290` | CartoDB Dark 暗黑透明地名注记（叠加层） | WGS84 (WebMercator) | Z1-20 | PNG | 1354ms | `https://{$serverpart}.basemaps.cartocdn.com/dark_only_labels/{$z}/{$x}/{$y}.png` | `a-d` |
| `291` | CartoDB Voyager 透明地名路网注记（叠加层） | WGS84 (WebMercator) | Z1-20 | PNG | 1355ms | `https://{$serverpart}.basemaps.cartocdn.com/rastertiles/voyager_only_labels/{$z}/{$x}/{$y}.png` | `a-d` |
| `292` | Esri 全球地名与境界标注（透明叠加） | WGS84 (WebMercator) | Z1-19 | PNG | 1457ms | `https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `293` | Esri 全球透明交通路网（透明叠加） | WGS84 (WebMercator) | Z1-19 | PNG | 1644ms | `https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Transportation/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `294` | OpenSeaMap 全球航海海图（透明叠加） | WGS84 (WebMercator) | Z1-18 | PNG | 2154ms | `https://tiles.openseamap.org/seamark/{$z}/{$x}/{$y}.png` | `-` |
| `295` | Waymarked Trails 徒步路线（透明叠加） | WGS84 (WebMercator) | Z1-18 | PNG | 2097ms | `https://tile.waymarkedtrails.org/hiking/{$z}/{$x}/{$y}.png` | `-` |
| `296` | Waymarked Trails 骑行路线（透明叠加） | WGS84 (WebMercator) | Z1-18 | PNG | 2206ms | `https://tile.waymarkedtrails.org/cycling/{$z}/{$x}/{$y}.png` | `-` |
| `462` | Arcgis World_Navigation_Charts | WGS84 (WebMercator) | Z1-12 | PNG | 2674ms | `http://services.arcgisonline.com/arcgis/rest/services/Specialty/World_Navigation_Charts/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `485` | Arcgis_World_Boundaries_and_Places_Alternate备用 | WGS84 (WebMercator) | Z1-12 | PNG | 2493ms | `http://services.arcgisonline.com/arcgis/rest/services/Reference/World_Boundaries_and_Places_Alternate/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `480` | Arcgis_World_Dark_Gray_Reference | WGS84 (WebMercator) | Z1-18 | PNG | 2406ms | `http://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `478` | Arcgis_World_Light_Gray_Reference | WGS84 (WebMercator) | Z1-18 | PNG | 2549ms | `http://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Light_Gray_Reference/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `464` | Arcgis_World_Ocean_Reference | WGS84 (WebMercator) | Z1-16 | PNG | 2450ms | `http://services.arcgisonline.com/arcgis/rest/services/Ocean/World_Ocean_Reference/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `487` | Arcgis_World_Reference_Overlay | WGS84 (WebMercator) | Z1-13 | PNG | 2949ms | `http://services.arcgisonline.com/arcgis/rest/services/Reference/World_Reference_Overlay/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `297` | Esri.ArcticOceanReference | WGS84 (WebMercator) | Z1-24 | PNG | 2347ms | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Arctic_Ocean_Reference/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `298` | Strava.All | WGS84 (WebMercator) | Z1-15 | PNG | 2333ms | `https://heatmap-external-a.strava.com/tiles/all/hot/{$z}/{$x}/{$y}.png` | `-` |
| `299` | Strava.Ride | WGS84 (WebMercator) | Z1-15 | PNG | 2216ms | `https://heatmap-external-a.strava.com/tiles/ride/hot/{$z}/{$x}/{$y}.png` | `-` |
| `300` | Strava.Run | WGS84 (WebMercator) | Z1-15 | PNG | 1848ms | `https://heatmap-external-a.strava.com/tiles/run/bluered/{$z}/{$x}/{$y}.png` | `-` |
| `301` | Strava.Water | WGS84 (WebMercator) | Z1-15 | PNG | 1385ms | `https://heatmap-external-a.strava.com/tiles/water/blue/{$z}/{$x}/{$y}.png` | `-` |
| `302` | Strava.Winter | WGS84 (WebMercator) | Z1-15 | PNG | 1650ms | `https://heatmap-external-a.strava.com/tiles/winter/hot/{$z}/{$x}/{$y}.png` | `-` |
| `303` | tile.waymarkedtrails.org / riding | WGS84 (WebMercator) | Z1-18 | PNG | 2083ms | `https://tile.waymarkedtrails.org/riding/{$z}/{$x}/{$y}.png` | `-` |
| `304` | 智图世界水系无注记专题图 | GCJ-02 (火星墨卡托) | Z1-10 | PNG | 5371ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/hydrogrphic_net_symbolonly/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `305` | 智图世界水系标注专题图 | GCJ-02 (火星墨卡托) | Z1-10 | PNG | 5126ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/hydrogrphic_net_labelonly/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `306` | 智图植被专题图 | GCJ-02 (火星墨卡托) | Z1-10 | PNG | 233ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/vegetation/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `307` | 智图海洋专题图 | GCJ-02 (火星墨卡托) | Z1-10 | PNG | 225ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/ocean/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `308` | 智图行政区域 | GCJ-02 (火星墨卡托) | Z1-10 | PNG | 375ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/administrative_division_boundaryandlabel/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `309` | 腾讯路网小字体 | GCJ-02 (火星墨卡托) | Z1-18 | PNG | 5571ms | `http://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y}&styleid=2&version=110` | `0-3` |

### 港澳台与亚太 / 欧美官方测绘（27）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `310` | 台湾通用电子地图（NLSC 官方） | WGS84 (WebMercator) | Z1-20 | PNG | 2125ms | `https://wmts.nlsc.gov.tw/wmts/EMAP/default/GoogleMapsCompatible/{$z}/{$y}/{$x}` | `-` |
| `311` | 台湾正射影像卫星图（NLSC 官方） | WGS84 (WebMercator) | Z1-20 | JPG | 2256ms | `https://wmts.nlsc.gov.tw/wmts/PHOTO2/default/GoogleMapsCompatible/{$z}/{$y}/{$x}` | `-` |
| `312` | 香港地政总署矢量底图（LandsD） | WGS84 (WebMercator) | Z1-20 | PNG | 2181ms | `https://mapapi.geodata.gov.hk/gs/api/v1.0.0/xyz/basemap/wgs84/{$z}/{$x}/{$y}.png` | `-` |
| `313` | 香港地政总署航拍影像（LandsD） | WGS84 (WebMercator) | Z1-19 | PNG | 2710ms | `https://mapapi.geodata.gov.hk/gs/api/v1.0.0/xyz/imagery/wgs84/{$z}/{$x}/{$y}.png` | `-` |
| `314` | 香港地政总署中文标注（透明叠加） | WGS84 (WebMercator) | Z1-20 | PNG | 1608ms | `https://mapapi.geodata.gov.hk/gs/api/v1.0.0/xyz/label/hk/tc/wgs84/{$z}/{$x}/{$y}.png` | `-` |
| `315` | 日本国土地理院标准地图（GSI） | WGS84 (WebMercator) | Z2-18 | PNG | 2197ms | `https://cyberjapandata.gsi.go.jp/xyz/std/{$z}/{$x}/{$y}.png` | `-` |
| `316` | 日本国土地理院航拍影像（GSI SeamlessPhoto） | WGS84 (WebMercator) | Z2-18 | JPG | 1994ms | `https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{$z}/{$x}/{$y}.jpg` | `-` |
| `317` | 日本国土地理院阴影起伏图（GSI Hillshade） | WGS84 (WebMercator) | Z2-16 | PNG | 1921ms | `https://cyberjapandata.gsi.go.jp/xyz/hillshademap/{$z}/{$x}/{$y}.png` | `-` |
| `318` | 新加坡 OneMap 官方标准地图 | WGS84 (WebMercator) | Z11-19 | PNG | 2207ms | `https://www.onemap.gov.sg/maps/tiles/Default/{$z}/{$x}/{$y}.png` | `-` |
| `319` | 瑞士 SwissTopo 官方地形图 | WGS84 (WebMercator) | Z2-18 | JPG | 1808ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.pixelkarte-farbe/default/current/3857/{$z}/{$x}/{$y}.jpeg` | `-` |
| `320` | 瑞士 SwissTopo 官方航拍影像 | WGS84 (WebMercator) | Z2-19 | JPG | 1642ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.swissimage/default/current/3857/{$z}/{$x}/{$y}.jpeg` | `-` |
| `321` | SwissFederalGeoportal.JourneyThroughTime | WGS84 (WebMercator) | Z2-18 | PNG | 2345ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.zeitreihen/default/18641231/3857/{$z}/{$x}/{$y}.png` | `-` |
| `322` | SwissFederalGeoportal.NationalMapGrey | WGS84 (WebMercator) | Z2-18 | JPG | 1999ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.pixelkarte-grau/default/current/3857/{$z}/{$x}/{$y}.jpeg` | `-` |
| `323` | 地理院タイル(English) | WGS84 (WebMercator) | Z5-11 | PNG | 2063ms | `https://cyberjapandata.gsi.go.jp/xyz/english/{$z}/{$x}/{$y}.png` | `-` |
| `324` | 地理院タイル(土地利用図) | WGS84 (WebMercator) | Z11-14 | PNG | 2514ms | `https://cyberjapandata.gsi.go.jp/xyz/lum200k/{$z}/{$x}/{$y}.png` | `-` |
| `325` | 地理院タイル(淡色地図) | WGS84 (WebMercator) | Z2-18 | PNG | 2218ms | `https://cyberjapandata.gsi.go.jp/xyz/pale/{$z}/{$x}/{$y}.png` | `-` |
| `326` | 地理院タイル(白地図) | WGS84 (WebMercator) | Z5-14 | PNG | 1699ms | `https://cyberjapandata.gsi.go.jp/xyz/blank/{$z}/{$x}/{$y}.png` | `-` |
| `327` | 地理院タイル(空中写真:1936年～1942年\|東京23区) | WGS84 (WebMercator) | Z13-18 | PNG | 2015ms | `https://cyberjapandata.gsi.go.jp/xyz/ort_riku10/{$z}/{$x}/{$y}.png` | `-` |
| `328` | 地理院タイル(空中写真:1945～1950年) | WGS84 (WebMercator) | Z15-17 | PNG | 2019ms | `https://cyberjapandata.gsi.go.jp/xyz/ort_USA10/{$z}/{$x}/{$y}.png` | `-` |
| `329` | 地理院タイル(空中写真:1961～1964年) | WGS84 (WebMercator) | Z15-17 | PNG | 2019ms | `https://cyberjapandata.gsi.go.jp/xyz/ort_old10/{$z}/{$x}/{$y}.png` | `-` |
| `330` | 地理院タイル(空中写真:1974～1978年) | WGS84 (WebMercator) | Z10-17 | JPG | 1809ms | `https://cyberjapandata.gsi.go.jp/xyz/gazo1/{$z}/{$x}/{$y}.jpg` | `-` |
| `331` | 地理院タイル(空中写真:1979～1983年) | WGS84 (WebMercator) | Z15-17 | JPG | 1676ms | `https://cyberjapandata.gsi.go.jp/xyz/gazo2/{$z}/{$x}/{$y}.jpg` | `-` |
| `332` | 地理院タイル(空中写真:1984～1986年) | WGS84 (WebMercator) | Z15-17 | JPG | 1728ms | `https://cyberjapandata.gsi.go.jp/xyz/gazo3/{$z}/{$x}/{$y}.jpg` | `-` |
| `333` | 地理院タイル(空中写真:1988～1990年) | WGS84 (WebMercator) | Z15-17 | JPG | 1726ms | `https://cyberjapandata.gsi.go.jp/xyz/gazo4/{$z}/{$x}/{$y}.jpg` | `-` |
| `334` | 地理院タイル(空中写真:電子国土基本図) | WGS84 (WebMercator) | Z2-18 | JPG | 1705ms | `https://cyberjapandata.gsi.go.jp/xyz/ort/{$z}/{$x}/{$y}.jpg` | `-` |
| `335` | 地理院タイル(色別標高図) | WGS84 (WebMercator) | Z5-15 | PNG | 1912ms | `https://cyberjapandata.gsi.go.jp/xyz/relief/{$z}/{$x}/{$y}.png` | `-` |
| `336` | 地理院タイル(都市圏活断層図) | WGS84 (WebMercator) | Z11-16 | PNG | 2248ms | `https://cyberjapandata.gsi.go.jp/xyz/afm/{$z}/{$x}/{$y}.png` | `-` |

### 天地图与国内省市政务节点（14）

| MapID | 图源名称 | 坐标系 | 级别 | 格式 | 延迟 | 奥维 URL 模板 | 主机编号 |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `421` | 天地图中国近海海洋等深面 | WGS84 (WebMercator) | Z1-18 | PNG | 1383ms | `http://t{$serverpart}.tianditu.gov.cn/shuishen_w/wmts?tk=915de993ea6873664830bf5d8217723c&SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=shuishen&STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&transparent=true&TILEMATRIX={$z}&TILEROW={$y}&TILECOL={$x}` | `0-6` |
| `410` | 天地图地形底图球面墨卡托投影 | WGS84 (WebMercator) | Z1-18 | JPG | 240ms | `http://t{$serverpart}.tianditu.gov.cn/DataServer?T=ter_w&tk=bd4db1e806f3089bf333fd83c2e40685&x={$x}&y={$y}&l={$z}` | `0-6` |
| `413` | 天地图境界（省级以上）经纬度投影 | CGCS2000/WGS84 (经纬度) | Z1-10 | PNG | 174ms | `http://t{$serverpart}.tianditu.gov.cn/DataServer?T=ibo_c&tk=dd32148a58cdbe73ea4dec079b2cc10a&x={$x}&y={$y}&l={$z}` | `0-6` |
| `406` | 天地图影像底图球面墨卡托投影 | WGS84 (WebMercator) | Z1-18 | JPG | 253ms | `http://t{$serverpart}.tianditu.gov.cn/DataServer?T=img_w&tk=4267820f43926eaf808d61dc07269beb&x={$x}&y={$y}&l={$z}` | `0-6` |
| `407` | 天地图影像注记经纬度投影 | CGCS2000/WGS84 (经纬度) | Z1-18 | PNG | 364ms | `http://t{$serverpart}.tianditu.gov.cn/DataServer?T=cia_c&tk=d5b24677cd5d66023be61f408eeaf45a&x={$x}&y={$y}&l={$z}` | `0-6` |
| `442` | 天地图江苏省影像图 | CGCS2000/WGS84 (经纬度) | Z1-21 | JPG | 22871ms | `http://jiangsu.tianditu.gov.cn/mapjs2/rest/services/MapJS/js_yxdt_latest/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `446` | 天地图江苏省影像图2016 | CGCS2000/WGS84 (经纬度) | Z1-21 | JPG | 13261ms | `http://jiangsu.tianditu.gov.cn/mapjs2/rest/services/MapJS/js_yxdt_2016/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `445` | 天地图江苏省影像图2018 | CGCS2000/WGS84 (经纬度) | Z1-21 | JPG | 11354ms | `http://jiangsu.tianditu.gov.cn/mapjs2/rest/services/MapJS/js_yxdt_2018/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `443` | 天地图江苏省影像注记 | CGCS2000/WGS84 (经纬度) | Z1-21 | PNG | 834ms | `http://jiangsu.tianditu.gov.cn/mapjs2/rest/services/MapJS/js_yxzj_latest/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `402` | 天地图矢量底图球面墨卡托投影 | WGS84 (WebMercator) | Z1-18 | PNG | 374ms | `http://t{$serverpart}.tianditu.gov.cn/DataServer?T=vec_w&tk=95f9ccab2e663ea84e7ebb8d386c0e67&x={$x}&y={$y}&l={$z}` | `0-6` |
| `401` | 天地图矢量底图经纬度投影 | CGCS2000/WGS84 (经纬度) | Z1-18 | PNG | 360ms | `http://t{$serverpart}.tianditu.gov.cn/DataServer?T=vec_c&tk=4d31097b672c8fd94163bd51c5d62f68&x={$x}&y={$y}&l={$z}` | `0-6` |
| `431` | 极夜蓝风格江苏省矢量地图 | CGCS2000/WGS84 (经纬度) | Z1-18 | PNG | 552ms | `http://218.2.231.245/historyraster/rest/services/historyVector/js_sldt_blue/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `433` | 浅灰色风格江苏省矢量地图 | CGCS2000/WGS84 (经纬度) | Z1-18 | PNG | 492ms | `http://218.2.231.245/historyraster/rest/services/historyVector/js_sldt_grey/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `432` | 蓝黑色风格江苏省矢量地图 | CGCS2000/WGS84 (经纬度) | Z1-18 | PNG | 1116ms | `http://218.2.231.245/historyraster/rest/services/historyVector/js_sldt_black/MapServer/tile/{$z}/{$y}/{$x}` | `-` |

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

### 🔄 自动历寻与每日更新机制
- **多渠道自动发现**：每日定时通过 GitHub Search API 检索新更新的 `.ovmap` / QGIS XML / JSON / 瓦片清单仓库，并同步拉取 OpenStreetMap Wiki 瓦片目录与 Esri World Imagery Wayback 最新卫星影像发布。
- **安全与防误删保障**：内置 SSRF 内网地址拦截、私有 Token 自动过滤与脱敏、历史存活池保底回测以及每日增删差异审计（[`dist/changelog.json`](dist/changelog.json)）。
- **自定义发现种子**：编辑 [`data/discovery_seeds.json`](data/discovery_seeds.json) 即可追加自定义 GitHub 检索词或公开网页图源地址。

---

## ⚠️ 免责声明

- 本仓库仅收录互联网公开可访问的在线瓦片图源地址与开源社区配置，不托管、不代理、不存储任何地图瓦片数据。
- 部分境外图源（如 Google、部分海外节点）受网络环境影响，国内访问速度可能随网络条件变化；请严格遵守各图源服务商的 Terms of Service 及当地测绘法规，仅限个人学习、户外探索与非商业研究用途。
