"""Carte de voeux EDLC 2027 - v7 : les personnages de la charte tiennent une pancarte de voeux."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, '..', 'images')
SEG = os.path.join(BASE, 'seg')
OUT = os.path.join(BASE, 'frames_v7')
os.makedirs(OUT, exist_ok=True)

W = H = 1080
SS = 2
SW, SH = W * SS, H * SS
FPS = 25
T_TOTAL = 11.0
N = int(T_TOTAL * FPS)

RED, ORANGE, YELLOW = (0xEF, 0x3F, 0x34), (0xF8, 0x94, 0x10), (0xFF, 0xCB, 0x1F)
BLUE, GREEN, PINK = (0x26, 0x40, 0x8F), (0x36, 0xB9, 0x95), (0xF5, 0x97, 0xB8)
WHITE = (255, 255, 255)

FD = '/usr/share/fonts/opentype/inter/'
f_year = ImageFont.truetype(FD + 'InterDisplay-Black.otf', 190 * SS)
f_kick = ImageFont.truetype(FD + 'Inter-SemiBold.otf', 27 * SS)
f_p2 = ImageFont.truetype(FD + 'Inter-Medium.otf', 27 * SS)
f_sig = ImageFont.truetype(FD + 'InterDisplay-Bold.otf', 36 * SS)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a))
def eoc(x): return 1 - (1 - x) ** 3
def eoq(x): return 1 - (1 - x) ** 5
def eio(x): return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eob(x, s=1.70158): return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def lerpc(c1, c2, x): return tuple(int(round(lerp(a, b, x))) for a, b in zip(c1, c2))

# ---------- logo ----------
logo = Image.open(os.path.join(IMG, '3.png')).convert('RGBA')
la = np.array(logo); la[..., :3] = 255; la[:262, :213, 3] = 0
logo = Image.fromarray(la)
LOGO_W = 300
ls = LOGO_W / logo.width
LOGO_H = round(logo.height * ls)
LOGO_X, LOGO_Y = (W - LOGO_W) / 2, 42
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


# ---------- characters (original illustration, one layer each) ----------
NAMES = ['blue', 'yellow', 'green', 'orange', 'pink', 'red']
ORDER = [int(k) for k in np.load(os.path.join(SEG, 'order.npy'))]   # back -> front
BODY = [(50, 62, 129), (254, 203, 38), (0, 186, 150), (248, 148, 30), (255, 149, 180), (238, 60, 51)]
SRC_W, SRC_H = 495, 271
CROWD_W = 820
cscale = CROWD_W / SRC_W
K = cscale * SS
SIGN_W, SIGN_H = 850, 560
SIGN_X, SIGN_Y = (W - SIGN_W) / 2, 462          # rest position (top-left), output px
CUT = 100                                         # native y hidden by the sign top
CROWD_X = (W - CROWD_W) / 2
CROWD_Y = SIGN_Y - CUT * cscale
chars = []
for k, nm in enumerate(NAMES):
    im = Image.open(os.path.join(SEG, f'char_{k}_{nm}.png')).convert('RGBA')
    im = im.crop((0, 0, SRC_W, CUT + 22))              # only what can peek above the sign
    big = im.resize((round(SRC_W * K), round((CUT + 22) * K)), Image.LANCZOS)
    x0, y0, x1, y1 = big.getbbox()
    chars.append(dict(sp=big.crop((x0, y0, x1, y1)), ox=x0, oy=y0))
# hands gripping the sign: (character, native x)
HANDS = [(0, 34), (0, 84), (1, 112), (1, 146), (2, 176), (2, 232), (3, 254), (3, 306),
         (4, 326), (4, 366), (5, 414), (5, 472)]
PHASE = [0.0, 1.9, 0.8, 2.7, 1.4, 3.3]

def sm(x): return x * x * (3 - 2 * x)
def char_motion(i, t):
    """smooth, continuous: breathing bob + a cheerful 'ola' every few seconds"""
    dy = 7 * math.sin(2 * math.pi * 0.62 * t + PHASE[i])
    rot = 2.2 * math.sin(2 * math.pi * 0.47 * t + PHASE[i] * 1.3)
    for t0 in (4.6, 7.4):                         # two waves left -> right
        p = prog(t, t0 + i * 0.16, t0 + i * 0.16 + 0.9)
        if 0 < p < 1:
            dy -= 34 * math.sin(math.pi * p) ** 2
            rot += 4 * math.sin(2 * math.pi * p) * (1 if i % 2 else -1)
    return dy, rot

def sign_motion(t):
    pe = prog(t, 2.85, 3.85)
    rise = (1 - eob(pe, 1.25)) * 640
    dy = 5 * math.sin(2 * math.pi * 0.5 * t)
    rot = 1.4 * math.sin(2 * math.pi * 0.36 * t + 0.6)
    for t0 in (4.6, 7.4):                          # the sign is lifted with the wave
        p = prog(t, t0 + 0.3, t0 + 1.5)
        if 0 < p < 1: dy -= 16 * math.sin(math.pi * p) ** 2
    return rise + dy, rot

# ---------- text on the sign ----------
f_kick = ImageFont.truetype(FD + 'Inter-SemiBold.otf', 30 * SS)
f_year = ImageFont.truetype(FD + 'InterDisplay-Black.otf', 200 * SS)
f_p2 = ImageFont.truetype(FD + 'Inter-Medium.otf', 27 * SS)
f_sig = ImageFont.truetype(FD + 'InterDisplay-Bold.otf', 38 * SS)
INKT = (0x3A, 0x3F, 0x4F)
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

kicker = sprite('MEILLEURS VŒUX', f_kick, BLUE, spacing=10 * SS)
DIG = '2027'; DCOL = [BLUE, GREEN, ORANGE, RED]
dsp = [sprite(ch, f_year, c) for ch, c in zip(DIG, DCOL)]
adv = [f_year.getlength(ch) for ch in DIG]
lines = [sprite('Que 2027 soit une année riche en projets,', f_p2, INKT),
         sprite('en réussites et en belles collaborations.', f_p2, INKT)]
sig = sprite('La force du collectif', f_sig, RED)
PADG = 40 * SS          # margin around the sign sprite (for rotation)

def sign_sprite(t):
    sw, sh = SIGN_W * SS, SIGN_H * SS
    im = Image.new('RGBA', (sw + 2 * PADG, sh + 2 * PADG), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # soft shadow + card
    d.rounded_rectangle([PADG + 10 * SS, PADG + 14 * SS, PADG + sw + 10 * SS, PADG + sh + 14 * SS],
                        radius=30 * SS, fill=(20, 33, 80, 120))
    d.rounded_rectangle([PADG, PADG, PADG + sw, PADG + sh], radius=30 * SS, fill=WHITE)
    cx = PADG + sw / 2
    def put(sp, cy, a=1.0, dy=0.0, scale=1.0):
        if a <= 0: return
        if scale != 1.0:
            sp = sp.resize((max(1, int(sp.width * scale)), max(1, int(sp.height * scale))), Image.BICUBIC)
        im.alpha_composite(faded(sp, a) if a < 1 else sp,
                           (int(cx - sp.width / 2), int(PADG + (cy + dy) * SS - sp.height / 2)))
    p = eoc(prog(t, 3.45, 4.0)); put(kicker, 82, p, (1 - p) * 12)
    # digits pop in one by one
    tot = sum(adv) - 3 * SS * 3
    x = cx - tot / 2
    for i, sp in enumerate(dsp):
        p = prog(t, 3.6 + i * 0.12, 3.6 + i * 0.12 + 0.5)
        if p > 0:
            sc = max(0.01, eob(p, 2.0))
            spr = sp.resize((max(1, int(sp.width * sc)), max(1, int(sp.height * sc))), Image.BICUBIC)
            gx = x + f_year.getbbox(DIG[i])[0] + sp.width / 2
            # gentle individual bounce while holding
            by = 4 * math.sin(2 * math.pi * 0.8 * t + i * 0.9) * prog(t, 4.4, 5.0)
            im.alpha_composite(spr, (int(gx - spr.width / 2), int(PADG + (222 + by) * SS - spr.height / 2)))
        x += adv[i] - 3 * SS
    BW, BH, GAP = 300, 7, 6
    seg = (BW - GAP * 5) / 6
    for i, c in enumerate([RED, ORANGE, YELLOW, GREEN, PINK, BLUE]):
        p = eoc(prog(t, 4.0 + i * 0.06, 4.35 + i * 0.06))
        if p <= 0: continue
        x0 = cx / SS - BW / 2 + i * (seg + GAP)
        d.rounded_rectangle([x0 * SS, PADG + (338 - BH / 2) * SS, (x0 + seg * p) * SS, PADG + (338 + BH / 2) * SS],
                            radius=BH / 2 * SS, fill=c)
    for j, ln in enumerate(lines):
        p = eoc(prog(t, 4.15 + j * 0.12, 4.7 + j * 0.12)); put(ln, 392 + j * 38, p, (1 - p) * 10)
    p = eoc(prog(t, 4.45, 5.05)); put(sig, 488, p, (1 - p) * 10)
    return im

def hand_shape(col):
    w, h = 40 * SS, 58 * SS
    im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, 4 + w, 4 + h], radius=19 * SS, fill=col + (255,))
    for j in range(3):   # fingers curled over the sign, as in the brand drawings
        fx = 4 + w * (0.27 + 0.23 * j)
        d.line([fx, 4 + h * 0.45, fx, 4 + h * 0.86], fill=(11, 26, 58), width=int(2.2 * SS))
    return im
HAND_SP = [hand_shape(c) for c in BODY]

def rot_pt(x, y, cx, cy, deg):
    a = math.radians(-deg)
    return cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)

IRIS = [YELLOW, ORANGE, PINK, GREEN, RED, BLUE]
IRIS_T0, IRIS_STEP, IRIS_DUR = 1.30, 0.11, 0.95
RMAX = math.hypot(W, H) * 0.62
DECO = [
    (W + 40, -40, 250, 170, GREEN, 90, 5, 2.75),
    (-30, 330, 110, 74, ORANGE, 270, 6, 2.9),
    (W + 10, 300, 80, 52, PINK, 180, -7, 3.05),
    (70, 150, 46, 29, YELLOW, 0, -8, 3.15)]

def render(t):
    img = Image.new('RGBA', (SW, SH), WHITE + (255,))
    d = ImageDraw.Draw(img)
    cx0, cy0 = PIC_MID
    for i, col in enumerate(IRIS):
        p = prog(t, IRIS_T0 + i * IRIS_STEP, IRIS_T0 + i * IRIS_STEP + IRIS_DUR)
        if p <= 0: continue
        rr = eio(p) * RMAX
        d.ellipse([(cx0 - rr) * SS, (cy0 - rr) * SS, (cx0 + rr) * SS, (cy0 + rr) * SS], fill=col)
    for (ax, ay, R, r, col, a0, spd, ts) in DECO:
        p = eoc(prog(t, ts, ts + 0.9))
        if p <= 0: continue
        ang, e = a0 + spd * (t - ts), 180 * p
        m = Image.new('L', (SW, SH), 0); md = ImageDraw.Draw(m)
        md.pieslice([(ax - R) * SS, (ay - R) * SS, (ax + R) * SS, (ay + R) * SS], ang, ang + e, fill=255)
        md.pieslice([(ax - r) * SS, (ay - r) * SS, (ax + r) * SS, (ay + r) * SS], ang - 2, ang + e + 2, fill=0)
        img.paste(Image.new('RGBA', (SW, SH), col + (255,)), (0, 0), m)

    sdy, srot = sign_motion(t)
    if t > 2.85:
        # soft white halo behind the group (keeps the blue character readable)
        p = eoc(prog(t, 2.85, 3.7))
        hy = 250 + (1 - p) * 700
        d.ellipse([(W / 2 - 600) * SS, hy * SS, (W / 2 + 600) * SS, (hy + 1300) * SS], fill=(236, 240, 250))
        # characters behind the sign
        for k in ORDER:
            c = chars[k]
            cdy, crot = char_motion(k, t)
            sp = c['sp']
            if abs(crot) > 0.05:
                sp = sp.rotate(crot, resample=Image.BICUBIC, center=(sp.width / 2, sp.height))
            img.alpha_composite(sp, (int(CROWD_X * SS + c['ox']), int(CROWD_Y * SS + c['oy'] + (cdy + sdy) * SS)))
        # the sign
        ss_ = sign_sprite(t)
        ssr = ss_.rotate(srot, resample=Image.BICUBIC)
        scx, scy = (SIGN_X + SIGN_W / 2) * SS, (SIGN_Y + SIGN_H / 2 + sdy) * SS
        img.alpha_composite(ssr, (int(scx - ssr.width / 2), int(scy - ssr.height / 2)))
        # hands, attached to the top edge of the sign
        for (k, nx) in HANDS:
            hx = (CROWD_X + nx * cscale) * SS
            cdy, _ = char_motion(k, t)
            hy_ = (SIGN_Y + 4 + sdy + 0.25 * min(0, cdy)) * SS
            px, py = rot_pt(hx, hy_, scx, scy, srot)
            hs = HAND_SP[k].rotate(srot, resample=Image.BICUBIC, expand=True)
            img.alpha_composite(hs, (int(px - hs.width / 2), int(py - hs.height * 0.42)))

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

    out = img.convert('RGB').resize((W, H), Image.LANCZOS)
    f = prog(t, T_TOTAL - 0.5, T_TOTAL)
    if f > 0:
        out = Image.blend(out, Image.new('RGB', out.size, WHITE), eio(f))
    return out

if __name__ == '__main__':
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            render(float(ts)).save(os.path.join(BASE, f'v7_{ts}.png'))
    else:
        for i in range(N):
            render(i / FPS).save(os.path.join(OUT, f'f{i:04d}.png'))
        print('frames', N)
