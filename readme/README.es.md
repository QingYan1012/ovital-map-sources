[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · **Español** · [Français](README.fr.md)

# Suscripciones de mapas de Ovital

Busca imágenes satelitales, carreteras y relieve por nombre traducido u original, pinyin o MapID. Cambiar el idioma conserva los archivos de importación y los identificadores de las capas.

**[🗺 Abrir el catálogo](https://qingyan1012.github.io/ovital-map-sources/?lang=es)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## Primeros pasos

Abre el catálogo en otra pantalla. En Ovital, escanea primero la capa de carreteras y después el mapa base correspondiente. Una capa independiente solo necesita un código. Si usas un único dispositivo, guarda la imagen QR o importa un archivo .ovmap.

## Capas de carreteras según la red

**Fuera de China continental** · Para mapas mundiales WGS84, prueba Google 346 o 361. Si no están disponibles, usa Esri 350 o CARTO 348. Elige Esri 349 para topónimos y límites, o CARTO 347 para mapas oscuros. Alternativa nocturna · Esri Dark Gray Reference 480 (Z0–16).

**En China continental** · Para mapas de China GCJ-02, usa Amap 331 o Tencent 344. Para carreteras sin etiquetas, elige 342 o 343.

Comprueba la proyección, la cobertura y el zoom independientemente de la red. Los números anteriores son de la suscripción completa. Los paquetes QR tienen sus propios números. Combina códigos de la misma fila. [Recomendaciones actuales y alternativas](../README.md#network-overlays)

### Fuera de China continental · Google

| WGS84 · ① Carreteras | WGS84 · ② Mapa base | 812 · Capa independiente |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/811.png" width="224" alt="811">](../dist/qr/google-road-overlay/811.png)<br>`811` | [<img src="../dist/qr/google-road-overlay/810.png" width="224" alt="810">](../dist/qr/google-road-overlay/810.png)<br>`810` | [<img src="../dist/qr/google-road-overlay/812.png" width="224" alt="812">](../dist/qr/google-road-overlay/812.png)<br>`812` |

### En China continental · Amap

| GCJ-02 · ① Carreteras | GCJ-02 · ② Mapa base | 201 · Capa independiente |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="224" alt="801">](../dist/qr/google-road-overlay/801.png)<br>`801` | [<img src="../dist/qr/google-road-overlay/800.png" width="224" alt="800">](../dist/qr/google-road-overlay/800.png)<br>`800` | [<img src="../dist/qr/common/201.png" width="224" alt="201">](../dist/qr/common/201.png)<br>`201` |

### Esri / Bing · WGS84

Escanea 803 una sola vez y luego 802 para Esri o 804 para Bing. Ambos mapas base comparten las mismas etiquetas WGS84.

| ① Topónimos compartidos | ② Esri | ② Bing |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/803.png" width="224" alt="803">](../dist/qr/google-road-overlay/803.png)<br>`803` | [<img src="../dist/qr/google-road-overlay/802.png" width="224" alt="802">](../dist/qr/google-road-overlay/802.png)<br>`802` | [<img src="../dist/qr/google-road-overlay/804.png" width="224" alt="804">](../dist/qr/google-road-overlay/804.png)<br>`804` |

### Google + Amap · GCJ-02

Para superponer las carreteras de Amap a las imágenes de Google en China, escanea 821 y después 820. Si prefieres un mapa híbrido independiente, escanea solo 822. No combines 821 con 810.

| GCJ-02 · ① Carreteras | GCJ-02 · ② Mapa base | 822 · Capa independiente |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/821.png" width="224" alt="821">](../dist/qr/google-road-overlay/821.png)<br>`821` | [<img src="../dist/qr/google-road-overlay/820.png" width="224" alt="820">](../dist/qr/google-road-overlay/820.png)<br>`820` | [<img src="../dist/qr/google-road-overlay/822.png" width="224" alt="822">](../dist/qr/google-road-overlay/822.png)<br>`822` |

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

### Esri Wayback

Compara dos ediciones de Esri Wayback en el mismo lugar y con el mismo zoom. La fecha de publicación corresponde al mosaico. Consulta los metadatos del punto elegido para conocer la fecha de captura. La red actual puede incluir carreteras construidas después de la toma.

## Mapbox

[Obtener un token público](https://console.mapbox.com/account/access-tokens/) · [Abrir las herramientas de Mapbox](https://qingyan1012.github.io/ovital-map-sources/?lang=es#mapbox)

Elige las imágenes por satélite 958 e introduce un token público exclusivo para este uso que empiece por `pk.`. Prueba una tesela antes de comparar los mapas. Importa 958 mediante QR o la versión de 512 píxeles (959) mediante un archivo `.ovmap`. Las solicitudes pueden generar cargos. No compartas archivos ni códigos QR que contengan el token.

## ⚡ Conexión directa

Crea un Cloudflare Worker con el script enlazado. Conserva las rutas permitidas y la verificación de acceso. En Settings → Variables and Secrets, guarda un valor aleatorio en el secreto `ACCESS_KEY`. Vincula tu dominio, consulta `/health` y comprueba una tesela real.

Introduce el dominio y la clave en el generador privado de códigos QR. Para WGS84, escanea 831 y luego 830. Para GCJ-02, escanea 841 y luego 840. No compartas la clave ni los códigos personales.

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [Archivos de despliegue](../workers/google-tile-proxy/README.md) · [Generador QR](https://qingyan1012.github.io/ovital-map-sources/?lang=es#cf-worker)

## Calidad y privacidad

El panel de búsqueda muestra las últimas comprobaciones, los aciertos de caché y los cambios en la suscripción. Una fuente puede estar temporalmente fuera de servicio. Comprueba la cobertura antes de salir al campo. Los favoritos se guardan en este navegador salvo que los exportes. Respeta las condiciones de uso y redistribución de cada proveedor.

### Interpretar las pruebas

La disponibilidad es el porcentaje de pruebas satisfactorias. Compara también el número de pruebas. La latencia depende del lugar de medición. Comprueba la zona de interés desde tu propia red.

## Solución de problemas

- ¿Carreteras desplazadas? Comprueba los sistemas de coordenadas y los identificadores del grupo QR. Si se duplican los nombres, desactiva la capa de etiquetas añadida al mapa híbrido.
- ¿Teselas vacías? Reduce el zoom y prueba una ciudad cercana. Si Mapbox devuelve 401 o 403, revisa los permisos del token y las restricciones de URL. Si devuelve 429, pausa las solicitudes y revisa el consumo.

## Idioma

Usa el icono del globo en la barra superior. Se aplica primero el idioma del enlace, seguido de la preferencia guardada, el idioma del navegador y el chino simplificado.

[Lista completa](../README.md#sources) · [Historial de comprobaciones](../dist/performance.json) · [Informar de un problema](https://github.com/QingYan1012/ovital-map-sources/issues)
