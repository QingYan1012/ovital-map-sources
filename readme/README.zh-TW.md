[简体中文](../README.md) · **繁體中文** · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md)

# 奧維互動地圖圖源訂閱

瀏覽衛星影像、道路網和地形圖。支援使用譯名、原始名稱、拼音或 MapID 搜尋。切換語言不會變更匯入檔案或圖層編號。

**[🗺 開啟圖源庫](https://qingyan1012.github.io/ovital-map-sources/?lang=zh-TW)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## 快速開始

在另一個螢幕開啟圖源庫，使用奧維先掃描道路圖層，再掃描對應的底圖。單一圖層只需掃描一個 QR 碼。若僅使用一部裝置，可儲存 QR 碼圖片或匯入 .ovmap 檔案。

## 依網路選擇疊加圖層

**海外網路** · 全球 WGS84 底圖優先使用 Google 346 或 361，無法使用時改選 Esri 350 或 CARTO 348。地名與界線選 Esri 349，夜間選 CARTO 347。 夜間備用 · Esri Dark Gray Reference 480 (Z0–16).

**中國大陸網路** · 中國區域 GCJ-02 底圖優先使用高德 331 或騰訊 344，純道路可選 342 或 343。

網路所在地不決定底圖座標系，請核對座標系、涵蓋範圍和縮放層級。上方為完整訂閱編號，下方為獨立的組合包編號，請依同一列掃碼。 [最新推薦及備用圖層](../README.md#network-overlays)

### 海外網路 · Google

| WGS84 · ① 道路圖層 | WGS84 · ② 底圖 | 812 · 單獨匯入 |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/811.png" width="224" alt="811">](../dist/qr/google-road-overlay/811.png)<br>`811` | [<img src="../dist/qr/google-road-overlay/810.png" width="224" alt="810">](../dist/qr/google-road-overlay/810.png)<br>`810` | [<img src="../dist/qr/google-road-overlay/812.png" width="224" alt="812">](../dist/qr/google-road-overlay/812.png)<br>`812` |

### 中國大陸網路 · Amap

| GCJ-02 · ① 道路圖層 | GCJ-02 · ② 底圖 | 201 · 單獨匯入 |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="224" alt="801">](../dist/qr/google-road-overlay/801.png)<br>`801` | [<img src="../dist/qr/google-road-overlay/800.png" width="224" alt="800">](../dist/qr/google-road-overlay/800.png)<br>`800` | [<img src="../dist/qr/common/201.png" width="224" alt="201">](../dist/qr/common/201.png)<br>`201` |

### Esri / Bing · WGS84

先掃描 803 一次，再依需求掃描 Esri 802 或 Bing 804。兩張底圖共用同一個 WGS84 注記圖層。

| ① 共用地名注記 | ② Esri | ② Bing |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/803.png" width="224" alt="803">](../dist/qr/google-road-overlay/803.png)<br>`803` | [<img src="../dist/qr/google-road-overlay/802.png" width="224" alt="802">](../dist/qr/google-road-overlay/802.png)<br>`802` | [<img src="../dist/qr/google-road-overlay/804.png" width="224" alt="804">](../dist/qr/google-road-overlay/804.png)<br>`804` |

### Google + Amap · GCJ-02

在中國區域使用 Google 影像搭配高德路網時，依序掃描 821、820。若只需單層混合圖，掃描 822 即可。請勿將 821 與 810 配對。

| GCJ-02 · ① 道路圖層 | GCJ-02 · ② 底圖 | 822 · 單獨匯入 |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/821.png" width="224" alt="821">](../dist/qr/google-road-overlay/821.png)<br>`821` | [<img src="../dist/qr/google-road-overlay/820.png" width="224" alt="820">](../dist/qr/google-road-overlay/820.png)<br>`820` | [<img src="../dist/qr/google-road-overlay/822.png" width="224" alt="822">](../dist/qr/google-road-overlay/822.png)<br>`822` |

## 下載與訂閱

若要自動更新，請複製 JSON 訂閱連結。若只匯入一次，可下載原生圖源包。在 QGIS 中將 XML 載入為 XYZ 連線。

- [全部圖源](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · `subscription.json`
- [中國大陸線路](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-china.json) · `subscription-china.json`
- [海外線路](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-overseas.json) · `subscription-overseas.json`
- [推薦圖源](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/recommended.ovmap) · `ovmap/recommended.ovmap`
- [完整圖源包](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/all-live.ovmap) · `ovmap/all-live.ovmap`

## 影像比較

選取兩張相容的底圖並拖曳分隔線。請確認座標系統和縮放範圍相符。混用 WGS84 與 GCJ-02 可能造成道路位置偏移。

可依城市搜尋低雲量的 Sentinel-2 影像。雲量代表整個場景。使用 Esri 時可選取地點查詢拍攝資訊，發布日期與拍攝日期可能不同。指定日期的 NASA 備用影像匯入後不會自動更新日期。

### Esri Wayback

在相同位置和縮放層級比較兩個 Esri Wayback 版本。版本日期代表拼接影像的發布時間。要確認拍攝日期，請查詢該點的影像中繼資料。現行路網可能包含拍攝後才興建的道路。

## Mapbox

[申請公開權杖](https://console.mapbox.com/account/access-tokens/) · [開啟 Mapbox 工具](https://qingyan1012.github.io/ovital-map-sources/?lang=zh-TW#mapbox)

選擇原生衛星影像 958，輸入以 `pk.` 開頭的專用公開權杖。先測試單張圖磚，再進行地圖比較。958 可掃碼匯入，512 像素版本 959 請使用 `.ovmap` 檔案。圖磚請求可能產生費用，請勿分享含權杖的檔案或二維碼。

## ⚡ 直連部署

使用連結中的指令碼建立 Cloudflare Worker。保留路徑允許清單與存取驗證。在 Settings → Variables and Secrets 中將隨機值儲存為密鑰 `ACCESS_KEY`。綁定網域後，請檢查 `/health` 並確認實際圖磚可顯示。

在專屬 QR 碼產生器輸入網域與密鑰。WGS84 依序掃描 831、830，GCJ-02 依序掃描 841、840。請勿公開密鑰與專屬 QR 碼。

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [部署檔案](../workers/google-tile-proxy/README.md) · [QR 碼產生器](https://qingyan1012.github.io/ovital-map-sources/?lang=zh-TW#cf-worker)

## 品質與隱私權

搜源統計顯示近期檢測、快取命中及訂閱變更。寬限保留的圖源可能暫時無法使用，外業前請先確認目標區域的涵蓋情況。收藏只保存在目前瀏覽器，可自行匯出。使用與轉載應遵守各供應商條款。

### 如何解讀檢測結果

可用率是檢測成功的比例，請同時比較樣本數。延遲反映測試節點的網路狀況，選用前請以自己的網路測試目標區域。

## 常見問題

- 道路偏移？請核對底圖與路網的座標系，並確認兩個編號屬於同一組。若混合圖顯示重複地名，請關閉額外的注記圖層。
- 圖磚空白？縮小地圖並試看鄰近城市。Mapbox 回傳 401 或 403 時，請檢查權杖權限與網址限制。若回傳 429，請暫停請求並查看用量。

## 語言

使用頂部地球圖示切換。依序採用分享連結指定語言、已儲存的選擇、瀏覽器語言及簡體中文。

[完整圖源清單](../README.md#sources) · [檢測紀錄](../dist/performance.json) · [回報問題](https://github.com/QingYan1012/ovital-map-sources/issues)
