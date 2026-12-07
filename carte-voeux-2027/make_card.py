"""Carte de voeux EDLC 2027 - v10 « Soirée de fête »
Pictogramme -> fusée -> feu d'artifice qui révèle 2027, guirlande lumineuse, confettis,
équipe de la charte, final : le pictogramme dessiné en étincelles, puis logo rouge + « La force du collectif »."""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, '..', 'images')
OUT = os.path.join(BASE, 'frames_v18raw')
os.makedirs(OUT, exist_ok=True)

W = H = 1080
SS = 2
SW, SH = W * SS, H * SS
FPS = 25
T_TOTAL = 10.95
N = int(T_TOTAL * FPS)

RED, ORANGE, YELLOW = (0xEF, 0x3F, 0x34), (0xF8, 0x94, 0x10), (0xFF, 0xCB, 0x1F)
BLUE, GREEN, PINK = (0x26, 0x40, 0x8F), (0x36, 0xB9, 0x95), (0xF5, 0x97, 0xB8)
WHITE = (255, 255, 255)
GOLD = (255, 214, 120)
BRAND = [RED, ORANGE, YELLOW, GREEN, PINK]
FD = '/usr/share/fonts/opentype/inter/'

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a))
def eoc(x): return 1 - (1 - x) ** 3
def eoq(x): return 1 - (1 - x) ** 5
def eic(x): return x ** 3
def eio(x): return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eob(x, s=1.70158): return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def lerpc(c1, c2, x): return tuple(int(round(lerp(a, b, x))) for a, b in zip(c1, c2))

# ---------- night sky (brand blue) + soft stage light behind the team ----------
yy, xx = np.mgrid[0:H, 0:W].astype(float)
r = np.clip(np.hypot(xx - W / 2, (yy - 420) * 1.1) / 860, 0, 1) ** 1.25
C0, C1 = np.array((0x2C, 0x47, 0x9C)), np.array((0x14, 0x22, 0x55))
sky = C0[None, None] * (1 - r[..., None]) + C1[None, None] * r[..., None]
g = np.clip(1 - np.hypot((xx - W / 2) / 560, (yy - 1010) / 430), 0, 1) ** 1.6
sky = sky * (1 - 0.55 * g[..., None]) + np.array((0x6A, 0x86, 0xD0))[None, None] * 0.55 * g[..., None]
SKY = Image.fromarray(sky.astype(np.uint8)).resize((SW, SH), Image.BICUBIC).convert('RGBA')

# ---------- logo / pictogram ----------
logo_src = Image.open(os.path.join(IMG, '3.png')).convert('RGBA')
la = np.array(logo_src); la[:262, :213, 3] = 0
logo_col = Image.fromarray(la)
P_CX, P_CY, P_R, P_r, P_HEAD, P_LEGS = 123, 82, 77, 45, 36, 158
END_W = 600
es = END_W / logo_col.width
END = dict(img=logo_col.resize((int(END_W * SS), int(logo_col.height * es * SS)), Image.LANCZOS),
           x=(W - END_W) / 2, y=262)
END.update(pcx=END['x'] + P_CX * es, pcy=END['y'] + P_CY * es, pr=P_R * es)

def draw_picto(img, cx, cy, R, arms, legs, head, color, alpha=255):
    cx, cy, R = cx * SS, cy * SS, R * SS
    r, hr, dy = R * P_r / P_R, R * P_HEAD / P_R, R * P_LEGS / P_R
    m = Image.new('L', img.size, 0)
    d = ImageDraw.Draw(m)
    def half_ring(cx, cy, mid, e):
        if e <= 0.001: return
        a0, a1 = mid - 90 * e, mid + 90 * e
        d.pieslice([cx - R, cy - R, cx + R, cy + R], a0, a1, fill=255)
        d.pieslice([cx - r, cy - r, cx + r, cy + r], a0 - 1, a1 + 1, fill=0)
    half_ring(cx, cy, 90, arms)
    half_ring(cx, cy + dy, 270, legs)
    if head > 0.001:
        h = hr * head
        d.ellipse([cx - h, cy - h, cx + h, cy + h], fill=255)
    if alpha < 255: m = m.point(lambda v: v * alpha // 255)
    img.paste(Image.new('RGBA', img.size, color + (255,)), (0, 0), m)

PI_R = 165
PI_CX, PI_CY = W / 2, H / 2 - 0.79 * PI_R - 10
PIC_MID = (PI_CX, PI_CY + 0.79 * PI_R)
BURST1 = (W / 2, 360, 2.62)          # the pictogram-rocket explodes here

# ---------- team ----------
crowd = Image.open(os.path.join(IMG, '4.png')).convert('RGBA')
CROWD_W = 760
CROWD_H = round(crowd.height * CROWD_W / crowd.width)
crowd_s = crowd.resize((CROWD_W * SS, CROWD_H * SS), Image.LANCZOS)
CROWD_X, CROWD_Y = (W - CROWD_W) / 2, H - CROWD_H + 4

# ---------- text ----------
def sprite(txt, font, color, spacing=0):
    widths = [font.getlength(ch) for ch in txt]
    tw = int(sum(widths) + spacing * (len(txt) - 1)) + 8
    asc, desc = font.getmetrics()
    im = Image.new('RGBA', (tw, asc + desc + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if spacing:
        x = 4
        for ch, w in zip(txt, widths):
            d.text((x, 4), ch, font=font, fill=color + (255,)); x += w + spacing
    else:
        d.text((4, 4), txt, font=font, fill=color + (255,))
    return im.crop(im.getbbox())
def faded(sp, a):
    if a >= 0.999: return sp
    s = sp.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * a))); return s
def scaled(sp, k):
    if abs(k - 1) < 0.003: return sp
    return sp.resize((max(1, int(sp.width * k)), max(1, int(sp.height * k))), Image.BICUBIC)

f_kick = ImageFont.truetype(FD + 'Inter-SemiBold.otf', 28 * SS)
f_year = ImageFont.truetype(FD + 'InterDisplay-Black.otf', 205 * SS)
f_line = ImageFont.truetype(FD + 'Inter-Medium.otf', 28 * SS)
f_end = ImageFont.truetype(FD + 'InterDisplay-Bold.otf', 58 * SS)
kicker = sprite('MEILLEURS VŒUX', f_kick, YELLOW, spacing=12 * SS)
DIG = '2027'
dsp = [sprite(ch, f_year, WHITE) for ch in DIG]
adv = [f_year.getlength(ch) for ch in DIG]
lines = [sprite('Que 2027 soit une année riche en projets,', f_line, WHITE),
         sprite('en réussites et en belles collaborations\u202f!', f_line, WHITE)]
f_end1 = ImageFont.truetype(FD + 'Inter-Bold.otf', 30 * SS)
f_end2 = ImageFont.truetype(FD + 'InterDisplay-Black.otf', 132 * SS)
end_l1 = sprite('LA FORCE DU', f_end1, RED, spacing=11 * SS)
E2 = 'collectif'
e2_sp = [sprite(ch, f_end2, BLUE) for ch in E2]
e2_adv = [f_end2.getlength(ch) for ch in E2]
e2_trk = -3 * SS
e2_tot = sum(e2_adv) + e2_trk * (len(E2) - 1)
e2_x, _x = [], SW / 2 - e2_tot / 2
for i, ch in enumerate(E2):
    e2_x.append(_x + f_end2.getbbox(ch)[0]); _x += e2_adv[i] + e2_trk
E2_TOP = f_end2.getbbox('collectif')[1]
L1_Y, E2_BASE_Y = 605, 650          # top of line 1 / top of the big word box
# highlighter stroke behind 'collectif'
HL_W, HL_H = e2_tot / SS + 60, 46
def make_hl():
    im = Image.new('RGBA', (int(HL_W * SS), int((HL_H + 20) * SS)), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im); hr = random.Random(5)
    top = [(x, 10 + hr.uniform(-3, 3)) for x in np.linspace(0, HL_W, 14)]
    bot = [(x, 10 + HL_H + hr.uniform(-3, 3)) for x in np.linspace(HL_W, 0, 14)]
    dd.polygon([(x * SS, y * SS) for x, y in top + bot], fill=(0xF6, 0xD9, 0x8E, 255))
    return im.rotate(-1.6, resample=Image.BICUBIC, expand=True)
HL = make_hl()
# soft bokeh decor for the end card
def make_bokeh():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    for (x, y, r, c, a) in [(90, 140, 42, YELLOW, 60), (985, 190, 34, PINK, 60), (170, 960, 38, GREEN, 45),
                            (950, 930, 46, ORANGE, 45), (960, 610, 20, BLUE, 35), (95, 640, 18, RED, 40),
                            (330, 90, 14, GREEN, 45), (760, 1010, 16, YELLOW, 60), (560, 1000, 12, PINK, 50),
                            (720, 70, 12, ORANGE, 45)]:
        dd.ellipse([x - r, y - r, x + r, y + r], fill=c + (a,))
    return im.filter(ImageFilter.GaussianBlur(6)).resize((SW, SH), Image.BICUBIC)
BOKEH = make_bokeh()
sp_off = [ (f_end2.getbbox(ch)[1] - E2_TOP) for ch in E2 ]
GOLDS = (0xE0, 0xAE, 0x44)
STARS = [(165, 360, 22, GOLDS, 0.0), (925, 380, 26, GOLDS, 0.15), (225, 600, 14, GOLDS, 0.3), (860, 590, 16, GOLDS, 0.45),
         (185, 820, 18, GOLDS, 0.6), (900, 800, 22, GOLDS, 0.75), (540, 175, 16, GOLDS, 0.9), (380, 900, 12, GOLDS, 1.0),
         (700, 905, 14, GOLDS, 1.1), (60, 480, 10, GOLDS, 1.2), (1020, 500, 12, GOLDS, 1.3)]
def star(d, x, y, r, col):
    pts = []
    for k in range(8):
        a = k * math.pi / 4 - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.26
        pts.append(((x + rr * math.cos(a)) * SS, (y + rr * math.sin(a)) * SS))
    d.polygon(pts, fill=col)
KICK_Y, YEAR_CY, LINE_Y = 236, 368, (504, 544)
trk = -4 * SS
tot = sum(adv) + trk * 3
dcx, x = [], SW / 2 - tot / 2
for i, ch in enumerate(DIG):
    dcx.append(x + f_year.getbbox(ch)[0] + dsp[i].width / 2); x += adv[i] + trk

# ---------- string lights ----------
BULBS = []
for j in range(18):
    bx = -10 + j * 64
    u = (bx - W / 2) / (W / 2 + 40)
    by = 28 + 88 * (1 - u * u)
    BULBS.append((bx, by, [RED, YELLOW, GREEN, ORANGE, PINK][j % 5], j))
def garland_y(x):
    u = (x - W / 2) / (W / 2 + 40)
    return 28 + 88 * (1 - u * u)

def draw_garland(img, t):
    drop = eoc(prog(t, 2.5, 3.3))
    if drop <= 0: return
    off = (1 - drop) * -170
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    pts = [(x, garland_y(x) + off) for x in range(-20, W + 21, 8)]
    d.line(pts, fill=(255, 255, 255, 90), width=2)
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    for (bx, by, c, j) in BULBS:
        by += off + 13
        on = prog(t, 3.0 + j * 0.05, 3.15 + j * 0.05)
        chase = 0.5 + 0.5 * math.sin(2 * math.pi * (0.9 * t - j * 0.12))
        lvl = on * (0.55 + 0.45 * chase)
        cc = lerpc((70, 80, 110), c, on)
        d.rectangle([bx - 4, by - 15, bx + 4, by - 7], fill=(200, 205, 220, 255))
        d.ellipse([bx - 8, by - 9, bx + 8, by + 13], fill=cc + (255,))
        d.ellipse([bx - 3, by - 5, bx + 1, by + 1], fill=(255, 255, 255, int(170 * on)))
        gd.ellipse([bx - 24, by - 22, bx + 24, by + 26], fill=c + (int(150 * lvl),))
    glow = glow.filter(ImageFilter.GaussianBlur(10))
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.alpha_composite(glow); out.alpha_composite(lay)
    img.alpha_composite(out.resize((SW, SH), Image.BILINEAR))

# ---------- confetti ----------
rng = random.Random(2027)
CONF = []
for k in range(95):
    CONF.append(dict(t0=rng.uniform(2.9, 10.4), x=rng.uniform(10, W - 10), v=rng.uniform(70, 125),
                     sw=rng.uniform(8, 26), sf=rng.uniform(0.5, 1.3), ph=rng.uniform(0, 6.28),
                     c=rng.choice([(0xE9, 0xB9, 0x4F), (0xF2, 0xC9, 0x6B), (0xD9, 0xA4, 0x3A), RED]), kind=rng.choice(['r', 'r', 'r', 'c']),
                     s=rng.uniform(5, 10), rot=rng.uniform(0, 360), rv=rng.uniform(-220, 220), fl=rng.uniform(2, 5)))
def draw_confetti(d, t, sel=lambda c: True, fade=1.0):
    for c in CONF:
        tt = t - c['t0']
        if tt <= 0 or not sel(c): continue
        y = -20 + c['v'] * tt
        if y > H + 20: continue
        x = c['x'] + c['sw'] * math.sin(c['sf'] * 2 * math.pi * tt * 0.5 + c['ph'])
        a = int(255 * prog(tt, 0, 0.3) * fade)
        col = c['c'] + (a,)
        if c['kind'] == 'c':
            rr = c['s'] * 0.45
            d.ellipse([(x - rr) * SS, (y - rr) * SS, (x + rr) * SS, (y + rr) * SS], fill=col)
        else:
            ang = math.radians(c['rot'] + c['rv'] * tt)
            sq = abs(math.cos(c['fl'] * tt + c['ph']))
            w_, h_ = c['s'], c['s'] * 0.45 * (0.2 + 0.8 * sq)
            pts = []
            for px, py in ((-w_ / 2, -h_), (w_ / 2, -h_), (w_ / 2, h_), (-w_ / 2, h_)):
                pts.append(((x + px * math.cos(ang) - py * math.sin(ang)) * SS, (y + px * math.sin(ang) + py * math.cos(ang)) * SS))
            d.polygon(pts, fill=col)

# ---------- fireworks ----------
frng = random.Random(77)
FW_SETS = [(YELLOW, GOLD), (PINK, WHITE), (GREEN, GOLD), (ORANGE, YELLOW), (RED, PINK), (WHITE, GOLD)]
BURSTS = []
def make_burst(t, x, y, size, cols, n):
    parts = []
    for j in range(n):
        a = frng.uniform(0, 2 * math.pi)
        sp = size * (0.35 + 0.65 * math.sqrt(frng.random()))
        parts.append((a, sp, cols[0] if frng.random() < 0.7 else cols[1], frng.uniform(0, 6.28)))
    BURSTS.append(dict(t=t, x=x, y=y, parts=parts, life=frng.uniform(1.5, 1.9), rocket=True))
make_burst(BURST1[2], BURST1[0], BURST1[1], 560, (GOLD, WHITE), 190)
BURSTS[0]['rocket'] = False
tb, side = 3.6, 0
while tb < 6.45:
    x = frng.uniform(95, 245) if side == 0 else frng.uniform(835, 985)
    make_burst(tb, x, frng.uniform(240, 560), frng.uniform(300, 380), frng.choice(FW_SETS), frng.randint(95, 120))
    tb += frng.uniform(0.42, 0.62); side = 1 - side if frng.random() < 0.85 else side

def fw_pos(b, a, sp, tt):
    k = 2.2
    dist = sp / k * (1 - math.exp(-k * tt))
    return b['x'] + math.cos(a) * dist, b['y'] + math.sin(a) * dist + 42 * tt * tt

# finale: the pictogram drawn by sparkles
FR, FCX, FCY, FIN_T = 96, W / 2, 300, 99.0
def picto_points():
    pts, rr = [], random.Random(7)
    R, r_ = FR, FR * P_r / P_R
    hr, dy = FR * P_HEAD / P_R, FR * P_LEGS / P_R
    def ring(cy, a0, a1, n):
        for _ in range(n):
            a = math.radians(rr.uniform(a0, a1)); rad = math.sqrt(rr.uniform(r_ * r_, R * R))
            pts.append((FCX + rad * math.cos(a), cy + rad * math.sin(a)))
    ring(FCY, 0, 180, 260); ring(FCY + dy, 180, 360, 260)
    for _ in range(120):
        a = rr.uniform(0, 2 * math.pi); rad = hr * math.sqrt(rr.random())
        pts.append((FCX + rad * math.cos(a), FCY + rad * math.sin(a)))
    return pts
PPTS = picto_points()
FBX, FBY = FCX, FCY + 80
prr = random.Random(11)
PSEED = [(prr.uniform(0, 6.28), prr.uniform(0.75, 1.25), prr.choice([WHITE, WHITE, GOLD, YELLOW, PINK, RED])) for _ in PPTS]

def fireworks(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    used = False
    for b in BURSTS:
        if b['rocket']:
            rt = t - (b['t'] - 0.5)
            if 0 < rt < 0.5:
                p = eoc(rt / 0.5); ry = lerp(H * 0.72, b['y'], p)
                for s_ in range(6):
                    d.ellipse([b['x'] - 2.5 + math.sin(s_ * 3) * 1.5, ry + s_ * 9 - 2.5, b['x'] + 2.5, ry + s_ * 9 + 2.5],
                              fill=(255, 230, 190, int(230 * (1 - s_ / 6))))
                used = True
        tt = t - b['t']
        if tt <= 0 or tt > b['life']: continue
        used = True
        fade = (1 - tt / b['life']) ** 1.1
        if tt < 0.14:
            rr_ = 34 * (1 - tt / 0.14) * (1.6 if not b['rocket'] else 1)
            d.ellipse([b['x'] - rr_, b['y'] - rr_, b['x'] + rr_, b['y'] + rr_], fill=(255, 250, 235, 240))
        for (a, sp, c, ph) in b['parts']:
            tw = 1.0 if tt < b['life'] * 0.5 else 0.45 + 0.55 * abs(math.sin(tt * 26 + ph * 3))
            # tapered trail: 4 segments
            prev = fw_pos(b, a, sp, max(0, tt - 0.2))
            for s_ in range(1, 5):
                cur = fw_pos(b, a, sp, max(0, tt - 0.2 + 0.05 * s_))
                al = int(255 * fade * tw * (s_ / 4) ** 1.5)
                d.line([prev, cur], fill=c + (al,), width=1 + s_ // 2)
                prev = cur
            d.ellipse([prev[0] - 2.2, prev[1] - 2.2, prev[0] + 2.2, prev[1] + 2.2], fill=(255, 255, 245, int(255 * fade * tw)))
    # finale pictogram
    rt = t - (FIN_T - 0.55)
    if 0 < rt < 0.55:
        p = eoc(rt / 0.55); ry = lerp(H * 0.72, FBY, p)
        for s_ in range(7):
            d.ellipse([FBX - 3, ry + s_ * 10 - 3, FBX + 3, ry + s_ * 10 + 3], fill=(255, 230, 190, int(240 * (1 - s_ / 7))))
        used = True
    tt = t - FIN_T
    if tt > 0 and tt < 1.9:
        used = True
        if tt < 0.18:
            rr_ = 50 * (1 - tt / 0.18)
            d.ellipse([FBX - rr_, FBY - rr_, FBX + rr_, FBY + rr_], fill=(255, 250, 235, 240))
        fade = 1 - prog(tt, 1.35, 1.9)
        for (tx, ty), (ph, spd, c) in zip(PPTS, PSEED):
            ox = FBX + (tx - FBX) * 2.0 + 46 * math.cos(ph)
            oy = FBY + (ty - FBY) * 2.0 + 46 * math.sin(ph)
            if tt < 0.25:
                q = eoc(tt / 0.25); x, y = lerp(FBX, ox, q), lerp(FBY, oy, q)
            else:
                q = eio(prog(tt, 0.25, 0.25 + 0.6 * spd)); x, y = lerp(ox, tx, q), lerp(oy, ty, q)
            y += 30 * prog(tt, 1.3, 1.9) ** 2
            tw = 0.55 + 0.45 * math.sin(tt * 24 + ph * 5)
            sz = 2.4 if tt > 0.8 else 3.0
            d.ellipse([x - sz, y - sz, x + sz, y + sz], fill=c + (int(255 * fade * tw),))
    if not used: return None
    small = lay.resize((W // 2, H // 2), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.alpha_composite(small); out.alpha_composite(small); out.alpha_composite(lay)
    return out.resize((SW, SH), Image.BILINEAR)

TXT_OUT = 99.0
T0 = 0.0
END_T = 5.9


# ================= v16 main scene: hanging baubles =================
CREAM_A, CREAM_B = np.array((0xFF, 0xF8, 0xEE)), np.array((0xFB, 0xE7, 0xD0))
_yy, _xx = np.mgrid[0:H, 0:W]
_r = np.clip(np.hypot(_xx - W / 2, _yy - H * 0.42) / (W * 0.78), 0, 1) ** 1.6
_bg = CREAM_A[None, None] * (1 - _r[..., None]) + CREAM_B[None, None] * _r[..., None]
BG = Image.fromarray(_bg.astype(np.uint8)).resize((SW, SH), Image.BICUBIC).convert('RGBA')

DARKRED = (0xB8, 0x26, 0x22)
CAPC, CAPD = (0xE9, 0xB9, 0x4F), (0xB9, 0x86, 0x2C)
STRC = (0xC9, 0xA4, 0x5C)
f_ball = ImageFont.truetype(FD + 'InterDisplay-Black.otf', 104 * SS)
BR = 80
BALLS = []
for i, (ch, cy) in enumerate(zip('2027', (292, 336, 304, 326))):
    BALLS.append(dict(ch=ch, ax=540 + (i - 1.5) * 210, cy=cy, t0=0.12 + 0.16 * i, ph=i * 1.7))
def make_ball(ch, L, digit=True):
    # layer centred on the anchor (top of string, placed at y=0); side big enough to rotate
    side = int(2 * (L + BR + 40) * SS)
    im = Image.new('RGBA', (side, side), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    c = side / 2
    def P(x, y): return (c + x * SS, c + y * SS)
    dd.line([P(0, -L - 900 if False else -L), P(0, L - BR - 14)], fill=STRC + (255,), width=int(2 * SS))
    # loop + cap
    dd.ellipse([*P(-9, L - BR - 30), *P(9, L - BR - 12)], outline=CAPD + (255,), width=int(3 * SS))
    dd.rounded_rectangle([*P(-24, L - BR - 16), *P(24, L - BR + 8)], radius=5 * SS, fill=CAPC + (255,))
    for k in range(-18, 20, 9):
        dd.line([P(k, L - BR - 14), P(k, L - BR + 6)], fill=CAPD + (255,), width=int(2 * SS))
    # ball with shading
    dd.ellipse([*P(-BR, L - BR), *P(BR, L + BR)], fill=DARKRED + (255,))
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).ellipse([*P(-BR + 2, L - BR + 2), *P(BR - 14, L + BR - 16)], fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(9 * SS))
    clip = Image.new('L', im.size, 0); ImageDraw.Draw(clip).ellipse([*P(-BR, L - BR), *P(BR, L + BR)], fill=255)
    from PIL import ImageChops
    sh = ImageChops.multiply(sh, clip)
    redl = Image.new('RGBA', im.size, RED + (255,)); redl.putalpha(sh); im.alpha_composite(redl)
    # highlight
    hl = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse([*P(-BR * 0.62, L - BR * 0.78), *P(-BR * 0.18, L - BR * 0.42)], fill=(255, 255, 255, 120))
    hl = hl.filter(ImageFilter.GaussianBlur(5 * SS)); im.alpha_composite(hl)
    # digit
    if not digit: return im
    sp = sprite(ch, f_ball, WHITE)
    im.alpha_composite(sp, (int(c - sp.width / 2), int(c + L * SS - sp.height / 2 + 3 * SS)))
    return im
for b in BALLS:
    b['L'] = b['cy']            # anchor at y=0
    b['im'] = make_ball(b['ch'], b['L'])
# last bauble: 6 rolls to 7 like a combination-lock wheel
LB = BALLS[3]
LB['base'] = make_ball('7', LB['L'], digit=False)
ROLL_A, ROLL_B = 1.85, 2.75
def roll_ease(q):
    if q < 0.75: return eio(q / 0.75) * 1.06
    return 1 + 0.06 * math.cos((q - 0.75) / 0.25 * math.pi) * (1 - (q - 0.75) / 0.25) if q < 1 else 1.0
DG = {ch: sprite(ch, f_ball, WHITE) for ch in '67'}
_side = LB['base'].width; _c = _side / 2
ROLL_MASK = Image.new('L', (_side, _side), 0)
ImageDraw.Draw(ROLL_MASK).ellipse([_c - (BR - 5) * SS, _c + (LB['L'] - BR + 5) * SS, _c + (BR - 5) * SS, _c + (LB['L'] + BR - 5) * SS], fill=255)
def rolled_ball(q):
    im = LB['base'].copy()
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    span = 1.18 * BR * SS
    ccy = _c + LB['L'] * SS + 3 * SS
    for ch, pos in (('6', -q), ('7', 1 - q)):
        a = pos * 1.25                      # angle on the wheel (rad)
        if abs(a) >= 1.45: continue
        sp = DG[ch]
        k = max(0.05, math.cos(a))
        spr = sp.resize((sp.width, max(1, int(sp.height * k))), Image.BICUBIC)
        spr = faded(spr, 0.35 + 0.65 * k)
        y = ccy + math.sin(a) * span
        lay.alpha_composite(spr, (int(_c - spr.width / 2), int(y - spr.height / 2)))
    lay.putalpha(ImageChops.multiply(lay.getchannel('A'), ROLL_MASK))
    im.alpha_composite(lay)
    # wheel shading at top/bottom while it turns
    return im


# falling golden stars / dots
srng = random.Random(9)
FALL = []
for k in range(60):
    FALL.append(dict(x=srng.uniform(20, W - 20), y0=srng.uniform(-H, H), v=srng.uniform(28, 60),
                     r=srng.uniform(5, 13), c=srng.choice([(0xE9, 0xB9, 0x4F), (0xF2, 0xC9, 0x6B), (0xD9, 0xA4, 0x3A)]),
                     ph=srng.uniform(0, 6.28), star=srng.random() < 0.6, sw=srng.uniform(6, 18)))
def draw_fall(d, t, a=1.0):
    for f in FALL:
        y = (f['y0'] + f['v'] * t) % (H + 60) - 30
        x = f['x'] + f['sw'] * math.sin(t * 0.8 + f['ph'])
        tw = 0.65 + 0.35 * math.sin(t * 3.2 + f['ph'] * 3)
        al = int(255 * a * (0.55 + 0.45 * tw))
        if f['star']:
            star(d, x, y, f['r'] * tw, f['c'] + (al,))
        else:
            rr = f['r'] * 0.32
            d.ellipse([(x - rr) * SS, (y - rr) * SS, (x + rr) * SS, (y + rr) * SS], fill=f['c'] + (al,))

line_sp = [sprite('Que 2027 soit une année riche en projets,', f_line, BLUE),
           sprite('en réussites et en belles collaborations !', f_line, BLUE)]
kick16 = sprite('MEILLEURS VŒUX', f_kick, (0xC9, 0x96, 0x2E), spacing=12 * SS)
K16_Y, L16_Y = 478, (536, 576)

def render(t):
    if t >= END_T + 0.55:
        return render_end(t)
    img = BG.copy()
    d = ImageDraw.Draw(img)
    draw_fall(d, t, eoc(prog(t, 0.0, 0.6)))
    # baubles drop in with a springy bounce, then swing gently
    for b in BALLS:
        tt = t - b['t0']
        if tt <= 0: continue
        p = prog(tt, 0, 0.75)
        dy = -(b['L'] + BR + 40) * (1 - eob(p, 1.6))
        amp = 1.2 + 3.2 * math.exp(-max(0, tt - 0.5) * 1.4)
        ang = amp * math.sin(2.1 * tt + b['ph']) * prog(tt, 0.35, 0.8)
        if b is LB:
            q = prog(t, ROLL_A, ROLL_B)
            src = b['im'] if q >= 1 else rolled_ball(roll_ease(q) if q > 0 else 0.0)
        else:
            src = b['im']
        im = src.rotate(ang, resample=Image.BICUBIC)
        img.alpha_composite(im, (int(b['ax'] * SS - im.width / 2), int(dy * SS - im.height / 2)))
        # little glint when it lands
        g = tt - 0.75
        if 0 < g < 0.5:
            gx = b['ax'] + 52 + 0 * g; gy = b['cy'] - 60 + dy
            star(d, gx, gy, 20 * math.sin(math.pi * g / 0.5), (255, 255, 255, 240))
    d = ImageDraw.Draw(img)
    # texts
    # click sparkle when the 7 locks in
    g2 = t - (ROLL_A + 0.68)
    if 0 < g2 < 0.55:
        for kx, ky, kr in ((LB['ax'] + 70, LB['cy'] - 70, 26), (LB['ax'] - 78, LB['cy'] - 40, 16), (LB['ax'] + 86, LB['cy'] + 30, 14)):
            star(d, kx, ky, kr * math.sin(math.pi * g2 / 0.55), (0xE0, 0xAE, 0x44, 255))
    p = eoc(prog(t, 2.35, 2.8))
    if p > 0:
        img.alpha_composite(faded(kick16, p), (int((SW - kick16.width) / 2), int((K16_Y + (1 - p) * 12) * SS - kick16.height / 2)))
    for j, sp in enumerate(line_sp):
        p = eoc(prog(t, 2.55 + j * 0.13, 3.1 + j * 0.13))
        if p > 0:
            img.alpha_composite(faded(sp, p), (int((SW - sp.width) / 2), int((L16_Y[j] + (1 - p) * 12) * SS - sp.height / 2)))
    # team
    p_in = eoc(prog(t, 0.7, 1.5))
    if p_in > 0:
        off = (1 - p_in) * (CROWD_H + 30) + 3 * math.sin(2 * math.pi * 0.45 * t) * p_in
        img.alpha_composite(crowd_s, (int(CROWD_X * SS), int((CROWD_Y + off) * SS)))
    # white iris to the end card
    p = prog(t, END_T, END_T + 0.55)
    if p > 0:
        rr = eio(p) * math.hypot(W, H) * 0.56
        ImageDraw.Draw(img).ellipse([(W / 2 - rr) * SS, (420 - rr) * SS, (W / 2 + rr) * SS, (420 + rr) * SS], fill=WHITE)
    return img.convert('RGB').resize((W, H), Image.LANCZOS)

def render_end(t):
    lt = t - (END_T + 0.55)
    img = Image.new('RGBA', (SW, SH), WHITE + (255,))
    d = ImageDraw.Draw(img)
    # soft confetti on the end card too
    draw_confetti(d, t - (END_T - 4.15), fade=0.6)
    arms = eio(prog(lt, 0.30, 0.95)); legs = eio(prog(lt, 0.60, 1.25))
    head = eob(prog(lt, 0.05, 0.55), 2.2)
    mv = eio(prog(lt, 1.45, 2.1))
    draw_picto(img, lerp(PI_CX, END['pcx'], mv), lerp(PI_CY, END['pcy'], mv), lerp(PI_R, END['pr'], mv), arms, legs, head, RED)
    w = eoc(prog(lt, 1.95, 2.6))
    if w > 0:
        li = END['img']; lw = int(li.width * w)
        if lw > 0: img.alpha_composite(li.crop((0, 0, lw, li.height)), (int(END['x'] * SS), int(END['y'] * SS)))
    # line 1: small spaced caps
    p = eoc(prog(lt, 2.45, 2.95))
    if p > 0:
        img.alpha_composite(faded(end_l1, p), (int((SW - end_l1.width) / 2), int((L1_Y + (1 - p) * 14) * SS)))
    # highlighter wipes in behind the big word
    w = eio(prog(lt, 3.05, 3.5))
    if w > 0:
        cw = int(HL.width * w)
        img.alpha_composite(HL.crop((0, 0, cw, HL.height)), (int(SW / 2 - HL.width / 2), int((E2_BASE_Y + 44) * SS)))
    # big word, letters pop one by one
    for i, sp in enumerate(e2_sp):
        p = prog(lt, 2.6 + i * 0.045, 2.6 + i * 0.045 + 0.45)
        if p <= 0: continue
        k = 0.5 + 0.5 * eob(p, 2.0)
        spr = faded(scaled(sp, k), min(1, p * 2.5))
        cx_ = e2_x[i] + sp.width / 2
        cy_ = E2_BASE_Y * SS + sp.height / 2 + (1 - eoc(p)) * 30 * SS
        # keep baseline: letters share the font box top
        img.alpha_composite(spr, (int(cx_ - spr.width / 2), int(cy_ - spr.height / 2 + (sp_off[i]))))
    # twinkling stars
    for (x, y, r, c, dl) in STARS:
        p = prog(lt, 2.3 + dl * 0.9, 2.3 + dl * 0.9 + 0.4)
        if p <= 0: continue
        tw = 0.7 + 0.3 * math.sin(lt * 5 + x)
        star(d, x, y, r * eob(p, 2.5) * tw, c + (255,))
    out = img.convert('RGB').resize((W, H), Image.LANCZOS)
    f = prog(t, T_TOTAL - 0.45, T_TOTAL)
    if False:
        out = Image.blend(out, Image.new('RGB', out.size, WHITE), eio(f))
    return out

if __name__ == '__main__':
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            render(float(ts)).save(os.path.join(BASE, f'v10_{ts}.png'))
    else:
        for i in range(N):
            render(i / FPS).save(os.path.join(OUT, f'f{i:04d}.png'))
        print('frames', N)
