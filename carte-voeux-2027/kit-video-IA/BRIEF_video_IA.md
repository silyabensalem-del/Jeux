# Brief : animer l'équipe EDLC avec un outil vidéo IA

Objectif : obtenir des personnages qui bougent de façon vraiment fluide (bras levés, rires, petits sauts), comme sur la carte de l'an dernier, puis l'insérer dans la carte de vœux 2027 aux couleurs de la charte.

## 1. Fichiers du kit

| Fichier | À quoi il sert |
|---|---|
| `image_de_depart_IA_1080x1080.png` | Image à donner à l'outil IA : l'équipe de la charte, le ciel bleu de la charte, la guirlande lumineuse, **sans texte** |
| `clip_intro.mp4` | Début de la carte : le pictogramme se dessine et part en fusée |
| `clip_fin_logo.mp4` | Fin de la carte : logo EDLC rouge + « La force du collectif » |
| `texte_2027_transparent.png` | « MEILLEURS VŒUX 2027 » + la phrase, sur fond transparent, à poser par-dessus la vidéo IA |

## 2. Outil à utiliser

Un outil **« image vers vidéo »** (image-to-video). Les plus connus sont Runway, Kling et Luma Dream Machine. Le principe est le même partout : on charge une image de départ, on écrit ce qui doit se passer, l'outil génère une courte vidéo.

Réglages conseillés :
- format **carré 1:1** ;
- durée **5 à 10 secondes** ;
- l'image de départ = `image_de_depart_IA_1080x1080.png`.

## 3. Texte à copier dans l'outil (le « prompt »)

Ces outils comprennent mieux l'anglais. Copier tel quel :

> Flat 2D cartoon animation, same illustration style as the start image, no style change. A diverse team of six friends stands together at a New Year's Eve party under a glowing string of colorful lights. They celebrate: they smile and laugh, raise their arms in the air, cheer, sway gently and do small happy jumps. Colorful confetti falls slowly and colorful fireworks burst in the dark blue sky above them. Smooth, fluid, joyful character animation. Static camera. Keep the characters' colors, shapes and outfits exactly as in the start image. No text.

Si l'outil propose un champ **« negative prompt »** (ce qu'il faut éviter) :

> text, letters, logo, distorted faces, extra limbs, extra fingers, morphing, style change, 3D, realistic, camera movement, blur

Traduction pour info : animation cartoon 2D à plat, même style que l'image ; l'équipe fête le Nouvel An sous une guirlande lumineuse, rit, lève les bras, se balance, fait de petits sauts ; confettis et feux d'artifice colorés dans le ciel bleu ; animation fluide, caméra fixe, aucun texte.

**Conseils :**
- Générer **3 ou 4 versions** et garder la meilleure : les résultats varient à chaque essai.
- Vérifier les visages et les mains image par image : les IA déforment parfois les doigts.
- Ne jamais demander à l'IA d'écrire « 2027 » ou le nom EDLC : elle déforme souvent les lettres. Le texte s'ajoute après (étape 4).

## 4. Montage (Canva, CapCut ou équivalent)

1. `clip_intro.mp4`
2. la vidéo IA, avec `texte_2027_transparent.png` posé par-dessus en haut de l'image (le haut de l'image de départ est volontairement vide pour ça)
3. `clip_fin_logo.mp4`

Exporter en **MP4 1080 × 1080** pour LinkedIn et les réseaux sociaux. Pour un e-mail, exporter aussi en **GIF** (600 px de large maximum pour limiter le poids).

## 5. Points de vigilance avant diffusion

- Les personnages restent ceux de la charte : vérifier que l'IA n'a pas changé leurs couleurs ou leurs vêtements.
- Couleurs de la charte : #EF3F34, #F89410, #FFCB1F, #26408F, #36B995, #F597B8.
- Relire le texte : « Que 2027 soit une année riche en projets, en réussites et en belles collaborations. »
- Vérifier les conditions d'utilisation de l'outil IA choisi pour un usage commercial ou associatif.
