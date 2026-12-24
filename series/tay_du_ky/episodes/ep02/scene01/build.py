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

cfg = dict(dir=HERE, ep='ep02', sc='scene01', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=520, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=WX, R=125, kw=dict(staff=False), dy=95), sys=dict(fn=system_orb, x=1000, orb=True)),
  head=[('title', 3.4)], tail=[('end', 1.2)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    orb_for(S, t, TL, ['l4', 'l6'])
    arrive = SC['l8'][0]-.5
    if t < arrive:
        S['bg'] = 'mountain_road'; S['show'].discard('wukong'); mx = lerp(260, 800, cl(t/arrive)); S.setdefault('x', {})['minh'] = mx
        S['base']['minh'] = dict(pose=walk(t, 6), sweat=1)
        S['zoom'] = 1.4; S['focus'] = (mx+120, 690)
        if lid in ('l4', 'l6'): S['zoom'] = 1.3; S['focus'] = (mx+160, 650)
        if t < SC['l1'][0]:
            caption(S, 'TẬP 02', y=300, size=96, a=min(1, t/.8)); caption(S, 'LÃO TÔN KHÔNG CẦN SƯ PHỤ', y=420, size=58, a=min(1, t/.8)); S['zoom'] = 1.15; S['focus'] = (mx+200, 650)
    else:
        S['bg'] = 'ngu_hanh_son'; S['base']['minh'] = dict(pose='stand')
        if t < SC['l10'][0]: S['base']['wukong'] = dict(eyes='closed')
        cam(S, TL, t, {'minh': 520, 'wukong': WX})
        if lid is None: S['zoom'] = 1.3; S['focus'] = (860, 650)
    if 'wukong' in S['show']: S['items'].append((rock, WX, 880+55, 1.15))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
