[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · **English** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md)

# Ovital map subscriptions

Browse satellite imagery, roads and terrain. Search by localized or original name, pinyin or MapID. Language selection changes the interface only. Import files and layer IDs stay the same.

**[🗺 Open the map library](https://qingyan1012.github.io/ovital-map-sources/?lang=en)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## Quick start

Open the library on a second screen. In Ovital, scan the road overlay first and the matching basemap second. For a single layer, scan just its code. If both devices use the same screen, download the QR image or import an .ovmap file.

## Road overlays by network

**Outside mainland China** · For global WGS84 maps, try Google 346 or 361 first. If unavailable, use Esri 350 or CARTO 348. Esri 349 adds place names and boundaries. CARTO 347 suits dark maps. Night fallback · Esri Dark Gray Reference 480 (Z0–16).

**Mainland China** · For GCJ-02 maps of China, use Amap 331 or Tencent 344. For roads without labels, use 342 or 343.

Match the projection, coverage and zoom range. Network location alone does not determine the map grid. The numbers above refer to the full subscription. The QR packs below use separate IDs. Scan within a single row. [Current recommendations and fallbacks](../README.md#network-overlays)

### Outside mainland China · Google

| WGS84 · ① Road overlay | WGS84 · ② Basemap | 812 · Standalone |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/811.png" width="224" alt="811">](../dist/qr/google-road-overlay/811.png)<br>`811` | [<img src="../dist/qr/google-road-overlay/810.png" width="224" alt="810">](../dist/qr/google-road-overlay/810.png)<br>`810` | [<img src="../dist/qr/google-road-overlay/812.png" width="224" alt="812">](../dist/qr/google-road-overlay/812.png)<br>`812` |

### Mainland China · Amap

| GCJ-02 · ① Road overlay | GCJ-02 · ② Basemap | 201 · Standalone |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="224" alt="801">](../dist/qr/google-road-overlay/801.png)<br>`801` | [<img src="../dist/qr/google-road-overlay/800.png" width="224" alt="800">](../dist/qr/google-road-overlay/800.png)<br>`800` | [<img src="../dist/qr/common/201.png" width="224" alt="201">](../dist/qr/common/201.png)<br>`201` |

### Esri / Bing · WGS84

Scan 803 once, then choose 802 for Esri or 804 for Bing. Both basemaps use the same WGS84 labels.

| ① Shared labels | ② Esri | ② Bing |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/803.png" width="224" alt="803">](../dist/qr/google-road-overlay/803.png)<br>`803` | [<img src="../dist/qr/google-road-overlay/802.png" width="224" alt="802">](../dist/qr/google-road-overlay/802.png)<br>`802` | [<img src="../dist/qr/google-road-overlay/804.png" width="224" alt="804">](../dist/qr/google-road-overlay/804.png)<br>`804` |

### Google + Amap · GCJ-02

For Google imagery aligned with Amap roads in China, scan 821 then 820. For a single hybrid layer, scan only 822. Do not pair 821 with 810.

| GCJ-02 · ① Road overlay | GCJ-02 · ② Basemap | 822 · Standalone |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/821.png" width="224" alt="821">](../dist/qr/google-road-overlay/821.png)<br>`821` | [<img src="../dist/qr/google-road-overlay/820.png" width="224" alt="820">](../dist/qr/google-road-overlay/820.png)<br>`820` | [<img src="../dist/qr/google-road-overlay/822.png" width="224" alt="822">](../dist/qr/google-road-overlay/822.png)<br>`822` |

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

### Esri Wayback

Choose two Esri Wayback releases for the same location and zoom. The release date identifies a mosaic. Check the imagery metadata at your point for the capture date. A modern road overlay can show roads built after the image was taken.

## Mapbox

[Get a public token](https://console.mapbox.com/account/access-tokens/) · [Open Mapbox tools](https://qingyan1012.github.io/ovital-map-sources/?lang=en#mapbox)

Choose 958 for satellite imagery and enter a dedicated public token starting with `pk.`. Test one tile before comparing maps. Use QR for 958 or import the 512 px version (959) as an `.ovmap` file. Requests may incur charges. Never share exports containing your token.

## ⚡ Direct connection

Create a Cloudflare Worker from the linked script. Keep the allowed paths and authentication checks. In Settings → Variables and Secrets, store a random value as the secret `ACCESS_KEY`. Bind your domain and check `/health`, then verify an actual tile.

Enter your domain and key in the private QR generator. For WGS84 scan 831 then 830. For GCJ-02 scan 841 then 840. Keep these codes and your key private.

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [Deployment files](../workers/google-tile-proxy/README.md) · [QR generator](https://qingyan1012.github.io/ovital-map-sources/?lang=en#cf-worker)

## Quality and privacy

The discovery panel reports recent checks, cache hits and subscription changes. A retained layer can be temporarily unavailable. Check local coverage before fieldwork. Favorites stay in this browser unless exported. Follow each provider’s terms for use and redistribution.

### Reading the checks

Availability is the share of successful checks. Compare sample counts as well as percentages. Latency is measured from the test location. Test the same area on your own network before choosing a layer.

## Troubleshooting

- Roads shifted? Check both coordinate systems and the two IDs in the same QR group. If the labels appear twice, turn off the extra overlay on the hybrid map.
- Blank tiles? Zoom out and try a nearby city. For Mapbox, check token permissions and URL restrictions on 401 or 403. On 429, pause requests and review usage.

## Language

Use the globe in the top bar. Shared links can specify a language. Without a link preference, the site uses your saved choice, then the browser language, then Simplified Chinese.

[Full source list](../README.md#sources) · [Check history](../dist/performance.json) · [Report an issue](https://github.com/QingYan1012/ovital-map-sources/issues)
