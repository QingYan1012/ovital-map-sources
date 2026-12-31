[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Español](README.es.md) · **Français**

# Abonnements aux cartes Ovital

Recherchez des images satellite, des routes et des cartes du relief par nom traduit ou original, pinyin ou MapID. Le changement de langue conserve les fichiers d’importation et les identifiants des couches.

**[🗺 Ouvrir le catalogue](https://qingyan1012.github.io/ovital-map-sources/?lang=fr)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## Prise en main

Ouvrez le catalogue sur un autre écran. Dans Ovital, scannez la couche routière, puis le fond de carte correspondant. Une couche autonome ne demande qu’un code. Sur un seul appareil, enregistrez l’image du code QR ou importez un fichier .ovmap.

## Couches routières selon le réseau

**Hors de Chine continentale** · Pour les cartes mondiales WGS84, privilégiez Google 346 ou 361. À défaut, utilisez Esri 350 ou CARTO 348. Choisissez Esri 349 pour les noms et limites, ou CARTO 347 pour les cartes sombres. Alternative de nuit · Esri Dark Gray Reference 480 (Z0–16).

**En Chine continentale** · Pour les cartes de Chine GCJ-02, utilisez Amap 331 ou Tencent 344. Pour les routes sans libellés, choisissez 342 ou 343.

Vérifiez la projection, la couverture et les niveaux de zoom indépendamment du réseau. Les numéros ci-dessus concernent l’abonnement complet. Les lots QR ont leurs propres numéros. Associez les codes d’une même ligne. [Recommandations et solutions de repli à jour](../README.md#network-overlays)

### Hors de Chine continentale · Google

| WGS84 · ① Couche routière | WGS84 · ② Fond de carte | 812 · Couche autonome |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/811.png" width="224" alt="811">](../dist/qr/google-road-overlay/811.png)<br>`811` | [<img src="../dist/qr/google-road-overlay/810.png" width="224" alt="810">](../dist/qr/google-road-overlay/810.png)<br>`810` | [<img src="../dist/qr/google-road-overlay/812.png" width="224" alt="812">](../dist/qr/google-road-overlay/812.png)<br>`812` |

### En Chine continentale · Amap

| GCJ-02 · ① Couche routière | GCJ-02 · ② Fond de carte | 201 · Couche autonome |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="224" alt="801">](../dist/qr/google-road-overlay/801.png)<br>`801` | [<img src="../dist/qr/google-road-overlay/800.png" width="224" alt="800">](../dist/qr/google-road-overlay/800.png)<br>`800` | [<img src="../dist/qr/common/201.png" width="224" alt="201">](../dist/qr/common/201.png)<br>`201` |

### Esri / Bing · WGS84

Scannez 803 une fois, puis 802 pour Esri ou 804 pour Bing. Les deux fonds utilisent les mêmes libellés en WGS84.

| ① Noms de lieux partagés | ② Esri | ② Bing |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/803.png" width="224" alt="803">](../dist/qr/google-road-overlay/803.png)<br>`803` | [<img src="../dist/qr/google-road-overlay/802.png" width="224" alt="802">](../dist/qr/google-road-overlay/802.png)<br>`802` | [<img src="../dist/qr/google-road-overlay/804.png" width="224" alt="804">](../dist/qr/google-road-overlay/804.png)<br>`804` |

### Google + Amap · GCJ-02

Pour superposer les routes Amap aux images Google en Chine, scannez 821 puis 820. Pour la carte hybride autonome, scannez uniquement 822. Évitez de combiner 821 et 810.

| GCJ-02 · ① Couche routière | GCJ-02 · ② Fond de carte | 822 · Couche autonome |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/821.png" width="224" alt="821">](../dist/qr/google-road-overlay/821.png)<br>`821` | [<img src="../dist/qr/google-road-overlay/820.png" width="224" alt="820">](../dist/qr/google-road-overlay/820.png)<br>`820` | [<img src="../dist/qr/google-road-overlay/822.png" width="224" alt="822">](../dist/qr/google-road-overlay/822.png)<br>`822` |

## Téléchargements et abonnements

Copiez le lien JSON pour les mises à jour automatiques. Pour un import ponctuel, téléchargez le lot de cartes. Dans QGIS, chargez le fichier XML en tant que connexions XYZ.

- [Toutes les sources](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · `subscription.json`
- [Accès en Chine](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-china.json) · `subscription-china.json`
- [Accès international](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription-overseas.json) · `subscription-overseas.json`
- [Sélection](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/recommended.ovmap) · `ovmap/recommended.ovmap`
- [Lot complet](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/ovmap/all-live.ovmap) · `ovmap/all-live.ovmap`

## Comparer les images

Choisissez deux cartes compatibles et déplacez le séparateur. Vérifiez le système de coordonnées et les niveaux de zoom. L’association de WGS84 et de GCJ-02 peut décaler les routes.

Recherchez par ville les scènes Sentinel-2 peu nuageuses. La couverture nuageuse concerne toute la scène. Dans Esri, sélectionnez un point pour consulter la date de prise de vue, qui peut différer de la date de publication. Les couches de secours de la NASA conservent leur date après importation.

### Esri Wayback

Comparez deux éditions Esri Wayback au même endroit et au même niveau de zoom. La date de publication correspond à la mosaïque. Consultez les métadonnées du point choisi pour connaître la date de prise de vue. Le réseau actuel peut inclure des routes construites depuis.

## Mapbox

[Obtenir un jeton public](https://console.mapbox.com/account/access-tokens/) · [Ouvrir les outils Mapbox](https://qingyan1012.github.io/ovital-map-sources/?lang=fr#mapbox)

Choisissez les images satellite 958 et saisissez un jeton public dédié commençant par `pk.`. Testez une tuile avant de comparer les cartes. Importez 958 par QR ou la version 512 pixels (959) par fichier `.ovmap`. Les requêtes peuvent être facturées. Ne partagez ni fichier ni code QR contenant votre jeton.

## ⚡ Connexion directe

Créez un Cloudflare Worker à partir du script indiqué. Conservez les chemins autorisés et le contrôle d’accès. Dans Settings → Variables and Secrets, attribuez une valeur aléatoire au secret `ACCESS_KEY`. Associez votre domaine, vérifiez `/health`, puis affichez une vraie tuile.

Saisissez le domaine et la clé dans le générateur privé de codes QR. Pour WGS84, scannez 831 puis 830. Pour GCJ-02, scannez 841 puis 840. Gardez la clé et ces codes confidentiels.

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [Fichiers de déploiement](../workers/google-tile-proxy/README.md) · [Générateur de codes QR](https://qingyan1012.github.io/ovital-map-sources/?lang=fr#cf-worker)

## Qualité et confidentialité

Les statistiques indiquent les derniers contrôles, les accès au cache et les modifications de l’abonnement. Une carte peut être temporairement indisponible. Vérifiez la couverture avant de partir sur le terrain. Les favoris restent dans ce navigateur sauf si vous les exportez. Respectez les conditions d’utilisation et de redistribution de chaque fournisseur.

### Lire les résultats

La disponibilité correspond à la proportion de tests réussis. Comparez aussi le nombre de tests. La latence dépend du lieu de mesure. Vérifiez la zone visée sur votre propre réseau.

## Dépannage

- Routes décalées ? Vérifiez les systèmes de coordonnées et les identifiants du groupe QR. Si les noms apparaissent en double, désactivez la couche de libellés ajoutée à la carte hybride.
- Tuiles vides ? Réduisez le zoom et essayez une ville voisine. En cas d’erreur Mapbox 401 ou 403, vérifiez les droits du jeton et les restrictions d’URL. En cas d’erreur 429, suspendez les requêtes et consultez votre consommation.

## Langue

Utilisez le globe dans la barre supérieure. Le site privilégie la langue du lien, puis votre choix enregistré, la langue du navigateur et enfin le chinois simplifié.

[Catalogue complet](../README.md#sources) · [Historique des contrôles](../dist/performance.json) · [Signaler un problème](https://github.com/QingYan1012/ovital-map-sources/issues)
