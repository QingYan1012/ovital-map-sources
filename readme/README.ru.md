[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Русский** · [Español](README.es.md) · [Français](README.fr.md)

# Подписки на карты Ovital

Ищите спутниковые снимки, дороги и рельеф по переведённому или исходному названию, пиньиню или MapID. Выбор языка не влияет на файлы импорта и номера слоёв.

**[🗺 Открыть каталог](https://qingyan1012.github.io/ovital-map-sources/?lang=ru)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## Начало работы

Откройте каталог на другом экране. В Ovital сначала отсканируйте код дорожного слоя, затем код подходящей базовой карты. Для отдельного слоя нужен один код. Если у вас одно устройство, сохраните изображение QR-кода или импортируйте файл .ovmap.

## Дорожные слои по типу сети

**За пределами материкового Китая** · Для карт мира WGS84 выбирайте Google 346 или 361. Если они недоступны, подойдут Esri 350 или CARTO 348. Для названий и границ используйте Esri 349, для тёмных карт — CARTO 347. Ночной резерв · Esri Dark Gray Reference 480 (Z0–16).

**В материковом Китае** · Для карт Китая GCJ-02 подходят Amap 331 и Tencent 344. Дороги без подписей — 342 и 343.

Проверяйте систему координат, покрытие и масштаб независимо от сети. Выше указаны номера полной подписки. У наборов QR ниже свои номера. Сочетайте коды из одной строки. [Актуальные рекомендации и замены](../README.md#network-overlays)

### За пределами материкового Китая · Google

| WGS84 · ① Дорожный слой | WGS84 · ② Базовая карта | 812 · Отдельный слой |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/811.png" width="224" alt="811">](../dist/qr/google-road-overlay/811.png)<br>`811` | [<img src="../dist/qr/google-road-overlay/810.png" width="224" alt="810">](../dist/qr/google-road-overlay/810.png)<br>`810` | [<img src="../dist/qr/google-road-overlay/812.png" width="224" alt="812">](../dist/qr/google-road-overlay/812.png)<br>`812` |

### В материковом Китае · Amap

| GCJ-02 · ① Дорожный слой | GCJ-02 · ② Базовая карта | 201 · Отдельный слой |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="224" alt="801">](../dist/qr/google-road-overlay/801.png)<br>`801` | [<img src="../dist/qr/google-road-overlay/800.png" width="224" alt="800">](../dist/qr/google-road-overlay/800.png)<br>`800` | [<img src="../dist/qr/common/201.png" width="224" alt="201">](../dist/qr/common/201.png)<br>`201` |

### Esri / Bing · WGS84

Один раз отсканируйте 803, затем 802 для Esri или 804 для Bing. Обе карты используют один слой подписей WGS84.

| ① Общие подписи | ② Esri | ② Bing |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/803.png" width="224" alt="803">](../dist/qr/google-road-overlay/803.png)<br>`803` | [<img src="../dist/qr/google-road-overlay/802.png" width="224" alt="802">](../dist/qr/google-road-overlay/802.png)<br>`802` | [<img src="../dist/qr/google-road-overlay/804.png" width="224" alt="804">](../dist/qr/google-road-overlay/804.png)<br>`804` |

### Google + Amap · GCJ-02

Чтобы наложить дороги Amap на снимки Google в Китае, отсканируйте 821, затем 820. Для отдельной гибридной карты достаточно кода 822. Не сочетайте 821 и 810.

| GCJ-02 · ① Дорожный слой | GCJ-02 · ② Базовая карта | 822 · Отдельный слой |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/821.png" width="224" alt="821">](../dist/qr/google-road-overlay/821.png)<br>`821` | [<img src="../dist/qr/google-road-overlay/820.png" width="224" alt="820">](../dist/qr/google-road-overlay/820.png)<br>`820` | [<img src="../dist/qr/google-road-overlay/822.png" width="224" alt="822">](../dist/qr/google-road-overlay/822.png)<br>`822` |

## Загрузка и подписки

Для автоматического обновления скопируйте ссылку на подписку JSON. Для разового импорта скачайте пакет карт. В QGIS загрузите XML как подключения XYZ.

- [Все карты](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · `subscription.json`
- [Маршруты в Китае](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-china.json) · `subscription-china.json`
- [Международные маршруты](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-overseas.json) · `subscription-overseas.json`
- [Подборка](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/recommended.ovmap) · `ovmap/recommended.ovmap`
- [Полный пакет](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/all-live.ovmap) · `ovmap/all-live.ovmap`

## Сравнение снимков

Выберите две совместимые карты и перетащите разделитель. Проверьте систему координат и диапазон масштабов. При сочетании WGS84 и GCJ-02 дороги могут сместиться.

Найдите снимки Sentinel-2 с небольшой облачностью по городу. Процент облачности относится ко всей сцене. В Esri выберите точку, чтобы проверить дату съёмки. Дата публикации может отличаться. Дата резервного слоя NASA после импорта остаётся фиксированной.

### Esri Wayback

Сравнивайте два выпуска Esri Wayback в одной точке при одинаковом масштабе. Дата выпуска относится к публикации мозаики. Дату съёмки ищите в метаданных снимка в выбранной точке. Современная дорожная сеть может включать дороги, построенные после съёмки.

## Mapbox

[Получить публичный токен](https://console.mapbox.com/account/access-tokens/) · [Открыть инструменты Mapbox](https://qingyan1012.github.io/ovital-map-sources/?lang=ru#mapbox)

Выберите спутниковые снимки 958 и введите отдельный публичный токен с префиксом `pk.`. Перед сравнением карт проверьте один тайл. Импортируйте 958 по QR-коду, а версию 959 с тайлами 512 пикселей — из файла `.ovmap`. Запросы могут быть платными. Не передавайте файлы и QR-коды с токеном другим людям.

## ⚡ Прямое подключение

Создайте Cloudflare Worker из скрипта по ссылке. Сохраните список разрешённых путей и проверку доступа. В Settings → Variables and Secrets задайте случайное значение секрета `ACCESS_KEY`. Подключите свой домен и проверьте `/health`, затем загрузите реальный тайл.

Введите домен и ключ в генератор личных QR-кодов. Для WGS84 сканируйте 831, затем 830. Для GCJ-02 сканируйте 841, затем 840. Не публикуйте ключ и личные коды.

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [Файлы для развёртывания](../workers/google-tile-proxy/README.md) · [Генератор QR-кодов](https://qingyan1012.github.io/ovital-map-sources/?lang=ru#cf-worker)

## Качество и конфиденциальность

Статистика показывает последние проверки, попадания в кэш и изменения подписки. Некоторые карты могут временно не работать. Перед выездом проверьте покрытие. Избранное хранится в браузере, пока вы его не экспортируете. Соблюдайте правила использования и распространения данных каждого поставщика.

### Как читать результаты

Доступность показывает долю успешных проверок. Сравнивайте также число проверок. Задержка зависит от места измерения. Проверьте нужный район в своей сети.

## Устранение неполадок

- Дороги смещены? Проверьте системы координат и номера слоёв в группе QR-кодов. Если названия дублируются, отключите дополнительный слой подписей на гибридной карте.
- Пустые тайлы? Уменьшите масштаб и проверьте соседний город. При ошибках Mapbox 401 или 403 проверьте права токена и ограничения URL. При ошибке 429 приостановите запросы и проверьте расход квоты.

## Язык

Используйте значок глобуса на верхней панели. Приоритет имеет язык ссылки, затем сохранённый выбор, язык браузера и упрощённый китайский.

[Полный список карт](../README.md#sources) · [История проверок](../dist/performance.json) · [Сообщить о проблеме](https://github.com/QingYan1012/ovital-map-sources/issues)
