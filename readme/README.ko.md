[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · **한국어** · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md)

# Ovital 지도 구독 안내

위성 영상, 도로망, 지형도를 번역된 이름이나 원래 이름, 병음, MapID로 검색할 수 있습니다. 표시 언어를 바꿔도 가져오기 파일과 레이어 ID는 유지됩니다.

**[🗺 지도 목록 열기](https://qingyan1012.github.io/ovital-map-sources/?lang=ko)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## 시작하기

다른 화면에서 목록을 열고 Ovital로 도로 레이어를 먼저 스캔한 뒤 해당 기본 지도를 스캔하세요. 단독 레이어는 코드 하나만 필요합니다. 기기가 하나라면 QR 이미지를 저장하거나 .ovmap 파일을 가져오세요.

## 네트워크별 도로 레이어

**중국 본토 외 네트워크** · 전 세계 WGS84 지도에는 Google 346 또는 361을 우선 사용하세요. 연결되지 않으면 Esri 350 또는 CARTO 348을 선택하세요. 지명과 경계는 Esri 349, 야간에는 CARTO 347을 권장합니다. 야간 대체 레이어 · Esri Dark Gray Reference 480 (Z0–16).

**중국 본토 네트워크** · 중국 GCJ-02 지도에는 Amap 331 또는 Tencent 344를 사용하세요. 도로만 보려면 342 또는 343을 선택하세요.

접속 위치와 별개로 좌표계, 범위와 확대 수준을 확인하세요. 위 번호는 전체 구독용입니다. 아래 QR 묶음은 별도 번호이므로 같은 행에서 조합하세요. [최신 추천 및 대체 레이어](../README.md#network-overlays)

### 중국 본토 외 네트워크 · Google

| WGS84 · ① 도로 레이어 | WGS84 · ② 기본 지도 | 812 · 단독 레이어 |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/811.png" width="224" alt="811">](../dist/qr/google-road-overlay/811.png)<br>`811` | [<img src="../dist/qr/google-road-overlay/810.png" width="224" alt="810">](../dist/qr/google-road-overlay/810.png)<br>`810` | [<img src="../dist/qr/google-road-overlay/812.png" width="224" alt="812">](../dist/qr/google-road-overlay/812.png)<br>`812` |

### 중국 본토 네트워크 · Amap

| GCJ-02 · ① 도로 레이어 | GCJ-02 · ② 기본 지도 | 201 · 단독 레이어 |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="224" alt="801">](../dist/qr/google-road-overlay/801.png)<br>`801` | [<img src="../dist/qr/google-road-overlay/800.png" width="224" alt="800">](../dist/qr/google-road-overlay/800.png)<br>`800` | [<img src="../dist/qr/common/201.png" width="224" alt="201">](../dist/qr/common/201.png)<br>`201` |

### Esri / Bing · WGS84

803을 한 번 스캔한 뒤 Esri는 802, Bing은 804를 스캔하세요. 두 배경 지도는 같은 WGS84 지명 레이어를 사용합니다.

| ① 공통 지명 레이어 | ② Esri | ② Bing |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/803.png" width="224" alt="803">](../dist/qr/google-road-overlay/803.png)<br>`803` | [<img src="../dist/qr/google-road-overlay/802.png" width="224" alt="802">](../dist/qr/google-road-overlay/802.png)<br>`802` | [<img src="../dist/qr/google-road-overlay/804.png" width="224" alt="804">](../dist/qr/google-road-overlay/804.png)<br>`804` |

### Google + Amap · GCJ-02

중국 지역에서 Google 영상에 Amap 도로를 겹치려면 821과 820을 차례로 스캔하세요. 단일 혼합 지도는 822만 스캔하면 됩니다. 821과 810은 함께 사용하지 마세요.

| GCJ-02 · ① 도로 레이어 | GCJ-02 · ② 기본 지도 | 822 · 단독 레이어 |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/821.png" width="224" alt="821">](../dist/qr/google-road-overlay/821.png)<br>`821` | [<img src="../dist/qr/google-road-overlay/820.png" width="224" alt="820">](../dist/qr/google-road-overlay/820.png)<br>`820` | [<img src="../dist/qr/google-road-overlay/822.png" width="224" alt="822">](../dist/qr/google-road-overlay/822.png)<br>`822` |

## 다운로드 및 구독

자동 업데이트를 원하면 JSON 구독 링크를 복사하세요. 한 번만 가져오려면 지도 묶음을 다운로드하세요. QGIS에서는 XML을 XYZ 연결로 불러옵니다.

- [전체 지도](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · `subscription.json`
- [중국 내 경로](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-china.json) · `subscription-china.json`
- [해외 경로](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-overseas.json) · `subscription-overseas.json`
- [추천](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/recommended.ovmap) · `ovmap/recommended.ovmap`
- [전체 묶음](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/all-live.ovmap) · `ovmap/all-live.ovmap`

## 영상 비교

호환되는 기본 지도 두 개를 선택한 후 구분선을 드래그하세요. 좌표계와 확대 범위를 맞춰야 합니다. WGS84와 GCJ-02를 섞으면 도로가 어긋날 수 있습니다.

도시별로 구름이 적은 Sentinel-2 영상을 검색하세요. 운량은 장면 전체의 값입니다. Esri에서 위치를 선택하면 촬영 정보를 확인할 수 있습니다. 게시일과 촬영일은 다를 수 있습니다. 날짜가 지정된 NASA 예비 영상은 가져온 후에도 날짜가 고정됩니다.

### Esri Wayback

Esri Wayback의 두 버전을 같은 위치와 확대 수준에서 비교하세요. 버전 날짜는 모자이크 영상의 공개일입니다. 촬영일은 해당 지점의 영상 메타데이터에서 확인하세요. 현재 도로망에는 촬영 후 개통된 도로도 포함될 수 있습니다.

## Mapbox

[공개 토큰 발급](https://console.mapbox.com/account/access-tokens/) · [Mapbox 도구 열기](https://qingyan1012.github.io/ovital-map-sources/?lang=ko#mapbox)

위성 영상 958을 선택하고 `pk.`로 시작하는 전용 공개 토큰을 입력하세요. 타일 한 장을 먼저 테스트한 뒤 지도를 비교하세요. 958은 QR 코드로, 512픽셀 버전인 959는 `.ovmap` 파일로 가져옵니다. 요청에 따라 요금이 발생할 수 있습니다. 토큰이 들어 있는 파일이나 QR 코드를 공유하지 마세요.

## ⚡ 직접 연결 설정

링크의 스크립트로 Cloudflare Worker를 만들고 허용 경로와 인증 검사를 유지하세요. Settings → Variables and Secrets에서 임의의 값을 `ACCESS_KEY` 비밀값으로 저장하세요. 도메인을 연결하고 `/health`와 실제 타일 표시를 확인하세요.

개인 QR 생성기에 도메인과 키를 입력하세요. WGS84는 831, 830 순으로, GCJ-02는 841, 840 순으로 스캔하세요. 개인 코드와 키를 공개하지 마세요.

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [배포 파일](../workers/google-tile-proxy/README.md) · [QR 생성기](https://qingyan1012.github.io/ovital-map-sources/?lang=ko#cf-worker)

## 품질 및 개인정보

검색 통계에서 최근 검사, 캐시 적중, 구독 변경을 확인할 수 있습니다. 목록에 있어도 일시적으로 사용할 수 없는 지도가 있습니다. 현장 작업 전에 해당 지역을 확인하세요. 즐겨찾기는 내보내지 않는 한 이 브라우저에만 저장됩니다. 각 제공자의 사용 및 재배포 조건을 준수하세요.

### 검사 결과 읽기

가용률은 전체 검사 중 성공한 비율입니다. 검사 횟수도 함께 비교하세요. 지연 시간은 측정 위치에 따라 달라지므로 사용할 네트워크에서 대상 지역을 직접 확인하세요.

## 문제 해결

- 도로 위치가 어긋나면 두 레이어의 좌표계와 QR 그룹 번호를 확인하세요. 혼합 지도에 지명이 두 번 표시되면 추가한 지명 레이어를 끄세요.
- 타일이 비어 있으면 지도를 축소하고 주변 도시를 확인하세요. Mapbox에서 401 또는 403이 뜨면 토큰 권한과 URL 제한을 확인하세요. 429가 뜨면 요청을 멈추고 사용량을 확인하세요.

## 언어

상단 지구본으로 언어를 바꿉니다. 공유 링크 지정 언어, 저장된 설정, 브라우저 언어, 중국어 간체 순으로 적용됩니다.

[전체 목록](../README.md#sources) · [검사 기록](../dist/performance.json) · [문제 신고](https://github.com/QingYan1012/ovital-map-sources/issues)
