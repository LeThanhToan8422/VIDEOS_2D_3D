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

cfg = dict(dir=HERE, ep='ep02', sc='scene04', bg='ngu_hanh_son', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=560, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=WX, R=125, kw=dict(staff=False), dy=95), sys=dict(fn=system_orb, x=900, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    orb_for(S, t, TL, ['l7', 'l10', 'l12', 'l14'])
    if t < SC['l15'][0]: S['base']['wukong'] = dict(eyes='closed')
    mx = 560; cam(S, TL, t, {'minh': mx, 'wukong': WX})
    grp = {'l1': ('l1', ic_lift), 'l2': ('l1', ic_lift), 'l3': ('l3', ic_boom), 'l4': ('l3', ic_boom), 'l5': ('l5', ic_phone), 'l6': ('l5', ic_phone), 'l7': ('l5', ic_phone), 'l8': ('l5', ic_phone)}
    if lid in grp:
        st, fn = grp[lid]; k = ease(cl((t-SC[st][0])/.35)); bubble(S, 1050, 270, 190, fn, k); S['zoom'] = 1.2; S['focus'] = (860, 560)
    if lid in ('l2', 'l4'): S['base']['minh'] = dict(pose='fall', eyes='dots', mouth='o', sweat=1); S.setdefault('x', {})['minh'] = 600
    elif lid in ('l9', 'l11', 'l13'): S['base']['minh'] = dict(pose='kneel')
    elif lid in ('l16',): S['base']['minh'] = dict(pose='point')
    if lid is None and t < SC['l1'][0]: S['zoom'] = 1.2; S['focus'] = (800, 650)
    if 'wukong' in S['show']: S['items'].append((rock, WX, 880+55, 1.15))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
