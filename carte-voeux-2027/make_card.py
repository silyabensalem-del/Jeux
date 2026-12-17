"""Carte de voeux EDLC 2027 - v10 « Soirée de fête »
Pictogramme -> fusée -> feu d'artifice qui révèle 2027, guirlande lumineuse, confettis,
équipe de la charte, final : le pictogramme dessiné en étincelles, puis logo rouge + « La force du collectif »."""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, '..', 'images')
OUT = os.path.join(BASE, 'frames_v27raw')
os.makedirs(OUT, exist_ok=True)

W = H = 1080
SS = 2
SW, SH = W * SS, H * SS
FPS = 25
T_TOTAL = 11.05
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
END_W = 680
es = END_W / logo_col.width
END = dict(img=logo_col.resize((int(END_W * SS), int(logo_col.height * es * SS)), Image.LANCZOS),
           x=W / 2 - 547 * END_W / 1079, y=H / 2 - 216.5 * END_W / 1079)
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
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=0)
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
f_line = ImageFont.truetype(FD + 'Inter-Medium.otf', 32 * SS)
f_end = ImageFont.truetype(FD + 'InterDisplay-Bold.otf', 58 * SS)
kicker = sprite('MEILLEURS VŒUX', f_kick, YELLOW, spacing=12 * SS)
DIG = '2027'
dsp = [sprite(ch, f_year, WHITE) for ch in DIG]
adv = [f_year.getlength(ch) for ch in DIG]
lines = [sprite('Ensemble, faisons de 2027 une année', f_line, WHITE),
         sprite('solidaire, engagée et audacieuse\u202f!', f_line, WHITE)]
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
HL_W, HL_H = e2_tot / SS + 16, 13
E2_H = (f_end2.getbbox('collectif')[3] - f_end2.getbbox('collectif')[1]) / SS
def make_hl():
    im = Image.new('RGBA', (int(HL_W * SS), int((HL_H + 20) * SS)), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im); hr = random.Random(5)
    top = [(x, 10 + hr.uniform(-1.2, 1.2)) for x in np.linspace(0, HL_W, 14)]
    bot = [(x, 10 + HL_H + hr.uniform(-1.2, 1.2)) for x in np.linspace(HL_W, 0, 14)]
    dd.polygon([(x * SS, y * SS) for x, y in top + bot], fill=RED + (255,))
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
STARS = [(165, 360, 22, GOLD, 0.0), (925, 380, 26, YELLOW, 0.15), (225, 600, 14, PINK, 0.3), (860, 590, 16, GREEN, 0.45),
         (185, 820, 18, ORANGE, 0.6), (900, 800, 22, GOLD, 0.75), (540, 175, 16, YELLOW, 0.9), (380, 900, 12, PINK, 1.0),
         (700, 905, 14, GOLD, 1.1), (60, 480, 10, GREEN, 1.2), (1020, 500, 12, PINK, 1.3)]
def star(d, x, y, r, col):
    pts = []
    for k in range(8):
        a = k * math.pi / 4 - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.26
        pts.append(((x + rr * math.cos(a)) * SS, (y + rr * math.sin(a)) * SS))
    d.polygon(pts, fill=col)
KICK_Y, YEAR_CY, LINE_Y = 236, 368, (508, 554)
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
                     c=rng.choice(BRAND + [GOLD, GOLD, WHITE]), kind=rng.choice(['r', 'r', 'r', 'c']),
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
T0 = 2.05
END_T = 6.7
ROLL_A, ROLL_B = 3.15, 3.6
def roll_ease(q):
    if q < 0.75: return eio(q / 0.75) * 1.06
    return 1 + 0.06 * math.cos((q - 0.75) / 0.25 * math.pi) * (1 - (q - 0.75) / 0.25) if q < 1 else 1.0
D6 = sprite('6', f_year, WHITE)
def roll_digit(q):
    d7 = dsp[3]
    wh = int(max(d7.height, D6.height) * 1.5); ww = max(d7.width, D6.width) + 20
    lay = Image.new('RGBA', (ww, wh), (0, 0, 0, 0))
    span = d7.height * 0.95
    for spx, pos in ((D6, -q), (d7, 1 - q)):
        a = pos * 1.25
        if abs(a) >= 1.5: continue
        kk = max(0.04, math.cos(a))
        sq = spx.resize((spx.width, max(1, int(spx.height * kk))), Image.BICUBIC)
        sq = faded(sq, 0.25 + 0.75 * kk)
        y = wh / 2 + math.sin(a) * span
        lay.alpha_composite(sq, (int(ww / 2 - sq.width / 2), int(y - sq.height / 2)))
    # soft vertical fade at the window edges (wheel effect)
    m = Image.new('L', (1, wh))
    for yy in range(wh):
        e = min(yy, wh - 1 - yy) / (wh * 0.18)
        m.putpixel((0, yy), int(255 * min(1, e)))
    m = m.resize((ww, wh))
    lay.putalpha(ImageChops.multiply(lay.getchannel('A'), m))
    return lay

def render(t):
    if t >= END_T + 0.55:
        return render_end(t)
    img = Image.new('RGBA', (SW, SH), WHITE + (255,))
    img = SKY.copy()
    d = ImageDraw.Draw(img)

    draw_garland(img, t)
    fw = fireworks(t)
    if fw is not None: img.alpha_composite(fw)

    # opening rocket
    if T0 <= t < BURST1[2]:
        q = eoc(prog(t, T0, BURST1[2]))
        cx = PI_CX + 10 * math.sin(q * 3.0)
        cy = lerp(H * 0.86, BURST1[1], q)
        for s_ in range(10):
            a_ = int(210 * (1 - s_ / 10))
            rr_ = 4.5 - s_ * 0.3
            d.ellipse([(cx - rr_) * SS, (cy + s_ * 13 - rr_) * SS, (cx + rr_) * SS, (cy + s_ * 13 + rr_) * SS], fill=(255, 230, 190, a_))
        d.ellipse([(cx - 6) * SS, (cy - 6) * SS, (cx + 6) * SS, (cy + 6) * SS], fill=(255, 250, 235, 255))

    # texts (revealed by the first burst)
    fo = 1 - eoc(prog(t, TXT_OUT, TXT_OUT + 0.45))
    for i, sp in enumerate(dsp):
        p = prog(t, 2.72 + abs(i - 1.5) * 0.1, 2.72 + abs(i - 1.5) * 0.1 + 0.6)
        if p <= 0 or fo <= 0: continue
        k = 0.55 + 0.45 * eob(p, 1.8)
        if i == 3:
            q = prog(t, ROLL_A, ROLL_B)
            base = D6 if q <= 0 else (sp if q >= 1 else roll_digit(roll_ease(q)))
        else:
            base = sp
        spr = faded(scaled(base, k), min(1, p * 2) * fo)
        im_y = YEAR_CY * SS + 3 * SS * math.sin(2 * math.pi * 0.5 * t + i * 0.8) * prog(t, 3.6, 4.2)
        img.alpha_composite(spr, (int(dcx[i] - spr.width / 2), int(im_y - spr.height / 2)))
    g2 = t - (ROLL_A + 0.34)
    if 0 < g2 < 0.55:
        for kx, ky, kr in ((dcx[3] / SS + 80, YEAR_CY - 95, 26), (dcx[3] / SS - 70, YEAR_CY - 80, 15), (dcx[3] / SS + 95, YEAR_CY + 40, 14)):
            star(d, kx, ky, kr * math.sin(math.pi * g2 / 0.55), GOLD + (255,))
    p = eoc(prog(t, 3.5, 3.95)) * fo
    if p > 0:
        img.alpha_composite(faded(kicker, p), (int((SW - kicker.width) / 2), int((KICK_Y + (1 - p) * 12) * SS - kicker.height / 2)))
    for j, sp in enumerate(lines):
        p = eoc(prog(t, 3.7 + j * 0.13, 4.3 + j * 0.13)) * fo
        if p > 0:
            img.alpha_composite(faded(sp, p * 0.92), (int((SW - sp.width) / 2), int((LINE_Y[j] + (1 - p) * 12) * SS - sp.height / 2)))

    # team
    p_in = eoc(prog(t, 2.9, 3.8))
    if p_in > 0:
        off = (1 - p_in) * (CROWD_H + 30) + 3 * math.sin(2 * math.pi * 0.45 * t) * p_in
        img.alpha_composite(crowd_s, (int(CROWD_X * SS), int((CROWD_Y + off) * SS)))

    draw_confetti(d, t)

    # white iris to the end card
    p = prog(t, END_T, END_T + 0.55)
    if p > 0:
        rr = eio(p) * math.hypot(W, H) * 0.56
        ImageDraw.Draw(img).ellipse([(W / 2 - rr) * SS, (330 - rr) * SS, (W / 2 + rr) * SS, (330 + rr) * SS], fill=WHITE)
    return img.convert('RGB').resize((W, H), Image.LANCZOS)

EP_R, EP_CX, EP_CY = 165, W / 2, H / 2 - 0.79 * 165
NAME_W = 380
_k = NAME_W / 577 * SS
_na = np.array(logo_src.crop((225, 80, 802, 245)))      # rows 0..164 = logo y 80..244
_a1, _a2 = _na.copy(), _na.copy()
_a1[90:, :, 3] = 0; _a1[90:100, 216:230, 3] = _na[90:100, 216:230, 3]   # keep the 'p' descender
_a2[:90, :, 3] = 0; _a2[90:100, 216:230, 3] = 0
_l1 = Image.fromarray(_a1); _l1 = _l1.crop(_l1.getbbox())
_l2 = Image.fromarray(_a2); _l2 = _l2.crop(_l2.getbbox())
_l1 = _l1.resize((int(_l1.width * _k), int(_l1.height * _k)), Image.LANCZOS)
_l2 = _l2.resize((int(_l2.width * _k), int(_l2.height * _k)), Image.LANCZOS)
_gap = int(4 * SS)
NAME = Image.new('RGBA', (max(_l1.width, _l2.width), _l1.height + _gap + _l2.height), (0, 0, 0, 0))
NAME.alpha_composite(_l1, ((NAME.width - _l1.width) // 2, 0))
NAME.alpha_composite(_l2, ((NAME.width - _l2.width) // 2, _l1.height + _gap))
NAME_Y = 680
LOOP = 1.15
def render_end(t):
    lt = t - (END_T + 0.55)
    img = Image.new('RGBA', (SW, SH), WHITE + (255,))
    d = ImageDraw.Draw(img)
    # soft confetti on the end card too
    draw_confetti(d, t - (END_T - 4.15), fade=0.6)
    arms = eio(prog(lt, 0.30, 0.95)); legs = eio(prog(lt, 0.60, 1.25))
    head = eob(prog(lt, 0.05, 0.55), 2.2)
    lp = max(0.0, t - T_TOTAL)            # > 0 only in the GIF loop-back segment
    if lp > 0:                             # navy sky opens again from the pictogram
        rr = eio(prog(lp, 0, 0.75)) * math.hypot(W, H) * 0.8
        if rr > 0:
            m = Image.new('L', (SW, SH), 0)
            cx0, cy0 = END['pcx'], END['pcy'] + 0.79 * END['pr']
            ImageDraw.Draw(m).ellipse([(cx0 - rr) * SS, (cy0 - rr) * SS, (cx0 + rr) * SS, (cy0 + rr) * SS], fill=255)
            img.paste(SKY, (0, 0), m)
    # big pictogram settles into the real logo, then the wordmark wipes in
    mv = eio(prog(lt, 1.45, 2.1))
    w = eoc(prog(lt, 1.95, 2.6))
    fo = 1 - prog(lp, 0, 0.3)
    if w > 0 and fo > 0:
        li = END['img']; lw = int(li.width * w)
        if lw > 0: img.alpha_composite(faded(li.crop((0, 0, lw, li.height)), fo), (int(END['x'] * SS), int(END['y'] * SS)))
    col = lerpc(RED, WHITE, eio(prog(lp, 0.1, 0.6)))
    sk = 1 - eic(prog(lp, 0.6, 1.0))
    if sk > 0.02:
        pcx, pcy, pr = lerp(EP_CX, END['pcx'], mv), lerp(EP_CY, END['pcy'], mv), lerp(EP_R, END['pr'], mv)
        draw_picto(img, pcx, pcy - 30 * (1 - sk), pr * sk, arms, legs, head, col)
    return img.convert('RGB').resize((W, H), Image.LANCZOS)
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
        img.alpha_composite(HL.crop((0, 0, cw, HL.height)), (int(SW / 2 - HL.width / 2), int((E2_BASE_Y + E2_H + 4) * SS)))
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
