[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · **English** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md)

# Ovital map subscriptions

Browse satellite imagery, roads and terrain. Search by localized or original name, pinyin or MapID. Language selection changes the interface only. Import files and layer IDs stay the same.

**[🗺 Open the map library](https://qingyan1012.github.io/ovital-map-sources/?lang=en)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## Quick start

Open the library on a second screen. In Ovital, scan the road overlay first and the matching basemap second. For a single layer, scan just its code. If both devices use the same screen, download the QR image or import an .ovmap file.

| GCJ-02 · ① Road overlay | GCJ-02 · ② Basemap | 201 · Standalone |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="188" alt="801">](../dist/qr/google-road-overlay/801.png) | [<img src="../dist/qr/google-road-overlay/800.png" width="188" alt="800">](../dist/qr/google-road-overlay/800.png) | [<img src="../dist/qr/common/201.png" width="188" alt="201">](../dist/qr/common/201.png) |

## Downloads and subscriptions

For automatic updates, copy a JSON subscription link. For a one-time import, download the native bundle. In QGIS, load the XML as XYZ connections.

- [All sources](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · `subscription.json`
- [China routes](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-china.json) · `subscription-china.json`
- [International routes](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-overseas.json) · `subscription-overseas.json`
- [Recommended](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/recommended.ovmap) · `ovmap/recommended.ovmap`
- [Full bundle](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/all-live.ovmap) · `ovmap/all-live.ovmap`

## Compare imagery

Select two compatible basemaps and drag the divider. Match the coordinate system and zoom range. Mixing WGS84 with GCJ-02 can shift roads relative to imagery.

Search for low-cloud Sentinel-2 scenes by city. Cloud cover describes the whole scene. For Esri, select a location to check acquisition metadata. A publication date may differ from the capture date. Dated NASA backups stay fixed after import.

## ⚡ Direct connection

Create a Cloudflare Worker from the linked script. Keep the allowed paths and authentication checks. In Settings → Variables and Secrets, store a random value as the secret `ACCESS_KEY`. Bind your domain and check `/health`, then verify an actual tile.

Enter your domain and key in the private QR generator. For WGS84 scan 831 then 830. For GCJ-02 scan 841 then 840. Keep these codes and your key private.

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [Deployment files](../workers/google-tile-proxy/README.md) · [QR generator](https://qingyan1012.github.io/ovital-map-sources/?lang=en#cf-worker)

## Quality and privacy

The discovery panel reports recent checks, cache hits and subscription changes. A retained layer can be temporarily unavailable. Check local coverage before fieldwork. Favorites stay in this browser unless exported. Follow each provider’s terms for use and redistribution.

## Language

Use the globe in the top bar. Shared links can specify a language. Without a link preference, the site uses your saved choice, then the browser language, then Simplified Chinese.

[Full source list](../README.md#sources) · [Check history](../dist/performance.json) · [Report an issue](https://github.com/QingYan1012/ovital-map-sources/issues)
