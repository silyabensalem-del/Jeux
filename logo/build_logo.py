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
  <g transform="translate(540,512) scale(.8)">
    <rect width="118" height="96" rx="14" fill="#F3F5FA" stroke="#D9DEEC" stroke-width="2"/>
    <text x="12" y="22" class="t" font-size="12.5" font-weight="700" fill="{ENCRE}">La Réunion</text>
    <path d="M38 44 C52 32 80 34 92 46 C102 58 100 74 88 82 C72 90 46 88 34 78 C24 68 26 54 38 44 Z" fill="{ROUGE}"/>
    <circle cx="62" cy="60" r="8.5" fill="#fff"/><circle cx="62" cy="60" r="5" fill="{BLEU}"/>
  </g>'''

# Marcheur : reprise du personnage du logo d'origine, redessiné en aplats (charte EDLC)
NAVY, NAVY2, BLANC = "#1E2C6E", "#17225A", "#FFFFFF"
L = f'stroke="{NAVY2}" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"'
W = 'stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round" opacity=".35"'
corps = f"""
    <!-- tapis de sol roulé -->
    <rect x="-64" y="26" width="66" height="40" rx="20" fill="#D9322A"/>
    <circle cx="-44" cy="46" r="17" fill="{ROUGE}"/>
    <path d="M-44 46 m0 -3 a3 3 0 1 1 -3 3 a6 6 0 1 1 6 6 a10 10 0 1 1 -10 -10" stroke="#B8261F" stroke-width="2.4" fill="none" stroke-linecap="round"/>
    <!-- sac à dos -->
    <rect x="-66" y="58" width="70" height="122" rx="24" fill="{ROUGE}"/>
    <rect x="-74" y="112" width="44" height="62" rx="16" fill="{ORANGE}"/>
    <path d="M-74 134 H-30" stroke="#D97E0A" stroke-width="2.4"/>
    <path d="M-60 70 C-58 90 -58 104 -56 112" stroke="#D9322A" stroke-width="2.4" fill="none" stroke-linecap="round"/>
    <!-- jambe arrière -->
    <path d="M-4 170 L36 172 L-20 282 L-52 270 Z" fill="{NAVY2}"/>
    <path d="M-74 266 C-80 276 -74 290 -58 292 L-24 292 C-20 284 -28 278 -40 276 L-48 268 Z" fill="#111A47"/>
    <!-- jambe avant -->
    <path d="M18 170 L66 170 L120 274 L90 288 Z" fill="{NAVY}"/>
    <path d="M86 284 C84 296 92 302 106 302 L140 302 C142 292 136 284 124 280 L116 272 Z" fill="#111A47"/>
    <path d="M40 186 L84 262" {W}/>
    <!-- buste -->
    <path d="M-8 72 C2 60 50 58 64 70 C72 98 74 140 70 174 L-6 176 C-16 140 -18 100 -8 72 Z" fill="{NAVY}"/>
    <path d="M-6 174 H70" stroke="#2A3C88" stroke-width="2.4"/>
    <!-- bras arrière (vers l'avant, main ouverte) -->
    <path d="M52 72 C70 80 92 116 108 146 L92 156 C80 132 62 108 48 96 Z" fill="{NAVY}"/>
    <path d="M70 102 C78 112 84 122 90 132" {W}/>
    <path d="M94 150 C92 162 98 174 110 176 C122 178 128 168 126 158 C124 150 116 144 108 144 Z" fill="{BLANC}" {L.replace('fill="none" ','')}/>
    <path d="M110 166 L112 178 M117 164 L120 175 M104 166 L104 176" {L}/>
    <!-- bretelles -->
    <path d="M6 64 C22 86 22 130 10 170" stroke="{ROUGE}" stroke-width="11" fill="none" stroke-linecap="round"/>
    <path d="M-4 68 C-14 100 -14 130 -8 160" stroke="#D9322A" stroke-width="9" fill="none" stroke-linecap="round"/>
    <!-- emblème EDLC -->
    <g transform="translate(52,128) scale(.6)" fill="none" stroke="#fff" stroke-width="7.5">
      <circle cx="0" cy="-27" r="8" fill="#fff" stroke="none"/>
      <path d="M-15 -20 A15 15 0 0 0 15 -20"/><path d="M-15 22 A15 15 0 0 1 15 22"/>
    </g>
    <!-- bras avant replié, main sur la bretelle -->
    <path d="M-6 80 C-22 96 -20 118 -4 124 L22 122 L22 106 L4 106 C2 98 4 90 2 84 Z" fill="{NAVY}"/>
    <path d="M-12 100 C-10 110 -6 116 0 118" {W}/>
    <rect x="12" y="98" width="24" height="26" rx="9" fill="{BLANC}" {L.replace('fill="none" ','')}/>
    <path d="M36 106 H26 M36 113 H26 M34 120 H26" {L}/>
    <!-- cou + tête -->
    <path d="M18 52 L20 66 L40 66 L38 52 Z" fill="{BLANC}" {L.replace('fill="none" ','')}/>
    <path d="M14 66 C22 74 40 74 48 66" stroke="#2A3C88" stroke-width="5" fill="none" stroke-linecap="round"/>
    <ellipse cx="34" cy="34" rx="24" ry="26" fill="{BLANC}" {L.replace('fill="none" ','')}/>
    <path d="M6 38 C-4 22 4 4 18 2 C20 -10 36 -14 46 -6 C58 -10 70 2 64 14 C70 20 66 28 60 26 C56 16 48 14 42 18 C36 12 28 14 26 22 C20 24 18 32 18 40 C16 48 12 50 8 48 Z" fill="{NAVY2}"/>
    <ellipse cx="16" cy="40" rx="5.5" ry="7" fill="{BLANC}" {L.replace('fill="none" ','')}/>
    <circle cx="38" cy="32" r="2.6" fill="{NAVY2}"/><circle cx="51" cy="31" r="2.6" fill="{NAVY2}"/>
    <path d="M47 36 C49 40 49 42 46 43" {L}/>
    <path d="M36 48 C41 53 49 52 53 46" {L}/>
"""
perso = f"""
  <style>.halo *{{fill:#fff !important;stroke:#fff !important;stroke-width:14px !important;opacity:1 !important}}</style>
  <g transform="translate(240,312) scale(.9)">
    <g class="halo">{corps}</g>
    {corps}
  </g>"""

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
