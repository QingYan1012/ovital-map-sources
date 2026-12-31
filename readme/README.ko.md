[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · **한국어** · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md)

# Ovital 지도 구독 안내

위성 영상, 도로망, 지형도를 번역된 이름이나 원래 이름, 병음, MapID로 검색할 수 있습니다. 표시 언어를 바꿔도 가져오기 파일과 레이어 ID는 유지됩니다.

**[🗺 지도 목록 열기](https://qingyan1012.github.io/ovital-map-sources/?lang=ko)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## 시작하기

다른 화면에서 목록을 열고 Ovital로 도로 레이어를 먼저 스캔한 뒤 해당 기본 지도를 스캔하세요. 단독 레이어는 코드 하나만 필요합니다. 기기가 하나라면 QR 이미지를 저장하거나 .ovmap 파일을 가져오세요.

| GCJ-02 · ① 도로 레이어 | GCJ-02 · ② 기본 지도 | 201 · 단독 레이어 |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="188" alt="801">](../dist/qr/google-road-overlay/801.png) | [<img src="../dist/qr/google-road-overlay/800.png" width="188" alt="800">](../dist/qr/google-road-overlay/800.png) | [<img src="../dist/qr/common/201.png" width="188" alt="201">](../dist/qr/common/201.png) |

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

## ⚡ 직접 연결 설정

링크의 스크립트로 Cloudflare Worker를 만들고 허용 경로와 인증 검사를 유지하세요. Settings → Variables and Secrets에서 임의의 값을 `ACCESS_KEY` 비밀값으로 저장하세요. 도메인을 연결하고 `/health`와 실제 타일 표시를 확인하세요.

개인 QR 생성기에 도메인과 키를 입력하세요. WGS84는 831, 830 순으로, GCJ-02는 841, 840 순으로 스캔하세요. 개인 코드와 키를 공개하지 마세요.

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [배포 파일](../workers/google-tile-proxy/README.md) · [QR 생성기](https://qingyan1012.github.io/ovital-map-sources/?lang=ko#cf-worker)

## 품질 및 개인정보

검색 통계에서 최근 검사, 캐시 적중, 구독 변경을 확인할 수 있습니다. 목록에 있어도 일시적으로 사용할 수 없는 지도가 있습니다. 현장 작업 전에 해당 지역을 확인하세요. 즐겨찾기는 내보내지 않는 한 이 브라우저에만 저장됩니다. 각 제공자의 사용 및 재배포 조건을 준수하세요.

## 언어

상단 지구본으로 언어를 바꿉니다. 공유 링크 지정 언어, 저장된 설정, 브라우저 언어, 중국어 간체 순으로 적용됩니다.

[전체 목록](../README.md#sources) · [검사 기록](../dist/performance.json) · [문제 신고](https://github.com/QingYan1012/ovital-map-sources/issues)
