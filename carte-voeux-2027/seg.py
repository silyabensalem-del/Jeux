import numpy as np
from PIL import Image
from collections import deque
a = np.array(Image.open('../images/4.png').convert('RGBA')).astype(int)
H, W = a.shape[:2]
op = a[..., 3] > 30
REFS = {'blue': (50, 62, 129), 'yellow': (254, 203, 38), 'green': (0, 186, 150),
        'orange': (248, 148, 30), 'pink': (255, 149, 180), 'red': (238, 60, 51)}
names = list(REFS)
ref = np.array([REFS[n] for n in names])
d = ((a[..., None, :3] - ref[None, None]) ** 2).sum(-1)
lab = d.argmin(-1)
lab[(d.min(-1) > 2500) | ~op] = -1
# connected components per label
comp = -np.ones((H, W), int); comps = []
for y in range(H):
    for x in range(W):
        if lab[y, x] >= 0 and comp[y, x] < 0:
            L = lab[y, x]; q = deque([(y, x)]); comp[y, x] = len(comps); pts = []
            while q:
                cy, cx = q.popleft(); pts.append((cy, cx))
                for ny, nx in ((cy+1,cx),(cy-1,cx),(cy,cx+1),(cy,cx-1)):
                    if 0<=ny<H and 0<=nx<W and comp[ny,nx]<0 and lab[ny,nx]==L:
                        comp[ny,nx]=len(comps); q.append((ny,nx))
            comps.append((L, pts))
big = [(i, names[L], len(p), min(q[1] for q in p), max(q[1] for q in p), min(q[0] for q in p), max(q[0] for q in p))
       for i, (L, p) in enumerate(comps) if len(p) > 60]
for b in big: print(b)
np.save('seg/lab.npy', lab); np.save('seg/comp.npy', comp)
