"""Génère logo-sur-la-route-2027.svg (charte EDLC). Lancer : python3 build_logo.py"""
import math
BLEU, VERT, JAUNE, ROUGE, ORANGE, ROSE = "#26408F", "#36B995", "#FFCB1F", "#EF3F34", "#F89410", "#F597B8"
ENCRE, PEAU = "#1B2456", "#F6C4A3"

k = 38; c = math.cos(math.radians(46.5))
P = lambda lo, la: ((lo + 5.1) * c * k + 12, (51.3 - la) * k + 8)
fmt = lambda L: " ".join(f"{x:.1f},{y:.1f}" for x, y in (P(*p) for p in L))
path = lambda L: "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in (P(*p) for p in L)) + " Z"

FR = [(2.37,51.05),(2.9,50.7),(3.6,50.5),(4.2,50.0),(4.8,50.15),(5.0,49.8),(5.8,49.55),(6.4,49.45),(7.0,49.15),(8.2,48.97),(7.8,48.5),(7.55,47.6),(6.9,47.35),(6.1,46.6),(6.1,46.15),(6.8,46.4),(7.0,45.9),(6.8,45.7),(7.1,45.2),(6.6,44.9),(7.0,44.2),(7.5,43.8),(7.0,43.55),(6.4,43.15),(5.9,43.1),(5.3,43.3),(4.8,43.4),(4.2,43.5),(3.5,43.3),(3.05,42.9),(3.15,42.45),(2.5,42.4),(1.7,42.5),(0.7,42.8),(-0.3,42.8),(-1.0,43.0),(-1.75,43.35),(-1.45,43.6),(-1.25,44.4),(-1.15,45.4),(-1.1,45.8),(-1.2,46.2),(-2.0,46.8),(-2.5,47.25),(-3.0,47.5),(-4.2,47.8),(-4.7,48.0),(-4.75,48.4),(-4.3,48.65),(-3.5,48.8),(-2.6,48.55),(-1.9,48.7),(-1.4,48.65),(-1.6,49.2),(-1.9,49.7),(-1.25,49.7),(-1.1,49.35),(-0.2,49.3),(0.2,49.45),(0.1,49.7),(1.1,49.95),(1.6,50.2),(1.6,50.9)]
CORSE = [(a-1.4, b+0.6) for a, b in [(9.4,43.0),(9.55,42.6),(9.35,41.7),(9.2,41.35),(8.8,41.6),(8.6,41.9),(8.6,42.4),(9.3,42.7)]]
ZONES = [(BLEU,[(-6,52),(1.4,52),(1.4,49.0),(2.9,47.6),(0.9,46.4),(-6,46.4)]),
         (VERT,[(1.4,52),(10,52),(10,47.6),(5.0,48.0),(2.9,47.6),(1.4,49.0)]),
         (JAUNE,[(2.9,47.6),(5.0,48.0),(10,47.6),(10,44.2),(4.4,44.4),(2.4,45.9)]),
         (ORANGE,[(1.2,44.6),(4.4,44.4),(10,44.2),(10,40),(0.0,40),(-0.3,42.8),(0.8,43.4)]),
         (ROSE,[(-6,46.4),(0.9,46.4),(2.9,47.6),(2.4,45.9),(4.4,44.4),(1.2,44.6),(0.8,43.4),(-0.3,42.8),(0,40),(-6,40)])]
VILLES = [(-1.68,48.11),(2.35,48.85),(7.75,48.58),(4.83,45.76),(5.37,43.3),(1.44,43.6),(-0.58,44.84)]

def courbe(p):
    d = f"M{p[0][0]:.1f} {p[0][1]:.1f}"
    for i in range(len(p)-1):
        a, b, e, f = p[max(i-1,0)], p[i], p[i+1], p[min(i+2,len(p)-1)]
        d += f" C{b[0]+(e[0]-a[0])/6:.1f} {b[1]+(e[1]-a[1])/6:.1f} {e[0]-(f[0]-b[0])/6:.1f} {e[1]-(f[1]-b[1])/6:.1f} {e[0]:.1f} {e[1]:.1f}"
    return d

pv = [P(*v) for v in VILLES]
pins = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8.5" fill="#fff"/><circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{BLEU if i%2 else ROUGE}"/>' for i,(x,y) in enumerate(pv))

carte = f'''
  <g transform="translate(212,52) scale(1.3)">
    <defs><path id="fr" d="{path(FR)}"/><clipPath id="clipFr"><use href="#fr"/></clipPath></defs>
    <use href="#fr" transform="translate(5,7)" fill="{BLEU}" opacity=".07"/>
    <g clip-path="url(#clipFr)">
      {"".join(f'<polygon fill="{col}" points="{fmt(z)}"/>' for col,z in ZONES)}
      <g fill="none" stroke="#fff" stroke-width="3.5" stroke-linejoin="round">{"".join(f'<polygon points="{fmt(z)}"/>' for _,z in ZONES)}</g>
    </g>
    <path d="{path(CORSE)}" fill="{ORANGE}"/>
    <path d="{courbe(pv)}" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-dasharray="1 8"/>
    {pins}
  </g>'''

# Encart La Réunion (comme dans la vidéo SRT)
reunion = f'''
  <g transform="translate(140,410) scale(.8)">
    <rect width="118" height="96" rx="14" fill="#F3F5FA" stroke="#D9DEEC" stroke-width="2"/>
    <text x="12" y="22" class="t" font-size="12.5" font-weight="700" fill="{ENCRE}">La Réunion</text>
    <path d="M38 44 C52 32 80 34 92 46 C102 58 100 74 88 82 C72 90 46 88 34 78 C24 68 26 54 38 44 Z" fill="{ROUGE}"/>
    <circle cx="62" cy="60" r="8.5" fill="#fff"/><circle cx="62" cy="60" r="5" fill="{BLEU}"/>
  </g>'''

# Marcheur : le personnage du logo d'origine, détouré et recoloré aux couleurs EDLC (marcheur.png)
import base64, os
_png = base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "marcheur.png"), "rb").read()).decode()
MW, MH = 493, 647           # taille de marcheur.png
H_PERSO = 372               # hauteur affichée
perso = f'<image x="258" y="162" width="{MW*H_PERSO/MH:.1f}" height="{H_PERSO}" href="data:image/png;base64,{_png}"/>'

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 820" width="800" height="820">
  <!-- Charte EDLC : {BLEU} {VERT} {JAUNE} {ROUGE} {ORANGE} {ROSE} · titres Poppins, textes Open Sans -->
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;700;800&amp;display=swap');
    .t{{font-family:Poppins,'Open Sans',Arial,sans-serif}}
  </style>
  <rect width="800" height="820" fill="#fff"/>
  {carte}
  {reunion}
  {perso}
  <text class="t" x="400" y="660" text-anchor="middle" font-size="50" font-weight="600" fill="{BLEU}">Sur la route</text>
  <text class="t" x="400" y="738" text-anchor="middle" font-size="76" font-weight="800" fill="{BLEU}" letter-spacing="-1.5">des territoires</text>
  <rect x="300" y="760" width="200" height="36" rx="18" fill="{ROUGE}"/>
  <text class="t" x="400" y="785" text-anchor="middle" font-size="17" font-weight="700" fill="#fff" letter-spacing="3">ÉDITION 2027</text>
</svg>'''
open(__file__.replace("build_logo.py", "logo-sur-la-route-2027.svg"), "w").write(svg)
open(__file__.replace("build_logo.py", "logo-sur-la-route-2027-sans-reunion.svg"), "w").write(svg.replace(reunion, ""))
