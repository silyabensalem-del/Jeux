"""Personnages vectoriels articulés (style flat de la charte EDLC)."""
import math
from PIL import ImageDraw

LINE = (11, 26, 58)
OW = 2.6            # outline width (output px)

def mix(c, w=0.0, k=0.0):
    """lighten towards white by w, darken by k"""
    c = tuple(int(v + (255 - v) * w) for v in c)
    return tuple(int(v * (1 - k)) for v in c)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a))
def sm(x): return x * x * (3 - 2 * x)
def eob(x, s=1.7): return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def bump(t, t0, rise, hold, fall):
    if t < t0: return 0.0
    if t < t0 + rise: return sm((t - t0) / rise)
    if t < t0 + rise + hold: return 1.0
    return 1 - sm(clamp((t - t0 - rise - hold) / fall))
def lerp(a, b, x): return a + (b - a) * x

# colour, cx, shoulder y, body width, head radius, hair style
CHARS = [
    dict(col=(0x26, 0x40, 0x8F), cx=215, sy=792, w=162, hr=40, hair='short', skin_w=0.30),
    dict(col=(0xFF, 0xCB, 0x1F), cx=345, sy=818, w=146, hr=37, hair='bob', skin_w=0.35),
    dict(col=(0x36, 0xB9, 0x95), cx=472, sy=786, w=158, hr=40, hair='curly', skin_w=0.35),
    dict(col=(0xF8, 0x94, 0x10), cx=606, sy=766, w=172, hr=42, hair='swoop', skin_w=0.35),
    dict(col=(0xF5, 0x97, 0xB8), cx=737, sy=812, w=146, hr=36, hair='bun', skin_w=0.40),
    dict(col=(0xEF, 0x3F, 0x34), cx=866, sy=782, w=166, hr=41, hair='beard', skin_w=0.30),
]
DRAW_ORDER = [3, 5, 2, 0, 4, 1]   # back -> front
BLINKS = [[1.2, 5.1, 8.9], [2.0, 6.6, 9.6], [0.8, 4.9, 7.4], [3.5, 6.0, 9.2], [2.6, 5.6, 8.1], [1.6, 7.0, 9.9]]

REST = (78, 96)       # upper, forearm angle (deg, 0 = right, 90 = down) for the RIGHT arm
UP = (-64, -84)
WAVE = (-18, -100)
L1, L2, TH = 80, 74, 38   # arm segment lengths, thickness

def pose(i, t):
    c = CHARS[i]
    # entry
    pe = prog(t, 3.05 + i * 0.1, 3.05 + i * 0.1 + 0.8)
    dy = (1 - eob(pe, 1.5)) * 420
    dx = 0.0
    dy += 2.2 * math.sin(2 * math.pi * 0.55 * t + i * 1.3)        # breathing
    R = list(REST); L = list(REST)
    mouth = 0.0
    # A. "ola" with the arms, left -> right
    b = bump(t, 4.3 + i * 0.15, 0.28, 0.22, 0.38)
    if b > 0:
        R = [lerp(R[j], UP[j], b) for j in range(2)]; L = [lerp(L[j], UP[j], b) for j in range(2)]
        dy -= 22 * b
        mouth = max(mouth, b)
    # B. waving hello
    w = bump(t, 6.3 + i * 0.09, 0.35, 1.15, 0.4)
    if w > 0:
        osc = 30 * math.sin(2 * math.pi * 2.1 * (t - 6.3 - i * 0.09))
        tgt = (WAVE[0], WAVE[1] + osc)
        if i % 2 == 0: R = [lerp(R[j], tgt[j], w) for j in range(2)]
        else: L = [lerp(L[j], tgt[j], w) for j in range(2)]
        dx += 7 * w * math.sin(2 * math.pi * 0.9 * t + i)
        dy -= 4 * w * abs(math.sin(2 * math.pi * 1.05 * t + i))
        mouth = max(mouth, 0.35 * w)
    # C. everybody: big cheer + double jump
    b2 = bump(t, 8.15, 0.25, 0.85, 0.4)
    if b2 > 0:
        R = [lerp(R[j], UP[j], b2) for j in range(2)]; L = [lerp(L[j], UP[j], b2) for j in range(2)]
        mouth = max(mouth, b2)
        for j0 in (8.25, 8.72):
            p = prog(t, j0 + i * 0.03, j0 + i * 0.03 + 0.42)
            if 0 < p < 1: dy -= 38 * math.sin(math.pi * p)
        # hands wiggle when up
        R[1] += 10 * b2 * math.sin(2 * math.pi * 3 * t + i)
        L[1] += 10 * b2 * math.sin(2 * math.pi * 3 * t + i + 1)
    blink = 1.0
    for tb in BLINKS[i]:
        p = prog(t, tb, tb + 0.16)
        if 0 < p < 1: blink = min(blink, abs(1 - 2 * p))
    return dx, dy, R, L, mouth, max(0.12, blink)

def capsule(d, p0, p1, th, fill, ss):
    (x0, y0), (x1, y1) = p0, p1
    for width, col in ((th + 2 * OW, LINE), (th, fill)):
        r = width / 2 * ss
        d.line([x0 * ss, y0 * ss, x1 * ss, y1 * ss], fill=col, width=int(width * ss))
        for (x, y) in (p0, p1):
            d.ellipse([x * ss - r, y * ss - r, x * ss + r, y * ss + r], fill=col)

def arm(d, sx, sy, ua, fa, col, skin, side, ss):
    if side < 0:
        ua, fa = 180 - ua, 180 - fa
    ex, ey = sx + L1 * math.cos(math.radians(ua)), sy + L1 * math.sin(math.radians(ua))
    hx, hy = ex + L2 * math.cos(math.radians(fa)), ey + L2 * math.sin(math.radians(fa))
    def seg(p0, p1, width, c, caps):
        d.line([p0[0] * ss, p0[1] * ss, p1[0] * ss, p1[1] * ss], fill=c, width=int(width * ss))
        r = width / 2 * ss
        for (x, y) in caps:
            d.ellipse([x * ss - r, y * ss - r, x * ss + r, y * ss + r], fill=c)
    # outline pass (no cap at the shoulder so the arm grows out of the body)
    seg((sx, sy), (ex, ey), TH + 2 * OW, LINE, [(ex, ey)])
    seg((ex, ey), (hx, hy), TH - 4 + 2 * OW, LINE, [(hx, hy)])
    # fill pass
    seg((sx, sy), (ex, ey), TH, col, [(sx, sy), (ex, ey)])
    seg((ex, ey), (hx, hy), TH - 4, col, [(hx, hy)])
    hr = 15
    d.ellipse([(hx - hr - OW) * ss, (hy - hr - OW) * ss, (hx + hr + OW) * ss, (hy + hr + OW) * ss], fill=LINE)
    d.ellipse([(hx - hr) * ss, (hy - hr) * ss, (hx + hr) * ss, (hy + hr) * ss], fill=skin)

def draw_char(d, i, t, ss, H):
    c = CHARS[i]
    dx, dy, R, L, mouth, blink = pose(i, t)
    col, w, hr = c['col'], c['w'], c['hr']
    skin = mix(col, c['skin_w'])
    dark = mix(col, 0, 0.18)
    cx, sy = c['cx'] + dx, c['sy'] + dy
    S = lambda *v: [x * ss for x in v]
    # neck + head
    hy = sy - 12 - hr
    hx = cx + dx * 0.4
    hair = c['hair']
    if hair == 'bob':
        d.ellipse(S(hx - hr - 9, hy - hr - 8, hx + hr + 9, hy + hr + 14), fill=LINE)
    d.rounded_rectangle(S(cx - 13, hy + hr - 12, cx + 13, sy + 14), radius=6 * ss, fill=skin)
    # body
    d.ellipse(S(cx - w / 2, sy - 8, cx + w / 2, sy + 140), fill=col)
    d.rectangle(S(cx - w / 2, sy + 66, cx + w / 2, H + 400), fill=col)
    d.arc(S(cx - 20, sy - 14, cx + 20, sy + 14), 20, 160, fill=LINE, width=int(OW * ss))   # collar
    # body fold lines (as in the brand illustrations)
    # head
    if hair == 'bun':
        d.ellipse(S(hx - 13, hy - hr - 24, hx + 13, hy - hr + 2), fill=LINE)
    if hair == 'curly':
        for ang in range(200, 345, 24):
            a = math.radians(ang)
            px, py = hx + (hr - 2) * math.cos(a), hy + (hr - 2) * math.sin(a)
            d.ellipse(S(px - 17, py - 17, px + 17, py + 17), fill=LINE)
    d.ellipse(S(hx - hr, hy - hr, hx + hr, hy + hr), fill=skin)
    # ears
    for sgn in (-1, 1):
        ex = hx + sgn * (hr - 2)
        d.ellipse(S(ex - 7, hy - 4, ex + 7, hy + 10), fill=skin)
    if hair in ('short', 'bun', 'beard'):
        d.pieslice(S(hx - hr - 2, hy - hr - 3, hx + hr + 2, hy + hr + 1), 180, 360, fill=LINE)
        d.ellipse(S(hx - hr + 4, hy - hr * 0.45, hx + hr - 4, hy + hr * 0.8), fill=skin)
    if hair == 'bob':
        d.pieslice(S(hx - hr - 3, hy - hr - 4, hx + hr + 3, hy + hr * 0.6), 180, 360, fill=LINE)
        d.ellipse(S(hx - hr + 6, hy - hr * 0.35, hx + hr - 4, hy + hr * 0.9), fill=skin)
    if hair == 'swoop':
        hc = mix(col, 0, 0.35)
        d.pieslice(S(hx - hr - 2, hy - hr - 6, hx + hr + 4, hy + hr * 0.5), 185, 355, fill=hc)
        d.ellipse(S(hx - hr + 4, hy - hr * 0.4, hx + hr - 2, hy + hr * 0.85), fill=skin)
        d.ellipse(S(hx - 4, hy - hr - 14, hx + 30, hy - hr + 10), fill=hc)
    if hair == 'curly':
        d.ellipse(S(hx - hr + 5, hy - hr * 0.35, hx + hr - 5, hy + hr * 0.85), fill=skin)
    if hair == 'beard':
        d.chord(S(hx - hr + 1, hy - hr * 0.2, hx + hr - 1, hy + hr + 2), 15, 165, fill=LINE)
        d.ellipse(S(hx - 14, hy + 6, hx + 14, hy + 22), fill=skin)
    # face
    ey = hy - 1
    for sgn in (-1, 1):
        ex = hx + sgn * 12
        h = 4.2 * blink
        d.ellipse(S(ex - 3.8, ey - h, ex + 3.8, ey + h), fill=LINE)
    # cheeks
    ck = mix((0xF5, 0x97, 0xB8), 0.1) if i != 4 else mix((0xEF, 0x3F, 0x34), 0.35)
    for sgn in (-1, 1):
        d.ellipse(S(hx + sgn * 21 - 6, hy + 8, hx + sgn * 21 + 6, hy + 14), fill=ck)
    my = hy + 13
    if mouth > 0.25:
        mh = 4 + 9 * mouth
        d.chord(S(hx - 10, my - mh, hx + 10, my + mh), 0, 180, fill=LINE)
    else:
        d.arc(S(hx - 9, my - 8, hx + 9, my + 4), 25, 155, fill=LINE, width=int(OW * ss))
    # arms (shoulders)
    shx = w / 2 - 22
    arm(d, cx + shx, sy + 22, R[0], R[1], col, skin, 1, ss)
    arm(d, cx - shx, sy + 22, L[0], L[1], col, skin, -1, ss)

def draw_crowd(img, t, ss, H):
    d = ImageDraw.Draw(img)
    for i in DRAW_ORDER:
        draw_char(d, i, t, ss, H)
