[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · **日本語** · [한국어](README.ko.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md)

# Ovital 地図配信ガイド

衛星画像、道路網、地形図を、翻訳名、元の名称、ピンイン、MapID で検索できます。言語を変更しても、インポートファイルやレイヤー ID は変わりません。

**[🗺 地図一覧を開く](https://qingyan1012.github.io/ovital-map-sources/?lang=ja)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## はじめに

別の画面に地図一覧を表示し、Ovital で道路レイヤー、対応するベースマップの順に QR コードを読み取ります。単独レイヤーは一つだけで使えます。端末が一台の場合は QR 画像を保存するか、.ovmap ファイルを読み込みます。

## 回線別の道路レイヤー

**中国本土以外の回線** · 世界の WGS84 地図には Google 346 または 361 を優先し、使えない場合は Esri 350 または CARTO 348 を選びます。地名・境界は Esri 349、夜間は CARTO 347 が適しています。 夜間の代替 · Esri Dark Gray Reference 480 (Z0–16).

**中国本土の回線** · 中国の GCJ-02 地図には高徳 331 または騰訊 344 を選びます。道路のみなら 342 または 343 を使います。

回線の所在地だけで判断せず、座標系、対象地域、ズーム範囲を確認してください。上記は全件購読の ID です。下の QR セットは別の ID なので同じ行で組み合わせてください。 [最新の推奨と代替レイヤー](../README.md#network-overlays)

### 中国本土以外の回線 · Google

| WGS84 · ① 道路レイヤー | WGS84 · ② ベースマップ | 812 · 単独レイヤー |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/811.png" width="224" alt="811">](../dist/qr/google-road-overlay/811.png)<br>`811` | [<img src="../dist/qr/google-road-overlay/810.png" width="224" alt="810">](../dist/qr/google-road-overlay/810.png)<br>`810` | [<img src="../dist/qr/google-road-overlay/812.png" width="224" alt="812">](../dist/qr/google-road-overlay/812.png)<br>`812` |

### 中国本土の回線 · Amap

| GCJ-02 · ① 道路レイヤー | GCJ-02 · ② ベースマップ | 201 · 単独レイヤー |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="224" alt="801">](../dist/qr/google-road-overlay/801.png)<br>`801` | [<img src="../dist/qr/google-road-overlay/800.png" width="224" alt="800">](../dist/qr/google-road-overlay/800.png)<br>`800` | [<img src="../dist/qr/common/201.png" width="224" alt="201">](../dist/qr/common/201.png)<br>`201` |

### Esri / Bing · WGS84

803 を一度読み取り、次に Esri なら 802、Bing なら 804 を読み取ります。両方の地図で同じ WGS84 のラベルを使えます。

| ① 共通の地名ラベル | ② Esri | ② Bing |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/803.png" width="224" alt="803">](../dist/qr/google-road-overlay/803.png)<br>`803` | [<img src="../dist/qr/google-road-overlay/802.png" width="224" alt="802">](../dist/qr/google-road-overlay/802.png)<br>`802` | [<img src="../dist/qr/google-road-overlay/804.png" width="224" alt="804">](../dist/qr/google-road-overlay/804.png)<br>`804` |

### Google + Amap · GCJ-02

中国で Google の衛星画像に高徳の道路を重ねる場合は、821、820 の順に読み取ります。単独のハイブリッド地図なら 822 だけで使えます。821 と 810 は組み合わせないでください。

| GCJ-02 · ① 道路レイヤー | GCJ-02 · ② ベースマップ | 822 · 単独レイヤー |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/821.png" width="224" alt="821">](../dist/qr/google-road-overlay/821.png)<br>`821` | [<img src="../dist/qr/google-road-overlay/820.png" width="224" alt="820">](../dist/qr/google-road-overlay/820.png)<br>`820` | [<img src="../dist/qr/google-road-overlay/822.png" width="224" alt="822">](../dist/qr/google-road-overlay/822.png)<br>`822` |

## ダウンロードと購読

自動更新には JSON の購読リンクをコピーします。一度だけ取り込む場合は地図パックをダウンロードします。QGIS では XML を XYZ 接続として読み込みます。

- [すべての地図](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · `subscription.json`
- [中国国内回線](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-china.json) · `subscription-china.json`
- [海外回線](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-overseas.json) · `subscription-overseas.json`
- [おすすめ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/recommended.ovmap) · `ovmap/recommended.ovmap`
- [全地図パック](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/all-live.ovmap) · `ovmap/all-live.ovmap`

## 画像を比較する

互換性のある二つの地図を選び、境界線をドラッグします。座標系とズーム範囲を揃えてください。WGS84 と GCJ-02 を混在させると道路の位置がずれることがあります。

都市別に雲の少ない Sentinel-2 画像を検索できます。雲量はシーン全体の値です。Esri は地点を選ぶと撮影情報を確認できます。公開日と撮影日は異なる場合があります。日付指定の NASA 予備画像は読み込み後も日付が固定されます。

### Esri Wayback

Esri Wayback の異なる 2 つの版を同じ地点とズームで比較します。版の日付はモザイク画像の公開日です。撮影日はその地点の画像メタデータで確認してください。現在の道路網には撮影後に開通した道路も含まれます。

## Mapbox

[公開トークンを取得](https://console.mapbox.com/account/access-tokens/) · [Mapbox ツールを開く](https://qingyan1012.github.io/ovital-map-sources/?lang=ja#mapbox)

衛星画像 958 を選び、`pk.` で始まる専用の公開トークンを入力します。まずタイルを 1 枚テストしてから地図を比較します。958 は QR コードで、512 ピクセル版の 959 は `.ovmap` ファイルで取り込みます。リクエストには料金がかかる場合があります。トークンを含むファイルや QR コードは共有しないでください。

## ⚡ 直接接続の設定

リンク先のスクリプトで Cloudflare Worker を作成します。許可パスと認証処理は残し、Settings → Variables and Secrets でランダムな値をシークレット `ACCESS_KEY` に設定します。独自ドメインを割り当て、`/health` と実際のタイル表示を確認します。

専用 QR 生成画面にドメインとキーを入力します。WGS84 は 831、830 の順、GCJ-02 は 841、840 の順で読み取ります。キーと専用 QR コードは公開しないでください。

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [設定ファイル](../workers/google-tile-proxy/README.md) · [QR 生成画面](https://qingyan1012.github.io/ovital-map-sources/?lang=ja#cf-worker)

## 品質とプライバシー

収集統計には直近の検査、キャッシュヒット、購読の変更が表示されます。掲載中でも一時的に使えない地図があります。現地作業前に対象地域を確認してください。お気に入りは書き出さない限りブラウザー内に保存されます。利用や再配布には各提供元の規約が適用されます。

### 検査結果の見方

可用率は検査が成功した割合です。検査回数も合わせて比較してください。応答時間は測定地点によって変わるため、利用する回線で対象地域を確認してください。

## よくある質問

- 道路がずれる場合は、座標系が一致し、同じ組の ID を使っているか確認してください。地名が二重に表示される場合は、ハイブリッド地図に追加したラベルを外します。
- タイルが空白の場合はズームアウトし、近くの都市も試してください。Mapbox で 401 または 403 が出たらトークンの権限と URL 制限を確認します。429 の場合はリクエストを止め、使用量を確認してください。

## 言語

上部の地球アイコンで切り替えます。共有リンクの指定、保存した設定、ブラウザーの言語、簡体字中国語の順に適用されます。

[全地図一覧](../README.md#sources) · [検査履歴](../dist/performance.json) · [問題を報告](https://github.com/QingYan1012/ovital-map-sources/issues)
