"""Carte de voeux EDLC 2027 - v4 : format carré, personnages animés individuellement."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, '..', 'images')
SEG = os.path.join(BASE, 'seg')
OUT = os.path.join(BASE, 'frames_v6')
os.makedirs(OUT, exist_ok=True)

W = H = 1080
SS = 2
SW, SH = W * SS, H * SS
FPS = 25
T_TOTAL = 10.6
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

# ---------- characters: original illustration, one layer each + articulated arms ----------
NAMES = ['blue', 'yellow', 'green', 'orange', 'pink', 'red']
ORDER = [int(k) for k in np.load(os.path.join(SEG, 'order.npy'))]   # back -> front
OWN = np.load(os.path.join(SEG, 'own.npy'))
BODY = [(50, 62, 129), (254, 203, 38), (0, 186, 150), (248, 148, 30), (255, 149, 180), (238, 60, 51)]
CROWD_W = 790
SRC_W, SRC_H = 495, 271
cscale = CROWD_W / SRC_W
CROWD_H = round(SRC_H * cscale)
CROWD_X, CROWD_Y = (W - CROWD_W) / 2, H - CROWD_H + 4
K = cscale * SS                      # native px -> supersampled px
PADS = 70 * SS
# arm polygons (native px of 4.png), pivot (shoulder / elbow), raise direction (+1 = to the right)
ARMS = {
    1: dict(poly=[(112,90),(98,98),(80,122),(62,160),(46,205),(46,228),(54,252),(64,264),(80,264),(84,250),(92,190),(100,140),(110,112)],
            piv=(104, 110), side=-1, up=150),
    2: dict(poly=[(204,96),(224,100),(240,120),(248,150),(250,200),(246,240),(238,262),(220,264),(208,258),(209,240),(212,200),(213,135),(206,112)],
            piv=(221, 112), side=1, up=150),
    4: dict(poly=[(300,148),(294,170),(294,210),(296,252),(305,262),(320,262),(334,252),(331,200),(328,150)],
            piv=(312, 158), side=-1, up=145),
    5: dict(poly=[(444,58),(470,58),(484,85),(491,125),(491,160),(478,200),(462,236),(450,260),(430,262),(416,252),(422,222),(440,170),(458,112),(450,80)],
            piv=(460, 84), side=1, up=178),
}
def poly_mask(poly, w, h, scale=4):
    m = Image.new('L', (w * scale, h * scale), 0)
    ImageDraw.Draw(m).polygon([(x * scale, y * scale) for x, y in poly], fill=255)
    return np.array(m.resize((w, h), Image.LANCZOS)).astype(float) / 255

def up(arr):
    return np.array(Image.fromarray(arr).resize((round(SRC_W * K), round(SRC_H * K)), Image.LANCZOS))

chars = []
for k, nm in enumerate(NAMES):
    L = np.array(Image.open(os.path.join(SEG, f'char_{k}_{nm}.png')).convert('RGBA'))
    arm = None
    if k in ARMS:
        cfg = ARMS[k]
        pm = poly_mask(cfg['poly'], SRC_W, SRC_H)
        A = L.copy().astype(float)
        A[..., 3] = A[..., 3] * pm * (OWN == k)
        # body behind the arm: flat body colour inside the silhouette
        Bf = L.astype(float)
        inside = (L[..., 3] > 0) & (pm > 0.01)
        for c in range(3):
            Bf[..., c] = np.where(inside, Bf[..., c] * (1 - pm) + BODY[k][c] * pm, Bf[..., c])
        L = Bf.astype(np.uint8)
        # shoulder cap so the joint never shows a seam
        Aim = Image.fromarray(A.astype(np.uint8))
        px, py = cfg['piv']
        ImageDraw.Draw(Aim).ellipse([px - 11, py - 11, px + 11, py + 11], fill=BODY[k] + (255,))
        Ab = up(np.array(Aim))
        # square canvas centred on the pivot
        P = (px * K, py * K)
        ys, xs = np.where(Ab[..., 3] > 0)
        R = int(np.max(np.hypot(xs - P[0], ys - P[1]))) + 8
        canvas = Image.new('RGBA', (2 * R, 2 * R), (0, 0, 0, 0))
        canvas.alpha_composite(Image.fromarray(Ab), (int(R - P[0]), int(R - P[1])))
        arm = dict(img=canvas, R=R, P=P, side=cfg['side'], up=cfg['up'])
    arr = up(L)
    arr = np.concatenate([arr, np.repeat(arr[-1:], PADS, axis=0)], axis=0)
    chars.append(dict(arr=arr, arm=arm))
LEFT2RIGHT = [0, 1, 2, 3, 4, 5]
TOPPAD = 260 * SS     # room above the body for raised arms

HOLD_T0, CYCLE = 4.3, 2.45
def bump(t, t0, rise, hold, fall):
    if t < t0: return 0.0
    if t < t0 + rise: return eio((t - t0) / rise)
    if t < t0 + rise + hold: return 1.0
    return 1 - eio(clamp((t - t0 - rise - hold) / fall))

def char_pose(k, t):
    """dy (px, up negative), body tilt (deg), squash, arm raise (0..1), arm wiggle (deg)"""
    i = LEFT2RIGHT.index(k)
    pe = prog(t, 3.05 + i * 0.1, 3.05 + i * 0.1 + 0.75)
    dy = (1 - eob(pe, 1.6)) * (CROWD_H * 0.9)
    dy += 1.6 * math.sin(2 * math.pi * 0.55 * t + i * 1.3)      # breathing
    rot, sy, arm, wig = 0.0, 1.0, 0.0, 0.0
    # 1) la ola: hop + arm up, left -> right
    st = HOLD_T0 + i * 0.14
    hp = (t - st) / 0.55
    if 0 <= hp <= 1:
        dy -= 30 * math.sin(math.pi * hp)
        if hp < 0.15: sy = 1 - 0.06 * math.sin(math.pi * hp / 0.15)
        elif hp > 0.85: sy = 1 - 0.06 * math.sin(math.pi * (hp - 0.85) / 0.15)
        else: sy = 1.025
    arm = max(arm, bump(t, st - 0.05, 0.28, 0.3, 0.35))
    # 2) hello: arms up and waving, others sway
    w = bump(t, 6.1 + i * 0.1, 0.4, 1.2, 0.45)
    if w > 0:
        arm = max(arm, w)
        wig += 16 * w * math.sin(2 * math.pi * 2.0 * (t - 6.1) + i)
        rot += 1.6 * w * math.sin(2 * math.pi * 0.9 * (t - 6.1) + i * 1.7)
    # 3) everybody: arms up + double jump
    b2 = bump(t, 8.2, 0.25, 0.9, 0.4)
    if b2 > 0:
        arm = max(arm, b2)
        wig += 8 * b2 * math.sin(2 * math.pi * 3 * t + i)
        for j0 in (8.3, 8.78):
            p = prog(t, j0 + i * 0.03, j0 + i * 0.03 + 0.42)
            if 0 < p < 1: dy -= 34 * math.sin(math.pi * p)
    return dy, rot, sy, arm, wig

def body_xform(k, t):
    c = chars[k]
    dy, rot, sy, arm, wig = char_pose(k, t)
    bw = c['arr'].shape[1]
    B = (CROWD_X * SS + bw / 2, CROWD_Y * SS + round(SRC_H * K))      # body pivot (bottom centre), world
    return dy, rot, arm, wig, B

def draw_body(img, k, t):
    c = chars[k]
    dy, rot, arm, wig, B = body_xform(k, t)
    sp = Image.fromarray(c['arr'])
    px, py = sp.width / 2, round(SRC_H * K)
    if abs(rot) > 0.05:
        sp = sp.rotate(rot, resample=Image.BICUBIC, center=(px, py))
    img.alpha_composite(sp, (int(B[0] - px), int(B[1] - py + dy * SS)))

def draw_arm(img, k, t):
    a = chars[k]['arm']
    if a is None: return
    dy, rot, arm, wig, B = body_xform(k, t)
    # shoulder position in world, following the body tilt
    Px = CROWD_X * SS + a['P'][0]; Py = CROWD_Y * SS + a['P'][1]
    th = math.radians(-rot)
    rx, ry = Px - B[0], Py - B[1]
    Wx = B[0] + rx * math.cos(th) - ry * math.sin(th)
    Wy = B[1] + rx * math.sin(th) + ry * math.cos(th) + dy * SS
    ang = a['side'] * (a['up'] * arm + wig * min(1, arm * 3)) + rot   # PIL: positive = counter-clockwise
    ai = a['img'].rotate(ang, resample=Image.BICUBIC)
    img.alpha_composite(ai, (int(Wx - a['R']), int(Wy - a['R'])))

def draw_crowd(img, t):
    for k in ORDER:
        draw_body(img, k, t)
        # arms at rest stay in their original depth; raised arms go on top of everyone
        if char_pose(k, t)[3] < 0.08: draw_arm(img, k, t)
    for k in ORDER:
        if char_pose(k, t)[3] >= 0.08: draw_arm(img, k, t)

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

kicker = sprite('MEILLEURS VŒUX', f_kick, WHITE, spacing=10 * SS)
TEXT = [
    (sprite('Que 2027 soit une année riche en projets,', f_p2, WHITE), 452, 3.5, 0.92),
    (sprite('en réussites et en belles collaborations.', f_p2, WHITE), 489, 3.62, 0.92),
    (sprite('La force du collectif', f_sig, YELLOW), 550, 3.95, 1.0),
]
DIG = '2027'
dsp = [sprite(ch, f_year, WHITE) for ch in DIG]
adv = [f_year.getlength(ch) for ch in DIG]
trk = -3 * SS
YEAR_CY = 300
dh = max(s.height for s in dsp)
ytop = YEAR_CY * SS - dh // 2
tot = sum(adv) + trk * 3
dxs, x = [], SW / 2 - tot / 2
for i, ch in enumerate(DIG):
    dxs.append(x + f_year.getbbox(ch)[0]); x += adv[i] + trk
KICK_Y, BAR_Y = 196, 400

def faded(sp, a):
    s = sp.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * a))); return s

IRIS = [YELLOW, ORANGE, PINK, GREEN, RED, BLUE]
IRIS_T0, IRIS_STEP, IRIS_DUR = 1.30, 0.11, 0.95
RMAX = math.hypot(W, H) * 0.62
DECO = [
    (W + 40, -40, 250, 170, GREEN, 90, 5, 2.75),
    (-30, 470, 120, 80, ORANGE, 270, 6, 2.9),
    (W + 10, 420, 80, 52, PINK, 180, -7, 3.05),
    (70, 150, 46, 29, YELLOW, 0, -8, 3.15)]
HILL = (W / 2, H + 420, 900, 420 + H - 600)   # cx, cy, rx, ry  -> top at y=600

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

    # white hill + characters (clipped to the hill so they pop out from behind it)
    p = eoc(prog(t, 2.85, 3.6))
    if p > 0:
        hcx, hcy, rx, ry = HILL
        hcy += (1 - p) * 520
        d.ellipse([(hcx - rx) * SS, (hcy - ry) * SS, (hcx + rx) * SS, (hcy + ry) * SS], fill=WHITE)
    if t > 3.0:
        draw_crowd(img, t)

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
    BW, BH, GAP = 300, 7, 6
    seg = (BW - GAP * 5) / 6
    for i, c in enumerate([RED, ORANGE, YELLOW, GREEN, PINK, WHITE]):
        p = eoc(prog(t, 3.15 + i * 0.07, 3.5 + i * 0.07))
        if p <= 0: continue
        x0 = W / 2 - BW / 2 + i * (seg + GAP)
        d.rounded_rectangle([x0 * SS, (BAR_Y - BH / 2) * SS, (x0 + seg * p) * SS, (BAR_Y + BH / 2) * SS],
                            radius=BH / 2 * SS, fill=c)
    for sp, yy, t0, al in TEXT:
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
            render(float(ts)).save(os.path.join(BASE, f'v6_{ts}.png'))
    else:
        for i in range(N):
            render(i / FPS).save(os.path.join(OUT, f'f{i:04d}.png'))
        print('frames', N)
