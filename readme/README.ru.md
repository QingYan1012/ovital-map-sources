[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Русский** · [Español](README.es.md) · [Français](README.fr.md)

# Подписки на карты Ovital

Ищите спутниковые снимки, дороги и рельеф по переведённому или исходному названию, пиньиню или MapID. Выбор языка не влияет на файлы импорта и номера слоёв.

**[🗺 Открыть каталог](https://qingyan1012.github.io/ovital-map-sources/?lang=ru)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## Начало работы

Откройте каталог на другом экране. В Ovital сначала отсканируйте код дорожного слоя, затем код подходящей базовой карты. Для отдельного слоя нужен один код. Если у вас одно устройство, сохраните изображение QR-кода или импортируйте файл .ovmap.

| GCJ-02 · ① Дорожный слой | GCJ-02 · ② Базовая карта | 201 · Отдельный слой |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="188" alt="801">](../dist/qr/google-road-overlay/801.png) | [<img src="../dist/qr/google-road-overlay/800.png" width="188" alt="800">](../dist/qr/google-road-overlay/800.png) | [<img src="../dist/qr/common/201.png" width="188" alt="201">](../dist/qr/common/201.png) |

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

## ⚡ Прямое подключение

Создайте Cloudflare Worker из скрипта по ссылке. Сохраните список разрешённых путей и проверку доступа. В Settings → Variables and Secrets задайте случайное значение секрета `ACCESS_KEY`. Подключите свой домен и проверьте `/health`, затем загрузите реальный тайл.

Введите домен и ключ в генератор личных QR-кодов. Для WGS84 сканируйте 831, затем 830. Для GCJ-02 сканируйте 841, затем 840. Не публикуйте ключ и личные коды.

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [Файлы для развёртывания](../workers/google-tile-proxy/README.md) · [Генератор QR-кодов](https://qingyan1012.github.io/ovital-map-sources/?lang=ru#cf-worker)

## Качество и конфиденциальность

Статистика показывает последние проверки, попадания в кэш и изменения подписки. Некоторые карты могут временно не работать. Перед выездом проверьте покрытие. Избранное хранится в браузере, пока вы его не экспортируете. Соблюдайте правила использования и распространения данных каждого поставщика.

## Язык

Используйте значок глобуса на верхней панели. Приоритет имеет язык ссылки, затем сохранённый выбор, язык браузера и упрощённый китайский.

[Полный список карт](../README.md#sources) · [История проверок](../dist/performance.json) · [Сообщить о проблеме](https://github.com/QingYan1012/ovital-map-sources/issues)
