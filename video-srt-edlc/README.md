# SRT EDLC – « Sur la route des territoires » (vidéo animée LinkedIn)

## Fichiers finaux
| Fichier | Format | Usage conseillé |
|---|---|---|
| `SRT-EDLC-sur-la-route-des-territoires-1x1.mp4` | 1080×1080 (carré), ~62 s, son | post LinkedIn standard |
| `SRT-EDLC-sur-la-route-des-territoires-4x5.mp4` | 1080×1350 (4:5), ~62 s, son | prend plus de place dans le fil mobile |

Aperçu dans le navigateur : `index.html` (ou `index.html?format=4x5`).

## Déroulé
1. **Accroche** (0–2 s) : « 40 étapes. 33 territoires. 1 défi. »
2. **Logo SRT + logo EDLC**, puis le personnage sort du logo et part marcher
3. **Le défi** : titre (Poppins) + texte rouge (Open Sans), le personnage traverse l'écran
4. **Carte** : 40 étapes dans l'ordre chronologique, rythme posé puis légèrement accéléré ; nouveaux départements en rouge, retours en orange (« 2e fois »… comptés par territoire) ; vols vers / depuis La Réunion
5. **Conclusion** : chiffres, message de prévention, appel à l'action (entrepreneursdelacite.org), logos

## Modifier
- Étapes : tableau `STEPS` dans `index.html`
- Rythme de la carte : variable `f` (section TIMELINE)
- Tout régénérer (vidéos + son) : `./build.sh` (node + playwright, python3 + numpy/scipy, ffmpeg)

## Son
Bande-son **synthétisée par `audio.py`** (aucun échantillon externe, donc libre de droits) : nappe + arpège + basse légère,
« pop » à chaque épingle, souffle pour les vols. Volume : environ −17 LUFS, crête −3 dBFS.

## Crédits
Fond de carte : [gregoiredavid/france-geojson](https://github.com/gregoiredavid/france-geojson) · Polices : Poppins, Open Sans (licence OFL) ·
Logos : `assets/logo-srt.png` + `assets/logo-srt-picto.png` (SRT), `assets/logo-edlc.png` (EDLC) · Personnage découpé du nouveau logo SRT, avec son liseré blanc (`assets/perso-*.png`). Palette : bleu #26408F, rouge EDLC #E53D34.
