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

cfg = dict(dir=HERE, ep='ep02', sc='scene02', bg='ngu_hanh_son', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=520, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=WX, R=125, kw=dict(staff=False), dy=95), sys=dict(fn=system_orb, x=860, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    if 'wukong' in S['show']: S['items'].append((rock, WX, 880+55, 1.15))
    cam(S, TL, t, {'minh': 520, 'wukong': WX})
    if lid is None and t < SC['l1'][0]: S['zoom'] = 1.3; S['focus'] = (860, 650)
    k = 0 if t < SC['l19'][0] else ease(cl((t-SC['l19'][0])/.9))
    S['items'].append((lambda cr, x, y, s, k=k: book(cr, x, y, s, k*9), 598+k*1000, 748-k*420, 1.0))
    if lid == 'l18': tint(S, (1, .3, .1, .12)); S['shake'] = 12
    if lid == 'l19':
        tint(S, (1, .3, .1, .08)); S['x'] = {'minh': lerp(520, 330, ease(TL.u_of(lid, t)))}; S['base']['minh'] = dict(pose=walk(t, 9)); S['shake'] = 6*(1-TL.u_of(lid, t))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
