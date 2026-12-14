# SRT EDLC – « Sur la route des territoires » (mini-vidéo animée)

- **Vidéo finale** : `SRT-EDLC-sur-la-route-des-territoires.mp4` (1080×1080, 30 i/s, ~71 s, sans son)
- **Aperçu dans le navigateur** : ouvrir `index.html` (bouton « Rejouer »)

## Déroulé
1. Logo (0–3,6 s)
2. Texte du défi 2026 (3,6–9,6 s)
3. Carte : le personnage du logo marche d'étape en étape (40 étapes, dans l'ordre chronologique) ; chaque nouveau département se colore en rouge, les retours ajoutent une épingle orange ; trajets en avion vers / depuis La Réunion ; compteurs « étapes » et « territoires »
4. Conclusion : « 40 étapes · 33 territoires », message de prévention, logo

Le personnage est découpé du logo (`assets/perso-haut.png`, `assets/perso-complet.png`) ; ses jambes sont redessinées pour l'animation de marche.

## Modifier
Dans `index.html`, tableau `STEPS` : ordre des étapes, lieu affiché, départements à colorer, coordonnées des épingles.
Puis régénérer : `node export.js 30 SRT-EDLC-sur-la-route-des-territoires.mp4` (Playwright + ffmpeg).

Fond de carte : [gregoiredavid/france-geojson](https://github.com/gregoiredavid/france-geojson) · Polices : Poppins (titres), Open Sans (textes) (OFL). Logos : `assets/logo.png` (SRT), `assets/logo-edlc.png` (EDLC).
