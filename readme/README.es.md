[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · **Español** · [Français](README.fr.md)

# Suscripciones de mapas de Ovital

Busca imágenes satelitales, carreteras y relieve por nombre traducido u original, pinyin o MapID. Cambiar el idioma conserva los archivos de importación y los identificadores de las capas.

**[🗺 Abrir el catálogo](https://qingyan1012.github.io/ovital-map-sources/?lang=es)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## Primeros pasos

Abre el catálogo en otra pantalla. En Ovital, escanea primero la capa de carreteras y después el mapa base correspondiente. Una capa independiente solo necesita un código. Si usas un único dispositivo, guarda la imagen QR o importa un archivo .ovmap.

| GCJ-02 · ① Carreteras | GCJ-02 · ② Mapa base | 201 · Capa independiente |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="188" alt="801">](../dist/qr/google-road-overlay/801.png) | [<img src="../dist/qr/google-road-overlay/800.png" width="188" alt="800">](../dist/qr/google-road-overlay/800.png) | [<img src="../dist/qr/common/201.png" width="188" alt="201">](../dist/qr/common/201.png) |

## Descargas y suscripciones

Copia el enlace JSON para recibir actualizaciones automáticas. Para una importación puntual, descarga el paquete nativo. En QGIS, carga el XML como conexiones XYZ.

- [Todas las fuentes](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · `subscription.json`
- [Rutas en China](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-china.json) · `subscription-china.json`
- [Rutas internacionales](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-overseas.json) · `subscription-overseas.json`
- [Recomendados](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/recommended.ovmap) · `ovmap/recommended.ovmap`
- [Paquete completo](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/all-live.ovmap) · `ovmap/all-live.ovmap`

## Comparar imágenes

Elige dos mapas compatibles y arrastra el separador. Comprueba el sistema de coordenadas y los niveles de zoom. Combinar WGS84 con GCJ-02 puede desplazar las carreteras.

Busca escenas Sentinel-2 con poca nubosidad por ciudad. El porcentaje corresponde a la escena completa. En Esri, selecciona un punto para consultar la fecha de captura, que puede diferir de la de publicación. Las capas de respaldo de la NASA conservan su fecha al importarlas.

## ⚡ Conexión directa

Crea un Cloudflare Worker con el script enlazado. Conserva las rutas permitidas y la verificación de acceso. En Settings → Variables and Secrets, guarda un valor aleatorio en el secreto `ACCESS_KEY`. Vincula tu dominio, consulta `/health` y comprueba una tesela real.

Introduce el dominio y la clave en el generador privado de códigos QR. Para WGS84, escanea 831 y luego 830. Para GCJ-02, escanea 841 y luego 840. No compartas la clave ni los códigos personales.

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [Archivos de despliegue](../workers/google-tile-proxy/README.md) · [Generador QR](https://qingyan1012.github.io/ovital-map-sources/?lang=es#cf-worker)

## Calidad y privacidad

El panel de búsqueda muestra las últimas comprobaciones, los aciertos de caché y los cambios en la suscripción. Una fuente puede estar temporalmente fuera de servicio. Comprueba la cobertura antes de salir al campo. Los favoritos se guardan en este navegador salvo que los exportes. Respeta las condiciones de uso y redistribución de cada proveedor.

## Idioma

Usa el icono del globo en la barra superior. Se aplica primero el idioma del enlace, seguido de la preferencia guardada, el idioma del navegador y el chino simplificado.

[Lista completa](../README.md#sources) · [Historial de comprobaciones](../dist/performance.json) · [Informar de un problema](https://github.com/QingYan1012/ovital-map-sources/issues)
