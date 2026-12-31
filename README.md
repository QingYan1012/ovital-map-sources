<a id="top"></a>

![Ovital Map Sources · 奥维互动地图图源订阅](docs/readme/cover.svg)

# 奥维互动地图图源订阅

<a href="#sources"><img alt="收录图源" src="https://img.shields.io/badge/Sources-265-16836c?style=flat-square"></a> <a href="#changes"><img alt="最后更新" src="https://img.shields.io/badge/Updated-2026-12-31-2869c4?style=flat-square"></a> <a href="https://github.com/QingYan1012/ovital-map-sources/actions/workflows/ci.yml"><img alt="CI Tests" src="https://github.com/QingYan1012/ovital-map-sources/actions/workflows/ci.yml/badge.svg"></a> <a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/License-MIT-52657f?style=flat-square"></a>

🌐 **简体中文** · [繁體中文](readme/README.zh-TW.md) · [English](readme/README.en.md) · [日本語](readme/README.ja.md) · [한국어](readme/README.ko.md) · [Русский](readme/README.ru.md) · [Español](readme/README.es.md) · [Français](readme/README.fr.md)

扫码导入卫星影像、路网和地形图，或下载 JSON 订阅与 QGIS 配置。

**[常用二维码](#common-qr) · [⚡ 直连部署](#direct-deploy) · [下载二维码包](dist/recommended-qr.zip) · [下载与订阅](#download) · [在线选图](https://qingyan1012.github.io/ovital-map-sources/)**

[导入教程](#import) · [质量记录](#quality) · [网络与叠加层](#network-overlays) · [场景推荐](#picks) · [图源清单](#sources) · [常见问题](#faq)

| 收录图源 | 国内候选 | 海外线路 | 图源分类 |
| ---: | ---: | ---: | ---: |
| **265** | **81** | **184** | **7** |

<a id="quick-start"></a>

## 🚀 快速开始

1. **选图**　打开[在线管理页面](https://qingyan1012.github.io/ovital-map-sources/)选取图源。
2. **扫码**　先扫路网或注记，再扫配套底图。
3. **检查**　在奥维里切换到新底图，放大到熟悉的路口。如有偏移，先核对两层的[坐标系](#coordinates)。

<a id="common-qr"></a>

## 📱 常用图源二维码

**组合地图**先扫路网或注记，再扫同组底图。**单层地图**只扫一张。点击二维码可打开原图。

海外网络优先选 Google，国内网络优先选高德。每个编号只需导入一次，路网和底图请按同一行配对。详见[分网络推荐](#network-overlays)。

### 海外网络 · Google · WGS84

| 谷歌路网 | 谷歌卫星 | 谷歌混合 |
| :---: | :---: | :---: |
| [<img src="dist/qr/google-road-overlay/811.png" width="224" alt="811 谷歌路网 WGS84">](dist/qr/google-road-overlay/811.png)<br>`811` · WGS84<br>**🟢 第一步** | [<img src="dist/qr/google-road-overlay/810.png" width="224" alt="810 谷歌卫星 WGS84">](dist/qr/google-road-overlay/810.png)<br>`810` · WGS84<br>**🔵 第二步** | [<img src="dist/qr/google-road-overlay/812.png" width="224" alt="812 谷歌混合 WGS84">](dist/qr/google-road-overlay/812.png)<br>`812` · WGS84<br>**🟣 单层导入** |

### 国内网络 · 高德 · GCJ-02

| 高德路网 | 高德卫星 | 高德电子地图 |
| :---: | :---: | :---: |
| [<img src="dist/qr/google-road-overlay/801.png" width="224" alt="801 高德路网 GCJ-02">](dist/qr/google-road-overlay/801.png)<br>`801` · GCJ-02<br>**🟢 第一步** | [<img src="dist/qr/google-road-overlay/800.png" width="224" alt="800 高德卫星 GCJ-02">](dist/qr/google-road-overlay/800.png)<br>`800` · GCJ-02<br>**🔵 第二步** | [<img src="dist/qr/common/201.png" width="224" alt="201 高德电子地图 GCJ-02">](dist/qr/common/201.png)<br>`201` · GCJ-02<br>**🟣 单层导入** |

### 全球影像 · Esri 与 Bing · WGS84

| Esri 地名注记 | Esri 卫星 | Bing 卫星 |
| :---: | :---: | :---: |
| [<img src="dist/qr/google-road-overlay/803.png" width="224" alt="803 Esri 地名注记 WGS84">](dist/qr/google-road-overlay/803.png)<br>`803` · WGS84<br>**🟢 第一步** | [<img src="dist/qr/google-road-overlay/802.png" width="224" alt="802 Esri 卫星 WGS84">](dist/qr/google-road-overlay/802.png)<br>`802` · WGS84<br>**🔵 第二步** | [<img src="dist/qr/google-road-overlay/804.png" width="224" alt="804 Bing 卫星 WGS84">](dist/qr/google-road-overlay/804.png)<br>`804` · WGS84<br>**🔵 第二步** |

### 中国区域 · Google 与高德 · GCJ-02

| 高德路网 | 谷歌卫星 | 谷歌混合 |
| :---: | :---: | :---: |
| [<img src="dist/qr/google-road-overlay/821.png" width="224" alt="821 高德路网 GCJ-02">](dist/qr/google-road-overlay/821.png)<br>`821` · GCJ-02<br>**🟢 第一步** | [<img src="dist/qr/google-road-overlay/820.png" width="224" alt="820 谷歌卫星 GCJ-02">](dist/qr/google-road-overlay/820.png)<br>`820` · GCJ-02<br>**🔵 第二步** | [<img src="dist/qr/google-road-overlay/822.png" width="224" alt="822 谷歌混合 GCJ-02">](dist/qr/google-road-overlay/822.png)<br>`822` · GCJ-02<br>**🟣 单层导入** |

<details><summary>查看卫星与路网配对编号</summary>

| 底图 | 先扫 | 再扫 |
| --- | :---: | :---: |
| 谷歌卫星 · WGS84 | 811 | 810 |
| 高德卫星 · GCJ-02 | 801 | 800 |
| Esri 卫星 · WGS84 | 803 | 802 |
| Bing 卫星 · WGS84 | 803 | 804 |
| 谷歌卫星 · GCJ-02 | 821 | 820 |

</details>

[查看各平台导入步骤](#import) · [更多图源](#sources) · [下载与订阅](#download)

<a id="direct-deploy"></a>

## ⚡ 直连部署 · Cloudflare Workers

**[打开专属二维码生成器](https://qingyan1012.github.io/ovital-map-sources/#cf-worker)** · [部署目录](workers/google-tile-proxy/) · [手动部署详解](workers/google-tile-proxy/README.md)

已有 Worker 的用户可直接打开生成器。首次配置请准备自己的 Cloudflare 账户与域名，并确认有权使用对应图源。可用性、速度和费用取决于网络与账户方案。

### 手动部署

1. 在 [Workers 控制台](https://dash.cloudflare.com/) 创建 Worker，使用仓库的 [worker.js](workers/google-tile-proxy/worker.js)。保留路径白名单与访问校验。
2. 在 Settings → Variables and Secrets 中添加 [Secret](https://developers.cloudflare.com/workers/configuration/secrets/) `ACCESS_KEY`，由自己设置随机值并保存部署。不要把密钥贴进聊天、仓库或截图。
3. 在 Settings → Domains & Routes 添加[自定义域名](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/)，例如 `tiles.example.com`。等待 DNS 与 HTTPS 证书生效。
4. 打开 `https://tiles.example.com/health`，将示例域名换成自己的域名。返回 `{"ok":true,"service":"ovital-google-tile-proxy"}` 表示服务已响应。还需检查实际瓦片是否能显示。
5. 在[生成器](https://qingyan1012.github.io/ovital-map-sources/#cf-worker)输入域名和密钥，生成 6 张专属二维码。WGS84 先扫 831 再扫 830，GCJ-02 先扫 841 再扫 840。832 和 842 可单独使用。二维码含个人配置，请勿公开分享。

```mermaid
flowchart LR
    A[创建 Worker] --> B[配置密钥] --> C[绑定域名] --> D[健康检查] --> E[生成二维码并试载]
```

### AI 一键部署提示词

使用代码块右上角的复制按钮，交给有权操作该账户的助手。复制文本不会自动执行部署。

```text
请先检查 https://github.com/QingYan1012/ovital-map-sources/tree/main/workers/google-tile-proxy 的 README.md、worker.js 和 wrangler.toml。
向我说明计划，等我确认部署后再操作我的 Cloudflare Worker。保留路径白名单和访问校验。
登录和设置 ACCESS_KEY 由我在控制台完成。不要索取或输出密钥。确认我的自定义域名后再绑定。
验证 HTTPS 和 /health，说明如何生成 6 张专属二维码、按顺序导入并验证瓦片。不要上传二维码。
```

**排查**　域名打不开时检查 DNS 和证书。健康检查成功但瓦片被拒绝时，核对密钥和域名后重新生成。地图空白时，检查图源授权、覆盖区域、网络及缩放级别。

命令行用户可在仓库根目录运行 `python -m ovital_sources build-proxy-qr --help`，查看本地生成与验证选项。

<a id="picks"></a>

## 🧭 按用途选图

在[在线管理页](https://qingyan1012.github.io/ovital-map-sources/)按名称选图。这里使用全量订阅编号。

| 场景 | 编号与图源 | 选择依据 |
| --- | --- | --- |
| 日常浏览 | 201 · 高德矢量电子地图<br>GCJ-02 (火星墨卡托) | 入选精品包 |
| 快速预览 | 219 · Bing 必应最新动态卫星影像（免版本号永不过期）<br>WGS84 (WebMercator) | 海外单次延迟最低的候选底图 |
| 卫星影像 | 211 · Google 卫星混合图（中文标注）<br>WGS84 (WebMercator) | 查看地物纹理 |
| 地物比对 | 216 · Esri ArcGIS Clarity 超清卫星影像<br>WGS84 (WebMercator) | 有区域相对配准通过记录 |
| 户外地形 | 277 · 腾讯地形晕渲地图<br>GCJ-02 (火星墨卡托) | 查看地形起伏 |
| 历史对比 | 228 · [CH] Canton Fribourg 2016<br>WGS84 (WebMercator) | 按影像日期选择 |
| 夜间浏览 | 205 · 腾讯暗黑电子地图<br>GCJ-02 (火星墨卡托) | 暗色底图 |

已排除宽限期和异常图源。除快速预览外，同类优先推荐[评分](dist/quality.json)较高的图源。

<a id="network-overlays"></a>

## 🛣️ 按网络选择叠加层

先核对底图坐标系、覆盖范围和缩放层级，再按当前网络选择服务。海外访问中国区域的 GCJ-02 底图时，仍须配 GCJ-02 路网。

以下使用**全量订阅编号**。扫码导入请看[常用二维码](#common-qr)，组合包有独立编号。

### 海外网络 · 全球 WGS84 底图

| 用途 | 首选 | 备用（按顺序） |
| --- | --- | --- |
| 路网 | 346 · Google 路网 | 361 · Google Roads<br>350 · Esri 交通<br>348 · CARTO Voyager |
| 地名与境界 | 349 · Esri 地名境界 | 348 · CARTO Voyager |
| 夜间注记 | 347 · CARTO Dark | 480 · Esri 深灰注记（Z0–16） |

### 国内网络 · 中国区域 GCJ-02 底图

| 用途 | 首选 | 备用（按顺序） |
| --- | --- | --- |
| 道路与地名 | 331 · 高德路网 | 344 · 腾讯路网 |
| 无文字路网 | 342 · 高德道路 | 343 · 腾讯道路 |

海外网络访问中国区域 GCJ-02 底图可选 345 · Google 路网。

<details><summary>推荐依据与自动替补规则</summary>

每次发布排除失效、宽限期和质量异常的图源。海外参考历史检测，国内参考有效城市抽测，缺少国内样本时按服务商顺序选择。至少 5 个样本且成功率达到 95% 的图层优先。同档全球路网优先 Google，缺失时改用 Esri 或 CARTO。同优先级比较成功率和延迟。路网全部失效时保留纯底图，地名和夜间注记仍可手动选择。注记密度随区域和层级变化，局部瓦片可能完全透明。

</details>

### 卫星底图搭配

在管理页选择同坐标系的叠加层。以下是手动搭配建议，导入包的原有绑定保持不变。

| 底图 | 叠加层 | 层级 |
| --- | --- | --- |
| 213 · Google Earth | 346 · Google 路网 | Z1–20 |
| 215 · Esri 全球影像 | 346 · Google 路网 | Z1–19 |
| 219 · Bing 卫星 | 350 · Esri 交通 | Z1–19 |
| 539 · Wayback (2019-12-12) | 346 · Google 路网 | Z1–19 |
| 958 · [Mapbox 原生卫星](#mapbox)（自备 Token） | 346 · Google 路网 | Z1–20 |
| 200 · 高德卫星 | 331 · 高德路网 | Z1–18 |
| 203 · 腾讯卫星 | 344 · 腾讯路网 | Z1–18 |

历史影像与现行路网的年代可能不同。用于定位前，请在目标区域核对道路交叉口等固定地物。


### NASA Aqua 最近有效日期备用图源

检测时间 2026-12-31 10:40 UTC。每次在线构建按产品独立回查最近 7 天。每个日期至少需要两个地区返回日期吻合、内容不同的有效瓦片。抽样不代表全球覆盖。

备用源单独导入，不替换动态源 271、272。导入后日期固定，需要更新时重新下载。

- **581 假彩色 7-2-1 · 2026-12-30 UTC**（对应 271） · [下载二维码](dist/nasa-latest/581.png) · 已验证北京、上海
- **582 真彩色 · 2026-12-30 UTC**（对应 272） · [下载二维码](dist/nasa-latest/582.png) · 已验证北京、上海

[独立 JSON 及检测明细](dist/nasa-latest.json) · [二维码包](dist/nasa-latest/qr.zip) · [兼容导入包](dist/nasa-latest/maps.ovmap)

### 最新卫星影像

管理页支持每日产品日、Esri 点位拍摄日期、历史分屏及 Sentinel-2 低云检索。详见[影像查询与奥维切片说明](SATELLITE.md)。


### 15 条图源专项复核

专项记录保留原采样结论。本轮状态随构建更新，常规测活不代表深检通过。

| MapID | 专项日期 | 原结论 | 本轮状态 | 原复核说明 |
|---|---|---|---|---|
| 262 | 2026-12-26 | 待复核 | 存量待复核 | 极区投影 EPSG:3031 不支持 |
| 560 | 2026-12-26 | 待复核 | 本期未收录 | 极区投影 EPSG:3031 不支持 |
| 561 | 2026-12-26 | 待复核 | 本期未收录 | 极区投影 EPSG:3413 不支持 |
| 562 | 2026-12-26 | 待复核 | 本期未收录 | 极区投影 EPSG:3031 不支持 |
| 563 | 2026-12-26 | 待复核 | 本期未收录 | 极区投影 EPSG:3413 不支持 |
| 269 | 2026-12-26 | 待复核 | 本期未收录 | 极区投影 EPSG:3031 不支持 |
| 492 | 2026-12-26 | 通过 | 配置已变更 | 同域 HTTPS 直连，地形抽样最高通过 Z13，其他区域存在重复瓦片 |
| 307 | 2026-12-26 | 待复核 | 存量待复核 | 不同区域和层级返回相同图片，暂不计为有效覆盖 |
| 340 | 2026-12-26 | 通过 | 常规测活 | 东京市区 Z14–17 抽样通过 |
| 478 | 2026-12-26 | 通过 | 配置已变更 | HTTPS 注记在 Z8、9、13 可见，Z17、18 样本全透明 |
| 362 | 2026-12-26 | 待复核 | 本期未收录 | 透明热力瓦片为 512 像素，Z10、11 有效，Z12 返回 403 |
| 363 | 2026-12-26 | 待复核 | 本期未收录 | 透明热力瓦片为 512 像素，Z10、11 有效，Z12 返回 403 |
| 536 | 2026-12-26 | 待复核 | 存量待复核 | 部分瓦片回退到其他历史版本，保留原始版本号 |
| 537 | 2026-12-26 | 待复核 | 存量待复核 | 部分瓦片回退到其他历史版本，保留原始版本号 |
| 543 | 2026-12-26 | 待复核 | 存量待复核 | 部分瓦片回退到其他历史版本，保留原始版本号 |

[查看专项采样明细](dist/review-15.json)


### 图源准入与轮换抽检

深检通过 **38/74**（51.4%） · 待验证 18 · 隔离 10

通过 38 · 常规测活 175 · 初检失败 29 · 存量待复核 52 · 隔离 10 · 待验证 18

[逐项检测结果和最近 30 轮趋势](dist/admission.json) · 管理页可按首次发现、恢复上线、路径变更和异常原因筛选。

- NOAA21 VIIRS 真彩色 · 通过 · 默认地址有效区域 广州、北京 · 已验证历史对照 无
- NOAA21 VIIRS M11-I2-I1 · 通过 · 默认地址有效区域 广州、北京 · 已验证历史对照 无
- NOAA21 VIIRS M3-I3-M11 · 通过 · 默认地址有效区域 广州、北京 · 已验证历史对照 无
- NOAA20 VIIRS 真彩色 · 通过 · 默认地址有效区域 广州、北京 · 已验证历史对照 无
- NOAA20 VIIRS M11-I2-I1 · 通过 · 默认地址有效区域 广州、北京 · 已验证历史对照 无
- NOAA20 VIIRS M3-I3-M11 · 通过 · 默认地址有效区域 广州、北京 · 已验证历史对照 无


在线深检至少需两块内容不同的有效瓦片。新增和恢复候选还需通过至少半数样本。两条 MODIS Aqua 日影像仅在默认地址通过时计为成功，历史对照仅用于诊断。最高通过层级仅代表本次抽样。历史日期取自名称或路径，像素变化不能证明实际拍摄时间。


### 图源健康与影像细节

**S** 0 · **A** 185 · **B** 3 · **C** 20 · **待验证** 2 · **异常** 55

海外累计通过率 A ≥ 95%，B ≥ 85%，其余为 C。少于 5 次待验证，有风险提示优先标为异常。S 还要求至少 10 次、通过率 ≥ 99%、近期云测成功率 ≥ 95% 且有配准记录并全部通过。

| 北京影像抽样 | 声明上限 | 最高细节候选 | 云测成功城市 |
|---|---:|---:|---:|
| 200 高德卫星影像图 | Z18 | Z18 | 23/24 |
| 203 腾讯卫星影像图 | Z18 | Z18 | 24/24 |
| 210 Google 卫星影像（无偏移 WGS84） | Z21 | Z21 | — |
| 215 Esri ArcGIS 全球高清卫星影像 | Z19 | Z19 | 23/24 |
| 216 Esri ArcGIS Clarity 超清卫星影像 | Z19 | Z19 | 0/24（跳转 24） |
| 219 Bing 必应最新动态卫星影像（免版本号永不过期） | Z19 | Z19 | 23/24 |

细节候选来自北京单点相邻层级的像素差异，不能证明原生分辨率或全国覆盖。云测仅统计直接返回图片的城市。跳转需另行验证。

精品 7 天窗口最高通过率 · 高德矢量电子地图 100.0%（采样 7 天，共 23 次）

精品 30 天窗口最高通过率 · 高德矢量电子地图 100.0%（采样 10 天，共 28 次）

**精品综合评分前五**　高德矢量电子地图 98.1 · 高德标准电子地图（wprd） 98.1 · 腾讯卫星影像图 98.1 · 腾讯标准电子地图 98.1 · 腾讯暗黑电子地图 98.1

**上游通过率**（至少实测 10 条，排除延后复测）　previous_live_pool 197/197 · curated_2026 68/68 · discover:github:opengeos/qgis-basemaps 0/39 · discover:github:Aroharyo/indonesia-gis-rest-servers 0/12

[逐项质量数据](dist/quality.json) · [影像抽样记录](data/imagery-checks.json)

<a id="import"></a>

## 📲 扫码导入

- **电脑**　打开「自定义地图 → 自定义地图管理 → 扫描二维码」，选择保存的二维码图片。
- **Android / iOS**　用奥维扫描另一台设备上的二维码。若当前版本支持相册识别，也可选取已保存的原图。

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
| 全部 265 条 | [JSON](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/subscription.json) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) |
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

**全部 265 条** · jsDelivr / GitHub Raw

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
| **全量测活可用合集** | 265 | [`all-live.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/all-live.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/all-live.ovmap) |
| **精选核心高频图源** | 71 | [`curated-top.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/curated-top.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/curated-top.ovmap) |
| **国内主流（高德 / 腾讯 / 百度）** | 本分类 9 + 绑定叠加 2 | [`01-china-mainstream.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/01-china-mainstream.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/01-china-mainstream.ovmap) |
| **高清卫星与遥感影像** | 本分类 46 + 绑定叠加 4 | [`02-satellite-imagery.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/02-satellite-imagery.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/02-satellite-imagery.ovmap) |
| **户外地形 / 等高线 / 徒步骑行** | 本分类 27 + 绑定叠加 1 | [`03-outdoor-topo.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/03-outdoor-topo.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/03-outdoor-topo.ovmap) |
| **全球矢量底图 / 暗黑极简** | 本分类 65 + 绑定叠加 1 | [`04-vector-street.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/04-vector-street.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/04-vector-street.ovmap) |
| **透明叠加图层（路网 / 铁路 / 海图 / 境界）** | 38 | [`05-overlays-thematic.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/05-overlays-thematic.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/05-overlays-thematic.ovmap) |
| **港澳台与亚太 / 欧美官方测绘** | 本分类 28 + 绑定叠加 1 | [`06-asia-pacific-official.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/06-asia-pacific-official.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/06-asia-pacific-official.ovmap) |
| **历史影像图源** | 本分类 52 + 绑定叠加 1 | [`08-historical-imagery.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/by-category/08-historical-imagery.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/by-category/08-historical-imagery.ovmap) |
| **多重影像互备与对比合集（含对齐路网）** | 本分类 29 + 绑定叠加 5 | [`multi-imagery.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/multi-imagery.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/multi-imagery.ovmap) |
| **质量评分精品包** | 本分类 15 + 绑定叠加 2 | [`recommended.ovmap`](https://cdn.jsdelivr.net/gh/QingYan1012/ovital-map-sources@main/dist/ovmap/recommended.ovmap) | [Raw](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/recommended.ovmap) |

> 分类包数量可能高于清单中的分类数量。`.ovmap` 包会附带该分类底图已绑定、但不属于本分类的叠加层。表中写成「本分类 N + 绑定叠加 M」。

</details>

<a id="status"></a>

## 📊 采集与测活统计

[更新日志](#changes) · [质量记录](#quality) · [坐标与叠加](#coordinates)

更新于 **2026-12-31 18:40 (北京时间)** · [测活报告](dist/report.json) · [测速与配准](docs/quality.html)

| 原始采集 | 去重及排除 | 去重保留 | 最终收录 | 未收录 |
| ---: | ---: | ---: | ---: | ---: |
| 1,203 | 604 | 599 | 265 | 334 |

去重后保留 **599** 条候选，最终收录 **265** 条，收录率 **44.2%**。部分图源可能延期检测或处于宽限期。

<details><summary>查看各来源采集数量</summary>

| 来源 | 数量 |
| --- | ---: |
| `curated_2026` | 76 |
| `discover:esri-wayback-latest` | 15 |
| `discover:esri-world-imagery` | 1 |
| `discover:github-search` | 328 |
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
| `previous_live_pool` | 265 |

</details>

<a id="changes"></a>

### 📝 更新日志

上轮 265 条，本轮 **新增 0 条**、**移除 0 条**，现收录 265 条。

[查看本轮新增与移除明细](dist/changelog.json)

<a id="quality"></a>

## 📈 质量记录

点击图表可查看原图。筛选条以原始采集量为基准，趋势图按发布批次等距排列。

<p align="center">
  <a href="docs/readme/categories.svg"><img src="docs/readme/categories.svg" width="396" alt="图源分类"></a>
  <a href="docs/readme/routes.svg"><img src="docs/readme/routes.svg" width="396" alt="订阅线路"></a>
</p>

<p align="center">
  <a href="docs/readme/collection.svg"><img src="docs/readme/collection.svg" width="396" alt="原始采集、去重保留与最终收录"></a>
  <a href="docs/readme/trend.svg"><img src="docs/readme/trend.svg" width="396" alt="最近 30 次发布的收录趋势"></a>
</p>

<p align="center">
  <a href="docs/readme/history.svg"><img src="docs/readme/history.svg" width="396" alt="历史可用率与样本数"></a>
  <a href="docs/readme/latency.svg"><img src="docs/readme/latency.svg" width="396" alt="海外节点单次延迟"></a>
</p>

两份榜单均排除宽限保留的图源。历史可用率相同时，样本较多的排在前面。

[最近 30 份快照](docs/readme/history.json) · [检测报告](dist/report.json) · [返回统计](#status)

<details><summary>查看排名明细与健康记录</summary>

**历史可用率**

- 201 · 高德矢量电子地图 — 100.0%（50 次）
- 202 · 高德标准电子地图（wprd） — 100.0%（50 次）
- 203 · 腾讯卫星影像图 — 100.0%（50 次）
- 204 · 腾讯标准电子地图 — 100.0%（50 次）
- 205 · 腾讯暗黑电子地图 — 100.0%（50 次）

**海外节点延迟**

- 480 · Dark Gray Reference — 100 ms
- 291 · ESRI National Geographic USA Topo Maps — 150 ms
- 219 · Bing 必应最新动态卫星影像（免版本号永不过期） — 200 ms
- 409 · 地理院タイル(空中写真:1988～1990年) — 250 ms
- 360 · Esri.ArcticOceanReference — 300 ms

宽限期保留 0 条。曾失败且当前连续成功 1 次的图源有 0 条。可在[诊断报告](dist/report.json)查看失败原因及上次成功时间。

</details>

### 国内城市抽测

每行对应一次云端抽测，按成功城市数和延迟中位数阅读。历史记录仅反映采样时的网络。

| 图源 | 日期 UTC | 成功城市 | 中位数 |
| --- | --- | ---: | ---: |
| 高德矢量电子地图 | 2026-12-20 | 24/24 | 38.5 ms |
| 腾讯卫星影像图 | 2026-12-22 | 24/24 | 132.0 ms |
| Esri ArcGIS 全球高清卫星影像 | 2026-12-20 | 23/24 | 685 ms |
| Esri ArcGIS Clarity 超清卫星影像 | 2026-12-22 | 0/24 | — |
| Bing 必应最新动态卫星影像（免版本号永不过期） | 2026-12-22 | 23/24 | 897 ms |
| Esri 全球透明交通路网（透明叠加） | 2026-12-22 | 24/24 | 854.5 ms |
| 高德卫星影像图 | 2026-12-20 | 23/24 | 62 ms |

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

<details><summary>相对配准 · 10 条通过，6 条待复核</summary>

- 2026-12-20 · 39.9042, 116.4074 · Z15 · 216 对照 215 · 中位残差 2.17 m · 通过
- 2026-12-20 · 39.9928, 116.3913 · Z15 · 216 对照 215 · 中位残差 2.38 m · 通过
- 2026-12-20 · 39.91, 116.46 · Z15 · 216 对照 215 · 中位残差 1.70 m · 通过
- 2026-12-20 · 39.9042, 116.4074 · Z17 · 216 对照 215 · 中位残差 1.79 m · 通过
- 2026-12-20 · 39.9928, 116.3913 · Z17 · 216 对照 215 · 中位残差 暂无 · 待复核
- 2026-12-20 · 39.91, 116.46 · Z17 · 216 对照 215 · 中位残差 暂无 · 待复核
- 2026-12-22 · 31.2304, 121.4737 · Z15 · 216 对照 215 · 中位残差 1.96 m · 通过
- 2026-12-22 · 23.1291, 113.2644 · Z15 · 216 对照 215 · 中位残差 3.98 m · 通过
- 2026-12-20 · 39.9042, 116.4074 · Z15 · 219 对照 215 · 中位残差 3.08 m · 待复核
- 2026-12-20 · 39.9928, 116.3913 · Z15 · 219 对照 215 · 中位残差 1.63 m · 通过
- 2026-12-20 · 39.91, 116.46 · Z15 · 219 对照 215 · 中位残差 2.55 m · 通过
- 2026-12-20 · 39.9042, 116.4074 · Z17 · 219 对照 215 · 中位残差 暂无 · 待复核
- 2026-12-20 · 39.9928, 116.3913 · Z17 · 219 对照 215 · 中位残差 暂无 · 待复核
- 2026-12-20 · 39.91, 116.46 · Z17 · 219 对照 215 · 中位残差 暂无 · 待复核
- 2026-12-22 · 31.2304, 121.4737 · Z15 · 219 对照 215 · 中位残差 3.53 m · 通过
- 2026-12-22 · 23.1291, 113.2644 · Z15 · 219 对照 215 · 中位残差 2.88 m · 通过

</details>

### 客户端兼容性

| 环境 | 验证范围与建议 |
| --- | --- |
| Windows 奥维 10.7.7 | 曾验证 18 个图层的二维码。当前包尚未整包复验。 |
| Android | 暂无本轮实机记录。先试扫一组路网与底图。 |
| iOS | 暂无本轮实机记录。先确认扫码或相册读取功能。 |

<a id="sources"></a>

## 🗂️ 图源清单

按分类展开查看参数和瓦片地址。每组最多显示 20 条，点击分类末尾的链接可返回目录。

> 表中「延迟」为 GitHub 海外节点（`ubuntu-latest`）测活耗时，不代表中国大陆访问速度。

[国内主流](#maps-china-mainstream) · [高清卫星与遥感影像](#maps-satellite-imagery) · [户外地形](#maps-outdoor-topo) · [全球矢量底图](#maps-vector-street) · [透明叠加图层](#maps-overlays-thematic) · [港澳台与亚太](#maps-asia-pacific-official) · [历史影像图源](#maps-historical-imagery)

<a id="maps-china-mainstream"></a>

<details><summary><strong>国内主流（高德 / 腾讯 / 百度）</strong> · 9 条</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `200`<br>高德卫星影像图 | GCJ-02 (火星墨卡托)<br>Z1–18 | JPG<br>0 ms |
| `201`<br>高德矢量电子地图 | GCJ-02 (火星墨卡托)<br>Z1–18 | PNG<br>900 ms |
| `202`<br>高德标准电子地图（wprd） | GCJ-02 (火星墨卡托)<br>Z1–18 | PNG<br>1,850 ms |
| `203`<br>腾讯卫星影像图 | GCJ-02 (火星墨卡托)<br>Z1–18 | JPG<br>1,850 ms |
| `204`<br>腾讯标准电子地图 | GCJ-02 (火星墨卡托)<br>Z1–18 | PNG<br>1,050 ms |
| `205`<br>腾讯暗黑电子地图 | GCJ-02 (火星墨卡托)<br>Z1–18 | PNG<br>1,500 ms |
| `209`<br>腾讯地图 | GCJ-02 (火星墨卡托)<br>Z1–18 | JPG<br>4,300 ms |
| `531`<br>高德地图大字体（老版） | GCJ-02 (火星墨卡托)<br>Z1–18 | PNG<br>1,700 ms |
| `207`<br>高德标准地图（Normal） | GCJ-02 (火星墨卡托)<br>Z1–19 | PNG<br>900 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `200` | `http://webst0{$serverpart}.is.autonavi.com/appmaptile?style=6&x={$x}&y={$y}&z={$z}` | `1-4` |
| `201` | `http://webrd0{$serverpart}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={$x}&y={$y}&z={$z}` | `1-4` |
| `202` | `http://wprd0{$serverpart}.is.autonavi.com/appmaptile?x={$x}&y={$y}&z={$z}&lang=zh_cn&size=1&scl=1&style=7` | `1-4` |
| `203` | `https://p{$serverpart}.map.gtimg.com/sateTiles/{$z}/{$x/16}/{$y!/16}/{$x}_{$y!}.jpg` | `0-3` |
| `204` | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=0` | `0-3` |
| `205` | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&styleid=4&scene=0` | `0-3` |
| `209` | `http://rt{$serverpart}.map.gtimg.com/realtimerender?z={$z}&x={$x}&y={$y!}&type=vector&style=0` | `0-3` |
| `531` | `http://webst0{$serverpart}.is.autonavi.com/appmaptile?style=7&x={$x}&y={$y}&z={$z}` | `1-4` |
| `207` | `http://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=7&x={$x}&y={$y}&z={$z}` | `-` |

</details>

[↑ 返回分类目录](#sources)

</details>

<a id="maps-satellite-imagery"></a>

<details><summary><strong>高清卫星与遥感影像</strong> · 46 条</summary>

<details><summary>第 1–20 条 · Google 卫星影像（无偏移 WGS84） 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `210`<br>Google 卫星影像（无偏移 WGS84） | WGS84 (WebMercator)<br>Z1–21 | JPG<br>0 ms |
| `211`<br>Google 卫星混合图（中文标注） | WGS84 (WebMercator)<br>Z1–21 | JPG<br>0 ms |
| `212`<br>Google 卫星影像（火星坐标 GCJ-02） | GCJ-02 (火星墨卡托)<br>Z1–21 | JPG<br>3,300 ms |
| `213`<br>Google Earth 超清卫星（khms 自动追踪最新版） | WGS84 (WebMercator)<br>Z1–21 | JPG<br>2,050 ms |
| `214`<br>Google 卫星混合图（火星坐标 GCJ-02） | GCJ-02 (火星墨卡托)<br>Z1–21 | JPG<br>1,200 ms |
| `215`<br>Esri ArcGIS 全球高清卫星影像 | WGS84 (WebMercator)<br>Z1–19 | JPG<br>0 ms |
| `216`<br>Esri ArcGIS Clarity 超清卫星影像 | WGS84 (WebMercator)<br>Z1–19 | JPG<br>1,100 ms |
| `217`<br>Bing 必应高清卫星影像（自动追踪最新版） | WGS84 (WebMercator)<br>Z1–19 | JPG<br>650 ms |
| `218`<br>Bing 必应卫星混合图（中文标注·自动追踪最新版） | WGS84 (WebMercator)<br>Z1–19 | JPG<br>1,550 ms |
| `219`<br>Bing 必应最新动态卫星影像（免版本号永不过期） | WGS84 (WebMercator)<br>Z1–19 | JPG<br>200 ms |
| `220`<br>Bing 必应最新动态卫星混合路网（中文） | WGS84 (WebMercator)<br>Z1–19 | JPG<br>950 ms |
| `221`<br>EOX Sentinel-2 无云卫星影像 (2025) | WGS84 (WebMercator)<br>Z1–15 | JPG<br>1,100 ms |
| `222`<br>USGS 美国国家高清卫星影像 | WGS84 (WebMercator)<br>Z1–16 | JPG<br>900 ms |
| `532`<br>Esri Wayback 最新卫星影像 (2026-12-17) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>700 ms |
| `583`<br>NOAA21 VIIRS 真彩色 | WGS84 (WebMercator)<br>Z1–9 | JPG<br>2,200 ms |
| `584`<br>NOAA21 VIIRS M11-I2-I1 | WGS84 (WebMercator)<br>Z1–9 | JPG<br>3,350 ms |
| `585`<br>NOAA21 VIIRS M3-I3-M11 | WGS84 (WebMercator)<br>Z1–9 | JPG<br>1,750 ms |
| `586`<br>NOAA20 VIIRS 真彩色 | WGS84 (WebMercator)<br>Z1–9 | JPG<br>2,050 ms |
| `587`<br>NOAA20 VIIRS M11-I2-I1 | WGS84 (WebMercator)<br>Z1–9 | JPG<br>1,700 ms |
| `588`<br>NOAA20 VIIRS M3-I3-M11 | WGS84 (WebMercator)<br>Z1–9 | JPG<br>1,800 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `210` | `https://mt{$serverpart}.google.com/vt/lyrs=s&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `211` | `https://mt{$serverpart}.google.com/vt/lyrs=y&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `212` | `https://mt{$serverpart}.google.com/vt/lyrs=s&hl=zh-CN&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `213` | `https://khms{$serverpart}.google.com/kh/v=1018&x={$x}&y={$y}&z={$z}` | `0-3` |
| `214` | `https://mt{$serverpart}.google.com/vt/lyrs=y&hl=zh-CN&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `215` | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `216` | `https://clarity.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `217` | `https://ecn.t{$serverpart}.tiles.virtualearth.net/tiles/a{$x}{$y}{$z}{4}.jpeg?g=15674` | `0-3` |
| `218` | `https://ecn.t{$serverpart}.tiles.virtualearth.net/tiles/h{$x}{$y}{$z}{4}.jpeg?g=15674&mkt=zh-CN` | `0-3` |
| `219` | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=A&n=z` | `0-3` |
| `220` | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=A,G,L&n=z` | `0-3` |
| `221` | `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/GoogleMapsCompatible/{$z}/{$y}/{$x}.jpg` | `-` |
| `222` | `https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `532` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/{$z}/{$y}/{$x}` | `-` |
| `583` | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_NOAA21_CorrectedReflectance_TrueColor/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpeg` | `-` |
| `584` | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_NOAA21_CorrectedReflectance_BandsM11-I2-I1/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpeg` | `-` |
| `585` | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_NOAA21_CorrectedReflectance_BandsM3-I3-M11/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpeg` | `-` |
| `586` | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_NOAA20_CorrectedReflectance_TrueColor/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpeg` | `-` |
| `587` | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_NOAA20_CorrectedReflectance_BandsM11-I2-I1/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpeg` | `-` |
| `588` | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_NOAA20_CorrectedReflectance_BandsM3-I3-M11/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpeg` | `-` |

</details>

</details>

<details><summary>第 21–40 条 · [AT] Vienna: Orthofoto (aerial image) 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `224`<br>[AT] Vienna: Orthofoto (aerial image) | WGS84 (WebMercator)<br>Z10–21 | JPG<br>1,500 ms |
| `235`<br>[CH] Kanton Aargau 20cm (AGIS 2025) | WGS84 (WebMercator)<br>Z4–20 | PNG<br>1,500 ms |
| `253`<br>[DE] Berlin/Geoportal DOP20RGB (2025) | WGS84 (WebMercator)<br>Z1–20 | PNG<br>2,700 ms |
| `254`<br>[DE] Berlin/Geoportal DOP20RGB (2025) Sommer | WGS84 (WebMercator)<br>Z1–20 | PNG<br>4,900 ms |
| `255`<br>[DE] Berlin/Geoportal DOP20RGB (2026) | WGS84 (WebMercator)<br>Z1–20 | PNG<br>4,150 ms |
| `467`<br>Arcgis_World_Imagery_Firefly | WGS84 (WebMercator)<br>Z1–12 | JPG<br>600 ms |
| `257`<br>Bing Maps Satellite Imagery | WGS84 (WebMercator)<br>Z0–19 | JPG<br>350 ms |
| `258`<br>Bing卫星中文地名混合图（路网偏） | WGS84 (WebMercator)<br>Z1–18 | JPG<br>450 ms |
| `259`<br>BING卫星图 | WGS84 (WebMercator)<br>Z1–18 | JPG<br>550 ms |
| `260`<br>Bing卫星英文地名混合图（地名偏） | WGS84 (WebMercator)<br>Z1–18 | JPG<br>1,150 ms |
| `261`<br>BING卫星路网英文地名混合图（路网偏） | WGS84 (WebMercator)<br>Z1–18 | JPG<br>2,000 ms |
| `546`<br>Blue Marble Shaded Relief (MODIS) | WGS84 (WebMercator)<br>Z0–8 | JPG<br>1,100 ms |
| `547`<br>Blue Marble Shaded Relief and Bathymetry (MODIS) | WGS84 (WebMercator)<br>Z0–8 | JPG<br>900 ms |
| `548`<br>Digital Elevation Model (Color Index, SRTM) | WGS84 (WebMercator)<br>Z0–12 | PNG<br>1,250 ms |
| `262`<br>Esri.AntarcticImagery | WGS84 (WebMercator)<br>Z1–24 | PNG<br>2,050 ms |
| `274`<br>gibs.earthdata.nasa.gov / GoogleMapsCompatible_Level9 | WGS84 (WebMercator)<br>Z1–18 | JPG<br>350 ms |
| `264`<br>Google Satellite | WGS84 (WebMercator)<br>Z0–20 | JPG<br>500 ms |
| `265`<br>Google Satellite Hybrid | WGS84 (WebMercator)<br>Z0–19 | JPG<br>4,250 ms |
| `266`<br>Google_TMS_11 | GCJ-02 (火星墨卡托)<br>Z1–18 | JPG<br>450 ms |
| `267`<br>Google_TMS_12 | GCJ-02 (火星墨卡托)<br>Z1–18 | PNG<br>2,650 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `224` | `https://mapsneu.wien.gv.at/wmts/lb/farbe/google3857/{$z}/{$y}/{$x}.jpeg` | `-` |
| `235` | `https://mapproxy.osm.ch/tiles/AGIS2025/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `253` | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2025-dop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `254` | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2025-truedop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `255` | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2026-dop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `467` | `http://fly.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Firefly/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `257` | `https://t0.tiles.virtualearth.net/tiles/a{$x}{$y}{$z}{4}.jpeg?g=15674&mkt=en-us&n=z` | `-` |
| `258` | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=A,L&og=1429` | `-` |
| `259` | `http://ecn.dynamic.t{$serverpart}.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=en-us&it=A&shading=hill&n=z&cb=1` | `0-2` |
| `260` | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?it=A,L&og=1446&mkt=zh` | `-` |
| `261` | `http://ecn.dynamic.t{$serverpart}.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=en-us&it=A,G,L&og=1419&n=z` | `0-2` |
| `546` | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief/default/GoogleMapsCompatible_Level8/{$z}/{$y}/{$x}.jpeg` | `-` |
| `547` | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{$z}/{$y}/{$x}.jpeg` | `-` |
| `548` | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/SRTM_Color_Index/default/GoogleMapsCompatible_Level12/{$z}/{$y}/{$x}.png` | `-` |
| `262` | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Antarctic_Imagery/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `274` | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_SNPP_CorrectedReflectance_TrueColor/default//GoogleMapsCompatible_Level9/{$z}/{$y}/{$x}.jpg` | `-` |
| `264` | `https://mt1.google.com/vt/lyrs=s&x={$x}&y={$y}&z={$z}` | `-` |
| `265` | `https://mt1.google.com/vt/lyrs=y&x={$x}&y={$y}&z={$z}` | `-` |
| `266` | `https://www.google.cn/maps/vt?lyrs=s@189&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `267` | `https://www.google.cn/maps/vt?lyrs=y@189&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |

</details>

</details>

<details><summary>第 41–46 条 · NASA VIIRS Black Marble 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `589`<br>NASA VIIRS Black Marble | WGS84 (WebMercator)<br>Z0–8 | PNG<br>300 ms |
| `533`<br>NIMBO – Free Satellite Basemap | WGS84 (WebMercator)<br>Z0–19 | PNG<br>2,800 ms |
| `275`<br>service.pdok.nl / EPSG:3857 | WGS84 (WebMercator)<br>Z1–18 | JPG<br>1,050 ms |
| `590`<br>tiles.maps.eox.at / g | WGS84 (WebMercator)<br>Z1–18 | JPG<br>2,400 ms |
| `591`<br>tiles.maps.eox.at / g | WGS84 (WebMercator)<br>Z1–18 | JPG<br>3,150 ms |
| `276`<br>智图北京街区专题图 | GCJ-02 (火星墨卡托)<br>Z1–15 | PNG<br>850 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `589` | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_Black_Marble/default/2016-01-01/GoogleMapsCompatible_Level8/{$z}/{$y}/{$x}.png` | `-` |
| `533` | `https://prod-data.nimbo.earth/mapcache-free/tms/1.0.0/latest@kermap/{$z}/{$x}/{$y!}.png` | `-` |
| `275` | `https://service.pdok.nl/hwh/luchtfotorgb/wmts/v1_0/Actueel_ortho25/EPSG:3857/{$z}/{$x}/{$y}.jpeg` | `-` |
| `590` | `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{$z}/{$y}/{$x}.jpg` | `-` |
| `591` | `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{$z}/{$y}/{$x}.jpg` | `-` |
| `276` | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/Beijing_Block/MapServer/tile/{$z}/{$y}/{$x}` | `-` |

</details>

</details>

[↑ 返回分类目录](#sources)

</details>

<a id="maps-outdoor-topo"></a>

<details><summary><strong>户外地形 / 等高线 / 徒步骑行</strong> · 27 条</summary>

<details><summary>第 1–20 条 · 腾讯地形晕渲地图 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `277`<br>腾讯地形晕渲地图 | GCJ-02 (火星墨卡托)<br>Z1–14 | JPG<br>1,400 ms |
| `278`<br>Google 地形等高线图（中文） | WGS84 (WebMercator)<br>Z1–16 | JPG<br>2,100 ms |
| `279`<br>OpenTopoMap 户外等高线地形图 | WGS84 (WebMercator)<br>Z1–17 | PNG<br>2,000 ms |
| `280`<br>CyclOSM 户外骑行与等高线图 | WGS84 (WebMercator)<br>Z1–20 | PNG<br>1,300 ms |
| `281`<br>Esri World Topo 全球地形图 | WGS84 (WebMercator)<br>Z1–19 | JPG<br>1,750 ms |
| `282`<br>Esri NatGeo 国家地理经典地图 | WGS84 (WebMercator)<br>Z1–16 | JPG<br>1,750 ms |
| `283`<br>Esri 全球山体阴影（Hillshade） | WGS84 (WebMercator)<br>Z1–16 | JPG<br>3,500 ms |
| `284`<br>USGS 美国国家地形等高线图 | WGS84 (WebMercator)<br>Z1–16 | JPG<br>2,300 ms |
| `285`<br>[CH] Kanton Aargau 50cm DTM/Hillshade | WGS84 (WebMercator)<br>Z2–19 | PNG<br>1,450 ms |
| `286`<br>api.thunderforest.com / cycle | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,050 ms |
| `287`<br>api.thunderforest.com / outdoors | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,200 ms |
| `288`<br>Argenmap (topográfico) | WGS84 (WebMercator)<br>Z0–19 | PNG<br>2,800 ms |
| `289`<br>Australia - Tasmania LIST Topographic | WGS84 (WebMercator)<br>Z0–19 | PNG<br>2,600 ms |
| `290`<br>Bing地形图 | GCJ-02 (火星墨卡托)<br>Z1–18 | JPG<br>950 ms |
| `549`<br>Digital Elevation Model (Color Shaded Relief, ASTER, Terra) | WGS84 (WebMercator)<br>Z0–12 | JPG<br>500 ms |
| `291`<br>ESRI National Geographic USA Topo Maps | WGS84 (WebMercator)<br>Z0–19 | PNG<br>150 ms |
| `292`<br>FREEMAP SK | WGS84 (WebMercator)<br>Z0–19 | PNG<br>2,700 ms |
| `293`<br>gibs.earthdata.nasa.gov / GoogleMapsCompatible_Level12 | WGS84 (WebMercator)<br>Z1–18 | JPG<br>500 ms |
| `550`<br>Google Terrain | WGS84 (WebMercator)<br>Z0–19 | PNG<br>1,450 ms |
| `551`<br>Google Terrain Hybrid | WGS84 (WebMercator)<br>Z0–19 | PNG<br>1,750 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `277` | `https://p{$serverpart}.map.gtimg.com/demTiles/{$z}/{$x/16}/{$y!/16}/{$x}_{$y!}.jpg` | `0-3` |
| `278` | `https://mt{$serverpart}.google.com/vt/lyrs=p&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `279` | `https://{$serverpart}.tile.opentopomap.org/{$z}/{$x}/{$y}.png` | `a-c` |
| `280` | `https://{$serverpart}.tile-cyclosm.openstreetmap.fr/cyclosm/{$z}/{$x}/{$y}.png` | `a-c` |
| `281` | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `282` | `https://server.arcgisonline.com/ArcGIS/rest/services/NatGeo_World_Map/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `283` | `https://server.arcgisonline.com/ArcGIS/rest/services/Elevation/World_Hillshade/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `284` | `https://basemap.nationalmap.gov/arcgis/rest/services/USGSTopo/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `285` | `https://mapproxy.osm.ch/tiles/AGIS2014HILLSHADE/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `286` | `https://api.thunderforest.com/cycle/{$z}/{$x}/{$y}.png` | `-` |
| `287` | `https://api.thunderforest.com/outdoors/{$z}/{$x}/{$y}.png` | `-` |
| `288` | `https://wms.ign.gob.ar/geoserver/gwc/service/tms/1.0.0/mapabase_topo@EPSG%3A3857@png/{$z}/{$x}/{$y!}.png` | `-` |
| `289` | `https://services.thelist.tas.gov.au/arcgis/rest/services/Basemaps/Topographic/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `290` | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,LC,BX,RL&shading=t&n=z&og=1526&cstl=vb&o=webp` | `-` |
| `549` | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/ASTER_GDEM_Color_Shaded_Relief/default/GoogleMapsCompatible_Level12/{$z}/{$y}/{$x}.jpeg` | `-` |
| `291` | `https://services.arcgisonline.com/arcgis/rest/services/USA_Topo_Maps/MapServer/tile/{$z}/{$y}/{$x}.png` | `-` |
| `292` | `https://outdoor.tiles.freemap.sk/{$z}/{$x}/{$y}@2x` | `-` |
| `293` | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/ASTER_GDEM_Greyscale_Shaded_Relief/default/GoogleMapsCompatible_Level12/{$z}/{$y}/{$x}.jpg` | `-` |
| `550` | `https://mt1.google.com/vt/lyrs=t&x={$x}&y={$y}&z={$z}` | `-` |
| `551` | `https://mt1.google.com/vt/lyrs=p&x={$x}&y={$y}&z={$z}` | `-` |

</details>

</details>

<details><summary>第 21–27 条 · OpenTopoMap 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `552`<br>OpenTopoMap | WGS84 (WebMercator)<br>Z1–17 | PNG<br>2,150 ms |
| `492`<br>server.arcgisonline.com / tile | WGS84 (WebMercator)<br>Z1–18 | PNG<br>1,300 ms |
| `491`<br>Tiles (C) Esri -- Source: Esri | WGS84 (WebMercator)<br>Z1–18 | PNG<br>800 ms |
| `592`<br>tiles.maps.eox.at / g | WGS84 (WebMercator)<br>Z1–18 | JPG<br>1,300 ms |
| `294`<br>UN.ClearMap | WGS84 (WebMercator)<br>Z1–18 | PNG<br>4,600 ms |
| `593`<br>World Hillshade Dark | WGS84 (WebMercator)<br>Z0–16 | PNG<br>2,750 ms |
| `295`<br>智图山体阴影专题图 | WGS84 (WebMercator)<br>Z1–10 | PNG<br>2,500 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `552` | `https://tile.opentopomap.org/{$z}/{$x}/{$y}.png` | `-` |
| `492` | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Terrain_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `491` | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Shaded_Relief/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `592` | `https://tiles.maps.eox.at/wmts/1.0.0/terrain-light_3857/default/g/{$z}/{$y}/{$x}.jpg` | `-` |
| `294` | `https://geoservices.un.org/arcgis/rest/services/ClearMap_WebTopo/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `593` | `https://services.arcgisonline.com/arcgis/rest/services/Elevation/World_Hillshade_Dark/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `295` | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/hillshade/MapServer/tile/{$z}/{$y}/{$x}` | `-` |

</details>

</details>

[↑ 返回分类目录](#sources)

</details>

<a id="maps-vector-street"></a>

<details><summary><strong>全球矢量底图 / 暗黑极简</strong> · 65 条</summary>

<details><summary>第 1–20 条 · Google 电子路网地图（中文） 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `297`<br>Google 电子路网地图（中文） | GCJ-02 (火星墨卡托)<br>Z1–21 | PNG<br>800 ms |
| `298`<br>Google 经典路网街道图（中文 lyrs=r） | WGS84 (WebMercator)<br>Z1–21 | PNG<br>1,100 ms |
| `299`<br>Bing 必应最新动态中文路网地形（国内直连） | WGS84 (WebMercator)<br>Z1–19 | JPG<br>4,800 ms |
| `300`<br>Bing 必应最新暗黑中文路网图（国内直连） | WGS84 (WebMercator)<br>Z1–19 | PNG<br>2,550 ms |
| `301`<br>Bing 必应最新浅灰极简路网图 | WGS84 (WebMercator)<br>Z1–19 | PNG<br>1,250 ms |
| `302`<br>Bing 必应矢量街道图（中文·自动追踪最新版） | WGS84 (WebMercator)<br>Z1–19 | PNG<br>700 ms |
| `303`<br>OpenStreetMap 标准矢量图 | WGS84 (WebMercator)<br>Z1–19 | PNG<br>1,750 ms |
| `304`<br>OSM Humanitarian 人道主义高清图 | WGS84 (WebMercator)<br>Z1–19 | PNG<br>1,550 ms |
| `305`<br>CartoDB Voyager 现代彩色底图 | WGS84 (WebMercator)<br>Z1–20 | PNG<br>450 ms |
| `306`<br>CartoDB Positron 极简浅灰底图 | WGS84 (WebMercator)<br>Z1–20 | PNG<br>2,150 ms |
| `307`<br>CartoDB Dark Matter 极简暗黑底图 | WGS84 (WebMercator)<br>Z1–20 | PNG<br>1,700 ms |
| `308`<br>[AT] Vienna: Mehrzweckkarte (general purpose) | WGS84 (WebMercator)<br>Z10–19 | JPG<br>3,250 ms |
| `309`<br>[CH] Stadt Zürich Übersichtsplan | WGS84 (WebMercator)<br>Z3–21 | PNG<br>2,750 ms |
| `310`<br>[DE] Berlin/Geoportal ALKIS | WGS84 (WebMercator)<br>Z1–21 | PNG<br>1,250 ms |
| `311`<br>[DE] Berlin/Geoportal Baumbestand, Alkis s/w | WGS84 (WebMercator)<br>Z1–21 | PNG<br>2,800 ms |
| `312`<br>[DE] Berlin/Geoportal Straßenbefahrung 2014, Alkis | WGS84 (WebMercator)<br>Z1–21 | PNG<br>2,000 ms |
| `313`<br>[DE] Offene Regionalkarte Mecklenburg-Vorpommern (ORKa.MV) | WGS84 (WebMercator)<br>Z12–19 | PNG<br>1,850 ms |
| `314`<br>api.thunderforest.com / landscape | WGS84 (WebMercator)<br>Z1–18 | PNG<br>3,200 ms |
| `315`<br>api.thunderforest.com / transport | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,150 ms |
| `476`<br>Arcgis_World_Street_Map | WGS84 (WebMercator)<br>Z1–22 | JPG<br>700 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `297` | `https://mt{$serverpart}.google.com/vt/lyrs=m&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `298` | `https://mt{$serverpart}.google.com/vt/lyrs=r&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `299` | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,L&shading=hill&n=z` | `0-3` |
| `300` | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,L&cstl=vbd&n=z` | `0-3` |
| `301` | `https://t{$serverpart}.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,L&cstl=vb&n=z` | `0-3` |
| `302` | `https://ecn.t{$serverpart}.tiles.virtualearth.net/tiles/r{$x}{$y}{$z}{4}.jpeg?g=15674&mkt=zh-CN` | `0-3` |
| `303` | `https://tile.openstreetmap.org/{$z}/{$x}/{$y}.png` | `-` |
| `304` | `https://{$serverpart}.tile.openstreetmap.fr/hot/{$z}/{$x}/{$y}.png` | `a-c` |
| `305` | `https://{$serverpart}.basemaps.cartocdn.com/rastertiles/voyager/{$z}/{$x}/{$y}.png` | `a-d` |
| `306` | `https://{$serverpart}.basemaps.cartocdn.com/light_all/{$z}/{$x}/{$y}.png` | `a-d` |
| `307` | `https://{$serverpart}.basemaps.cartocdn.com/dark_all/{$z}/{$x}/{$y}.png` | `a-d` |
| `308` | `https://mapsneu.wien.gv.at/wmts/fmzk/pastell/google3857/{$z}/{$y}/{$x}.jpeg` | `-` |
| `309` | `https://mapproxy.osm.ch/tiles/zh_uebersichtsplan/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `310` | `https://mapproxy.codefor.de/tiles/1.0.0/alkis_30/mercator/{$z}/{$x}/{$y}.png` | `-` |
| `311` | `https://mapproxy.codefor.de/tiles/1.0.0/baumbestand_0_1_3_4_alkis/mercator/{$z}/{$x}/{$y}.png` | `-` |
| `312` | `https://mapproxy.codefor.de/tiles/1.0.0/strassenbefahrung_alkis/mercator/{$z}/{$x}/{$y}.png` | `-` |
| `313` | `https://www.orka-mv.de/geodienste/orkamv/tiles/1.0.0/orkamv/GLOBAL_WEBMERCATOR/{$z}/{$x}/{$y}.png` | `-` |
| `314` | `https://api.thunderforest.com/landscape/{$z}/{$x}/{$y}.png` | `-` |
| `315` | `https://api.thunderforest.com/transport/{$z}/{$x}/{$y}.png` | `-` |
| `476` | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{$z}/{$y}/{$x}` | `-` |

</details>

</details>

<details><summary>第 21–40 条 · Bing Maps 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `316`<br>Bing Maps | WGS84 (WebMercator)<br>Z0–19 | PNG<br>900 ms |
| `317`<br>Bing夜景图 | GCJ-02 (火星墨卡托)<br>Z1–18 | JPG<br>2,400 ms |
| `553`<br>CartoDb Dark Matter | WGS84 (WebMercator)<br>Z0–20 | PNG<br>400 ms |
| `554`<br>CartoDb Positron | WGS84 (WebMercator)<br>Z0–20 | PNG<br>800 ms |
| `318`<br>ESRI Gray (dark) | WGS84 (WebMercator)<br>Z0–16 | PNG<br>2,750 ms |
| `319`<br>ESRI Gray (light) | WGS84 (WebMercator)<br>Z1–20 | PNG<br>750 ms |
| `320`<br>Esri.ArcticOceanBase | WGS84 (WebMercator)<br>Z1–24 | PNG<br>600 ms |
| `321`<br>freemap.sk / T | WGS84 (WebMercator)<br>Z1–18 | JPG<br>1,300 ms |
| `555`<br>Google Maps | GCJ-02 (火星墨卡托)<br>Z0–19 | PNG<br>2,000 ms |
| `322`<br>Google_TMS_10 | GCJ-02 (火星墨卡托)<br>Z1–18 | PNG<br>2,800 ms |
| `323`<br>GURS: Road lines | WGS84 (WebMercator)<br>Z8–19 | PNG<br>2,250 ms |
| `594`<br>Kaartgegevens (C) Kadaster | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,650 ms |
| `595`<br>Kaartgegevens (C) Kadaster | WGS84 (WebMercator)<br>Z1–18 | PNG<br>3,700 ms |
| `596`<br>Kaartgegevens (C) Kadaster | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,550 ms |
| `597`<br>Kaartgegevens (C) Kadaster | WGS84 (WebMercator)<br>Z1–18 | PNG<br>3,000 ms |
| `324`<br>map.atownsend.org.uk / hot | WGS84 (WebMercator)<br>Z1–18 | PNG<br>1,550 ms |
| `325`<br>OpenPlanetary Mars Basemap v0.2 | WGS84 (WebMercator)<br>Z0–19 | PNG<br>1,150 ms |
| `326`<br>OSM Veloroad | WGS84 (WebMercator)<br>Z6–15 | PNG<br>1,700 ms |
| `603`<br>s3.amazonaws.com / terrarium | WGS84 (WebMercator)<br>Z1–18 | PNG<br>1,400 ms |
| `463`<br>server.arcgisonline.com / tile | WGS84 (WebMercator)<br>Z1–18 | PNG<br>500 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `316` | `https://ecn.dynamic.t0.tiles.virtualearth.net/comp/CompositionHandler/{$x}{$y}{$z}{4}?mkt=en-us&it=G,VE,BX,L,LA&shading=hill` | `-` |
| `317` | `http://t.ssl.ak.dynamic.tiles.virtualearth.net/comp/ch/{$x}{$y}{$z}{4}?mkt=zh-CN&it=G,LC,BX,RL&n=z&og=1526&cstl=vbd` | `-` |
| `553` | `http://basemaps.cartocdn.com/dark_all/{$z}/{$x}/{$y}.png` | `-` |
| `554` | `http://basemaps.cartocdn.com/light_all/{$z}/{$x}/{$y}.png` | `-` |
| `318` | `https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `319` | `https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `320` | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Arctic_Ocean_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `321` | `https://{$serverpart}.freemap.sk/T/{$z}/{$x}/{$y}.jpeg` | `a-c` |
| `555` | `https://mt1.google.com/vt/lyrs=m&x={$x}&y={$y}&z={$z}` | `-` |
| `322` | `https://www.google.cn/maps/vt?lyrs=m@189&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `323` | `https://wms.openstreetmap.de/tms/GURS-road-lines/{$z}/{$x}/{$y}.png` | `-` |
| `594` | `https://service.pdok.nl/brt/achtergrondkaart/wmts/v2_0/grijs/EPSG:3857/{$z}/{$x}/{$y}.png` | `-` |
| `595` | `https://service.pdok.nl/brt/achtergrondkaart/wmts/v2_0/pastel/EPSG:3857/{$z}/{$x}/{$y}.png` | `-` |
| `596` | `https://service.pdok.nl/brt/achtergrondkaart/wmts/v2_0/standaard/EPSG:3857/{$z}/{$x}/{$y}.png` | `-` |
| `597` | `https://service.pdok.nl/brt/achtergrondkaart/wmts/v2_0/water/EPSG:3857/{$z}/{$x}/{$y}.png` | `-` |
| `324` | `https://map.atownsend.org.uk/hot/{$z}/{$x}/{$y}.png` | `-` |
| `325` | `https://cartocdn-gusc.global.ssl.fastly.net/opmbuilder/api/v1/map/named/opm-mars-basemap-v0-2/all/{$z}/{$x}/{$y}.png` | `-` |
| `326` | `https://tile.osmz.ru/veloroad/{$z}/{$x}/{$y}.png` | `-` |
| `603` | `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{$z}/{$x}/{$y}.png` | `-` |
| `463` | `https://server.arcgisonline.com/ArcGIS/rest/services/Ocean/World_Ocean_Base/MapServer/tile/{$z}/{$y}/{$x}` | `-` |

</details>

</details>

<details><summary>第 41–60 条 · sgx.geodatenzentrum.de / WEBMERCATOR 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `598`<br>sgx.geodatenzentrum.de / WEBMERCATOR | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,600 ms |
| `604`<br>storage.googleapis.com / occurrence | WGS84 (WebMercator)<br>Z1–18 | PNG<br>1,900 ms |
| `328`<br>tile.memomaps.de / tilegen | WGS84 (WebMercator)<br>Z1–18 | PNG<br>1,350 ms |
| `329`<br>tile.mtbmap.cz / mtbmap_tiles | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,350 ms |
| `330`<br>tile.openstreetmap.be / osmbe | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,550 ms |
| `332`<br>tile.openstreetmap.bzh / br | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,550 ms |
| `333`<br>tile.openstreetmap.bzh / ca | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,100 ms |
| `334`<br>tile.openstreetmap.de / tiles | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,550 ms |
| `335`<br>tile.openstreetmap.fr / osmfr | WGS84 (WebMercator)<br>Z1–18 | PNG<br>5,050 ms |
| `336`<br>tile.osm.ch / osm-swiss-style | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,000 ms |
| `337`<br>tile.osm.ch / switzerland | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,200 ms |
| `338`<br>tileserver.memomaps.de / tilegen | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,100 ms |
| `599`<br>tms-pnoa-ma.idee.es / pnoa-ma | WGS84 (WebMercator)<br>Z1–18 | JPG<br>1,400 ms |
| `564`<br>今昔マップ(首都圏・1896-1909年) | WGS84 (WebMercator)<br>Z8–16 | PNG<br>1,450 ms |
| `565`<br>今昔マップ(首都圏・1917-1924年) | WGS84 (WebMercator)<br>Z8–16 | PNG<br>2,000 ms |
| `566`<br>今昔マップ(首都圏・1927-1939年) | WGS84 (WebMercator)<br>Z8–16 | PNG<br>1,600 ms |
| `567`<br>今昔マップ(首都圏・1944-1954年) | WGS84 (WebMercator)<br>Z8–16 | PNG<br>2,250 ms |
| `568`<br>今昔マップ(首都圏・1965-1968年) | WGS84 (WebMercator)<br>Z8–16 | PNG<br>2,050 ms |
| `569`<br>今昔マップ(首都圏・1975-1978年) | WGS84 (WebMercator)<br>Z8–16 | PNG<br>2,350 ms |
| `570`<br>今昔マップ(首都圏・1983-1987年) | WGS84 (WebMercator)<br>Z8–16 | PNG<br>2,200 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `598` | `https://sgx.geodatenzentrum.de/wmts_topplus_open/tile/1.0.0/web/default/WEBMERCATOR/{$z}/{$y}/{$x}.png` | `-` |
| `604` | `https://storage.googleapis.com/global-surface-water/tiles2021/occurrence/{$z}/{$x}/{$y}.png` | `-` |
| `328` | `https://tile.memomaps.de/tilegen/{$z}/{$x}/{$y}.png` | `-` |
| `329` | `http://tile.mtbmap.cz/mtbmap_tiles/{$z}/{$x}/{$y}.png` | `-` |
| `330` | `https://tile.openstreetmap.be/osmbe/{$z}/{$x}/{$y}.png` | `-` |
| `332` | `https://tile.openstreetmap.bzh/br/{$z}/{$x}/{$y}.png` | `-` |
| `333` | `https://tile.openstreetmap.bzh/ca/{$z}/{$x}/{$y}.png` | `-` |
| `334` | `https://tile.openstreetmap.de/{$z}/{$x}/{$y}.png` | `-` |
| `335` | `https://{$serverpart}.tile.openstreetmap.fr/osmfr/{$z}/{$x}/{$y}.png` | `a-c` |
| `336` | `https://tile.osm.ch/osm-swiss-style/{$z}/{$x}/{$y}.png` | `-` |
| `337` | `https://tile.osm.ch/switzerland/{$z}/{$x}/{$y}.png` | `-` |
| `338` | `https://tileserver.memomaps.de/tilegen/{$z}/{$x}/{$y}.png` | `-` |
| `599` | `https://tms-pnoa-ma.idee.es/1.0.0/pnoa-ma/{$z}/{$x}/{$y!}.jpeg` | `-` |
| `564` | `https://ktgis.net/kjmapw/kjtilemap/tokyo50/2man/{$z}/{$x}/{$y!}.png` | `-` |
| `565` | `https://ktgis.net/kjmapw/kjtilemap/tokyo50/00/{$z}/{$x}/{$y!}.png` | `-` |
| `566` | `https://ktgis.net/kjmapw/kjtilemap/tokyo50/01/{$z}/{$x}/{$y!}.png` | `-` |
| `567` | `https://ktgis.net/kjmapw/kjtilemap/tokyo50/02/{$z}/{$x}/{$y!}.png` | `-` |
| `568` | `https://ktgis.net/kjmapw/kjtilemap/tokyo50/03/{$z}/{$x}/{$y!}.png` | `-` |
| `569` | `https://ktgis.net/kjmapw/kjtilemap/tokyo50/04/{$z}/{$x}/{$y!}.png` | `-` |
| `570` | `https://ktgis.net/kjmapw/kjtilemap/tokyo50/05/{$z}/{$x}/{$y!}.png` | `-` |

</details>

</details>

<details><summary>第 61–65 条 · 今昔マップ(首都圏・1992-1995年) 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `571`<br>今昔マップ(首都圏・1992-1995年) | WGS84 (WebMercator)<br>Z8–16 | PNG<br>1,150 ms |
| `572`<br>今昔マップ(首都圏・1998-2005年) | WGS84 (WebMercator)<br>Z8–16 | PNG<br>2,050 ms |
| `339`<br>智图GeoQ_TMS_17 | GCJ-02 (火星墨卡托)<br>Z1–18 | PNG<br>4,200 ms |
| `340`<br>東京図測量原図(農林機構) | WGS84 (WebMercator)<br>Z0–17 | JPG<br>1,800 ms |
| `341`<br>迅速測図(農林機構) | WGS84 (WebMercator)<br>Z0–17 | JPG<br>1,650 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `571` | `https://ktgis.net/kjmapw/kjtilemap/tokyo50/06/{$z}/{$x}/{$y!}.png` | `-` |
| `572` | `https://ktgis.net/kjmapw/kjtilemap/tokyo50/07/{$z}/{$x}/{$y!}.png` | `-` |
| `339` | `https://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/WorldHydroMap/MapServer/tile/{$z}/{$y}/{$x}` | `0-7` |
| `340` | `https://boiledorange73.sakura.ne.jp/ws/tile/Tokyo5000-900913/{$z}/{$x}/{$y}.jpg` | `-` |
| `341` | `https://boiledorange73.sakura.ne.jp/ws/tile/Kanto_Rapid-900913/{$z}/{$x}/{$y}.jpg` | `-` |

</details>

</details>

[↑ 返回分类目录](#sources)

</details>

<a id="maps-overlays-thematic"></a>

<details><summary><strong>透明叠加图层（路网 / 铁路 / 海图 / 境界）</strong> · 38 条</summary>

<details><summary>第 1–20 条 · 高德路网标注（透明叠加） 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `331`<br>高德路网标注（透明叠加） | GCJ-02 (火星墨卡托)<br>Z1–18 | PNG<br>2,900 ms |
| `342`<br>高德纯路网无文字（透明叠加） | GCJ-02 (火星墨卡托)<br>Z1–18 | PNG<br>2,550 ms |
| `343`<br>腾讯纯道路骨架（透明叠加） | GCJ-02 (火星墨卡托)<br>Z1–18 | PNG<br>4,550 ms |
| `344`<br>腾讯路网地名标注（透明叠加） | GCJ-02 (火星墨卡托)<br>Z1–18 | PNG<br>4,500 ms |
| `345`<br>Google 纯路网地名注记（透明叠加·GCJ-02） | GCJ-02 (火星墨卡托)<br>Z1–20 | PNG<br>450 ms |
| `346`<br>Google 纯路网地名注记（透明叠加·WGS84） | WGS84 (WebMercator)<br>Z1–20 | PNG<br>500 ms |
| `347`<br>CartoDB Dark 暗黑透明地名注记（叠加层） | WGS84 (WebMercator)<br>Z1–20 | PNG<br>1,200 ms |
| `348`<br>CartoDB Voyager 透明地名路网注记（叠加层） | WGS84 (WebMercator)<br>Z1–20 | PNG<br>1,650 ms |
| `349`<br>Esri 全球地名与境界标注（透明叠加） | WGS84 (WebMercator)<br>Z1–19 | PNG<br>650 ms |
| `350`<br>Esri 全球透明交通路网（透明叠加） | WGS84 (WebMercator)<br>Z1–19 | PNG<br>350 ms |
| `351`<br>OpenSeaMap 全球航海海图（透明叠加） | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,600 ms |
| `352`<br>Waymarked Trails 徒步路线（透明叠加） | WGS84 (WebMercator)<br>Z1–18 | PNG<br>1,050 ms |
| `353`<br>Global Forest Watch 森林生态变化监测（透明叠加） | WGS84 (WebMercator)<br>Z1–12 | PNG<br>2,900 ms |
| `354`<br>OpenFlightMaps 航空空域与禁飞/管制区（透明叠加） | WGS84 (WebMercator)<br>Z4–14 | PNG<br>4,400 ms |
| `355`<br>Waymarked Trails 骑行路线（透明叠加） | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,850 ms |
| `356`<br>WDPA 全球自然保护区与国家公园红线（透明叠加） | WGS84 (WebMercator)<br>Z1–14 | PNG<br>1,700 ms |
| `358`<br>[AT] Vienna: Beschriftungen (annotations) | WGS84 (WebMercator)<br>Z12–19 | PNG<br>3,550 ms |
| `359`<br>[CH] Kanton Bern: Gebäudegrundrisse | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,650 ms |
| `462`<br>Arcgis World_Navigation_Charts | WGS84 (WebMercator)<br>Z1–12 | PNG<br>1,350 ms |
| `485`<br>Arcgis_World_Boundaries_and_Places_Alternate备用 | WGS84 (WebMercator)<br>Z1–12 | PNG<br>1,050 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `331` | `http://webst0{$serverpart}.is.autonavi.com/appmaptile?style=8&x={$x}&y={$y}&z={$z}` | `1-4` |
| `342` | `http://wprd0{$serverpart}.is.autonavi.com/appmaptile?x={$x}&y={$y}&z={$z}&lang=zh_cn&size=1&scl=2&style=8` | `1-4` |
| `343` | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=2&version=255` | `0-3` |
| `344` | `https://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&type=vector&styleid=3&version=255` | `0-3` |
| `345` | `https://mt{$serverpart}.google.com/vt/lyrs=h&hl=zh-CN&gl=cn&x={$x}&y={$y}&z={$z}` | `0-3` |
| `346` | `https://mt{$serverpart}.google.com/vt/lyrs=h&hl=zh-CN&x={$x}&y={$y}&z={$z}` | `0-3` |
| `347` | `https://{$serverpart}.basemaps.cartocdn.com/dark_only_labels/{$z}/{$x}/{$y}.png` | `a-d` |
| `348` | `https://{$serverpart}.basemaps.cartocdn.com/rastertiles/voyager_only_labels/{$z}/{$x}/{$y}.png` | `a-d` |
| `349` | `https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `350` | `https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Transportation/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `351` | `https://tiles.openseamap.org/seamark/{$z}/{$x}/{$y}.png` | `-` |
| `352` | `https://tile.waymarkedtrails.org/hiking/{$z}/{$x}/{$y}.png` | `-` |
| `353` | `https://tiles.globalforestwatch.org/umd_tree_cover_loss/latest/dynamic/{$z}/{$x}/{$y}.png` | `-` |
| `354` | `https://nwy-tiles-api.prod.newaydata.com/tiles/{$z}/{$x}/{$y}.png?path=latest/aero/latest` | `-` |
| `355` | `https://tile.waymarkedtrails.org/cycling/{$z}/{$x}/{$y}.png` | `-` |
| `356` | `https://data-gis.unep-wcmc.org/server/rest/services/ProtectedSites/The_World_Database_of_Protected_Areas/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `358` | `https://mapsneu.wien.gv.at/wmts/beschriftung/normal/google3857/{$z}/{$y}/{$x}.png` | `-` |
| `359` | `https://tile.osm.ch/bbe/{$z}/{$x}/{$y}.png` | `-` |
| `462` | `http://services.arcgisonline.com/arcgis/rest/services/Specialty/World_Navigation_Charts/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `485` | `http://services.arcgisonline.com/arcgis/rest/services/Reference/World_Boundaries_and_Places_Alternate/MapServer/tile/{$z}/{$y}/{$x}` | `-` |

</details>

</details>

<details><summary>第 21–38 条 · Arcgis_World_Reference_Overlay 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `487`<br>Arcgis_World_Reference_Overlay | WGS84 (WebMercator)<br>Z1–13 | PNG<br>1,000 ms |
| `556`<br>CartoDb Dark Matter (No Labels) | WGS84 (WebMercator)<br>Z0–20 | PNG<br>550 ms |
| `557`<br>CartoDb Positron (No Labels) | WGS84 (WebMercator)<br>Z0–20 | PNG<br>550 ms |
| `480`<br>Dark Gray Reference | WGS84 (WebMercator)<br>Z0–16 | PNG<br>100 ms |
| `600`<br>EOX Overlay | WGS84 (WebMercator)<br>Z0–14 | PNG<br>1,000 ms |
| `360`<br>Esri.ArcticOceanReference | WGS84 (WebMercator)<br>Z1–24 | PNG<br>300 ms |
| `361`<br>Google Roads | WGS84 (WebMercator)<br>Z0–19 | PNG<br>1,250 ms |
| `478`<br>Light Gray Reference | WGS84 (WebMercator)<br>Z0–16 | PNG<br>500 ms |
| `464`<br>Ocean Reference | WGS84 (WebMercator)<br>Z0–13 | PNG<br>700 ms |
| `558`<br>Strava All | WGS84 (WebMercator)<br>Z0–15 | PNG<br>2,750 ms |
| `559`<br>Strava Run | WGS84 (WebMercator)<br>Z0–15 | PNG<br>800 ms |
| `367`<br>tile.waymarkedtrails.org / riding | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,150 ms |
| `368`<br>智图世界水系无注记专题图 | GCJ-02 (火星墨卡托)<br>Z1–10 | PNG<br>2,100 ms |
| `369`<br>智图世界水系标注专题图 | GCJ-02 (火星墨卡托)<br>Z1–10 | PNG<br>1,100 ms |
| `370`<br>智图植被专题图 | GCJ-02 (火星墨卡托)<br>Z1–10 | PNG<br>1,050 ms |
| `371`<br>智图海洋专题图 | GCJ-02 (火星墨卡托)<br>Z1–10 | PNG<br>500 ms |
| `372`<br>智图行政区域 | GCJ-02 (火星墨卡托)<br>Z1–10 | PNG<br>2,150 ms |
| `373`<br>腾讯路网小字体 | GCJ-02 (火星墨卡托)<br>Z1–18 | PNG<br>3,400 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `487` | `http://services.arcgisonline.com/arcgis/rest/services/Reference/World_Reference_Overlay/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `556` | `http://basemaps.cartocdn.com/dark_nolabels/{$z}/{$x}/{$y}.png` | `-` |
| `557` | `http://basemaps.cartocdn.com/light_nolabels/{$z}/{$x}/{$y}.png` | `-` |
| `480` | `https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `600` | `https://tiles.maps.eox.at/wmts/1.0.0/overlay_3857/default/g/{$z}/{$y}/{$x}.png` | `-` |
| `360` | `http://server.arcgisonline.com/ArcGIS/rest/services/Polar/Arctic_Ocean_Reference/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `361` | `https://mt1.google.com/vt/lyrs=h&x={$x}&y={$y}&z={$z}` | `-` |
| `478` | `https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Reference/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `464` | `https://services.arcgisonline.com/arcgis/rest/services/Ocean/World_Ocean_Reference/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `558` | `https://heatmap-external-b.strava.com/tiles/all/bluered/{$z}/{$x}/{$y}.png` | `-` |
| `559` | `https://heatmap-external-b.strava.com/tiles/run/bluered/{$z}/{$x}/{$y}.png?v=19` | `-` |
| `367` | `https://tile.waymarkedtrails.org/riding/{$z}/{$x}/{$y}.png` | `-` |
| `368` | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/hydrogrphic_net_symbolonly/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `369` | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/hydrogrphic_net_labelonly/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `370` | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/vegetation/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `371` | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/ocean/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `372` | `http://thematic.geoq.cn/arcgis/rest/services/ThematicMaps/administrative_division_boundaryandlabel/MapServer/tile/{$z}/{$y}/{$x}` | `-` |
| `373` | `http://rt{$serverpart}.map.gtimg.com/tile?z={$z}&x={$x}&y={$y!}&styleid=2&version=110` | `0-3` |

</details>

</details>

[↑ 返回分类目录](#sources)

</details>

<a id="maps-asia-pacific-official"></a>

<details><summary><strong>港澳台与亚太 / 欧美官方测绘</strong> · 28 条</summary>

<details><summary>第 1–20 条 · 台湾通用电子地图（NLSC 官方） 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `357`<br>台湾通用电子地图（NLSC 官方） | WGS84 (WebMercator)<br>Z1–20 | PNG<br>1,250 ms |
| `374`<br>台湾正射影像卫星图（NLSC 官方） | WGS84 (WebMercator)<br>Z1–20 | JPG<br>1,550 ms |
| `378`<br>日本国土地理院标准地图（GSI） | WGS84 (WebMercator)<br>Z2–18 | PNG<br>550 ms |
| `379`<br>日本国土地理院航拍影像（GSI SeamlessPhoto） | WGS84 (WebMercator)<br>Z2–18 | JPG<br>1,400 ms |
| `380`<br>日本国土地理院阴影起伏图（GSI Hillshade） | WGS84 (WebMercator)<br>Z2–16 | PNG<br>2,550 ms |
| `381`<br>新加坡 OneMap 官方标准地图 | WGS84 (WebMercator)<br>Z11–19 | PNG<br>1,800 ms |
| `382`<br>瑞士 SwissTopo 官方地形图 | WGS84 (WebMercator)<br>Z2–18 | JPG<br>2,450 ms |
| `383`<br>瑞士 SwissTopo 官方航拍影像 | WGS84 (WebMercator)<br>Z2–19 | JPG<br>1,950 ms |
| `385`<br>[AT] basemap.at | WGS84 (WebMercator)<br>Z1–20 | PNG<br>6,200 ms |
| `386`<br>[AT] basemap.at Orthofoto | WGS84 (WebMercator)<br>Z1–20 | JPG<br>1,650 ms |
| `387`<br>[AT] basemap.at Overlay | WGS84 (WebMercator)<br>Z1–20 | PNG<br>2,950 ms |
| `388`<br>[AT] basemap.at Surface | WGS84 (WebMercator)<br>Z1–19 | JPG<br>1,600 ms |
| `389`<br>[AT] basemap.at Terrain | WGS84 (WebMercator)<br>Z1–19 | JPG<br>1,300 ms |
| `390`<br>[CH] swisstopo SWISSALTI3D | WGS84 (WebMercator)<br>Z1–18 | PNG<br>1,450 ms |
| `391`<br>[CH] swisstopo swissSURFACE3D | WGS84 (WebMercator)<br>Z1–18 | PNG<br>1,900 ms |
| `392`<br>[JP] Japan GSI airphoto Imagery | WGS84 (WebMercator)<br>Z14–18 | PNG<br>3,850 ms |
| `394`<br>[SG] Singapore OneMap Orthophoto | WGS84 (WebMercator)<br>Z10–18 | PNG<br>1,900 ms |
| `395`<br>[TW] NLSC General Map with Contour line | WGS84 (WebMercator)<br>Z1–15 | PNG<br>1,900 ms |
| `601`<br>cache.kartverket.no / webmercator | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,650 ms |
| `602`<br>cache.kartverket.no / webmercator | WGS84 (WebMercator)<br>Z1–18 | PNG<br>2,000 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `357` | `https://wmts.nlsc.gov.tw/wmts/EMAP/default/GoogleMapsCompatible/{$z}/{$y}/{$x}` | `-` |
| `374` | `https://wmts.nlsc.gov.tw/wmts/PHOTO2/default/GoogleMapsCompatible/{$z}/{$y}/{$x}` | `-` |
| `378` | `https://cyberjapandata.gsi.go.jp/xyz/std/{$z}/{$x}/{$y}.png` | `-` |
| `379` | `https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{$z}/{$x}/{$y}.jpg` | `-` |
| `380` | `https://cyberjapandata.gsi.go.jp/xyz/hillshademap/{$z}/{$x}/{$y}.png` | `-` |
| `381` | `https://www.onemap.gov.sg/maps/tiles/Default/{$z}/{$x}/{$y}.png` | `-` |
| `382` | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.pixelkarte-farbe/default/current/3857/{$z}/{$x}/{$y}.jpeg` | `-` |
| `383` | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.swissimage/default/current/3857/{$z}/{$x}/{$y}.jpeg` | `-` |
| `385` | `https://mapsneu.wien.gv.at/basemap/geolandbasemap/normal/google3857/{$z}/{$y}/{$x}.png` | `-` |
| `386` | `https://mapsneu.wien.gv.at/basemap/bmaporthofoto30cm/normal/google3857/{$z}/{$y}/{$x}.jpeg` | `-` |
| `387` | `https://mapsneu.wien.gv.at/basemap/bmapoverlay/normal/google3857/{$z}/{$y}/{$x}.png` | `-` |
| `388` | `https://mapsneu.wien.gv.at/basemap/bmapoberflaeche/grau/google3857/{$z}/{$y}/{$x}.jpeg` | `-` |
| `389` | `https://mapsneu.wien.gv.at/basemap/bmapgelaende/grau/google3857/{$z}/{$y}/{$x}.jpeg` | `-` |
| `390` | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.swissalti3d-reliefschattierung/default/current/3857/{$z}/{$x}/{$y}.png` | `-` |
| `391` | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.swisssurface3d-reliefschattierung-multidirektional/default/current/3857/{$z}/{$x}/{$y}.png` | `-` |
| `392` | `https://cyberjapandata.gsi.go.jp/xyz/airphoto/{$z}/{$x}/{$y}.png` | `-` |
| `394` | `https://www.onemap.gov.sg/maps/tiles/Satellite/{$z}/{$x}/{$y}.png` | `-` |
| `395` | `https://wmts.nlsc.gov.tw/wmts/EMAP5_OPENDATA/default/EPSG:3857/{$z}/{$y}/{$x}` | `-` |
| `601` | `https://cache.kartverket.no/v1/wmts/1.0.0/topo/default/webmercator/{$z}/{$y}/{$x}.png` | `-` |
| `602` | `https://cache.kartverket.no/v1/wmts/1.0.0/topograatone/default/webmercator/{$z}/{$y}/{$x}.png` | `-` |

</details>

</details>

<details><summary>第 21–28 条 · SwissFederalGeoportal.NationalMapGrey 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `398`<br>SwissFederalGeoportal.NationalMapGrey | WGS84 (WebMercator)<br>Z2–18 | JPG<br>1,150 ms |
| `399`<br>地理院タイル(English) | WGS84 (WebMercator)<br>Z5–11 | PNG<br>2,800 ms |
| `400`<br>地理院タイル(土地利用図) | WGS84 (WebMercator)<br>Z11–14 | PNG<br>1,850 ms |
| `401`<br>地理院タイル(淡色地図) | WGS84 (WebMercator)<br>Z2–18 | PNG<br>1,650 ms |
| `402`<br>地理院タイル(白地図) | WGS84 (WebMercator)<br>Z5–14 | PNG<br>800 ms |
| `410`<br>地理院タイル(空中写真:電子国土基本図) | WGS84 (WebMercator)<br>Z2–18 | JPG<br>1,000 ms |
| `411`<br>地理院タイル(色別標高図) | WGS84 (WebMercator)<br>Z5–15 | PNG<br>500 ms |
| `412`<br>地理院タイル(都市圏活断層図) | WGS84 (WebMercator)<br>Z11–16 | PNG<br>800 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `398` | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.pixelkarte-grau/default/current/3857/{$z}/{$x}/{$y}.jpeg` | `-` |
| `399` | `https://cyberjapandata.gsi.go.jp/xyz/english/{$z}/{$x}/{$y}.png` | `-` |
| `400` | `https://cyberjapandata.gsi.go.jp/xyz/lum200k/{$z}/{$x}/{$y}.png` | `-` |
| `401` | `https://cyberjapandata.gsi.go.jp/xyz/pale/{$z}/{$x}/{$y}.png` | `-` |
| `402` | `https://cyberjapandata.gsi.go.jp/xyz/blank/{$z}/{$x}/{$y}.png` | `-` |
| `410` | `https://cyberjapandata.gsi.go.jp/xyz/ort/{$z}/{$x}/{$y}.jpg` | `-` |
| `411` | `https://cyberjapandata.gsi.go.jp/xyz/relief/{$z}/{$x}/{$y}.png` | `-` |
| `412` | `https://cyberjapandata.gsi.go.jp/xyz/afm/{$z}/{$x}/{$y}.png` | `-` |

</details>

</details>

[↑ 返回分类目录](#sources)

</details>

<a id="maps-historical-imagery"></a>

<details><summary><strong>历史影像图源</strong> · 52 条</summary>

<details><summary>第 1–20 条 · Esri Wayback 历史卫星影像 (2026-11-18) 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `227`<br>Esri Wayback 历史卫星影像 (2026-11-18) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>2,800 ms |
| `226`<br>Esri Wayback 历史卫星影像 (2026-10-29) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>4,700 ms |
| `534`<br>Esri Wayback 历史卫星影像 (2014-12-30) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>3,250 ms |
| `535`<br>Esri Wayback 历史卫星影像 (2015-12-16) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>2,000 ms |
| `536`<br>Esri Wayback 历史卫星影像 (2016-12-20) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>2,300 ms |
| `537`<br>Esri Wayback 历史卫星影像 (2017-11-16) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>1,950 ms |
| `538`<br>Esri Wayback 历史卫星影像 (2018-12-14) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>1,450 ms |
| `539`<br>Esri Wayback 历史卫星影像 (2019-12-12) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>1,150 ms |
| `540`<br>Esri Wayback 历史卫星影像 (2020-12-16) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>650 ms |
| `541`<br>Esri Wayback 历史卫星影像 (2021-12-21) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>750 ms |
| `542`<br>Esri Wayback 历史卫星影像 (2022-12-14) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>800 ms |
| `543`<br>Esri Wayback 历史卫星影像 (2023-12-07) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>700 ms |
| `544`<br>Esri Wayback 历史卫星影像 (2024-12-12) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>550 ms |
| `545`<br>Esri Wayback 历史卫星影像 (2025-12-18) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>750 ms |
| `223`<br>[AT] imagico.de: Eastern Alps autumn colors 2019 | WGS84 (WebMercator)<br>Z1–13 | PNG<br>2,200 ms |
| `228`<br>[CH] Canton Fribourg 2016 | WGS84 (WebMercator)<br>Z3–21 | PNG<br>3,000 ms |
| `229`<br>[CH] imagico.de: Central Alps in late September 2016 | WGS84 (WebMercator)<br>Z1–13 | PNG<br>2,050 ms |
| `230`<br>[CH] imagico.de: Western Alps autumn colors 2017 | WGS84 (WebMercator)<br>Z1–13 | PNG<br>1,200 ms |
| `231`<br>[CH] Kanton Aargau 20cm (AGIS 2020) | WGS84 (WebMercator)<br>Z4–20 | PNG<br>4,050 ms |
| `232`<br>[CH] Kanton Aargau 20cm (AGIS 2021) | WGS84 (WebMercator)<br>Z4–20 | PNG<br>1,650 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `227` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/3692/{$z}/{$y}/{$x}` | `-` |
| `226` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/43291/{$z}/{$y}/{$x}` | `-` |
| `534` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/5844/{$z}/{$y}/{$x}` | `-` |
| `535` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/28163/{$z}/{$y}/{$x}` | `-` |
| `536` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/18966/{$z}/{$y}/{$x}` | `-` |
| `537` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/25521/{$z}/{$y}/{$x}` | `-` |
| `538` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/23448/{$z}/{$y}/{$x}` | `-` |
| `539` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/4756/{$z}/{$y}/{$x}` | `-` |
| `540` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/29260/{$z}/{$y}/{$x}` | `-` |
| `541` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/26120/{$z}/{$y}/{$x}` | `-` |
| `542` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/45134/{$z}/{$y}/{$x}` | `-` |
| `543` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/56102/{$z}/{$y}/{$x}` | `-` |
| `544` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/16453/{$z}/{$y}/{$x}` | `-` |
| `545` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/13192/{$z}/{$y}/{$x}` | `-` |
| `223` | `https://imagico.de/map/osmim_tiles.php?layer=S2B_R022_N47_20191026T101029&z={$z}&x={$x}&y={$y!}` | `-` |
| `228` | `https://mapproxy.osm.ch/tiles/fribourg_2016/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `229` | `https://imagico.de/map/osmim_tiles.php?layer=S2A_R065_N47_20160929T102022&z={$z}&x={$x}&y={$y!}` | `-` |
| `230` | `https://imagico.de/map/osmim_tiles.php?layer=walps_autumn_2017&z={$z}&x={$x}&y={$y!}` | `-` |
| `231` | `https://mapproxy.osm.ch/tiles/AGIS2020/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `232` | `https://mapproxy.osm.ch/tiles/AGIS2021/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |

</details>

</details>

<details><summary>第 21–40 条 · [CH] Kanton Aargau 20cm (AGIS 2022) 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `233`<br>[CH] Kanton Aargau 20cm (AGIS 2022) | WGS84 (WebMercator)<br>Z4–20 | PNG<br>2,600 ms |
| `234`<br>[CH] Kanton Aargau 20cm (AGIS 2023) | WGS84 (WebMercator)<br>Z4–20 | PNG<br>2,900 ms |
| `236`<br>[CH] Kanton Aargau 25cm (AGIS 2014) | WGS84 (WebMercator)<br>Z8–19 | PNG<br>4,150 ms |
| `237`<br>[CH] Kanton Aargau 25cm (AGIS 2016) | WGS84 (WebMercator)<br>Z8–19 | PNG<br>4,050 ms |
| `238`<br>[CH] Kanton Aargau 25cm (AGIS 2017) | WGS84 (WebMercator)<br>Z2–19 | PNG<br>1,950 ms |
| `239`<br>[CH] Kanton Aargau 25cm (AGIS 2019) | WGS84 (WebMercator)<br>Z4–19 | PNG<br>3,150 ms |
| `240`<br>[CH] Kanton Basel-Landschaft 10cm (2015) | WGS84 (WebMercator)<br>Z17–21 | PNG<br>2,100 ms |
| `241`<br>[CH] Kanton Basel-Stadt 2015 | WGS84 (WebMercator)<br>Z8–21 | PNG<br>1,500 ms |
| `242`<br>[CH] Kanton Basel-Stadt 2017 | WGS84 (WebMercator)<br>Z7–21 | PNG<br>1,600 ms |
| `243`<br>[CH] Stadt Uster Orthophoto 2008 10cm | WGS84 (WebMercator)<br>Z6–21 | PNG<br>1,150 ms |
| `244`<br>[CH] Stadt Zürich Luftbild 2011 | WGS84 (WebMercator)<br>Z4–21 | PNG<br>1,250 ms |
| `245`<br>[DE] Berlin/Geoportal DOP20RGB (2017) | WGS84 (WebMercator)<br>Z1–20 | PNG<br>3,400 ms |
| `246`<br>[DE] Berlin/Geoportal DOP20RGB (2018) | WGS84 (WebMercator)<br>Z1–20 | PNG<br>2,950 ms |
| `247`<br>[DE] Berlin/Geoportal DOP20RGB (2019) | WGS84 (WebMercator)<br>Z1–20 | PNG<br>3,100 ms |
| `248`<br>[DE] Berlin/Geoportal DOP20RGB (2020) | WGS84 (WebMercator)<br>Z1–20 | PNG<br>2,150 ms |
| `249`<br>[DE] Berlin/Geoportal DOP20RGB (2021) | WGS84 (WebMercator)<br>Z1–20 | PNG<br>1,750 ms |
| `250`<br>[DE] Berlin/Geoportal DOP20RGB (2022) | WGS84 (WebMercator)<br>Z1–20 | PNG<br>1,900 ms |
| `251`<br>[DE] Berlin/Geoportal DOP20RGB (2023) | WGS84 (WebMercator)<br>Z1–20 | PNG<br>1,750 ms |
| `252`<br>[DE] Berlin/Geoportal DOP20RGB (2024) | WGS84 (WebMercator)<br>Z1–20 | PNG<br>2,100 ms |
| `256`<br>[DE] Berlin/Geoportal TrueDOP20RGB (2020) | WGS84 (WebMercator)<br>Z1–20 | PNG<br>2,050 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `233` | `https://mapproxy.osm.ch/tiles/AGIS2022/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `234` | `https://mapproxy.osm.ch/tiles/AGIS2023/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `236` | `https://mapproxy.osm.ch/tiles/AGIS2014/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `237` | `https://mapproxy.osm.ch/tiles/AGIS2016/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `238` | `https://mapproxy.osm.ch/tiles/AGIS2017/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `239` | `https://mapproxy.osm.ch/tiles/AGIS2019/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `240` | `https://mapproxy.osm.ch/tiles/KTBASELLANDSCHAFT2015/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `241` | `https://mapproxy.osm.ch/tiles/KTBASELSTADT2015/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `242` | `https://mapproxy.osm.ch/tiles/KTBASELSTADT2017/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `243` | `https://mapproxy.osm.ch/tiles/uster/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `244` | `https://mapproxy.osm.ch/tiles/zh_luftbild2011/EPSG900913/{$z}/{$x}/{$y}.png?origin=nw` | `-` |
| `245` | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2017-dop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `246` | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2018-dop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `247` | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2019-dop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `248` | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2020-truedop20rgb/{$z}/{$x}/{$y}.png` | `-` |
| `249` | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2021-dop20rgbi/{$z}/{$x}/{$y}.png` | `-` |
| `250` | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2022-dop20rgbi/{$z}/{$x}/{$y}.png` | `-` |
| `251` | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2023-dop20rgbi/{$z}/{$x}/{$y}.png` | `-` |
| `252` | `https://tiles.codefor.de/berlin/geoportal/luftbilder/2024-dop20rgbi/{$z}/{$x}/{$y}.png` | `-` |
| `256` | `https://tiles.codefor.de/berlin-2020-truedop20rgb/{$z}/{$x}/{$y}.png` | `-` |

</details>

</details>

<details><summary>第 41–52 条 · [JP] Japan GSI airphoto Imagery/update 2019 等</summary>

| 编号与名称 | 坐标系与层级 | 格式与延迟 |
| --- | --- | ---: |
| `393`<br>[JP] Japan GSI airphoto Imagery/update 2019 | WGS84 (WebMercator)<br>Z14–18 | PNG<br>800 ms |
| `580`<br>[JP] Tokyo Nerima-ku Imagery 2016 | WGS84 (WebMercator)<br>Z10–19 | PNG<br>1,000 ms |
| `468`<br>Esri Wayback 历史卫星影像 (2019-05-15) | WGS84 (WebMercator)<br>Z1–20 | JPG<br>950 ms |
| `225`<br>Esri Wayback 历史卫星影像 (2026-09-24) | WGS84 (WebMercator)<br>Z1–19 | PNG<br>650 ms |
| `397`<br>SwissFederalGeoportal.JourneyThroughTime | WGS84 (WebMercator)<br>Z2–18 | PNG<br>1,700 ms |
| `403`<br>地理院タイル(空中写真:1936年～1942年&#124;東京23区) | WGS84 (WebMercator)<br>Z13–18 | PNG<br>550 ms |
| `404`<br>地理院タイル(空中写真:1945～1950年) | WGS84 (WebMercator)<br>Z15–17 | PNG<br>600 ms |
| `405`<br>地理院タイル(空中写真:1961～1964年) | WGS84 (WebMercator)<br>Z15–17 | PNG<br>650 ms |
| `406`<br>地理院タイル(空中写真:1974～1978年) | WGS84 (WebMercator)<br>Z10–17 | JPG<br>400 ms |
| `407`<br>地理院タイル(空中写真:1979～1983年) | WGS84 (WebMercator)<br>Z15–17 | JPG<br>600 ms |
| `408`<br>地理院タイル(空中写真:1984～1986年) | WGS84 (WebMercator)<br>Z15–17 | JPG<br>500 ms |
| `409`<br>地理院タイル(空中写真:1988～1990年) | WGS84 (WebMercator)<br>Z15–17 | JPG<br>250 ms |

<details><summary>瓦片地址与主机编号</summary>

| 编号 | 奥维 URL 模板 | 主机编号 |
| --- | --- | --- |
| `393` | `https://cyberjapandata.gsi.go.jp/xyz/nendophoto2019/{$z}/{$x}/{$y}.png` | `-` |
| `580` | `http://nyampire.conohawing.com/ortho-nerima-ku/{$z}/{$x}/{$y}.png` | `-` |
| `468` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/MapServer/tile/9598/{$z}/{$y}/{$x}` | `-` |
| `225` | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/63116/{$z}/{$y}/{$x}` | `-` |
| `397` | `https://wmts.geo.admin.ch/1.0.0/ch.swisstopo.zeitreihen/default/18641231/3857/{$z}/{$x}/{$y}.png` | `-` |
| `403` | `https://cyberjapandata.gsi.go.jp/xyz/ort_riku10/{$z}/{$x}/{$y}.png` | `-` |
| `404` | `https://cyberjapandata.gsi.go.jp/xyz/ort_USA10/{$z}/{$x}/{$y}.png` | `-` |
| `405` | `https://cyberjapandata.gsi.go.jp/xyz/ort_old10/{$z}/{$x}/{$y}.png` | `-` |
| `406` | `https://cyberjapandata.gsi.go.jp/xyz/gazo1/{$z}/{$x}/{$y}.jpg` | `-` |
| `407` | `https://cyberjapandata.gsi.go.jp/xyz/gazo2/{$z}/{$x}/{$y}.jpg` | `-` |
| `408` | `https://cyberjapandata.gsi.go.jp/xyz/gazo3/{$z}/{$x}/{$y}.jpg` | `-` |
| `409` | `https://cyberjapandata.gsi.go.jp/xyz/gazo4/{$z}/{$x}/{$y}.jpg` | `-` |

</details>

</details>

[↑ 返回分类目录](#sources)

</details>

<a id="mapbox"></a>

### Mapbox · 自备 Token

[打开 Mapbox 工具](https://qingyan1012.github.io/ovital-map-sources/#mapbox) · [申请公开令牌](https://account.mapbox.com/access-tokens/) · [计费](https://www.mapbox.com/pricing/) · [署名要求](https://docs.mapbox.com/help/dive-deeper/attribution/)

8 款经典样式及原生卫星 1×、2× 单独提供，不计入主订阅。2× 输出 512 像素瓦片，仅提供文件导入，不代表拍摄分辨率提高。

使用专用的 `pk.` 公开令牌。单点检测和多城抽测从当前设备发起，分屏浏览会继续请求瓦片，均可能计费。导出文件和二维码含令牌，请勿公开分享。

<details><summary>🔑 需要个人 API Key 的图源与申请入口</summary>

出于合规与稳定性考虑，以下需要个人申请 `tk` / `apikey` 的图源不硬编码失效公共 Key，请前往官方控制台申请后替换模板中的占位符：

| 图源名称 | 官方申请入口 | 坐标系 | 奥维 URL 模板 | 主机编号 |
| :--- | :--- | :--- | :--- | :---: |
| 天地图国家节点 - 卫星影像底图（球面墨卡托） | [国家地理信息公共服务平台（天地图）](https://console.tianditu.gov.cn/api/key) | WGS84 (WebMercator) | `https://t{$serverpart}.tianditu.gov.cn/DataServer?T=img_w&x={$x}&y={$y}&l={$z}&tk=YOUR_TIANDITU_TK` | `0-7` |
| 天地图国家节点 - 影像中文注记（球面墨卡托，透明叠加） | [国家地理信息公共服务平台（天地图）](https://console.tianditu.gov.cn/api/key) | WGS84 (WebMercator) | `https://t{$serverpart}.tianditu.gov.cn/DataServer?T=cia_w&x={$x}&y={$y}&l={$z}&tk=YOUR_TIANDITU_TK` | `0-7` |
| 天地图国家节点 - 矢量电子底图（球面墨卡托） | [国家地理信息公共服务平台（天地图）](https://console.tianditu.gov.cn/api/key) | WGS84 (WebMercator) | `https://t{$serverpart}.tianditu.gov.cn/DataServer?T=vec_w&x={$x}&y={$y}&l={$z}&tk=YOUR_TIANDITU_TK` | `0-7` |
| 天地图国家节点 - 矢量中文注记（球面墨卡托，透明叠加） | [国家地理信息公共服务平台（天地图）](https://console.tianditu.gov.cn/api/key) | WGS84 (WebMercator) | `https://t{$serverpart}.tianditu.gov.cn/DataServer?T=cva_w&x={$x}&y={$y}&l={$z}&tk=YOUR_TIANDITU_TK` | `0-7` |
| 天地图国家节点 - 地形晕渲底图（球面墨卡托） | [国家地理信息公共服务平台（天地图）](https://console.tianditu.gov.cn/api/key) | WGS84 (WebMercator) | `https://t{$serverpart}.tianditu.gov.cn/DataServer?T=ter_w&x={$x}&y={$y}&l={$z}&tk=YOUR_TIANDITU_TK` | `0-7` |
| 天地图国家节点 - 卫星影像底图（CGCS2000 经纬度） | [国家地理信息公共服务平台（天地图）](https://console.tianditu.gov.cn/api/key) | CGCS2000/WGS84 (经纬度) | `https://t{$serverpart}.tianditu.gov.cn/DataServer?T=img_c&x={$x}&y={$y}&l={$z}&tk=YOUR_TIANDITU_TK` | `0-7` |
| Thunderforest Outdoors 户外专业地形图 | [Thunderforest](https://www.thunderforest.com/pricing/) | WGS84 (WebMercator) | `https://{$serverpart}.tile.thunderforest.com/outdoors/{$z}/{$x}/{$y}.png?apikey=YOUR_THUNDERFOREST_KEY` | `a-c` |
| Mapbox Satellite Streets 高清卫星混合图 | [Mapbox](https://account.mapbox.com/access-tokens/) | WGS84 (WebMercator) | `https://api.mapbox.com/styles/v1/mapbox/satellite-streets-v12/tiles/256/{$z}/{$x}/{$y}?access_token=YOUR_MAPBOX_TOKEN` | `-` |
| Mapbox Satellite 纯卫星影像 | [Mapbox](https://account.mapbox.com/access-tokens/) | WGS84 (WebMercator) | `https://api.mapbox.com/styles/v1/mapbox/satellite-v9/tiles/256/{$z}/{$x}/{$y}?access_token=YOUR_MAPBOX_TOKEN` | `-` |
| Mapbox Outdoors 户外地形 | [Mapbox](https://account.mapbox.com/access-tokens/) | WGS84 (WebMercator) | `https://api.mapbox.com/styles/v1/mapbox/outdoors-v12/tiles/256/{$z}/{$x}/{$y}?access_token=YOUR_MAPBOX_TOKEN` | `-` |
| Mapbox Streets 道路交通 | [Mapbox](https://account.mapbox.com/access-tokens/) | WGS84 (WebMercator) | `https://api.mapbox.com/styles/v1/mapbox/streets-v12/tiles/256/{$z}/{$x}/{$y}?access_token=YOUR_MAPBOX_TOKEN` | `-` |
| Mapbox Light 浅色地图 | [Mapbox](https://account.mapbox.com/access-tokens/) | WGS84 (WebMercator) | `https://api.mapbox.com/styles/v1/mapbox/light-v11/tiles/256/{$z}/{$x}/{$y}?access_token=YOUR_MAPBOX_TOKEN` | `-` |
| Mapbox Dark 深色地图 | [Mapbox](https://account.mapbox.com/access-tokens/) | WGS84 (WebMercator) | `https://api.mapbox.com/styles/v1/mapbox/dark-v11/tiles/256/{$z}/{$x}/{$y}?access_token=YOUR_MAPBOX_TOKEN` | `-` |
| Mapbox Navigation Day 日间导航 | [Mapbox](https://account.mapbox.com/access-tokens/) | WGS84 (WebMercator) | `https://api.mapbox.com/styles/v1/mapbox/navigation-day-v1/tiles/256/{$z}/{$x}/{$y}?access_token=YOUR_MAPBOX_TOKEN` | `-` |
| Mapbox Navigation Night 夜间导航 | [Mapbox](https://account.mapbox.com/access-tokens/) | WGS84 (WebMercator) | `https://api.mapbox.com/styles/v1/mapbox/navigation-night-v1/tiles/256/{$z}/{$x}/{$y}?access_token=YOUR_MAPBOX_TOKEN` | `-` |
| Mapbox Satellite 原生卫星 | [Mapbox](https://account.mapbox.com/access-tokens/) | WGS84 (WebMercator) | `https://api.mapbox.com/v4/mapbox.satellite/{$z}/{$x}/{$y}.jpg90?access_token=YOUR_MAPBOX_TOKEN` | `-` |
| Mapbox Satellite 原生卫星 2× | [Mapbox](https://account.mapbox.com/access-tokens/) | WGS84 (WebMercator) | `https://api.mapbox.com/v4/mapbox.satellite/{$z}/{$x}/{$y}@2x.jpg90?access_token=YOUR_MAPBOX_TOKEN` | `-` |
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

<details><summary>查看采集与发布流程</summary>

```mermaid
flowchart TD
    A[公开图源] --> B[解析路径与去重] --> C[测活与健康记录]
    C --> D[分类及评分]
    D --> E[订阅与地图包]
    D --> F[二维码与质量记录]
    E --> G[README 与统计图]
    F --> G
```

</details>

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

<details><summary>本地运行、自动更新与二次开发</summary>

[查看采集配置与统计说明](DISCOVERY.md)

在线构建使用 Pillow 解码抽检瓦片。离线构建及订阅导出可使用 Python 标准库。项目内置原生 `.ovmap` 二进制编解码器、多源采集器、语义去重器与高并发瓦片测活引擎。

```bash
# 1. 全网自动发现最新图源 + 去重 + 真实瓦片测活 + 生成全部订阅产物
python -m pip install "Pillow>=11.3"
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

发现失效图源、坐标标注错误或希望补充公开图源时，请在本仓库提交 Issue，并附上图源名称、URL 模板和复现说明。地图服务商如需下架或更正收录条目，请提交 takedown Issue，并写明权利依据、涉及 URL 与联系方式。[查看本地构建与测试步骤](#advanced)。

---

<a id="disclaimer"></a>

## ⚠️ 免责声明

- 本仓库仅收录互联网公开可访问的在线瓦片图源地址与开源社区配置，不托管、不代理、不存储任何地图瓦片数据。
- 部分境外图源（如 Google、部分海外节点）受网络环境影响，国内访问速度可能随网络条件变化；请严格遵守各图源服务商的 Terms of Service 及当地测绘法规，仅限个人学习、户外探索与非商业研究用途。

[↑ 返回顶部](#top) · [快速开始](#quick-start) · [下载与订阅](#download) · [测活统计](#status) · [项目特色](#features)
