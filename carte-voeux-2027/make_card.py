"""Carte de voeux EDLC 2027 - v8 : pancarte tenue par les personnages de la charte,
bras qui font coucou, feu d'artifice, fin sur le logo rouge + 'La force du collectif'."""
import math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, '..', 'images')
SEG = os.path.join(BASE, 'seg')
OUT = os.path.join(BASE, 'frames_v8')
os.makedirs(OUT, exist_ok=True)

W = H = 1080
SS = 2
SW, SH = W * SS, H * SS
FPS = 25
T_TOTAL = 13.4
N = int(T_TOTAL * FPS)

RED, ORANGE, YELLOW = (0xEF, 0x3F, 0x34), (0xF8, 0x94, 0x10), (0xFF, 0xCB, 0x1F)
BLUE, GREEN, PINK = (0x26, 0x40, 0x8F), (0x36, 0xB9, 0x95), (0xF5, 0x97, 0xB8)
WHITE = (255, 255, 255)
INK = (0x1D, 0x1D, 0x1B)
LINE = (11, 26, 58)
NAVY_C, NAVY_E = (0x22, 0x36, 0x7C), (0x10, 0x1B, 0x48)

FD = '/usr/share/fonts/opentype/inter/'
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a))
def eoc(x): return 1 - (1 - x) ** 3
def eoq(x): return 1 - (1 - x) ** 5
def eio(x): return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eob(x, s=1.70158): return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def sm(x): return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def lerpc(c1, c2, x): return tuple(int(round(lerp(a, b, x))) for a, b in zip(c1, c2))

# ---------- background: deep brand-blue radial gradient ----------
yy, xx = np.mgrid[0:H, 0:W]
r = np.clip(np.hypot(xx - W / 2, yy - 430) / 820, 0, 1) ** 1.3
bg = np.zeros((H, W, 3))
for c in range(3): bg[..., c] = NAVY_C[c] * (1 - r) + NAVY_E[c] * r
BG = Image.fromarray(bg.astype(np.uint8)).resize((SW, SH), Image.BICUBIC).convert('RGBA')

# ---------- logo ----------
logo_src = Image.open(os.path.join(IMG, '3.png')).convert('RGBA')
la = np.array(logo_src); la[:262, :213, 3] = 0
logo_col = Image.fromarray(la.copy())                 # original colours, pictogram removed
la[..., :3] = 255
logo_wht = Image.fromarray(la)
P_CX, P_CY, P_R, P_r, P_HEAD, P_LEGS = 123, 82, 77, 45, 36, 158

def logo_place(width, x, y, src):
    s = width / src.width
    return dict(img=src.resize((int(width * SS), int(src.height * s * SS)), Image.LANCZOS), x=x, y=y, s=s,
                pcx=x + P_CX * s, pcy=y + P_CY * s, pr=P_R * s)
TOP = logo_place(300, (W - 300) / 2, 40, logo_wht)
END = logo_place(560, (W - 560) / 2, 330, logo_col)
PI_R = 165
PI_CX, PI_CY = W / 2, H / 2 - 0.79 * PI_R - 10
PIC_MID = (PI_CX, PI_CY + 0.79 * PI_R)

def draw_picto(layer, cx, cy, R, arms, legs, head, color):
    cx, cy, R = cx * SS, cy * SS, R * SS
    r, hr, dy = R * P_r / P_R, R * P_HEAD / P_R, R * P_LEGS / P_R
    m = Image.new('L', layer.size, 0)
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
    layer.paste(Image.new('RGBA', layer.size, color + (255,)), (0, 0), m)

# ---------- characters (original illustration, one layer each) ----------
NAMES = ['blue', 'yellow', 'green', 'orange', 'pink', 'red']
ORDER = [int(k) for k in np.load(os.path.join(SEG, 'order.npy'))]
BODY = [(50, 62, 129), (254, 203, 38), (0, 186, 150), (248, 148, 30), (255, 149, 180), (238, 60, 51)]
SRC_W, SRC_H = 495, 271
CROWD_W = 1000
cs = CROWD_W / SRC_W
K = cs * SS
CROWD_X = (W - CROWD_W) / 2
CROWD_Y = H - SRC_H * cs + 6
PADS = 90 * SS
chars = []
for k, nm in enumerate(NAMES):
    im = Image.open(os.path.join(SEG, f'char_{k}_{nm}.png')).convert('RGBA')
    arr = np.array(im.resize((round(SRC_W * K), round(SRC_H * K)), Image.LANCZOS))
    arr = np.concatenate([arr, np.repeat(arr[-1:], PADS, axis=0)], axis=0)
    sp = Image.fromarray(arr)
    x0, y0, x1, y1 = sp.getbbox()
    chars.append(dict(sp=sp.crop((x0, y0, x1, y1)), ox=x0, oy=y0))
PHASE = [0.0, 1.9, 0.8, 2.7, 1.4, 3.3]
HOPS = (6.3, 8.5)

def char_dy(i, t):
    pe = prog(t, 2.9 + abs(i - 2.5) * 0.07, 2.9 + abs(i - 2.5) * 0.07 + 0.9)
    dy = (1 - eob(pe, 1.3)) * 620
    dy += 6 * math.sin(2 * math.pi * 0.55 * t + PHASE[i])
    for t0 in HOPS:                                   # joyful wave left -> right
        p = prog(t, t0 + i * 0.13, t0 + i * 0.13 + 0.7)
        if 0 < p < 1: dy -= 26 * math.sin(math.pi * p) ** 2
    return dy

# ---------- sign ----------
SIGN_W, SIGN_H = 640, 300
SIGN_X, SIGN_Y = (W - SIGN_W) / 2, 748
PADG = 60 * SS
f_kick = ImageFont.truetype(FD + 'Inter-SemiBold.otf', 26 * SS)
f_year = ImageFont.truetype(FD + 'InterDisplay-Black.otf', 168 * SS)
f_line = ImageFont.truetype(FD + 'Inter-Medium.otf', 27 * SS)
f_end = ImageFont.truetype(FD + 'InterDisplay-Bold.otf', 60 * SS)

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
    s = sp.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * a))); return s

kicker = sprite('MEILLEURS VŒUX', f_kick, BLUE, spacing=9 * SS)
DIG = '2027'; DCOL = [BLUE, ORANGE, GREEN, RED]
dsp = [sprite(ch, f_year, c) for ch, c in zip(DIG, DCOL)]
adv = [f_year.getlength(ch) for ch in DIG]
top_lines = [sprite('Que 2027 soit une année riche en projets,', f_line, WHITE),
             sprite('en réussites et en belles collaborations.', f_line, WHITE)]
end_txt = sprite('La force du collectif', f_end, BLUE)

def grip(d, x, y, col):
    """four fingers curled over the top edge of the sign (sign-local SS coords, y = edge)"""
    fw, fh, gap = 12.5, 30, 0.5
    x0 = x - (4 * fw + 3 * gap) / 2 * SS
    for j in range(4):
        h = fh - (4 if j in (0, 3) else 0)
        fx = x0 + j * (fw + gap) * SS
        top = y - (12 if j in (1, 2) else 9) * SS
        d.rounded_rectangle([fx - 2.2 * SS, top - 2.2 * SS, fx + (fw + 2.2) * SS, top + (h + 2.2) * SS], radius=7 * SS, fill=LINE)
    for j in range(4):
        h = fh - (4 if j in (0, 3) else 0)
        fx = x0 + j * (fw + gap) * SS
        top = y - (12 if j in (1, 2) else 9) * SS
        d.rounded_rectangle([fx, top, fx + fw * SS, top + h * SS], radius=6 * SS, fill=col)

def side_grip(d, x, y, col, side):
    """hand wrapped around a side edge"""
    w, h = 30, 52
    x0 = x - (w - 12) * SS if side < 0 else x - 12 * SS
    d.rounded_rectangle([x0 - 2.4 * SS, y - 2.4 * SS, x0 + (w + 2.4) * SS, y + (h + 2.4) * SS], radius=14 * SS, fill=LINE)
    d.rounded_rectangle([x0, y, x0 + w * SS, y + h * SS], radius=13 * SS, fill=col)
    for j in (1, 2, 3):
        fy = y + h * SS * j / 4
        if side < 0: d.line([x0 + w * SS * 0.45, fy, x0 + w * SS - 1.5 * SS, fy], fill=LINE, width=int(2.2 * SS))
        else: d.line([x0 + 1.5 * SS, fy, x0 + w * SS * 0.55, fy], fill=LINE, width=int(2.2 * SS))

# who holds where (output x of finger grips on the top edge)
GRIPS = [(1, 262), (1, 334), (2, 404), (2, 486), (3, 562), (3, 640), (4, 708), (4, 780)]
SIDE = [(0, -1, 800), (5, 1, 800)]       # character, side, y (output)

_sign_cache = {}
def sign_sprite(t):
    key = round(t, 2) if t < 4.8 else 'static'
    if key in _sign_cache: return _sign_cache[key]
    sw, sh = SIGN_W * SS, SIGN_H * SS
    im = Image.new('RGBA', (sw + 2 * PADG, sh + 2 * PADG), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([PADG + 6 * SS, PADG + 12 * SS, PADG + sw + 6 * SS, PADG + sh + 12 * SS],
                        radius=18 * SS, fill=(5, 12, 40, 110))
    d.rounded_rectangle([PADG, PADG, PADG + sw, PADG + sh], radius=18 * SS, fill=(252, 252, 255))
    # brand strip along the bottom edge of the sign
    strip = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(strip)
    for i, c in enumerate([RED, ORANGE, YELLOW, GREEN, PINK, BLUE]):
        sd.rectangle([i * sw / 6, sh - 16 * SS, (i + 1) * sw / 6 + 1, sh], fill=c)
    mk = Image.new('L', (sw, sh), 0)
    ImageDraw.Draw(mk).rounded_rectangle([0, 0, sw, sh], radius=18 * SS, fill=255)
    im.paste(strip, (PADG, PADG), Image.composite(strip, Image.new('RGBA', (sw, sh)), mk).getchannel('A'))
    cx = PADG + sw / 2
    p = eoc(prog(t, 3.75, 4.3))
    if p > 0:
        sp = faded(kicker, p)
        im.alpha_composite(sp, (int(cx - sp.width / 2), int(PADG + (58 + (1 - p) * 10) * SS - sp.height / 2)))
    tot = sum(adv) - 3 * SS * 3
    x = cx - tot / 2
    for i, sp in enumerate(dsp):
        p = prog(t, 3.85 + i * 0.12, 3.85 + i * 0.12 + 0.55)
        if p > 0:
            sc = max(0.02, eob(p, 2.2))
            spr = sp.resize((max(1, int(sp.width * sc)), max(1, int(sp.height * sc))), Image.BICUBIC)
            gx = x + f_year.getbbox(DIG[i])[0] + sp.width / 2
            im.alpha_composite(spr, (int(gx - spr.width / 2), int(PADG + 172 * SS - spr.height / 2)))
        x += adv[i] - 3 * SS
    # hands holding the sign
    for (k, ox) in GRIPS:
        grip(d, PADG + (ox - SIGN_X) * SS, PADG, BODY[k])
    for (k, side, oy) in SIDE:
        ex = PADG if side < 0 else PADG + sw
        side_grip(d, ex, PADG + (oy - SIGN_Y) * SS, BODY[k], side)
    _sign_cache[key] = im
    return im

def sign_motion(t):
    pe = prog(t, 2.95, 3.95)
    rise = (1 - eob(pe, 1.3)) * 620
    dy = 4 * math.sin(2 * math.pi * 0.55 * t + 1.5)
    for t0 in HOPS:
        p = prog(t, t0 + 0.25, t0 + 1.2)
        if 0 < p < 1: dy -= 18 * math.sin(math.pi * p) ** 2
    rot = 1.5 * math.sin(2 * math.pi * 0.33 * t + 0.4)
    return rise + dy, rot

# ---------- waving arms (come out from behind the sign) ----------
# character, base x (output), lean (deg, + = to the right), phase
WAVERS = []   # pas de coucou
ARM_L, ARM_T = 235, 46

def draw_wave_arm(img, k, bx, lean, ph, t, base_y):
    grow = eoc(prog(t, 4.1 + ph * 0.12, 4.75 + ph * 0.12))
    if grow <= 0: return
    ang = lean + 11 * math.sin(2 * math.pi * 1.25 * t + ph)          # wave from the shoulder
    wr = 16 * math.sin(2 * math.pi * 1.25 * t + ph - 0.9)            # the hand follows a bit later
    a = math.radians(ang)
    L = ARM_L * (0.35 + 0.65 * grow)
    tx, ty = bx + L * math.sin(a), base_y - L * math.cos(a)
    col = BODY[k]
    lay = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for wdt, c in ((ARM_T + 5, LINE), (ARM_T, col)):
        d.line([bx * SS, base_y * SS, tx * SS, ty * SS], fill=c, width=int(wdt * SS))
    # open hand waving: palm + four spread fingers + thumb
    hand = Image.new('RGBA', (130 * SS, 150 * SS), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hand)
    cxh, cyh = 65 * SS, 92 * SS
    hh = 40
    def blob(box, rad, fillc):
        hd.rounded_rectangle([v * SS if i % 2 == 0 else v * SS for i, v in enumerate(box)], radius=rad * SS, fill=fillc)
    shapes = []
    for j, (dx, ln, rot) in enumerate([(-16, 30, -16), (-5, 36, -5), (6, 35, 5), (16, 29, 16)]):
        shapes.append((dx, ln, rot))
    for pass_, (o, c) in enumerate(((2.4, LINE), (0, col))):
        for (dx, ln, rot) in shapes:
            f = Image.new('RGBA', (30 * SS, 60 * SS), (0, 0, 0, 0))
            ImageDraw.Draw(f).rounded_rectangle([(9 - o) * SS, (8 - o) * SS, (21 + o) * SS, (8 + ln + o) * SS], radius=(6 + o) * SS, fill=c)
            f = f.rotate(-rot, resample=Image.BICUBIC, center=(15 * SS, (8 + ln) * SS))
            hand.alpha_composite(f, (int(cxh + dx * SS - 15 * SS), int(cyh - 22 * SS - (8 + ln) * SS + 6 * SS)))
        hd.ellipse([cxh - (24 + o) * SS, cyh - (26 + o) * SS, cxh + (24 + o) * SS, cyh + (20 + o) * SS], fill=c)
        th = Image.new('RGBA', (60 * SS, 30 * SS), (0, 0, 0, 0))
        ImageDraw.Draw(th).rounded_rectangle([(6 - o) * SS, (9 - o) * SS, (38 + o) * SS, (21 + o) * SS], radius=(6 + o) * SS, fill=c)
        th = th.rotate(35, resample=Image.BICUBIC, center=(38 * SS, 15 * SS))
        hand.alpha_composite(th, (int(cxh - 58 * SS), int(cyh - 10 * SS)))
    hand = hand.rotate(-(ang + wr), resample=Image.BICUBIC, center=(cxh, cyh + 14 * SS))
    lay.alpha_composite(hand, (int(tx * SS - cxh), int(ty * SS - cyh - 14 * SS)))
    img.alpha_composite(lay)

# ---------- fireworks ----------
rng = random.Random(27)
FW_COLS = [YELLOW, PINK, ORANGE, GREEN, WHITE, (255, 214, 120), RED]
bursts = []
t = 2.7
side = 0
while t < 8.4:
    if side == 0: x = rng.uniform(90, 250)
    elif side == 1: x = rng.uniform(830, 990)
    else: x = rng.uniform(380, 700)
    y = rng.uniform(330, 400) if side == 2 else rng.uniform(300, 430)
    c1, c2 = rng.sample(FW_COLS, 2)
    parts = []
    n = rng.randint(64, 80)
    for j in range(n):
        ang = 2 * math.pi * j / n + rng.uniform(-0.06, 0.06)
        parts.append((ang, rng.uniform(0.55, 1.0) * rng.uniform(300, 380), c1 if j % 3 else c2))
    bursts.append(dict(t=t, x=x, y=y, parts=parts, life=rng.uniform(1.4, 1.8)))
    t += rng.uniform(0.38, 0.6)
    side = (side + 1) % 3 if rng.random() < 0.8 else rng.randint(0, 1)

def fw_pos(b, ang, sp, tt):
    kd = 1.9
    dist = sp / kd * (1 - math.exp(-kd * tt))
    return b['x'] + math.cos(ang) * dist, b['y'] + math.sin(ang) * dist + 38 * tt * tt

# sample points on the EDLC pictogram
FR = 88                       # pictogram arm radius (output px)
FCX, FCY = W / 2, 318
FIN_T = 8.95                  # burst time
def picto_points():
    pts = []
    rr = random.Random(7)
    R, r = FR, FR * P_r / P_R
    hr, dy = FR * P_HEAD / P_R, FR * P_LEGS / P_R
    def ring(cy, a0, a1, n):
        for _ in range(n):
            a = math.radians(rr.uniform(a0, a1)); rad = math.sqrt(rr.uniform(r * r, R * R))
            pts.append((FCX + rad * math.cos(a), cy + rad * math.sin(a)))
    ring(FCY, 0, 180, 230)
    ring(FCY + dy, 180, 360, 230)
    for _ in range(105):
        a = rr.uniform(0, 2 * math.pi); rad = hr * math.sqrt(rr.random())
        pts.append((FCX + rad * math.cos(a), FCY + rad * math.sin(a)))
    return pts
PPTS = picto_points()
BX, BY = FCX, FCY + 70
prr = random.Random(11)
PSEED = [(prr.uniform(0, 6.28), prr.uniform(0.7, 1.3), prr.choice([WHITE, WHITE, (255, 226, 150), YELLOW, PINK]))
         for _ in PPTS]

def finale_layer(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rt = t - (FIN_T - 0.55)
    if 0 < rt < 0.55:                        # rocket
        p = eoc(rt / 0.55)
        ry = lerp(H * 0.66, BY, p)
        d.line([BX, ry + 60, BX, ry], fill=(255, 236, 200, 230), width=4)
        d.ellipse([BX - 4, ry - 4, BX + 4, ry + 4], fill=(255, 255, 240, 255))
    tt = t - FIN_T
    if tt <= 0: return lay if rt > 0 else None
    if tt < 0.18:
        rr_ = 46 * (1 - tt / 0.18)
        d.ellipse([BX - rr_, BY - rr_, BX + rr_, BY + rr_], fill=(255, 250, 230, 230))
    fade = 1 - prog(tt, 1.25, 1.75)
    if fade <= 0: return lay
    for (tx, ty), (ph, spd, c) in zip(PPTS, PSEED):
        # explode outwards, then gather into the pictogram
        p = eoc(prog(tt, 0.0, 0.75 * spd))
        ox = BX + (tx - BX) * 1.9 + 40 * math.cos(ph)
        oy = BY + (ty - BY) * 1.9 + 40 * math.sin(ph)
        if tt < 0.25:
            q = eoc(tt / 0.25); x, y = lerp(BX, ox, q), lerp(BY, oy, q)
        else:
            q = eio(prog(tt, 0.25, 0.25 + 0.6 * spd)); x, y = lerp(ox, tx, q), lerp(oy, ty, q)
        y += 26 * prog(tt, 1.2, 1.75) ** 2                   # sparkles start to fall
        tw = 0.55 + 0.45 * math.sin(tt * 24 + ph * 5)
        a = int(255 * fade * tw)
        sz = 2.6 if tt > 0.8 else 3.2
        d.ellipse([x - sz, y - sz, x + sz, y + sz], fill=c + (a,))
    return lay

def fireworks_layer(t, alpha=1.0):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    any_ = False
    for b in bursts:
        # rocket trail
        rt = t - (b['t'] - 0.45)
        if 0 < rt < 0.45:
            p = eoc(rt / 0.45)
            ry = lerp(H * 0.62, b['y'], p)
            d.line([b['x'], ry + 40, b['x'], ry], fill=(255, 236, 200, int(200 * alpha)), width=3)
            any_ = True
        tt = t - b['t']
        if tt <= 0 or tt > b['life']: continue
        any_ = True
        fade = (1 - tt / b['life']) ** 1.2 * alpha
        if tt < 0.12:   # flash
            rr = 22 * (1 - tt / 0.12)
            d.ellipse([b['x'] - rr, b['y'] - rr, b['x'] + rr, b['y'] + rr], fill=(255, 250, 230, int(220 * alpha)))
        for (ang, sp, c) in b['parts']:
            x1, y1 = fw_pos(b, ang, sp, tt)
            x0, y0 = fw_pos(b, ang, sp, max(0, tt - 0.24))
            tw = 0.6 + 0.4 * math.sin(tt * 30 + ang * 7) if tt > b['life'] * 0.55 else 1
            a = int(255 * fade * tw)
            d.line([x0, y0, x1, y1], fill=c + (a,), width=4)
            d.ellipse([x1 - 3, y1 - 3, x1 + 3, y1 + 3], fill=(255, 255, 240, a))
    fin = finale_layer(t)
    if fin is not None:
        lay.alpha_composite(fin); any_ = True
    if not any_: return None
    glow = lay.filter(ImageFilter.GaussianBlur(9))
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.alpha_composite(glow); out.alpha_composite(glow); out.alpha_composite(lay)
    return out.resize((SW, SH), Image.BILINEAR)

# ---------- decorative brand arcs ----------
DECO = [(W + 40, -40, 230, 158, GREEN, 90, 5, 2.75),
        (-40, 520, 120, 82, ORANGE, 270, 6, 2.9),
        (W + 20, 560, 90, 60, PINK, 180, -7, 3.05),
        (72, 120, 44, 28, YELLOW, 0, -8, 3.15)]
IRIS = [YELLOW, ORANGE, PINK, GREEN, RED, NAVY_C]
IRIS_T0, IRIS_STEP, IRIS_DUR = 1.30, 0.11, 0.95
RMAX = math.hypot(W, H) * 0.62
END_T = 10.45        # white iris to the end card

def render(t):
    if t >= END_T + 0.62:
        return render_end(t)
    img = Image.new('RGBA', (SW, SH), WHITE + (255,))
    # background revealed by the colour iris
    cx0, cy0 = PIC_MID
    full = prog(t, IRIS_T0 + 5 * IRIS_STEP + IRIS_DUR, 99) > 0
    if full:
        img = BG.copy()
    else:
        d = ImageDraw.Draw(img)
        for i, col in enumerate(IRIS):
            p = prog(t, IRIS_T0 + i * IRIS_STEP, IRIS_T0 + i * IRIS_STEP + IRIS_DUR)
            if p <= 0: continue
            rr = eio(p) * RMAX
            if col == NAVY_C:
                m = Image.new('L', (SW, SH), 0)
                ImageDraw.Draw(m).ellipse([(cx0 - rr) * SS, (cy0 - rr) * SS, (cx0 + rr) * SS, (cy0 + rr) * SS], fill=255)
                img.paste(BG, (0, 0), m)
            else:
                d.ellipse([(cx0 - rr) * SS, (cy0 - rr) * SS, (cx0 + rr) * SS, (cy0 + rr) * SS], fill=col)
    d = ImageDraw.Draw(img)
    for (ax, ay, R, r, col, a0, spd, ts) in DECO:
        p = eoc(prog(t, ts, ts + 0.9))
        if p <= 0: continue
        ang, e = a0 + spd * (t - ts), 180 * p
        m = Image.new('L', (SW, SH), 0); md = ImageDraw.Draw(m)
        md.pieslice([(ax - R) * SS, (ay - R) * SS, (ax + R) * SS, (ay + R) * SS], ang, ang + e, fill=255)
        md.pieslice([(ax - r) * SS, (ay - r) * SS, (ax + r) * SS, (ay + r) * SS], ang - 2, ang + e + 2, fill=0)
        img.paste(Image.new('RGBA', (SW, SH), col + (255,)), (0, 0), m)

    fw = fireworks_layer(t)
    if fw is not None: img.alpha_composite(fw)

    # top message
    for j, sp in enumerate(top_lines):
        p = eoc(prog(t, 3.5 + j * 0.12, 4.1 + j * 0.12))
        if p > 0:
            img.alpha_composite(faded(sp, p * 0.95), (int((SW - sp.width) / 2), int((214 + j * 40 + (1 - p) * 12) * SS - sp.height / 2)))

    if t > 2.85:
        sdy, srot = sign_motion(t)
        for k in ORDER:
            c = chars[k]
            img.alpha_composite(c['sp'], (int(CROWD_X * SS + c['ox']), int(CROWD_Y * SS + c['oy'] + char_dy(k, t) * SS)))
        for (k, bx, lean, ph) in WAVERS:
            draw_wave_arm(img, k, bx, lean, ph, t, SIGN_Y + 60 + char_dy(k, t))
        sp = sign_sprite(t)
        spr = sp.rotate(srot, resample=Image.BICUBIC)
        scx, scy = (SIGN_X + SIGN_W / 2) * SS, (SIGN_Y + SIGN_H / 2 + sdy) * SS
        img.alpha_composite(spr, (int(scx - spr.width / 2), int(scy - spr.height / 2)))

    # pictogram intro -> top logo (white)
    arms = eio(prog(t, 0.30, 0.95)); legs = eio(prog(t, 0.60, 1.25))
    head = eob(prog(t, 0.05, 0.55), 2.2)
    col = lerpc(RED, WHITE, eio(prog(t, 1.75, 2.15)))
    m = eio(prog(t, 2.15, 3.0))
    pl = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    draw_picto(pl, lerp(PI_CX, TOP['pcx'], m), lerp(PI_CY, TOP['pcy'], m), lerp(PI_R, TOP['pr'], m), arms, legs, head, col)
    img.alpha_composite(pl)
    w = eoc(prog(t, 2.8, 3.5))
    if w > 0:
        li = TOP['img']; lw = int(li.width * w)
        if lw > 0: img.alpha_composite(li.crop((0, 0, lw, li.height)), (int(TOP['x'] * SS), int(TOP['y'] * SS)))

    # white iris towards the end card
    p = prog(t, END_T, END_T + 0.62)
    if p > 0:
        rr = eio(p) * math.hypot(W, H) * 0.56
        ImageDraw.Draw(img).ellipse([(W / 2 - rr) * SS, (H / 2 - rr) * SS, (W / 2 + rr) * SS, (H / 2 + rr) * SS], fill=WHITE)
    return img.convert('RGB').resize((W, H), Image.LANCZOS)

def render_end(t):
    t0 = END_T + 0.62
    img = Image.new('RGBA', (SW, SH), WHITE + (255,))
    # red pictogram draws itself, then the wordmark slides in
    lt = t - t0
    arms = eio(prog(lt, 0.10, 0.60)); legs = eio(prog(lt, 0.30, 0.80))
    head = eob(prog(lt, 0.0, 0.40), 2.2)
    pl = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    draw_picto(pl, END['pcx'], END['pcy'], END['pr'], arms, legs, head, RED)
    img.alpha_composite(pl)
    w = eoc(prog(lt, 0.55, 1.2))
    if w > 0:
        li = END['img']; lw = int(li.width * w)
        if lw > 0: img.alpha_composite(li.crop((0, 0, lw, li.height)), (int(END['x'] * SS), int(END['y'] * SS)))
    # brand bar + signature
    d = ImageDraw.Draw(img)
    BW, BH, GAP = 300, 7, 6
    seg = (BW - GAP * 5) / 6
    for i, c in enumerate([RED, ORANGE, YELLOW, GREEN, PINK, BLUE]):
        p = eoc(prog(lt, 1.0 + i * 0.06, 1.35 + i * 0.06))
        if p <= 0: continue
        x0 = W / 2 - BW / 2 + i * (seg + GAP)
        d.rounded_rectangle([x0 * SS, (612 - BH / 2) * SS, (x0 + seg * p) * SS, (612 + BH / 2) * SS], radius=BH / 2 * SS, fill=c)
    p = eoc(prog(lt, 1.2, 1.8))
    if p > 0:
        img.alpha_composite(faded(end_txt, p), (int((SW - end_txt.width) / 2), int((690 + (1 - p) * 16) * SS - end_txt.height / 2)))
    out = img.convert('RGB').resize((W, H), Image.LANCZOS)
    f = prog(t, T_TOTAL - 0.45, T_TOTAL)
    if f > 0:
        out = Image.blend(out, Image.new('RGB', out.size, WHITE), eio(f))
    return out

if __name__ == '__main__':
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            render(float(ts)).save(os.path.join(BASE, f'v8_{ts}.png'))
    else:
        for i in range(N):
            render(i / FPS).save(os.path.join(OUT, f'f{i:04d}.png'))
        print('frames', N)
