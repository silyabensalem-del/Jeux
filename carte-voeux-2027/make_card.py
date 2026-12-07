"""Carte de voeux EDLC 2027 - v3 : portrait 4:5, texte complet, personnages animés (la ola)."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, '..', 'images')
OUT = os.path.join(BASE, 'frames_v3')
os.makedirs(OUT, exist_ok=True)

W, H, SS = 1080, 1350, 2
SW, SH = W * SS, H * SS
FPS = 25
T_TOTAL = 11.0
N = int(T_TOTAL * FPS)

RED, ORANGE, YELLOW = (0xEF, 0x3F, 0x34), (0xF8, 0x94, 0x10), (0xFF, 0xCB, 0x1F)
BLUE, GREEN, PINK = (0x26, 0x40, 0x8F), (0x36, 0xB9, 0x95), (0xF5, 0x97, 0xB8)
WHITE = (255, 255, 255)

FD = '/usr/share/fonts/opentype/inter/'
f_year = ImageFont.truetype(FD + 'InterDisplay-Black.otf', 250 * SS)
f_kick = ImageFont.truetype(FD + 'Inter-SemiBold.otf', 30 * SS)
f_p1 = ImageFont.truetype(FD + 'Inter-SemiBold.otf', 31 * SS)
f_p2 = ImageFont.truetype(FD + 'Inter-Regular.otf', 29 * SS)
f_sig = ImageFont.truetype(FD + 'InterDisplay-Bold.otf', 40 * SS)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a))
def eoc(x): return 1 - (1 - x) ** 3
def eoq(x): return 1 - (1 - x) ** 5
def eio(x): return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eob(x, s=1.70158): return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def lerpc(c1, c2, x): return tuple(int(round(lerp(a, b, x))) for a, b in zip(c1, c2))

# ---------- logo (white, pictogram redrawn as vector) ----------
logo = Image.open(os.path.join(IMG, '3.png')).convert('RGBA')
la = np.array(logo)
la[..., :3] = 255
la[:262, :213, 3] = 0
logo = Image.fromarray(la)
LOGO_W = 340
ls = LOGO_W / logo.width
LOGO_H = round(logo.height * ls)
LOGO_X, LOGO_Y = (W - LOGO_W) / 2, 62
logo_s = logo.resize((LOGO_W * SS, LOGO_H * SS), Image.LANCZOS)

P_CX, P_CY, P_R, P_r, P_HEAD, P_LEGS = 123, 82, 77, 45, 36, 158
PF_R, PF_CX, PF_CY = P_R * ls, LOGO_X + P_CX * ls, LOGO_Y + P_CY * ls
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

# ---------- characters ----------
crowd = Image.open(os.path.join(IMG, '4.png')).convert('RGBA')
CROWD_W = 780
CROWD_H = round(crowd.height * CROWD_W / crowd.width)
CROWD_X, CROWD_Y = (W - CROWD_W) / 2, H - CROWD_H + 6
cs = np.array(crowd.resize((CROWD_W * SS, CROWD_H * SS), Image.LANCZOS))
PAD = 80 * SS   # bottom padding (edge replicated) so lifted columns never leave a gap
crowd_arr = np.concatenate([cs, np.repeat(cs[-1:], PAD, axis=0)], axis=0)
CH, CWs = crowd_arr.shape[:2]
rows = np.arange(CH)[:, None]
cols = np.arange(CWs)[None, :]

def crowd_frame(t):
    """returns RGBA sprite with 'la ola' applied: a smooth bump lifting each character in turn"""
    lift = np.zeros(CWs)
    xs = np.arange(CWs) / SS
    OLA_T0, OLA_P, OLA_D = 4.55, 2.6, 1.5
    if t > OLA_T0:
        ph = (t - OLA_T0) % OLA_P
        if ph < OLA_D:
            c = lerp(-170, CROWD_W + 170, ph / OLA_D)
            lift = 30 * np.exp(-((xs - c) ** 2) / (2 * 78 ** 2))
    shift = (lift * SS).astype(int)
    src = rows + shift[None, :]
    valid = src < CH
    out = crowd_arr[np.clip(src, 0, CH - 1), np.broadcast_to(cols, src.shape)]
    out[~valid] = 0
    return Image.fromarray(out)

# ---------- text ----------
def sprite(txt, font, color, spacing=0):
    widths = [font.getlength(c) for c in txt]
    tw = int(sum(widths) + spacing * (len(txt) - 1)) + 8
    asc, desc = font.getmetrics()
    im = Image.new('RGBA', (tw, asc + desc + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if spacing:
        x = 4
        for c, w in zip(txt, widths):
            d.text((x, 4), c, font=font, fill=color + (255,)); x += w + spacing
    else:
        d.text((4, 4), txt, font=font, fill=color + (255,))
    return im.crop(im.getbbox())

NNBSP = ' '
kicker = sprite('MEILLEURS VŒUX', f_kick, WHITE, spacing=11 * SS)
TEXT = [  # (sprite, centre y, start time, alpha)
    (sprite('Toute l’équipe d’Entrepreneurs de la Cité vous adresse', f_p1, WHITE), 652, 3.55, 1.0),
    (sprite('ses meilleurs vœux pour cette nouvelle année' + NNBSP + '!', f_p1, WHITE), 694, 3.67, 1.0),
    (sprite('Que 2027 soit une année riche en projets,', f_p2, WHITE), 768, 3.95, 0.86),
    (sprite('en réussites et en belles collaborations.', f_p2, WHITE), 808, 4.07, 0.86),
]
SIG = sprite('La force du collectif', f_sig, YELLOW)
SIG_Y, SIG_T = 884, 4.35

DIG = '2027'
dsp = [sprite(c, f_year, WHITE) for c in DIG]
adv = [f_year.getlength(c) for c in DIG]
trk = -4 * SS
YEAR_CY = 425
dh = max(s.height for s in dsp)
ytop = YEAR_CY * SS - dh // 2
tot = sum(adv) + trk * 3
dxs, x = [], SW / 2 - tot / 2
for i, c in enumerate(DIG):
    dxs.append(x + f_year.getbbox(c)[0]); x += adv[i] + trk
KICK_Y, BAR_Y = 268, 572

def faded(sp, a):
    s = sp.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * a))); return s

IRIS = [YELLOW, ORANGE, PINK, GREEN, RED, BLUE]
IRIS_T0, IRIS_STEP, IRIS_DUR = 1.30, 0.11, 0.95
RMAX = math.hypot(W, H) * 0.62
DECO = [  # cx, cy, R, r, colour, start angle, deg/s, appear time
    (W + 40, -40, 290, 198, GREEN, 90, 5, 2.75),
    (-50, H - 330, 230, 156, ORANGE, 270, 5, 2.9),
    (W + 10, 600, 92, 60, PINK, 180, -7, 3.05),
    (70, 190, 52, 33, YELLOW, 0, -8, 3.15)]

def render(t):
    img = Image.new('RGBA', (SW, SH), WHITE + (255,))
    d = ImageDraw.Draw(img)
    cx0, cy0 = PIC_MID
    for i, col in enumerate(IRIS):
        p = prog(t, IRIS_T0 + i * IRIS_STEP, IRIS_T0 + i * IRIS_STEP + IRIS_DUR)
        if p <= 0: continue
        rr = eio(p) * RMAX
        d.ellipse([(cx0 - rr) * SS, (cy0 - rr) * SS, (cx0 + rr) * SS, (cy0 + rr) * SS], fill=col)

    deco = Image.new('L', (SW, SH), 0)
    for (ax, ay, R, r, col, a0, spd, ts) in DECO:
        p = eoc(prog(t, ts, ts + 0.9))
        if p <= 0: continue
        ang, e = a0 + spd * (t - ts), 180 * p
        m = Image.new('L', (SW, SH), 0); md = ImageDraw.Draw(m)
        md.pieslice([(ax - R) * SS, (ay - R) * SS, (ax + R) * SS, (ay + R) * SS], ang, ang + e, fill=255)
        md.pieslice([(ax - r) * SS, (ay - r) * SS, (ax + r) * SS, (ay + r) * SS], ang - 2, ang + e + 2, fill=0)
        img.paste(Image.new('RGBA', (SW, SH), col + (255,)), (0, 0), m)

    # white hill (brand arc) behind the characters
    p = eoc(prog(t, 3.0, 3.9))
    if p > 0:
        hcx, hcy, rx, ry = W / 2, H + 300, 920, 300 + H - 918
        hcy += (1 - p) * (ry + 20 - 300)
        d.ellipse([(hcx - rx) * SS, (hcy - ry) * SS, (hcx + rx) * SS, (hcy + ry) * SS], fill=WHITE)
    # characters: rise in, then la ola
    p = prog(t, 3.2, 4.25)
    if p > 0:
        y = CROWD_Y + (1 - eob(p, 1.2)) * (CROWD_H + 40)
        img.alpha_composite(crowd_frame(t), (int(CROWD_X * SS), int(y * SS)))

    # pictogram (intro kept), turns white, travels into the logo
    arms = eio(prog(t, 0.30, 0.95))
    legs = eio(prog(t, 0.60, 1.25))
    head = eob(prog(t, 0.05, 0.55), 2.2)
    col = lerpc(RED, WHITE, eio(prog(t, 1.75, 2.15)))
    m = eio(prog(t, 2.15, 3.0))
    pl = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    draw_picto(pl, lerp(PI_CX, PF_CX, m), lerp(PI_CY, PF_CY, m), lerp(PI_R, PF_R, m), arms, legs, head, col)
    img.alpha_composite(pl)

    w = eoc(prog(t, 2.8, 3.5))
    if w > 0:
        lw = int(logo_s.width * w)
        if lw > 0:
            img.alpha_composite(logo_s.crop((0, 0, lw, logo_s.height)), (int(LOGO_X * SS), int(LOGO_Y * SS)))

    p = eoc(prog(t, 2.45, 3.1))
    if p > 0:
        img.alpha_composite(faded(kicker, p), (int((SW - kicker.width) / 2),
                            int((KICK_Y + (1 - p) * 18) * SS - kicker.height / 2)))
    clip = ytop + dh + 4 * SS
    for i, sp in enumerate(dsp):
        p = prog(t, 2.55 + i * 0.09, 2.55 + i * 0.09 + 0.85)
        if p <= 0: continue
        y = int(ytop + (1 - eoq(p)) * dh * 1.05)
        vis = int(clip - y)
        if vis > 0:
            img.alpha_composite(sp.crop((0, 0, sp.width, min(sp.height, vis))), (int(dxs[i]), y))
    BW, BH, GAP = 330, 8, 6
    seg = (BW - GAP * 5) / 6
    for i, c in enumerate([RED, ORANGE, YELLOW, GREEN, PINK, WHITE]):
        p = eoc(prog(t, 3.15 + i * 0.07, 3.5 + i * 0.07))
        if p <= 0: continue
        x0 = W / 2 - BW / 2 + i * (seg + GAP)
        d.rounded_rectangle([x0 * SS, (BAR_Y - BH / 2) * SS, (x0 + seg * p) * SS, (BAR_Y + BH / 2) * SS],
                            radius=BH / 2 * SS, fill=c)
    for sp, yy, t0, al in TEXT + [(SIG, SIG_Y, SIG_T, 1.0)]:
        p = eoc(prog(t, t0, t0 + 0.6))
        if p <= 0: continue
        img.alpha_composite(faded(sp, p * al), (int((SW - sp.width) / 2),
                            int((yy + (1 - p) * 14) * SS - sp.height / 2)))

    out = img.convert('RGB').resize((W, H), Image.LANCZOS)
    f = prog(t, T_TOTAL - 0.5, T_TOTAL)
    if f > 0:
        out = Image.blend(out, Image.new('RGB', out.size, WHITE), eio(f))
    return out

if __name__ == '__main__':
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            render(float(ts)).save(os.path.join(BASE, f'v3_{ts}.png'))
    else:
        for i in range(N):
            render(i / FPS).save(os.path.join(OUT, f'f{i:04d}.png'))
        print('frames', N)
