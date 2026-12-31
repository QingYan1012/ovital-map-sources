[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Русский](README.ru.md) · [Español](README.es.md) · **Français**

# Abonnements aux cartes Ovital

Recherchez des images satellite, des routes et des cartes du relief par nom traduit ou original, pinyin ou MapID. Le changement de langue conserve les fichiers d’importation et les identifiants des couches.

**[🗺 Ouvrir le catalogue](https://qingyan1012.github.io/ovital-map-sources/?lang=fr)** · [JSON](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/subscription.json) · [QGIS XYZ](https://raw.githubusercontent.com/QingYan1012/ovital-map-sources/main/dist/qgis-xyz-tiles.xml)

## Prise en main

Ouvrez le catalogue sur un autre écran. Dans Ovital, scannez la couche routière, puis le fond de carte correspondant. Une couche autonome ne demande qu’un code. Sur un seul appareil, enregistrez l’image du code QR ou importez un fichier .ovmap.

| GCJ-02 · ① Couche routière | GCJ-02 · ② Fond de carte | 201 · Couche autonome |
|:---:|:---:|:---:|
| [<img src="../dist/qr/google-road-overlay/801.png" width="188" alt="801">](../dist/qr/google-road-overlay/801.png) | [<img src="../dist/qr/google-road-overlay/800.png" width="188" alt="800">](../dist/qr/google-road-overlay/800.png) | [<img src="../dist/qr/common/201.png" width="188" alt="201">](../dist/qr/common/201.png) |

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

## ⚡ Connexion directe

Créez un Cloudflare Worker à partir du script indiqué. Conservez les chemins autorisés et le contrôle d’accès. Dans Settings → Variables and Secrets, attribuez une valeur aléatoire au secret `ACCESS_KEY`. Associez votre domaine, vérifiez `/health`, puis affichez une vraie tuile.

Saisissez le domaine et la clé dans le générateur privé de codes QR. Pour WGS84, scannez 831 puis 830. Pour GCJ-02, scannez 841 puis 840. Gardez la clé et ces codes confidentiels.

[Cloudflare Workers](https://dash.cloudflare.com/) · [worker.js](../workers/google-tile-proxy/worker.js) · [Fichiers de déploiement](../workers/google-tile-proxy/README.md) · [Générateur de codes QR](https://qingyan1012.github.io/ovital-map-sources/?lang=fr#cf-worker)

## Qualité et confidentialité

Les statistiques indiquent les derniers contrôles, les accès au cache et les modifications de l’abonnement. Une carte peut être temporairement indisponible. Vérifiez la couverture avant de partir sur le terrain. Les favoris restent dans ce navigateur sauf si vous les exportez. Respectez les conditions d’utilisation et de redistribution de chaque fournisseur.

## Langue

Utilisez le globe dans la barre supérieure. Le site privilégie la langue du lien, puis votre choix enregistré, la langue du navigateur et enfin le chinois simplifié.

[Catalogue complet](../README.md#sources) · [Historique des contrôles](../dist/performance.json) · [Signaler un problème](https://github.com/QingYan1012/ovital-map-sources/issues)
