import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_card as m
from multiprocessing import Pool
SLOW = 1.35
OUT = os.path.join(m.BASE, 'frames_v26'); LOOPD = os.path.join(m.BASE, 'loop_v26')
os.makedirs(OUT, exist_ok=True); os.makedirs(LOOPD, exist_ok=True)
N2 = int((m.T_TOTAL - m.T0) * m.FPS * SLOW)
NL = int(m.LOOP * m.FPS * SLOW)
def job(i):
    if i < N2:
        m.render(min(m.T0 + i / (m.FPS * SLOW), m.T_TOTAL)).save(os.path.join(OUT, f'f{i:04d}.png'))
    else:
        j = i - N2
        m.render(m.T_TOTAL + (j + 1) / (m.FPS * SLOW)).save(os.path.join(LOOPD, f'l{j:04d}.png'))
if __name__ == '__main__':
    with Pool(4) as p: p.map(job, range(N2 + NL), chunksize=8)
    print('frames', N2, 'loop', NL)
