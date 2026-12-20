![Ovital Map Sources · 奥维互动地图图源订阅](docs/readme/cover.svg)

# 奥维互动地图图源订阅

![收录图源](https://img.shields.io/badge/Sources-247-brightgreen?style=flat-square) ![Updated](https://img.shields.io/badge/Updated-2026-12-20-blue?style=flat-square) [![CI Tests](https://github.com/QingYan1012/ovital-map-sources/actions/workflows/ci.yml/badge.svg)](https://github.com/QingYan1012/ovital-map-sources/actions/workflows/ci.yml) [![MIT](https://img.shields.io/badge/License-MIT-52657f?style=flat-square)](LICENSE)

按地区和用途查找卫星影像、路网、地形及历史地图。奥维用户可扫码导入，脚本和 QGIS 用户可直接下载配置。

**[在线选图](https://qingyan1012.github.io/ovital-map-sources/) · [常用二维码](#common-qr) · [下载二维码包](dist/recommended-qr.zip) · [订阅地址](#download) · [导入教程](#import)**

[图源清单](#sources) · [测活统计](#status) · [常见问题](#faq) · [更新日志](#changes)

| 收录图源 | 国内候选 | 海外线路 | 图源分类 |
| ---: | ---: | ---: | ---: |
| **247** | **84** | **163** | **7** |

[场景推荐](#picks) · [质量记录](#quality) · [坐标与叠加](#coordinates) · [故障排查](#faq)

<a id="quick-start"></a>

## 🚀 快速开始

1. **选图**　打开[在线管理页面](https://qingyan1012.github.io/ovital-map-sources/)选取图源。
2. **扫码**　先扫路网或注记，再扫配套底图。单层地图只需扫一次。
3. **检查**　在奥维里切换到新底图，放大到熟悉的路口。如有偏移，先核对两层的[坐标系](#faq)。

<a id="common-qr"></a>

## 📱 常用图源二维码

点击二维码查看原图。组合地图先扫左侧路网或注记，再扫对应底图。单层地图只扫一张。

编号相近的路网不能互换。每个编号只需导入一次，境外服务的可用性取决于所在网络。

### 高德 · GCJ-02

| 801 高德路网 | 800 高德卫星 | 201 高德电子地图 |
| :---: | :---: | :---: |
| [<img src="dist/qr/google-road-overlay/801.png" width="195" alt="801 高德路网 GCJ-02">](dist/qr/google-road-overlay/801.png)<br>GCJ-02 · 先扫 | [<img src="dist/qr/google-road-overlay/800.png" width="207" alt="800 高德卫星 GCJ-02">](dist/qr/google-road-overlay/800.png)<br>GCJ-02 · 先扫 801 | [<img src="dist/qr/common/201.png" width="183" alt="201 高德电子地图 GCJ-02">](dist/qr/common/201.png)<br>GCJ-02 · 单层 |

### 全球影像 · WGS84

| 803 Esri 地名注记 | 802 Esri 卫星 | 804 Bing 卫星 |
| :---: | :---: | :---: |
| [<img src="dist/qr/google-road-overlay/803.png" width="207" alt="803 Esri 地名注记 WGS84">](dist/qr/google-road-overlay/803.png)<br>WGS84 · 先扫 | [<img src="dist/qr/google-road-overlay/802.png" width="207" alt="802 Esri 卫星 WGS84">](dist/qr/google-road-overlay/802.png)<br>WGS84 · 先扫 803 | [<img src="dist/qr/google-road-overlay/804.png" width="207" alt="804 Bing 卫星 WGS84">](dist/qr/google-road-overlay/804.png)<br>WGS84 · 先扫 803 |

### 谷歌 · WGS84

| 811 谷歌路网 | 810 谷歌卫星 | 812 谷歌混合 |
| :---: | :---: | :---: |
| [<img src="dist/qr/google-road-overlay/811.png" width="195" alt="811 谷歌路网 WGS84">](dist/qr/google-road-overlay/811.png)<br>WGS84 · 先扫 | [<img src="dist/qr/google-road-overlay/810.png" width="195" alt="810 谷歌卫星 WGS84">](dist/qr/google-road-overlay/810.png)<br>WGS84 · 先扫 811 | [<img src="dist/qr/google-road-overlay/812.png" width="195" alt="812 谷歌混合 WGS84">](dist/qr/google-road-overlay/812.png)<br>WGS84 · 单层 |

### 谷歌与高德 · GCJ-02

| 821 高德路网 | 820 谷歌卫星 | 822 谷歌混合 |
| :---: | :---: | :---: |
| [<img src="dist/qr/google-road-overlay/821.png" width="195" alt="821 高德路网 GCJ-02">](dist/qr/google-road-overlay/821.png)<br>GCJ-02 · 先扫 | [<img src="dist/qr/google-road-overlay/820.png" width="207" alt="820 谷歌卫星 GCJ-02">](dist/qr/google-road-overlay/820.png)<br>GCJ-02 · 先扫 821 | [<img src="dist/qr/google-road-overlay/822.png" width="195" alt="822 谷歌混合 GCJ-02">](dist/qr/google-road-overlay/822.png)<br>GCJ-02 · 单层 |

### 卫星与路网组合

| 底图 | 先扫 | 再扫 |
| --- | :---: | :---: |
| 高德卫星 · GCJ-02 | 801 | 800 |
| Esri 卫星 · WGS84 | 803 | 802 |
| Bing 卫星 · WGS84 | 803 | 804 |
| 谷歌卫星 · WGS84 | 811 | 810 |
| 谷歌卫星 · GCJ-02 | 821 | 820 |

[查看各平台导入步骤](#import) · [更多图源](#sources) · [下载与订阅](#download)

<a id="picks"></a>

## 按用途选图

在[在线管理页](https://qingyan1012.github.io/ovital-map-sources/)查找图名并扫码。表内编号对应全量订阅，与上方卫星组合编号分开使用。

| 场景 | 编号与图源 | 选择依据 |
| --- | --- | --- |
| 日常浏览 | 202 · 高德标准电子地图（wprd）<br>GCJ-02 (火星墨卡托) | 入选精品包 |
| 快速预览 | 217 · Bing 必应高清卫星影像（自动追踪最新版）<br>WGS84 (WebMercator) | 海外单次延迟最低的候选底图 |
| 卫星影像 | 210 · Google 卫星影像（无偏移 WGS84）<br>WGS84 (WebMercator) | 查看地物纹理 |
| 地物比对 | 216 · Esri ArcGIS Clarity 超清卫星影像<br>WGS84 (WebMercator) | 有区域相对配准通过记录 |
| 户外地形 | 277 · 腾讯地形晕渲地图<br>GCJ-02 (火星墨卡托) | 查看地形起伏 |
| 历史对比 | 225 · Esri Wayback 历史卫星影像 (2026-09-24)<br>WGS84 (WebMercator) | 按影像日期选择 |
| 夜间浏览 | 205 · 腾讯暗黑电子地图<br>GCJ-02 (火星墨卡托) | 暗色底图 |
| 透明路网 | 343 · 腾讯纯道路骨架（透明叠加）<br>GCJ-02 (火星墨卡托) | 叠加到同坐标系底图 |

除快速预览外，同类候选按[现有质量评分](dist/quality.json)优先选取。排除宽限期和已标记异常的图源。

<a id="import"></a>

## 📱 扫码导入

- **电脑**　打开「自定义地图 → 自定义地图管理 → 扫描二维码」，选择保存的二维码图片。
- **Android**　用奥维的扫码入口扫描另一台设备上的二维码。若支持相册识别，也可选取已下载的原图。
- **iOS**　先保存二维码原图，使用奥维扫码入口选取图片。若版本不支持相册识别，请改扫另一块屏幕。

<details><summary>多图层导入顺序与 QGIS 配置</summary>

1. 解压二维码包，按编号逐张导入叠加层。只需导入一次共用的路网。
2. 再导入底图，逐个打开检查。编号已经存在时，先核对名称和坐标系。
3. QGIS 用户可从[下载区](#download)取得 XML，在浏览器面板的 XYZ Tiles 连接菜单中导入，再双击图层。

</details>

使用[二维码包](dist/recommended-qr.zip)时，先导入 `1-overlays`，再导入 `2-maps`。每个图层只导入一次。

<a id="download"></a>

## 📡 下载与订阅

脚本及支持 JSON 的客户端可复制下方链接。QGIS 用户请选择最后一行的 XML 配置。

| 用途 | jsDelivr | GitHub |
| --- | --- | --- |
| 国内候选 | [JSON](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription-china.json) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-china.json) |
| 海外图源 | [JSON](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription-overseas.json) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-overseas.json) |
| 全部 247 条 | [JSON](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription.json) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) |
| 卫星与路网 | [JSON](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/google-road-overlay.json) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/google-road-overlay.json) |
| QGIS XYZ | [XML](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/qgis-xyz-tiles.xml) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml) |

<details><summary>展开复制完整地址（每行一个）</summary>

**国内候选** · jsDelivr / GitHub Raw

```text
https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription-china.json
https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-china.json
```

**海外图源** · jsDelivr / GitHub Raw

```text
https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription-overseas.json
https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-overseas.json
```

**全部 247 条** · jsDelivr / GitHub Raw

```text
https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription.json
https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json
```

**卫星与路网** · jsDelivr / GitHub Raw

```text
https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/google-road-overlay.json
https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/google-road-overlay.json
```

**QGIS XYZ** · jsDelivr / GitHub Raw

```text
https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/qgis-xyz-tiles.xml
https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml
```

</details>

<details><summary>按分类下载 .ovmap 包及兼容性说明</summary>

Windows 奥维 10.7.7 实测拒绝了脚本生成的精品文件。下列文件仅保留兼容用途，建议先用二维码导入，再从客户端导出。

| 分类包 | 图源数量 | jsDelivr CDN 下载 | GitHub Raw 下载 |
| :--- | :---: | :--- | :--- |
| **谷歌卫星+路网叠加双组合（无偏移+高德对齐）** | 11 | [`google-road-overlay.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/google-road-overlay.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/google-road-overlay.ovmap) |
| **全量测活可用合集** | 247 | [`all-live.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/all-live.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/all-live.ovmap) |
| **精选核心高频图源** | 68 | [`curated-top.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/curated-top.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/curated-top.ovmap) |
| **国内主流（高德 / 腾讯 / 百度）** | 本分类 9 + 绑定叠加 1 | [`01-china-mainstream.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/01-china-mainstream.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/01-china-mainstream.ovmap) |
| **高清卫星与遥感影像** | 本分类 41 + 绑定叠加 3 | [`02-satellite-imagery.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/02-satellite-imagery.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/02-satellite-imagery.ovmap) |
| **户外地形 / 等高线 / 徒步骑行** | 本分类 26 + 绑定叠加 1 | [`03-outdoor-topo.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/03-outdoor-topo.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/03-outdoor-topo.ovmap) |
| **全球矢量底图 / 暗黑极简** | 本分类 48 + 绑定叠加 1 | [`04-vector-street.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/04-vector-street.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/04-vector-street.ovmap) |
| **透明叠加图层（路网 / 铁路 / 海图 / 境界）** | 42 | [`05-overlays-thematic.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/05-overlays-thematic.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/05-overlays-thematic.ovmap) |
| **港澳台与亚太 / 欧美官方测绘** | 本分类 30 + 绑定叠加 1 | [`06-asia-pacific-official.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/06-asia-pacific-official.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/06-asia-pacific-official.ovmap) |
| **历史影像图源** | 本分类 51 + 绑定叠加 1 | [`08-historical-imagery.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/08-historical-imagery.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/08-historical-imagery.ovmap) |
| **多重影像互备与对比合集（含对齐路网）** | 本分类 29 + 绑定叠加 4 | [`multi-imagery.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/multi-imagery.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/multi-imagery.ovmap) |
| **质量评分精品包** | 本分类 15 + 绑定叠加 3 | [`recommended.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/recommended.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/recommended.ovmap) |

> 分类包数量可能高于清单中的分类数量。`.ovmap` 包会附带该分类底图已绑定、但不属于本分类的叠加层。表中写成「本分类 N + 绑定叠加 M」。

</details>

<a id="status"></a>

## 📊 采集与测活统计

更新于 **2026-12-21 01:56 (北京时间)** · [测活报告](dist/report.json) · [测速与配准](docs/quality.html)

| 采集 | 去重剔除 | 候选 | 收录 | 未收录 |
| ---: | ---: | ---: | ---: | ---: |
| 942 | 432 | 510 | 247 | 263 |

本轮收录比例为 **48.4%**。部分图源可能因健康记录暂缓检测或在宽限期内保留。

<details><summary>查看各来源采集数量</summary>

| 来源 | 数量 |
| --- | ---: |
| `curated_2026` | 68 |
| `discover:esri-wayback-latest` | 15 |
| `discover:esri-world-imagery` | 1 |
| `discover:github-search` | 109 |
| `discover:leaflet-extras-providers` | 18 |
| `discover:nasa-gibs-mercator` | 5 |
| `discover:nextgis-quickmapservices` | 33 |
| `discover:opengeos-leafmap-basemaps` | 4 |
| `discover:osm-wiki-raster-tiles` | 52 |
| `discover:osmlab-editor-layer-index` | 80 |
| `discover:qgis-china-xyz-gist` | 15 |
| `github:geopandas/xyzservices` | 29 |
| `github:htoooth/Leaflet.ChineseTmsProviders` | 13 |
| `github:soneverdance/ovital` | 269 |
| `previous_live_pool` | 231 |

</details>

<a id="changes"></a>

### 📝 更新日志

上轮 231 条，本轮 **新增 16 条**、**移除 0 条**，现收录 247 条。

[查看本轮新增与移除明细](dist/changelog.json)

<a id="quality"></a>

## 质量记录

![按类别分布](docs/readme/categories.svg) | ![按线路分布](docs/readme/routes.svg)
:---: | :---:
![筛选数量](docs/readme/collection.svg) | ![最近发布批次](docs/readme/trend.svg)
![历史可用率](docs/readme/history.svg) | ![海外延迟](docs/readme/latency.svg)

趋势横轴按发布批次等距排列，最多保留 [30 份快照](docs/readme/history.json)。两张榜单只看仍收录且未处于宽限期的有效记录。历史可用率相同时优先展示样本较多的图源。

<details><summary>查看排名明细与健康记录</summary>

- 201 · 高德矢量电子地图 — 100.0%（19 次）
- 202 · 高德标准电子地图（wprd） — 100.0%（19 次）
- 203 · 腾讯卫星影像图 — 100.0%（19 次）
- 204 · 腾讯标准电子地图 — 100.0%（19 次）
- 205 · 腾讯暗黑电子地图 — 100.0%（19 次）

- 217 · Bing 必应高清卫星影像（自动追踪最新版） — 50 ms
- 218 · Bing 必应卫星混合图（中文标注·自动追踪最新版） — 100 ms
- 262 · Esri.AntarcticImagery — 100 ms
- 259 · BING卫星图 — 150 ms
- 261 · BING卫星路网英文地名混合图（路网偏） — 150 ms

宽限期保留 0 条。曾失败且当前连续成功 1 次的图源有 2 条。可在[诊断报告](dist/report.json)查看失败原因及上次成功时间。

</details>

### 国内城市抽测

每行对应一次云端抽测，按成功城市数和延迟中位数阅读。历史记录仅反映采样时的网络。

| 图源 | 日期 UTC | 成功城市 | 中位数 |
| --- | --- | ---: | ---: |
| 高德矢量电子地图 | 2026-12-20 | 24/24 | 38.5 ms |
| 高德卫星影像图 | 2026-12-20 | 23/24 | 62 ms |
| Esri ArcGIS 全球高清卫星影像 | 2026-12-20 | 23/24 | 685 ms |

<a id="coordinates"></a>

### 坐标与叠加

| 标记 | 选图建议 |
| --- | --- |
| WGS84 | 先选同标记的全球底图与路网，再核对地物。 |
| GCJ-02 | 高德、腾讯图层优先配同标记底图。 |
| BD-09 | 百度图层需核对专用投影、瓦片编号及客户端支持。 |

```mermaid
flowchart LR
    A[路网或注记] --> C{坐标与层级一致}
    B[卫星底图] --> C
    C -->|是| D[叠加后核对多个路口]
    C -->|否| E[更换配套图层]
```

在多个路口检查同方向偏移。若只有局部错位，还需检查拍摄时间与影像拼接。以下数值是独立验证点的相对配准残差，无法据此确定绝对定位精度或工程放样精度。

<details><summary>相对配准 · 6 条通过，6 条待复核</summary>

- 2026-12-20 · 39.9042, 116.4074 · Z15 · 216 对照 215 · 中位残差 2.17 m · 通过
- 2026-12-20 · 39.9928, 116.3913 · Z15 · 216 对照 215 · 中位残差 2.38 m · 通过
- 2026-12-20 · 39.91, 116.46 · Z15 · 216 对照 215 · 中位残差 1.70 m · 通过
- 2026-12-20 · 39.9042, 116.4074 · Z17 · 216 对照 215 · 中位残差 1.79 m · 通过
- 2026-12-20 · 39.9928, 116.3913 · Z17 · 216 对照 215 · 中位残差 暂无 · 待复核
- 2026-12-20 · 39.91, 116.46 · Z17 · 216 对照 215 · 中位残差 暂无 · 待复核
- 2026-12-20 · 39.9042, 116.4074 · Z15 · 219 对照 215 · 中位残差 3.08 m · 待复核
- 2026-12-20 · 39.9928, 116.3913 · Z15 · 219 对照 215 · 中位残差 1.63 m · 通过
- 2026-12-20 · 39.91, 116.46 · Z15 · 219 对照 215 · 中位残差 2.55 m · 通过
- 2026-12-20 · 39.9042, 116.4074 · Z17 · 219 对照 215 · 中位残差 暂无 · 待复核
- 2026-12-20 · 39.9928, 116.3913 · Z17 · 219 对照 215 · 中位残差 暂无 · 待复核
- 2026-12-20 · 39.91, 116.46 · Z17 · 219 对照 215 · 中位残差 暂无 · 待复核

</details>

### 客户端兼容性

| 环境 | 验证范围与建议 |
| --- | --- |
| Windows 奥维 10.7.7 | 曾验证 18 个图层的二维码。当前包尚未整包复验。 |
| Android | 暂无本轮实机记录。先试扫一组路网与底图。 |
| iOS | 暂无本轮实机记录。先确认扫码或相册读取功能。 |

<a id="sources"></a>

## 🗂️ 图源清单

展开分类查看地图编号、坐标系与瓦片路径。手机上可横向滑动表格。

> 表中「延迟」为 GitHub 海外节点（`ubuntu-latest`）测活耗时，不代表中国大陆访问速度。

<details><summary>国内主流（高德 / 腾讯 / 百度）（9）</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 | 奥维 URL 模板与主机编号 |
| --- | --- | --- | --- |
| `200`<br>高德卫星影像图 | GCJ-02 (火星墨卡托)<br>Z1-18 | JPG<br>2350ms | `http://webst0{$serverpart}.is.autonavi.com/appmaptile?style=6&x={$x}&y={$y}&z={$z}`<br>主机编号 `1-4` |
| `201`<br>高德矢量电子地图 | GCJ-02 (火星墨卡托)<br>Z1-18 | PNG<br>800ms | `http://webrd0{$serverpart}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={$x}&y={$y}&z={$z}`<br>主机编号 `1-4` |
| `202`<br>高德标准电子地图（wprd） | GCJ-02 (火星墨卡托)<br>Z1-18 | PNG<br>1400ms | `http://wprd0{$serverpart}.is.autonavi.com/appmaptile?x={$x}&y={$y}&z={$z}&lang=zh_cn&size=1&scl=1&style=7`<br>主机编号 `1-4` |
| `203`<br>腾讯卫星影像图 | GCJ-02 (火星墨卡托)<br>Z1-18 | JPG<br>2550ms | `https://p{$serverpart}.map.gtimg.com/sateTiles/{$z}/{$x/16}/{$y!/16}/{$x}_{$y!}.jpg`<br>主机编号 `0-3` |
| `204`<br>腾讯标准电子地图 | GCJ-02 (火星墨卡托)<br>Z1-18 | PNG<br>2550ms | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=0`<br>主机编号 `0-3` |
| `205`<br>腾讯暗黑电子地图 | GCJ-02 (火星墨卡托)<br>Z1-18 | PNG<br>1550ms | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&styleid=4&scene=0`<br>主机编号 `0-3` |
| `209`<br>腾讯地图 | GCJ-02 (火星墨卡托)<br>Z1-18 | JPG<br>3950ms | `http://rt{$serverpart}.map.gtimg.com/realtimerender?z={$z}&x={$x}&y={$y!}&type=vector&style=0`<br>主机编号 `0-3` |
| `531`<br>高德地图大字体（老版） | GCJ-02 (火星墨卡托)<br>Z1-18 | PNG<br>2650ms | `http://webst0{$serverpart}.is.autonavi.com/appmaptile?style=7&x={$x}&y={$y}&z={$z}`<br>主机编号 `1-4` |
| `207`<br>高德标准地图（Normal） | GCJ-02 (火星墨卡托)<br>Z1-19 | PNG<br>550ms | `http://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=7&x={$x}&y={$y}&z={$z}`<br>主机编号 `-` |

</details>

<details><summary>高清卫星与遥感影像（41）</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 | 奥维 URL 模板与主机编号 |
| --- | --- | --- | --- |
| `210`<br>Google 卫星影像（无偏移 WGS84） | WGS84 (WebMercator)<br>Z1-21 | JPG<br>700ms | `https://mt{$serverpart}.google.com/vt/lyrs=s&hl=zh-CN&x={$x}&y={$y}&z={$z}`<br>主机编号 `0-3` |
| `211`<br>Google 卫星混合图（中文标注） | WGS84 (WebMercator)<br>Z1-21 | JPG<br>1950ms | `https://mt{$serverpart}.google.com/vt/lyrs=y&hl=zh-CN&x={$x}&y={$y}&z={$z}`<br>主机编号 `0-3` |
| `212`<br>Google 卫星影像（火星坐标 GCJ-02） | GCJ-02 (火星墨卡托)<br>Z1-21 | JPG<br>550ms | `https://mt{$serverpart}.google.com/vt/lyrs=s&hl=zh-CN&gl=cn&x={$x}&y={$y}&z={$z}`<br>主机编号 `0-3` |
| `213`<br>Google Earth 超清卫星（khms 自动追踪最新版） | WGS84 (WebMercator)<br>Z1-21 | JPG<br>350ms | `https://khms{$serverpart}.google.com/kh/v=1018&x={$x}&y={$y}&z={$z}`<br>主机编号 `0-3` |
| `214`<br>Google 卫星混合图（火星坐标 GCJ-02） | GCJ-02 (火星墨卡托)<br>Z1-21 | JPG<br>3550ms | `https://mt{$serverpart}.google.com/vt/lyrs=y&hl=zh-CN&gl=cn&x={$x}&y={$y}&z={$z}`<br>主机编号 `0-3` |
| `215`<br>Esri ArcGIS 全球高清卫星影像 | WGS84 (WebMercator)<br>Z1-19 | JPG<br>0ms | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `216`<br>Esri ArcGIS Clarity 超清卫星影像 | WGS84 (WebMercator)<br>Z1-19 | JPG<br>550ms | `https://clarity.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `217`<br>Bing 必应高清卫星影像（自动追踪最新版） | WGS84 (WebMercator)<br>Z1-19 | JPG<br>50ms | `https://ecn.t{$serverpart}.tiles.virtualearth.net/tiles/a{$x}{$y}{$z}{4}.jpeg?g=15674`<br>主机编号 `0-3` |
| `218`<br>Bing 必应卫星混合图（中文标注·自动追踪最新版） | WGS84 (WebMercator)<br>Z1-19 | JPG<br>100ms | `https://ecn.t{$serverpart}.tiles.virtualearth.net/tiles/h{$x}{$y}{$z}{4}.jpeg?g=15674&mkt=zh-CN`<br>主机编号 `0-3` |
| `219`<br>Bing 必应最新动态卫星影像（免版本号永不过期） | WGS84 (WebMercator)<br>Z1-19 | JPG<br>550ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=A&n=z`<br>主机编号 `0-3` |
| `220`<br>Bing 必应最新动态卫星混合路网（中文） | WGS84 (WebMercator)<br>Z1-19 | JPG<br>550ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=A,G,L&n=z`<br>主机编号 `0-3` |
| `221`<br>EOX Sentinel-2 无云卫星影像 (2025) | WGS84 (WebMercator)<br>Z1-15 | JPG<br>1000ms | `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/GoogleMapsCompatible/{$z}/{$y}/{$x}.jpg`<br>主机编号 `-` |
| `222`<br>USGS 美国国家高清卫星影像 | WGS84 (WebMercator)<br>Z1-16 | JPG<br>450ms | `https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `532`<br>Esri Wayback 最新卫星影像 (2026-12-17) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>2500ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `224`<br>[AT] Vienna: Orthofoto (aerial image) | WGS84 (WebMercator)<br>Z10-21 | JPG<br>1500ms | `https://mapsneu.wien.gv.at/wmts/lb/farbe/google3857/{$z}/{$y}/{$x}.jpeg`<br>主机编号 `-` |
| `235`<br>[CH] Kanton Aargau 20cm (AGIS 2025) | WGS84 (WebMercator)<br>Z4-20 | PNG<br>1600ms | `https://mapproxy.osm.ch/tiles/AGIS2025/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `253`<br>[DE] Berlin/Geoportal DOP20RGB (2025) | WGS84 (WebMercator)<br>Z1-20 | PNG<br>3500ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2025-dop20rgb/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `254`<br>[DE] Berlin/Geoportal DOP20RGB (2025) Sommer | WGS84 (WebMercator)<br>Z1-20 | PNG<br>3250ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2025-truedop20rgb/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `255`<br>[DE] Berlin/Geoportal DOP20RGB (2026) | WGS84 (WebMercator)<br>Z1-20 | PNG<br>2850ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2026-dop20rgb/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `467`<br>Arcgis_World_Imagery_Firefly | WGS84 (WebMercator)<br>Z1-12 | JPG<br>350ms | `http://fly.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Firefly/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `257`<br>Bing Maps Satellite Imagery | WGS84 (WebMercator)<br>Z0-19 | JPG<br>1150ms | `https://t0.tiles.virtualearth.net/tiles/a{$x}{$y}{$z}{4}.jpeg?g=15674&mkt=en-us&n=z`<br>主机编号 `-` |
| `258`<br>Bing卫星中文地名混合图（路网偏） | WGS84 (WebMercator)<br>Z1-18 | JPG<br>450ms | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=A,L&og=1429`<br>主机编号 `-` |
| `259`<br>BING卫星图 | WGS84 (WebMercator)<br>Z1-18 | JPG<br>150ms | `http://ecn.dynamic.t{$serverpart}.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=en-us&it=A&shading=hill&n=z&cb=1`<br>主机编号 `0-2` |
| `260`<br>Bing卫星英文地名混合图（地名偏） | WGS84 (WebMercator)<br>Z1-18 | JPG<br>300ms | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?it=A,L&og=1446&mkt=zh`<br>主机编号 `-` |
| `261`<br>BING卫星路网英文地名混合图（路网偏） | WGS84 (WebMercator)<br>Z1-18 | JPG<br>150ms | `http://ecn.dynamic.t{$serverpart}.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=en-us&it=A,G,L&og=1419&n=z`<br>主机编号 `0-2` |
| `546`<br>Blue Marble Shaded Relief (MODIS) | WGS84 (WebMercator)<br>Z0-8 | JPG<br>600ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief/default/GoogleMapsCompatible_Level8/{$z}/{$y}/{$x}.jpeg`<br>主机编号 `-` |
| `547`<br>Blue Marble Shaded Relief and Bathymetry (MODIS) | WGS84 (WebMercator)<br>Z0-8 | JPG<br>550ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{$z}/{$y}/{$x}.jpeg`<br>主机编号 `-` |
| `548`<br>Digital Elevation Model (Color Index, SRTM) | WGS84 (WebMercator)<br>Z0-12 | PNG<br>700ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/SRTM_Color_Index/default/GoogleMapsCompatible_Level12/{$z}/{$y}/{$x}.png`<br>主机编号 `-` |
| `262`<br>Esri.AntarcticImagery | WGS84 (WebMercator)<br>Z1-24 | PNG<br>100ms | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Antarctic_Imagery/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `264`<br>Google Satellite | WGS84 (WebMercator)<br>Z0-20 | JPG<br>450ms | `https://mt1.google.com/vt/lyrs=s&x={$x}&y={$y}&z={$z}`<br>主机编号 `-` |
| `265`<br>Google Satellite Hybrid | WGS84 (WebMercator)<br>Z0-19 | JPG<br>3400ms | `https://mt1.google.com/vt/lyrs=y&x={$x}&y={$y}&z={$z}`<br>主机编号 `-` |
| `266`<br>Google_TMS_11 | GCJ-02 (火星墨卡托)<br>Z1-18 | JPG<br>1850ms | `https://www.google.cn/maps/vt?lyrs=s@189&gl=cn&x={$x}&y={$y}&z={$z}`<br>主机编号 `0-3` |
| `267`<br>Google_TMS_12 | GCJ-02 (火星墨卡托)<br>Z1-18 | PNG<br>1600ms | `https://www.google.cn/maps/vt?lyrs=y@189&gl=cn&x={$x}&y={$y}&z={$z}`<br>主机编号 `0-3` |
| `268`<br>NASAGIBS.BlueMarble | WGS84 (WebMercator)<br>Z1-8 | JPG<br>1350ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/GoogleMapsCompatible_Level8/{$z}/{$y}/{$x}.jpeg`<br>主机编号 `-` |
| `269`<br>NASAGIBS.MEaSUREsIceVelocity3031 | WGS84 (WebMercator)<br>Z1-4 | PNG<br>2100ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3031/best/MEaSUREs_Ice_Velocity_Antarctica/default/500m/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `271`<br>NASAGIBS.ModisAquaBands721CR | WGS84 (WebMercator)<br>Z1-9 | JPG<br>2000ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/MODIS_Aqua_CorrectedReflectance_Bands721/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpg`<br>主机编号 `-` |
| `272`<br>NASAGIBS.ModisAquaTrueColorCR | WGS84 (WebMercator)<br>Z1-9 | JPG<br>950ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/MODIS_Aqua_CorrectedReflectance_TrueColor/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpg`<br>主机编号 `-` |
| `274`<br>NASAGIBS.ViirsTrueColorCR | WGS84 (WebMercator)<br>Z1-9 | JPG<br>2550ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_SNPP_CorrectedReflectance_TrueColor/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpg`<br>主机编号 `-` |
| `533`<br>NIMBO – Free Satellite Basemap | WGS84 (WebMercator)<br>Z0-19 | PNG<br>3000ms | `https://prod-data.nimbo.earth/mapcache-free/tms/1.0.0/latest@kermap/{$z}/{$x}/{$y!}.png`<br>主机编号 `-` |
| `275`<br>service.pdok.nl / EPSG:3857 | WGS84 (WebMercator)<br>Z1-18 | JPG<br>2600ms | `https://service.pdok.nl/hwh/luchtfotorgb/wmts/v1_0/Actueel_ortho25/EPSG:3857/{$z}/{$x}/{$y}.jpeg`<br>主机编号 `-` |
| `276`<br>智图北京街区专题图 | GCJ-02 (火星墨卡托)<br>Z1-15 | PNG<br>2350ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/Beijing_Block/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |

</details>

<details><summary>户外地形 / 等高线 / 徒步骑行（26）</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 | 奥维 URL 模板与主机编号 |
| --- | --- | --- | --- |
| `277`<br>腾讯地形晕渲地图 | GCJ-02 (火星墨卡托)<br>Z1-14 | JPG<br>2300ms | `https://p{$serverpart}.map.gtimg.com/demTiles/{$z}/{$x/16}/{$y!/16}/{$x}_{$y!}.jpg`<br>主机编号 `0-3` |
| `278`<br>Google 地形等高线图（中文） | WGS84 (WebMercator)<br>Z1-16 | JPG<br>2200ms | `https://mt{$serverpart}.google.com/vt/lyrs=p&hl=zh-CN&x={$x}&y={$y}&z={$z}`<br>主机编号 `0-3` |
| `279`<br>OpenTopoMap 户外等高线地形图 | WGS84 (WebMercator)<br>Z1-17 | PNG<br>2250ms | `https://{$serverpart}.tile.opentopomap.org/{$z}/{$x}/{$y}.png`<br>主机编号 `a-c` |
| `280`<br>CyclOSM 户外骑行与等高线图 | WGS84 (WebMercator)<br>Z1-20 | PNG<br>1850ms | `https://{$serverpart}.tile-cyclosm.openstreetmap.fr/cyclosm/{$z}/{$x}/{$y}.png`<br>主机编号 `a-c` |
| `281`<br>Esri World Topo 全球地形图 | WGS84 (WebMercator)<br>Z1-19 | JPG<br>1800ms | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `282`<br>Esri NatGeo 国家地理经典地图 | WGS84 (WebMercator)<br>Z1-16 | JPG<br>450ms | `https://server.arcgisonline.com/ArcGIS/rest/services/NatGeo_World_Map/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `283`<br>Esri 全球山体阴影（Hillshade） | WGS84 (WebMercator)<br>Z1-16 | JPG<br>1300ms | `https://server.arcgisonline.com/ArcGIS/rest/services/Elevation/World_Hillshade/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `284`<br>USGS 美国国家地形等高线图 | WGS84 (WebMercator)<br>Z1-16 | JPG<br>1400ms | `https://basemap.nationalmap.gov/arcgis/rest/services/USGSTopo/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `285`<br>[CH] Kanton Aargau 50cm DTM/Hillshade | WGS84 (WebMercator)<br>Z2-19 | PNG<br>1450ms | `https://mapproxy.osm.ch/tiles/AGIS2014HILLSHADE/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `286`<br>api.thunderforest.com / cycle | WGS84 (WebMercator)<br>Z1-18 | PNG<br>2300ms | `https://api.thunderforest.com/cycle/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `287`<br>api.thunderforest.com / outdoors | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1400ms | `https://api.thunderforest.com/outdoors/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `490`<br>Arcgis_World_Physical_Map | WGS84 (WebMercator)<br>Z1-8 | JPG<br>2550ms | `http://services.arcgisonline.com/arcgis/rest/services/World_Physical_Map/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `491`<br>Arcgis_World_Shaded_Relief | WGS84 (WebMercator)<br>Z1-8 | JPG<br>3000ms | `http://services.arcgisonline.com/arcgis/rest/services/World_Shaded_Relief/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `492`<br>Arcgis_World_Terrain_Base | WGS84 (WebMercator)<br>Z1-13 | JPG<br>2050ms | `http://services.arcgisonline.com/arcgis/rest/services/World_Terrain_Base/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `288`<br>Argenmap (topográfico) | WGS84 (WebMercator)<br>Z0-19 | PNG<br>2050ms | `https://wms.ign.gob.ar/geoserver/gwc/service/tms/1.0.0/mapabase_topo@EPSG%3A3857@png/{$z}/{$x}/{$y!}.png`<br>主机编号 `-` |
| `289`<br>Australia - Tasmania LIST Topographic | WGS84 (WebMercator)<br>Z0-19 | PNG<br>3400ms | `https://services.thelist.tas.gov.au/arcgis/rest/services/Basemaps/Topographic/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `290`<br>Bing地形图 | GCJ-02 (火星墨卡托)<br>Z1-18 | JPG<br>650ms | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,LC,BX,RL&shading=t&n=z&og=1526&cstl=vb&o=webp`<br>主机编号 `-` |
| `549`<br>Digital Elevation Model (Color Shaded Relief, ASTER, Terra) | WGS84 (WebMercator)<br>Z0-12 | JPG<br>1000ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/ASTER_GDEM_Color_Shaded_Relief/default/GoogleMapsCompatible_Level12/{$z}/{$y}/{$x}.jpeg`<br>主机编号 `-` |
| `291`<br>ESRI National Geographic USA Topo Maps | WGS84 (WebMercator)<br>Z0-19 | PNG<br>700ms | `https://services.arcgisonline.com/arcgis/rest/services/USA_Topo_Maps/MapServer/tile/{$z}/{$y}/{$x}.png`<br>主机编号 `-` |
| `292`<br>FREEMAP SK | WGS84 (WebMercator)<br>Z0-19 | PNG<br>1300ms | `https://outdoor.tiles.freemap.sk/{$z}/{$x}/{$y}@2x`<br>主机编号 `-` |
| `550`<br>Google Terrain | WGS84 (WebMercator)<br>Z0-19 | PNG<br>1650ms | `https://mt1.google.com/vt/lyrs=t&x={$x}&y={$y}&z={$z}`<br>主机编号 `-` |
| `551`<br>Google Terrain Hybrid | WGS84 (WebMercator)<br>Z0-19 | PNG<br>2850ms | `https://mt1.google.com/vt/lyrs=p&x={$x}&y={$y}&z={$z}`<br>主机编号 `-` |
| `293`<br>NASAGIBS.ASTER_GDEM_Greyscale_Shaded_Relief | WGS84 (WebMercator)<br>Z1-12 | JPG<br>1150ms | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/ASTER_GDEM_Greyscale_Shaded_Relief/default/GoogleMapsCompatible_Level12/{$z}/{$y}/{$x}.jpg`<br>主机编号 `-` |
| `552`<br>OpenTopoMap | WGS84 (WebMercator)<br>Z1-17 | PNG<br>1700ms | `https://tile.opentopomap.org/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `294`<br>UN.ClearMap | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1800ms | `https://geoservices.un.org/arcgis/rest/services/ClearMap_WebTopo/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `295`<br>智图山体阴影专题图 | WGS84 (WebMercator)<br>Z1-10 | PNG<br>2450ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/hillshade/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |

</details>

<details><summary>全球矢量底图 / 暗黑极简（48）</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 | 奥维 URL 模板与主机编号 |
| --- | --- | --- | --- |
| `297`<br>Google 电子路网地图（中文） | GCJ-02 (火星墨卡托)<br>Z1-21 | PNG<br>2600ms | `https://mt{$serverpart}.google.com/vt/lyrs=m&hl=zh-CN&x={$x}&y={$y}&z={$z}`<br>主机编号 `0-3` |
| `298`<br>Google 经典路网街道图（中文 lyrs=r） | WGS84 (WebMercator)<br>Z1-21 | PNG<br>2050ms | `https://mt{$serverpart}.google.com/vt/lyrs=r&hl=zh-CN&x={$x}&y={$y}&z={$z}`<br>主机编号 `0-3` |
| `299`<br>Bing 必应最新动态中文路网地形（国内直连） | WGS84 (WebMercator)<br>Z1-19 | JPG<br>1400ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,L&shading=hill&n=z`<br>主机编号 `0-3` |
| `300`<br>Bing 必应最新暗黑中文路网图（国内直连） | WGS84 (WebMercator)<br>Z1-19 | PNG<br>2850ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,L&cstl=vbd&n=z`<br>主机编号 `0-3` |
| `301`<br>Bing 必应最新浅灰极简路网图 | WGS84 (WebMercator)<br>Z1-19 | PNG<br>1300ms | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,L&cstl=vb&n=z`<br>主机编号 `0-3` |
| `302`<br>Bing 必应矢量街道图（中文·自动追踪最新版） | WGS84 (WebMercator)<br>Z1-19 | PNG<br>1450ms | `https://ecn.t{$serverpart}.tiles.virtualearth.net/tiles/r{$x}{$y}{$z}{4}.jpeg?g=15674&mkt=zh-CN`<br>主机编号 `0-3` |
| `303`<br>OpenStreetMap 标准矢量图 | WGS84 (WebMercator)<br>Z1-19 | PNG<br>1000ms | `https://tile.openstreetmap.org/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `304`<br>OSM Humanitarian 人道主义高清图 | WGS84 (WebMercator)<br>Z1-19 | PNG<br>2750ms | `https://{$serverpart}.tile.openstreetmap.fr/hot/{$z}/{$x}/{$y}.png`<br>主机编号 `a-c` |
| `305`<br>CartoDB Voyager 现代彩色底图 | WGS84 (WebMercator)<br>Z1-20 | PNG<br>1900ms | `https://{$serverpart}.basemaps.cartocdn.com/rastertiles/voyager/{$z}/{$x}/{$y}.png`<br>主机编号 `a-d` |
| `306`<br>CartoDB Positron 极简浅灰底图 | WGS84 (WebMercator)<br>Z1-20 | PNG<br>1350ms | `https://{$serverpart}.basemaps.cartocdn.com/light_all/{$z}/{$x}/{$y}.png`<br>主机编号 `a-d` |
| `307`<br>CartoDB Dark Matter 极简暗黑底图 | WGS84 (WebMercator)<br>Z1-20 | PNG<br>900ms | `https://{$serverpart}.basemaps.cartocdn.com/dark_all/{$z}/{$x}/{$y}.png`<br>主机编号 `a-d` |
| `308`<br>[AT] Vienna: Mehrzweckkarte (general purpose) | WGS84 (WebMercator)<br>Z10-19 | JPG<br>1200ms | `https://mapsneu.wien.gv.at/wmts/fmzk/pastell/google3857/{$z}/{$y}/{$x}.jpeg`<br>主机编号 `-` |
| `309`<br>[CH] Stadt Zürich Übersichtsplan | WGS84 (WebMercator)<br>Z3-21 | PNG<br>1450ms | `https://mapproxy.osm.ch/tiles/zh_uebersichtsplan/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `310`<br>[DE] Berlin/Geoportal ALKIS | WGS84 (WebMercator)<br>Z1-21 | PNG<br>2450ms | `https://mapproxy.codefor.de/tiles/1.0.0/alkis_30/mercator/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `311`<br>[DE] Berlin/Geoportal Baumbestand, Alkis s/w | WGS84 (WebMercator)<br>Z1-21 | PNG<br>1950ms | `https://mapproxy.codefor.de/tiles/1.0.0/baumbestand_0_1_3_4_alkis/mercator/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `312`<br>[DE] Berlin/Geoportal Straßenbefahrung 2014, Alkis | WGS84 (WebMercator)<br>Z1-21 | PNG<br>1550ms | `https://mapproxy.codefor.de/tiles/1.0.0/strassenbefahrung_alkis/mercator/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `313`<br>[DE] Offene Regionalkarte Mecklenburg-Vorpommern (ORKa.MV) | WGS84 (WebMercator)<br>Z12-19 | PNG<br>2600ms | `https://www.orka-mv.de/geodienste/orkamv/tiles/1.0.0/orkamv/GLOBAL_WEBMERCATOR/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `314`<br>api.thunderforest.com / landscape | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1500ms | `https://api.thunderforest.com/landscape/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `315`<br>api.thunderforest.com / transport | WGS84 (WebMercator)<br>Z1-18 | PNG<br>2700ms | `https://api.thunderforest.com/transport/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `463`<br>Arcgis_World_Ocean_Base | WGS84 (WebMercator)<br>Z1-16 | JPG<br>1400ms | `http://services.arcgisonline.com/arcgis/rest/services/Ocean/World_Ocean_Base/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `476`<br>Arcgis_World_Street_Map | WGS84 (WebMercator)<br>Z1-22 | JPG<br>750ms | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `316`<br>Bing Maps | WGS84 (WebMercator)<br>Z0-19 | PNG<br>1800ms | `https://ecn.dynamic.t0.tiles.virtualearth.net/comp/CompositionHandler/{$x}{$y}{$z}{4}?mkt=en-us&it=G,VE,BX,L,LA&shading=hill`<br>主机编号 `-` |
| `317`<br>Bing夜景图 | GCJ-02 (火星墨卡托)<br>Z1-18 | JPG<br>1100ms | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,LC,BX,RL&n=z&og=1526&cstl=vbd`<br>主机编号 `-` |
| `553`<br>CartoDb Dark Matter | WGS84 (WebMercator)<br>Z0-20 | PNG<br>550ms | `http://basemaps.cartocdn.com/dark_all/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `554`<br>CartoDb Positron | WGS84 (WebMercator)<br>Z0-20 | PNG<br>1300ms | `http://basemaps.cartocdn.com/light_all/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `318`<br>ESRI Gray (dark) | WGS84 (WebMercator)<br>Z0-16 | PNG<br>2150ms | `https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `319`<br>ESRI Gray (light) | WGS84 (WebMercator)<br>Z1-20 | PNG<br>1000ms | `https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `320`<br>Esri.ArcticOceanBase | WGS84 (WebMercator)<br>Z1-24 | PNG<br>2150ms | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Arctic_Ocean_Base/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `321`<br>freemap.sk / T | WGS84 (WebMercator)<br>Z1-18 | JPG<br>1650ms | `https://{$serverpart}.freemap.sk/T/{$z}/{$x}/{$y}.jpeg`<br>主机编号 `a-c` |
| `555`<br>Google Maps | GCJ-02 (火星墨卡托)<br>Z0-19 | PNG<br>2250ms | `https://mt1.google.com/vt/lyrs=m&x={$x}&y={$y}&z={$z}`<br>主机编号 `-` |
| `322`<br>Google_TMS_10 | GCJ-02 (火星墨卡托)<br>Z1-18 | PNG<br>2500ms | `https://www.google.cn/maps/vt?lyrs=m@189&gl=cn&x={$x}&y={$y}&z={$z}`<br>主机编号 `0-3` |
| `323`<br>GURS: Road lines | WGS84 (WebMercator)<br>Z8-19 | PNG<br>1600ms | `https://wms.openstreetmap.de/tms/GURS-road-lines/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `324`<br>map.atownsend.org.uk / hot | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1400ms | `https://map.atownsend.org.uk/hot/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `325`<br>OpenPlanetary Mars Basemap v0.2 | WGS84 (WebMercator)<br>Z0-19 | PNG<br>1050ms | `https://cartocdn-gusc.global.ssl.fastly.net/opmbuilder/api/v1/map/named/opm-mars-basemap-v0-2/all/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `326`<br>OSM Veloroad | WGS84 (WebMercator)<br>Z6-15 | PNG<br>1250ms | `https://tile.osmz.ru/veloroad/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `328`<br>tile.memomaps.de / tilegen | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1750ms | `https://tile.memomaps.de/tilegen/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `329`<br>tile.mtbmap.cz / mtbmap_tiles | WGS84 (WebMercator)<br>Z1-18 | PNG<br>800ms | `http://tile.mtbmap.cz/mtbmap_tiles/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `330`<br>tile.openstreetmap.be / osmbe | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1400ms | `https://tile.openstreetmap.be/osmbe/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `332`<br>tile.openstreetmap.bzh / br | WGS84 (WebMercator)<br>Z1-18 | PNG<br>2400ms | `https://tile.openstreetmap.bzh/br/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `333`<br>tile.openstreetmap.bzh / ca | WGS84 (WebMercator)<br>Z1-18 | PNG<br>2300ms | `https://tile.openstreetmap.bzh/ca/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `334`<br>tile.openstreetmap.de / tiles | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1800ms | `https://tile.openstreetmap.de/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `335`<br>tile.openstreetmap.fr / osmfr | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1300ms | `https://{$serverpart}.tile.openstreetmap.fr/osmfr/{$z}/{$x}/{$y}.png`<br>主机编号 `a-c` |
| `336`<br>tile.osm.ch / osm-swiss-style | WGS84 (WebMercator)<br>Z1-18 | PNG<br>2100ms | `https://tile.osm.ch/osm-swiss-style/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `337`<br>tile.osm.ch / switzerland | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1850ms | `https://tile.osm.ch/switzerland/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `338`<br>tileserver.memomaps.de / tilegen | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1700ms | `https://tileserver.memomaps.de/tilegen/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `339`<br>智图GeoQ_TMS_17 | GCJ-02 (火星墨卡托)<br>Z1-18 | PNG<br>2450ms | `https://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/WorldHydroMap/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `0-7` |
| `340`<br>東京図測量原図(農林機構) | WGS84 (WebMercator)<br>Z0-17 | JPG<br>1300ms | `https://boiledorange73.sakura.ne.jp/ws/tile/Tokyo5000-900913/{$z}/{$x}/{$y}.jpg`<br>主机编号 `-` |
| `341`<br>迅速測図(農林機構) | WGS84 (WebMercator)<br>Z0-17 | JPG<br>2100ms | `https://boiledorange73.sakura.ne.jp/ws/tile/Kanto_Rapid-900913/{$z}/{$x}/{$y}.jpg`<br>主机编号 `-` |

</details>

<details><summary>透明叠加图层（路网 / 铁路 / 海图 / 境界）（42）</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 | 奥维 URL 模板与主机编号 |
| --- | --- | --- | --- |
| `331`<br>高德路网标注（透明叠加） | GCJ-02 (火星墨卡托)<br>Z1-18 | PNG<br>1800ms | `http://webst0{$serverpart}.is.autonavi.com/appmaptile?style=8&x={$x}&y={$y}&z={$z}`<br>主机编号 `1-4` |
| `342`<br>高德纯路网无文字（透明叠加） | GCJ-02 (火星墨卡托)<br>Z1-18 | PNG<br>1750ms | `http://wprd0{$serverpart}.is.autonavi.com/appmaptile?x={$x}&y={$y}&z={$z}&lang=zh_cn&size=1&scl=2&style=8`<br>主机编号 `1-4` |
| `343`<br>腾讯纯道路骨架（透明叠加） | GCJ-02 (火星墨卡托)<br>Z1-18 | PNG<br>1200ms | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=2&version=255`<br>主机编号 `0-3` |
| `344`<br>腾讯路网地名标注（透明叠加） | GCJ-02 (火星墨卡托)<br>Z1-18 | PNG<br>850ms | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=3&version=255`<br>主机编号 `0-3` |
| `345`<br>Google 纯路网地名注记（透明叠加·GCJ-02） | GCJ-02 (火星墨卡托)<br>Z1-20 | PNG<br>1700ms | `https://mt{$serverpart}.google.com/vt/lyrs=h&hl=zh-CN&gl=cn&x={$x}&y={$y}&z={$z}`<br>主机编号 `0-3` |
| `346`<br>Google 纯路网地名注记（透明叠加·WGS84） | WGS84 (WebMercator)<br>Z1-20 | PNG<br>1150ms | `https://mt{$serverpart}.google.com/vt/lyrs=h&hl=zh-CN&x={$x}&y={$y}&z={$z}`<br>主机编号 `0-3` |
| `347`<br>CartoDB Dark 暗黑透明地名注记（叠加层） | WGS84 (WebMercator)<br>Z1-20 | PNG<br>1000ms | `https://{$serverpart}.basemaps.cartocdn.com/dark_only_labels/{$z}/{$x}/{$y}.png`<br>主机编号 `a-d` |
| `348`<br>CartoDB Voyager 透明地名路网注记（叠加层） | WGS84 (WebMercator)<br>Z1-20 | PNG<br>900ms | `https://{$serverpart}.basemaps.cartocdn.com/rastertiles/voyager_only_labels/{$z}/{$x}/{$y}.png`<br>主机编号 `a-d` |
| `349`<br>Esri 全球地名与境界标注（透明叠加） | WGS84 (WebMercator)<br>Z1-19 | PNG<br>350ms | `https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `350`<br>Esri 全球透明交通路网（透明叠加） | WGS84 (WebMercator)<br>Z1-19 | PNG<br>1400ms | `https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Transportation/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `351`<br>OpenSeaMap 全球航海海图（透明叠加） | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1250ms | `https://tiles.openseamap.org/seamark/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `352`<br>Waymarked Trails 徒步路线（透明叠加） | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1000ms | `https://tile.waymarkedtrails.org/hiking/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `353`<br>Global Forest Watch 森林生态变化监测（透明叠加） | WGS84 (WebMercator)<br>Z1-12 | PNG<br>2500ms | `https://tiles.globalforestwatch.org/umd_tree_cover_loss/latest/dynamic/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `354`<br>OpenFlightMaps 航空空域与禁飞/管制区（透明叠加） | WGS84 (WebMercator)<br>Z4-14 | PNG<br>3150ms | `https://nwy-tiles-api.prod.newaydata.com/tiles/{$z}/{$x}/{$y}.png?path=latest/aero/latest`<br>主机编号 `-` |
| `355`<br>Waymarked Trails 骑行路线（透明叠加） | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1450ms | `https://tile.waymarkedtrails.org/cycling/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `356`<br>WDPA 全球自然保护区与国家公园红线（透明叠加） | WGS84 (WebMercator)<br>Z1-14 | PNG<br>1250ms | `https://data-gis.unep-wcmc.org/server/rest/services/ProtectedSites/The_World_Database_of_Protected_Areas/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `358`<br>[AT] Vienna: Beschriftungen (annotations) | WGS84 (WebMercator)<br>Z12-19 | PNG<br>1400ms | `https://mapsneu.wien.gv.at/wmts/beschriftung/normal/google3857/{$z}/{$y}/{$x}.png`<br>主机编号 `-` |
| `359`<br>[CH] Kanton Bern: Gebäudegrundrisse | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1500ms | `https://tile.osm.ch/bbe/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `462`<br>Arcgis World_Navigation_Charts | WGS84 (WebMercator)<br>Z1-12 | PNG<br>2000ms | `http://services.arcgisonline.com/arcgis/rest/services/Specialty/World_Navigation_Charts/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `485`<br>Arcgis_World_Boundaries_and_Places_Alternate备用 | WGS84 (WebMercator)<br>Z1-12 | PNG<br>750ms | `http://services.arcgisonline.com/arcgis/rest/services/Reference/World_Boundaries_and_Places_Alternate/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `480`<br>Arcgis_World_Dark_Gray_Reference | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1000ms | `http://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `478`<br>Arcgis_World_Light_Gray_Reference | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1300ms | `http://services.arcgisonline.com/arcgis/rest/services/Canvas/World_Light_Gray_Reference/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `464`<br>Arcgis_World_Ocean_Reference | WGS84 (WebMercator)<br>Z1-16 | PNG<br>1200ms | `http://services.arcgisonline.com/arcgis/rest/services/Ocean/World_Ocean_Reference/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `487`<br>Arcgis_World_Reference_Overlay | WGS84 (WebMercator)<br>Z1-13 | PNG<br>1850ms | `http://services.arcgisonline.com/arcgis/rest/services/Reference/World_Reference_Overlay/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `556`<br>CartoDb Dark Matter (No Labels) | WGS84 (WebMercator)<br>Z0-20 | PNG<br>350ms | `http://basemaps.cartocdn.com/dark_nolabels/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `557`<br>CartoDb Positron (No Labels) | WGS84 (WebMercator)<br>Z0-20 | PNG<br>950ms | `http://basemaps.cartocdn.com/light_nolabels/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `360`<br>Esri.ArcticOceanReference | WGS84 (WebMercator)<br>Z1-24 | PNG<br>1600ms | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Arctic_Ocean_Reference/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `361`<br>Google Roads | WGS84 (WebMercator)<br>Z0-19 | PNG<br>1700ms | `https://mt1.google.com/vt/lyrs=h&x={$x}&y={$y}&z={$z}`<br>主机编号 `-` |
| `558`<br>Strava All | WGS84 (WebMercator)<br>Z0-15 | PNG<br>1150ms | `https://heatmap-external-b.strava.com/tiles/all/bluered/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `559`<br>Strava Run | WGS84 (WebMercator)<br>Z0-15 | PNG<br>1400ms | `https://heatmap-external-b.strava.com/tiles/run/bluered/{$z}/{$x}/{$y}.png?v=19`<br>主机编号 `-` |
| `362`<br>Strava.All | WGS84 (WebMercator)<br>Z1-15 | PNG<br>1800ms | `https://heatmap-external-a.strava.com/tiles/all/hot/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `363`<br>Strava.Ride | WGS84 (WebMercator)<br>Z1-15 | PNG<br>950ms | `https://heatmap-external-a.strava.com/tiles/ride/hot/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `364`<br>Strava.Run | WGS84 (WebMercator)<br>Z1-15 | PNG<br>1300ms | `https://heatmap-external-a.strava.com/tiles/run/bluered/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `365`<br>Strava.Water | WGS84 (WebMercator)<br>Z1-15 | PNG<br>400ms | `https://heatmap-external-a.strava.com/tiles/water/blue/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `366`<br>Strava.Winter | WGS84 (WebMercator)<br>Z1-15 | PNG<br>900ms | `https://heatmap-external-a.strava.com/tiles/winter/hot/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `367`<br>tile.waymarkedtrails.org / riding | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1300ms | `https://tile.waymarkedtrails.org/riding/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `368`<br>智图世界水系无注记专题图 | GCJ-02 (火星墨卡托)<br>Z1-10 | PNG<br>1050ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/hydrogrphic_net_symbolonly/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `369`<br>智图世界水系标注专题图 | GCJ-02 (火星墨卡托)<br>Z1-10 | PNG<br>1050ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/hydrogrphic_net_labelonly/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `370`<br>智图植被专题图 | GCJ-02 (火星墨卡托)<br>Z1-10 | PNG<br>950ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/vegetation/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `371`<br>智图海洋专题图 | GCJ-02 (火星墨卡托)<br>Z1-10 | PNG<br>1200ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/ocean/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `372`<br>智图行政区域 | GCJ-02 (火星墨卡托)<br>Z1-10 | PNG<br>1250ms | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/administrative_division_boundaryandlabel/MapServer/tile/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `373`<br>腾讯路网小字体 | GCJ-02 (火星墨卡托)<br>Z1-18 | PNG<br>1350ms | `http://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&styleid=2&version=110`<br>主机编号 `0-3` |

</details>

<details><summary>港澳台与亚太 / 欧美官方测绘（30）</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 | 奥维 URL 模板与主机编号 |
| --- | --- | --- | --- |
| `357`<br>台湾通用电子地图（NLSC 官方） | WGS84 (WebMercator)<br>Z1-20 | PNG<br>2400ms | `https://wmts.nlsc.gov.tw/wmts/EMAP/default/GoogleMapsCompatible/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `374`<br>台湾正射影像卫星图（NLSC 官方） | WGS84 (WebMercator)<br>Z1-20 | JPG<br>1750ms | `https://wmts.nlsc.gov.tw/wmts/PHOTO2/default/GoogleMapsCompatible/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `375`<br>香港地政总署矢量底图（LandsD） | WGS84 (WebMercator)<br>Z1-20 | PNG<br>1600ms | `https://mapapi.geodata.gov.hk/gs/api/v1.0.0/xyz/basemap/wgs84/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `376`<br>香港地政总署航拍影像（LandsD） | WGS84 (WebMercator)<br>Z1-19 | PNG<br>2300ms | `https://mapapi.geodata.gov.hk/gs/api/v1.0.0/xyz/imagery/wgs84/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `377`<br>香港地政总署中文标注（透明叠加） | WGS84 (WebMercator)<br>Z1-20 | PNG<br>950ms | `https://mapapi.geodata.gov.hk/gs/api/v1.0.0/xyz/label/hk/tc/wgs84/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `378`<br>日本国土地理院标准地图（GSI） | WGS84 (WebMercator)<br>Z2-18 | PNG<br>1300ms | `https://cyberjapandata.gsi.go.jp/xyz/std/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `379`<br>日本国土地理院航拍影像（GSI SeamlessPhoto） | WGS84 (WebMercator)<br>Z2-18 | JPG<br>1300ms | `https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{$z}/{$x}/{$y}.jpg`<br>主机编号 `-` |
| `380`<br>日本国土地理院阴影起伏图（GSI Hillshade） | WGS84 (WebMercator)<br>Z2-16 | PNG<br>2200ms | `https://cyberjapandata.gsi.go.jp/xyz/hillshademap/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `381`<br>新加坡 OneMap 官方标准地图 | WGS84 (WebMercator)<br>Z11-19 | PNG<br>1800ms | `https://www.onemap.gov.sg/maps/tiles/Default/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `382`<br>瑞士 SwissTopo 官方地形图 | WGS84 (WebMercator)<br>Z2-18 | JPG<br>900ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.pixelkarte-farbe/default/current/3857/{$z}/{$x}/{$y}.jpeg`<br>主机编号 `-` |
| `383`<br>瑞士 SwissTopo 官方航拍影像 | WGS84 (WebMercator)<br>Z2-19 | JPG<br>600ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.swissimage/default/current/3857/{$z}/{$x}/{$y}.jpeg`<br>主机编号 `-` |
| `385`<br>[AT] basemap.at | WGS84 (WebMercator)<br>Z1-20 | PNG<br>3500ms | `https://mapsneu.wien.gv.at/basemap/geolandbasemap/normal/google3857/{$z}/{$y}/{$x}.png`<br>主机编号 `-` |
| `386`<br>[AT] basemap.at Orthofoto | WGS84 (WebMercator)<br>Z1-20 | JPG<br>1650ms | `https://mapsneu.wien.gv.at/basemap/bmaporthofoto30cm/normal/google3857/{$z}/{$y}/{$x}.jpeg`<br>主机编号 `-` |
| `387`<br>[AT] basemap.at Overlay | WGS84 (WebMercator)<br>Z1-20 | PNG<br>5800ms | `https://mapsneu.wien.gv.at/basemap/bmapoverlay/normal/google3857/{$z}/{$y}/{$x}.png`<br>主机编号 `-` |
| `388`<br>[AT] basemap.at Surface | WGS84 (WebMercator)<br>Z1-19 | JPG<br>1400ms | `https://mapsneu.wien.gv.at/basemap/bmapoberflaeche/grau/google3857/{$z}/{$y}/{$x}.jpeg`<br>主机编号 `-` |
| `389`<br>[AT] basemap.at Terrain | WGS84 (WebMercator)<br>Z1-19 | JPG<br>1800ms | `https://mapsneu.wien.gv.at/basemap/bmapgelaende/grau/google3857/{$z}/{$y}/{$x}.jpeg`<br>主机编号 `-` |
| `390`<br>[CH] swisstopo SWISSALTI3D | WGS84 (WebMercator)<br>Z1-18 | PNG<br>1250ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.swissalti3d-reliefschattierung/default/current/3857/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `391`<br>[CH] swisstopo swissSURFACE3D | WGS84 (WebMercator)<br>Z1-18 | PNG<br>950ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.swisssurface3d-reliefschattierung-multidirektional/default/current/3857/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `392`<br>[JP] Japan GSI airphoto Imagery | WGS84 (WebMercator)<br>Z14-18 | PNG<br>2250ms | `https://cyberjapandata.gsi.go.jp/xyz/airphoto/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `394`<br>[SG] Singapore OneMap Orthophoto | WGS84 (WebMercator)<br>Z10-18 | PNG<br>1600ms | `https://www.onemap.gov.sg/maps/tiles/Satellite/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `395`<br>[TW] NLSC General Map with Contour line | WGS84 (WebMercator)<br>Z1-15 | PNG<br>1800ms | `https://wmts.nlsc.gov.tw/wmts/EMAP5_OPENDATA/default/EPSG:3857/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `396`<br>[TW] Taiwan e-Map Open Data | WGS84 (WebMercator)<br>Z1-15 | PNG<br>1700ms | `https://wmts.nlsc.gov.tw/wmts/EMAP6_OPENDATA/default/GoogleMapsCompatible/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `398`<br>SwissFederalGeoportal.NationalMapGrey | WGS84 (WebMercator)<br>Z2-18 | JPG<br>950ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.pixelkarte-grau/default/current/3857/{$z}/{$x}/{$y}.jpeg`<br>主机编号 `-` |
| `399`<br>地理院タイル(English) | WGS84 (WebMercator)<br>Z5-11 | PNG<br>1950ms | `https://cyberjapandata.gsi.go.jp/xyz/english/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `400`<br>地理院タイル(土地利用図) | WGS84 (WebMercator)<br>Z11-14 | PNG<br>1400ms | `https://cyberjapandata.gsi.go.jp/xyz/lum200k/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `401`<br>地理院タイル(淡色地図) | WGS84 (WebMercator)<br>Z2-18 | PNG<br>1000ms | `https://cyberjapandata.gsi.go.jp/xyz/pale/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `402`<br>地理院タイル(白地図) | WGS84 (WebMercator)<br>Z5-14 | PNG<br>1200ms | `https://cyberjapandata.gsi.go.jp/xyz/blank/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `410`<br>地理院タイル(空中写真:電子国土基本図) | WGS84 (WebMercator)<br>Z2-18 | JPG<br>800ms | `https://cyberjapandata.gsi.go.jp/xyz/ort/{$z}/{$x}/{$y}.jpg`<br>主机编号 `-` |
| `411`<br>地理院タイル(色別標高図) | WGS84 (WebMercator)<br>Z5-15 | PNG<br>1050ms | `https://cyberjapandata.gsi.go.jp/xyz/relief/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `412`<br>地理院タイル(都市圏活断層図) | WGS84 (WebMercator)<br>Z11-16 | PNG<br>950ms | `https://cyberjapandata.gsi.go.jp/xyz/afm/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |

</details>

<details><summary>历史影像图源（51）</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 | 奥维 URL 模板与主机编号 |
| --- | --- | --- | --- |
| `227`<br>Esri Wayback 历史卫星影像 (2026-11-18) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>2150ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/3692/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `226`<br>Esri Wayback 历史卫星影像 (2026-10-29) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>2500ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/43291/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `534`<br>Esri Wayback 历史卫星影像 (2014-12-30) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>2450ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/5844/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `535`<br>Esri Wayback 历史卫星影像 (2015-12-16) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>1100ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/28163/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `536`<br>Esri Wayback 历史卫星影像 (2016-12-20) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>1750ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/18966/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `537`<br>Esri Wayback 历史卫星影像 (2017-11-16) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>1700ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/25521/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `538`<br>Esri Wayback 历史卫星影像 (2018-12-14) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>1100ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/23448/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `539`<br>Esri Wayback 历史卫星影像 (2019-12-12) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>900ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/4756/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `540`<br>Esri Wayback 历史卫星影像 (2020-12-16) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>1000ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/29260/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `541`<br>Esri Wayback 历史卫星影像 (2021-12-21) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>850ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/26120/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `542`<br>Esri Wayback 历史卫星影像 (2022-12-14) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>900ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/45134/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `543`<br>Esri Wayback 历史卫星影像 (2023-12-07) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>800ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/56102/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `544`<br>Esri Wayback 历史卫星影像 (2024-12-12) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>900ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/16453/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `545`<br>Esri Wayback 历史卫星影像 (2025-12-18) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>800ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/13192/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `223`<br>[AT] imagico.de: Eastern Alps autumn colors 2019 | WGS84 (WebMercator)<br>Z1-13 | PNG<br>1950ms | `https://imagico.de/map/osmim_tiles.php?layer=S2B_R022_N47_20191026T101029&z={$z}&x={$x}&y={$y!}`<br>主机编号 `-` |
| `228`<br>[CH] Canton Fribourg 2016 | WGS84 (WebMercator)<br>Z3-21 | PNG<br>1700ms | `https://mapproxy.osm.ch/tiles/fribourg_2016/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `229`<br>[CH] imagico.de: Central Alps in late September 2016 | WGS84 (WebMercator)<br>Z1-13 | PNG<br>1300ms | `https://imagico.de/map/osmim_tiles.php?layer=S2A_R065_N47_20160929T102022&z={$z}&x={$x}&y={$y!}`<br>主机编号 `-` |
| `230`<br>[CH] imagico.de: Western Alps autumn colors 2017 | WGS84 (WebMercator)<br>Z1-13 | PNG<br>1750ms | `https://imagico.de/map/osmim_tiles.php?layer=walps_autumn_2017&z={$z}&x={$x}&y={$y!}`<br>主机编号 `-` |
| `231`<br>[CH] Kanton Aargau 20cm (AGIS 2020) | WGS84 (WebMercator)<br>Z4-20 | PNG<br>1200ms | `https://mapproxy.osm.ch/tiles/AGIS2020/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `232`<br>[CH] Kanton Aargau 20cm (AGIS 2021) | WGS84 (WebMercator)<br>Z4-20 | PNG<br>1000ms | `https://mapproxy.osm.ch/tiles/AGIS2021/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `233`<br>[CH] Kanton Aargau 20cm (AGIS 2022) | WGS84 (WebMercator)<br>Z4-20 | PNG<br>1800ms | `https://mapproxy.osm.ch/tiles/AGIS2022/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `234`<br>[CH] Kanton Aargau 20cm (AGIS 2023) | WGS84 (WebMercator)<br>Z4-20 | PNG<br>1600ms | `https://mapproxy.osm.ch/tiles/AGIS2023/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `236`<br>[CH] Kanton Aargau 25cm (AGIS 2014) | WGS84 (WebMercator)<br>Z8-19 | PNG<br>1950ms | `https://mapproxy.osm.ch/tiles/AGIS2014/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `237`<br>[CH] Kanton Aargau 25cm (AGIS 2016) | WGS84 (WebMercator)<br>Z8-19 | PNG<br>2350ms | `https://mapproxy.osm.ch/tiles/AGIS2016/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `238`<br>[CH] Kanton Aargau 25cm (AGIS 2017) | WGS84 (WebMercator)<br>Z2-19 | PNG<br>1450ms | `https://mapproxy.osm.ch/tiles/AGIS2017/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `239`<br>[CH] Kanton Aargau 25cm (AGIS 2019) | WGS84 (WebMercator)<br>Z4-19 | PNG<br>1500ms | `https://mapproxy.osm.ch/tiles/AGIS2019/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `240`<br>[CH] Kanton Basel-Landschaft 10cm (2015) | WGS84 (WebMercator)<br>Z17-21 | PNG<br>1600ms | `https://mapproxy.osm.ch/tiles/KTBASELLANDSCHAFT2015/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `241`<br>[CH] Kanton Basel-Stadt 2015 | WGS84 (WebMercator)<br>Z8-21 | PNG<br>1200ms | `https://mapproxy.osm.ch/tiles/KTBASELSTADT2015/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `242`<br>[CH] Kanton Basel-Stadt 2017 | WGS84 (WebMercator)<br>Z7-21 | PNG<br>1250ms | `https://mapproxy.osm.ch/tiles/KTBASELSTADT2017/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `243`<br>[CH] Stadt Uster Orthophoto 2008 10cm | WGS84 (WebMercator)<br>Z6-21 | PNG<br>1100ms | `https://mapproxy.osm.ch/tiles/uster/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `244`<br>[CH] Stadt Zürich Luftbild 2011 | WGS84 (WebMercator)<br>Z4-21 | PNG<br>850ms | `https://mapproxy.osm.ch/tiles/zh_luftbild2011/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw`<br>主机编号 `-` |
| `245`<br>[DE] Berlin/Geoportal DOP20RGB (2017) | WGS84 (WebMercator)<br>Z1-20 | PNG<br>2000ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2017-dop20rgb/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `246`<br>[DE] Berlin/Geoportal DOP20RGB (2018) | WGS84 (WebMercator)<br>Z1-20 | PNG<br>1850ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2018-dop20rgb/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `247`<br>[DE] Berlin/Geoportal DOP20RGB (2019) | WGS84 (WebMercator)<br>Z1-20 | PNG<br>1700ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2019-dop20rgb/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `248`<br>[DE] Berlin/Geoportal DOP20RGB (2020) | WGS84 (WebMercator)<br>Z1-20 | PNG<br>1900ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2020-truedop20rgb/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `249`<br>[DE] Berlin/Geoportal DOP20RGB (2021) | WGS84 (WebMercator)<br>Z1-20 | PNG<br>2700ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2021-dop20rgbi/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `250`<br>[DE] Berlin/Geoportal DOP20RGB (2022) | WGS84 (WebMercator)<br>Z1-20 | PNG<br>2150ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2022-dop20rgbi/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `251`<br>[DE] Berlin/Geoportal DOP20RGB (2023) | WGS84 (WebMercator)<br>Z1-20 | PNG<br>2050ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2023-dop20rgbi/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `252`<br>[DE] Berlin/Geoportal DOP20RGB (2024) | WGS84 (WebMercator)<br>Z1-20 | PNG<br>2150ms | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2024-dop20rgbi/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `256`<br>[DE] Berlin/Geoportal TrueDOP20RGB (2020) | WGS84 (WebMercator)<br>Z1-20 | PNG<br>1950ms | `https://tiles.codefor.de/berlin-2020-truedop20rgb/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `393`<br>[JP] Japan GSI airphoto Imagery/update 2019 | WGS84 (WebMercator)<br>Z14-18 | PNG<br>1850ms | `https://cyberjapandata.gsi.go.jp/xyz/nendophoto2019/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `468`<br>Esri Wayback 历史卫星影像 (2019-05-15) | WGS84 (WebMercator)<br>Z1-20 | JPG<br>700ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer/tile/9598/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `225`<br>Esri Wayback 历史卫星影像 (2026-09-24) | WGS84 (WebMercator)<br>Z1-19 | PNG<br>900ms | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/63116/{$z}/{$y}/{$x}`<br>主机编号 `-` |
| `397`<br>SwissFederalGeoportal.JourneyThroughTime | WGS84 (WebMercator)<br>Z2-18 | PNG<br>1400ms | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.zeitreihen/default/18641231/3857/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `403`<br>地理院タイル(空中写真:1936年～1942年\|東京23区) | WGS84 (WebMercator)<br>Z13-18 | PNG<br>350ms | `https://cyberjapandata.gsi.go.jp/xyz/ort_riku10/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `404`<br>地理院タイル(空中写真:1945～1950年) | WGS84 (WebMercator)<br>Z15-17 | PNG<br>450ms | `https://cyberjapandata.gsi.go.jp/xyz/ort_USA10/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `405`<br>地理院タイル(空中写真:1961～1964年) | WGS84 (WebMercator)<br>Z15-17 | PNG<br>400ms | `https://cyberjapandata.gsi.go.jp/xyz/ort_old10/{$z}/{$x}/{$y}.png`<br>主机编号 `-` |
| `406`<br>地理院タイル(空中写真:1974～1978年) | WGS84 (WebMercator)<br>Z10-17 | JPG<br>200ms | `https://cyberjapandata.gsi.go.jp/xyz/gazo1/{$z}/{$x}/{$y}.jpg`<br>主机编号 `-` |
| `407`<br>地理院タイル(空中写真:1979～1983年) | WGS84 (WebMercator)<br>Z15-17 | JPG<br>300ms | `https://cyberjapandata.gsi.go.jp/xyz/gazo2/{$z}/{$x}/{$y}.jpg`<br>主机编号 `-` |
| `408`<br>地理院タイル(空中写真:1984～1986年) | WGS84 (WebMercator)<br>Z15-17 | JPG<br>700ms | `https://cyberjapandata.gsi.go.jp/xyz/gazo3/{$z}/{$x}/{$y}.jpg`<br>主机编号 `-` |
| `409`<br>地理院タイル(空中写真:1988～1990年) | WGS84 (WebMercator)<br>Z15-17 | JPG<br>200ms | `https://cyberjapandata.gsi.go.jp/xyz/gazo4/{$z}/{$x}/{$y}.jpg`<br>主机编号 `-` |

</details>

<details><summary>🔑 需要个人 API Key 的图源与申请入口</summary>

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

</details>

<a id="faq"></a>

## ❓ 常见问题

```mermaid
flowchart TD
    A[图层无法使用] --> B{能否导入}
    B -->|否| C[下载二维码原图并检查编号冲突]
    B -->|是| D{底图是否可见}
    D -->|否| E[检查网络与授权并切换缩放级别]
    D -->|是| F[检查叠加层顺序与坐标系]
```

<details><summary>白屏、瓦片缺失或扫码失败</summary>

先关闭叠加层试载底图。若只有局部空白，检查覆盖范围与缩放层级。若所有级别均失败，切换到同地区其他来源，并检查是否需要个人密钥。扫码失败时打开二维码原图，避免使用压缩截图。

</details>

**导入与显示**

- **无法导入 .ovmap 怎么办？** 请改用[扫码导入](#import)。Windows 奥维 10.7.7 已验证过一组 18 个图层的二维码，其他版本请先试扫一组。
- **为什么有的图源在国内会偏移？** 国内互联网地图常用 GCJ-02。清单里的坐标系已经标注，GCJ-02 图源可与高德/腾讯路网对齐，WGS84 图源适合无偏移全球底图。

**速度与图源选择**

- **表里的延迟能代表国内速度吗？** 不能。延迟来自 GitHub 海外节点 `ubuntu-latest`，不代表中国大陆访问速度。
- **历史影像在哪里？** 见分类包 `08-historical-imagery.ovmap` 和上方「历史影像图源」清单，名称中带发布或拍摄日期。
- **天地图等官方源为什么要自己申请 Key？** 这些服务需要个人免费密钥。仓库只提供占位模板，不内置公共 Key。

<a id="features"></a>

## ✨ 项目特色

```mermaid
flowchart TD
    A[公开图源] --> B[解析路径与去重] --> C[测活与健康记录]
    C --> D[分类及评分]
    D --> E[订阅与地图包]
    D --> F[二维码与质量记录]
    E --> G[README 与统计图]
    F --> G
```

- 自动发现公开的 XYZ、WMTS 和 QuadKey 瓦片路径，合并重复地址并检查返回的图片。
- 按线路和用途组织图源，保留坐标系、缩放层级与叠加关系。
- GitHub Actions 每日计划运行两次，同步生成订阅、二维码和本页统计。

[快速开始](#quick-start) · [高级配置](#advanced) · [免责声明](#disclaimer)

<a id="advanced"></a>

## 🛠️ 高级配置

<details><summary>脚本订阅与 JSON 读取</summary>

直接拉取 JSON 订阅源即可获取全部存活图源的结构化参数及 `ovobj_qr` 官方扫码协议串：
```bash
curl -sL https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription.json | jq '.meta'
```

</details>

<details><summary>Cloudflare Workers 自建代理与二维码生成</summary>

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

</details>

<details><summary>本地运行、自动更新与二次开发</summary>

[查看采集配置与统计说明](DISCOVERY.md)

本项目纯 Python 标准库实现，**零第三方运行依赖**，内置原生 `.ovmap` 二进制编解码器、多源采集器、语义去重器与高并发瓦片测活引擎。

```bash
# 1. 全网自动发现最新图源 + 去重 + 真实瓦片测活 + 生成全部订阅产物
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

### 🔄 自动发现与每日两次更新机制
- **多渠道自动发现**：每日两次定时通过 GitHub Search API 检索新更新的 `.ovmap` / QGIS XML / JSON / 瓦片清单仓库，并同步拉取 OpenStreetMap Wiki 瓦片目录与 Esri World Imagery Wayback 最新卫星影像发布。
- **安全与防误删保障**：内置 SSRF 内网地址拦截、私有 Token 自动过滤与脱敏、历史存活池保底回测以及每日增删差异审计（[`dist/changelog.json`](dist/changelog.json)）。
- **自定义发现种子**：编辑 [`data/discovery_seeds.json`](data/discovery_seeds.json) 即可追加自定义 GitHub 检索词或公开网页图源地址。

</details>

## 🤝 参与贡献

发现失效图源、坐标标注错误或希望补充公开图源时，请在本仓库提交 Issue，并附上图源名称、URL 模板和复现说明。地图服务商如需下架或更正收录条目，请提交 takedown Issue，并写明权利依据、涉及 URL 与联系方式。本地构建与测试步骤见下一节。

---

<a id="disclaimer"></a>

## ⚠️ 免责声明

- 本仓库仅收录互联网公开可访问的在线瓦片图源地址与开源社区配置，不托管、不代理、不存储任何地图瓦片数据。
- 部分境外图源（如 Google、部分海外节点）受网络环境影响，国内访问速度可能随网络条件变化；请严格遵守各图源服务商的 Terms of Service 及当地测绘法规，仅限个人学习、户外探索与非商业研究用途。

[返回快速开始](#quick-start) · [下载与订阅](#download) · [项目特色](#features)
