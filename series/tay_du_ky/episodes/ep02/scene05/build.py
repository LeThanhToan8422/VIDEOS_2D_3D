import sys, pathlib, math
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import numpy as np, cairo
import lighting
from stage import *
from characters import *
from bg import H, rrect, ell, fs, poly
from dialogue import lerp, ease, walk
import play, acting
from shared import *
from lines import LINES, KIND

WX = 1180
def cl(x, a=0, b=1): return max(a, min(b, x))

cfg = dict(dir=HERE, ep='ep02', sc='scene05', bg='ngu_hanh_son', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=520, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=WX, R=125, kw=dict(staff=False), dy=95), sys=dict(fn=system_orb, x=860, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    orb_for(S, t, TL, ['l22'])
    tint(S, (1, .5, .15, .16)); cam(S, TL, t, {'minh': 520, 'wukong': WX})
    if lid is None and t < SC['l1'][0]: S['zoom'] = 1.3; S['focus'] = (860, 650)
    if lid == 'l10': S['zoom'] = 1.35; S['focus'] = (700, 650)
    if lid == 'l22':
        S['zoom'] = 1.25; S['focus'] = (860, 650); panel(S, 330, 70, 1260, 330, 'WESTWARD SYSTEM', ['Đối tượng bắt đầu xem xét đề nghị hợp tác.', 'Điều kiện giao ước: CHƯA HOÀN TẤT.'], R=38, k=ease(cl((t-SC['l22'][0])/.4)))
    if 'wukong' in S['show']: S['items'].append((rock, WX, 880+55, 1.15))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
