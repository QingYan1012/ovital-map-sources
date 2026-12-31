[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · **日本語** · [한국어](README.ko.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md)

# Ovital 地図配信ガイド

衛星画像、道路網、地形図を、翻訳名、元の名称、ピンイン、MapID で検索できます。言語を変更しても、インポートファイルやレイヤー ID は変わりません。

**[🗺 地図一覧を開く](https://qingyan1012.github.io/ovital-map-sources/?lang=ja)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## はじめに

別の画面に地図一覧を表示し、Ovital で道路レイヤー、対応するベースマップの順に QR コードを読み取ります。単独レイヤーは一つだけで使えます。端末が一台の場合は QR 画像を保存するか、.ovmap ファイルを読み込みます。

| GCJ-02 · ① 道路レイヤー | GCJ-02 · ② ベースマップ | 201 · 単独レイヤー |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="188" alt="801">](../dist/qr/google-road-overlay/801.png) | [<img src="../dist/qr/google-road-overlay/800.png" width="188" alt="800">](../dist/qr/google-road-overlay/800.png) | [<img src="../dist/qr/common/201.png" width="188" alt="201">](../dist/qr/common/201.png) |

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

## ⚡ 直接接続の設定

リンク先のスクリプトで Cloudflare Worker を作成します。許可パスと認証処理は残し、Settings → Variables and Secrets でランダムな値をシークレット `ACCESS_KEY` に設定します。独自ドメインを割り当て、`/health` と実際のタイル表示を確認します。

専用 QR 生成画面にドメインとキーを入力します。WGS84 は 831、830 の順、GCJ-02 は 841、840 の順で読み取ります。キーと専用 QR コードは公開しないでください。

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [設定ファイル](../workers/google-tile-proxy/README.md) · [QR 生成画面](https://qingyan1012.github.io/ovital-map-sources/?lang=ja#cf-worker)

## 品質とプライバシー

収集統計には直近の検査、キャッシュヒット、購読の変更が表示されます。掲載中でも一時的に使えない地図があります。現地作業前に対象地域を確認してください。お気に入りは書き出さない限りブラウザー内に保存されます。利用や再配布には各提供元の規約が適用されます。

## 言語

上部の地球アイコンで切り替えます。共有リンクの指定、保存した設定、ブラウザーの言語、簡体字中国語の順に適用されます。

[全地図一覧](../README.md#sources) · [検査履歴](../dist/performance.json) · [問題を報告](https://github.com/QingYan1012/ovital-map-sources/issues)
