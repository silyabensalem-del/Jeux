# SRT EDLC – « Sur la route des territoires » (vidéo animée LinkedIn)

## Fichiers finaux
| Fichier | Format | Usage conseillé |
|---|---|---|
| `SRT-EDLC-sur-la-route-des-territoires-1x1.mp4` | 1080×1080 (carré), ~66 s, son | post LinkedIn standard |
| `SRT-EDLC-sur-la-route-des-territoires-4x5.mp4` | 1080×1350 (4:5), ~66 s, son | prend plus de place dans le fil mobile |

Aperçu dans le navigateur : `index.html` (ou `index.html?format=4x5`).

## Déroulé
1. **Accroche** sur fond rouge plein (0–2 s), transition en cercle vers le logo ; accroche : « 42 interventions. 32 territoires. 1 défi. »
2. **Logo SRT + logo EDLC**, puis le personnage sort du logo et part marcher
3. **Le défi** : titre (Poppins) + texte rouge (Open Sans), le personnage traverse l'écran
4. **Carte** : 42 interventions dans l'ordre chronologique (compteur de lieux différents : Étang-Salé compte comme La Réunion), rythme posé puis légèrement accéléré ; nouveaux départements en rouge, retours en orange (« 2e fois »… comptés par territoire) ; vols vers / depuis La Réunion
5. **Conclusion** en deux écrans (style des vidéos EDLC, transitions en cercle) : fond bleu avec les chiffres en cartes et « La prévention des risques, c’est avant tout un sujet de terrain. », puis fond blanc « La prochaine étape est peut-être chez vous ? », le personnage arrive en marchant, logos

## Modifier
- Étapes : tableau `STEPS` dans `index.html`
- Rythme de la carte : variable `f` (section TIMELINE)
- Tout régénérer (vidéos + son) : `./build.sh` (node + playwright, python3 + numpy/scipy, ffmpeg)

## Son
Bande-son **synthétisée par `audio.py`** (aucun échantillon externe, donc libre de droits) : nappe + arpège + basse légère,
« pop » à chaque épingle, souffle pour les vols. Volume : environ −17 LUFS, crête −3 dBFS.

## Crédits
Fond de carte : [gregoiredavid/france-geojson](https://github.com/gregoiredavid/france-geojson) · Polices : Poppins, Open Sans (licence OFL) ·
Logos : `assets/logo-srt.png` (SRT, sac à dos recoloré en rouge ; `logo-srt-picto.png` pour le bandeau de la carte), `assets/logo-edlc.png` (EDLC) · Personnage découpé du logo SRT (`assets/perso-*.png`).

Palette alignée sur le logo : bleu `#26408F` et rouge `#E53D34` en couleurs principales ; orange, vert et jaune du logo en accents.
