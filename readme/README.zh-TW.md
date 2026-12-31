[简体中文](../README.md) · **繁體中文** · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md)

# 奧維互動地圖圖源訂閱

瀏覽衛星影像、道路網和地形圖。支援使用譯名、原始名稱、拼音或 MapID 搜尋。切換語言不會變更匯入檔案或圖層編號。

**[🗺 開啟圖源庫](https://qingyan1012.github.io/ovital-map-sources/?lang=zh-TW)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## 快速開始

在另一個螢幕開啟圖源庫，使用奧維先掃描道路圖層，再掃描對應的底圖。單一圖層只需掃描一個 QR 碼。若僅使用一部裝置，可儲存 QR 碼圖片或匯入 .ovmap 檔案。

| GCJ-02 · ① 道路圖層 | GCJ-02 · ② 底圖 | 201 · 單獨匯入 |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="188" alt="801">](../dist/qr/google-road-overlay/801.png) | [<img src="../dist/qr/google-road-overlay/800.png" width="188" alt="800">](../dist/qr/google-road-overlay/800.png) | [<img src="../dist/qr/common/201.png" width="188" alt="201">](../dist/qr/common/201.png) |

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

## ⚡ 直連部署

使用連結中的指令碼建立 Cloudflare Worker。保留路徑允許清單與存取驗證。在 Settings → Variables and Secrets 中將隨機值儲存為密鑰 `ACCESS_KEY`。綁定網域後，請檢查 `/health` 並確認實際圖磚可顯示。

在專屬 QR 碼產生器輸入網域與密鑰。WGS84 依序掃描 831、830，GCJ-02 依序掃描 841、840。請勿公開密鑰與專屬 QR 碼。

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [部署檔案](../workers/google-tile-proxy/README.md) · [QR 碼產生器](https://qingyan1012.github.io/ovital-map-sources/?lang=zh-TW#cf-worker)

## 品質與隱私權

搜源統計顯示近期檢測、快取命中及訂閱變更。寬限保留的圖源可能暫時無法使用，外業前請先確認目標區域的涵蓋情況。收藏只保存在目前瀏覽器，可自行匯出。使用與轉載應遵守各供應商條款。

## 語言

使用頂部地球圖示切換。依序採用分享連結指定語言、已儲存的選擇、瀏覽器語言及簡體中文。

[完整圖源清單](../README.md#sources) · [檢測紀錄](../dist/performance.json) · [回報問題](https://github.com/QingYan1012/ovital-map-sources/issues)
