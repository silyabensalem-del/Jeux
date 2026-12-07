import numpy as np, itertools
from PIL import Image
a = np.array(Image.open('../images/4.png').convert('RGBA'))
H, W = a.shape[:2]
op = a[..., 3] > 30
lab = np.load('seg/lab.npy')
comp = np.load('seg/comp.npy')
# drop tiny colour specks (keep labels only on components >= 40 px) -> treated as lines
sizes = np.bincount(comp[comp >= 0])
small = (comp >= 0) & (sizes[np.clip(comp, 0, None)] < 40)
lab[small] = -1
NB = [(1, 0), (-1, 0), (0, 1), (0, -1)]
def shift(x, dy, dx, fill):
    o = np.full_like(x, fill)
    ys = slice(max(dy, 0), H + min(dy, 0)); yd = slice(max(-dy, 0), H + min(-dy, 0))
    xs = slice(max(dx, 0), W + min(dx, 0)); xd = slice(max(-dx, 0), W + min(-dx, 0))
    o[ys, xs] = x[yd, xd]; return o
# 1. propagate labels to lines / hair
own = lab.copy(); own[~op] = -1
for _ in range(200):
    un = op & (own < 0)
    if not un.any(): break
    for dy, dx in NB:
        s = shift(own, dy, dx, -1)
        m = un & (s >= 0) & (own < 0)
        own[m] = s[m]
print('unassigned', (op & (own < 0)).sum())
K = 6
BODY = [(50,62,129,255),(254,203,38,255),(0,186,150,255),(248,148,30,255),(255,149,180,255),(238,60,51,255)]
layers, fills = [], []
for k in range(K):
    L = np.zeros_like(a); m = own == k; L[m] = a[m]
    have = m.copy(); fill = np.zeros((H, W), bool)
    # smooth hull of the character: morphological closing (disk-ish, r=18)
    R = 18
    dil = m.copy()
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            if dy * dy + dx * dx <= R * R: dil |= shift(m, dy, dx, False)
    ero = dil.copy()
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            if dy * dy + dx * dx <= R * R: ero &= shift(dil, dy, dx, True)
    near = m.copy()
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dy * dy + dx * dx <= 16: near |= shift(m, dy, dx, False)
    target = op & ~m & (ero | near)
    for _ in range(24):
        for dy, dx in NB:
            sh = shift(have, dy, dx, False)
            new = target & sh & ~have
            if new.any():
                L[new] = BODY[k]; have |= new; fill |= new
    layers.append(L); fills.append(fill)
F = np.array([[ (fills[i] & (own == j)).sum() for j in range(K)] for i in range(K)])
best = min(itertools.permutations(range(K)),
           key=lambda p: sum(F[p[a_]][p[b_]] for a_ in range(K) for b_ in range(a_)))  # i drawn after j and fills on j
best = (0, 5, 4, 3, 1, 2)  # manual: blue, red, pink, orange, yellow, green (back -> front)
print('order back->front', best)
pos = {k: i for i, k in enumerate(best)}
for i in range(K):
    for j in range(K):
        if i != j and pos[i] > pos[j]:   # i in front of j: i's fill on j would show -> drop
            bad = fills[i] & (own == j)
            layers[i][bad] = 0
# verify rest frame
comp_im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
for k in best: comp_im.alpha_composite(Image.fromarray(layers[k]))
diff = np.abs(np.array(comp_im).astype(int) - a.astype(int))[op].max(-1)
print('rest diff >8 px:', (diff > 8).sum(), 'of', op.sum())
names = ['blue', 'yellow', 'green', 'orange', 'pink', 'red']
for k in range(K):
    Image.fromarray(layers[k]).save(f'seg/char_{k}_{names[k]}.png')
np.save('seg/order.npy', np.array(best)); np.save('seg/own.npy', own)
# contact sheet
sheet = Image.new('RGBA', (W * 3, H * 2), (30, 50, 120, 255))
for k in range(K):
    sheet.alpha_composite(Image.fromarray(layers[k]), ((k % 3) * W, (k // 3) * H))
sheet.save('seg/sheet.png')
