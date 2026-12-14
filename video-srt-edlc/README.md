# SRT EDLC – « Sur la route des territoires » (mini-vidéo animée)

- **Vidéo finale** : `SRT-EDLC-sur-la-route-des-territoires.mp4` (1080×1080, 30 i/s, ~42 s, sans son)
- **Aperçu dans le navigateur** : ouvrir `index.html` (bouton « Rejouer »)

## Déroulé
1. Logo (0–3,6 s)
2. Texte du défi 2026 (3,6–9,6 s)
3. Carte : les 31 territoires se colorent un par un, avec épingles, tracé de la route, compteur, et un avion vers La Réunion
4. Conclusion : « 20+ événements · ~30 territoires », message de prévention, logo

## Modifier
Dans `index.html`, tableau `STEPS` : ordre des étapes, noms, épingles, étapes mises en avant (`key: true`).
Puis régénérer : `node export.js 30 SRT-EDLC-sur-la-route-des-territoires.mp4` (Playwright + ffmpeg).

Fond de carte : [gregoiredavid/france-geojson](https://github.com/gregoiredavid/france-geojson) · Polices : Anton, Montserrat (OFL).
