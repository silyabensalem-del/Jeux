# SRT EDLC – « Sur la route des territoires » (vidéo animée LinkedIn)

## Fichiers finaux
| Fichier | Format | Usage conseillé |
|---|---|---|
| `SRT-EDLC-sur-la-route-des-territoires-1x1.mp4` | 1080×1080 (carré), ~65 s, son | post LinkedIn standard |
| `SRT-EDLC-sur-la-route-des-territoires-4x5.mp4` | 1080×1350 (4:5), ~65 s, son | prend plus de place dans le fil mobile |

Aperçu dans le navigateur : `index.html` (ou `index.html?format=4x5`).

## Déroulé
1. **Accroche** (0–2 s) : « 42 interventions. 32 territoires. 1 projet. »
2. **Logo SRT + logo EDLC**, puis le personnage sort du logo et part marcher
3. **Le projet** : titre (Poppins) + texte rouge (Open Sans), le personnage traverse l'écran
4. **Carte** : 42 interventions dans l'ordre chronologique (compteur de lieux différents : Étang-Salé compte comme La Réunion), rythme posé puis légèrement accéléré ; nouveaux départements en rouge, retours signalés par une épingle bleue (« 2e fois »… comptés par territoire) ; vols vers / depuis La Réunion
5. **Conclusion** : fond bleu (transition en cercle) avec les chiffres dans des ronds (comme les compteurs de la carte) et « La prévention des risques, c’est avant tout un sujet de terrain. », puis écran blanc « La prochaine étape est peut-être chez vous ! » avec le logo SRT seul, en grand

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
