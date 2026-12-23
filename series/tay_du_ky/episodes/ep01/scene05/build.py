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
cfg = dict(dir=HERE, sc='scene05', bg='ngu_hanh_son', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=520, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=WX, R=125, kw=dict(staff=False)), sys=dict(fn=system_orb, x=860, orb=True)),
  head=[('open', 1.6)], tail=[('end', 1.2)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    orb_for(S, t, TL, ['l3', 'l5', 'l7'])
    if t < SC['l11'][0]: S['show'].discard('wukong')
    else:
        k = ease((t-SC['l11'][0])/.6); S['dy']['wukong'] = lerp(300, 95, k)
    # Wukong sits behind a foreground boulder so only head+shoulders show
    if 'wukong' in S['show']: S['items'].append((rock, WX, 880+55, 1.15))
    if t < SC['l1'][0]: S['zoom'] = lerp(1.1, 1.3, u('open')); S['focus'] = (700, 650)
    elif n in (1, 2, 4, 6, 8): S['zoom'] = lerp(1.5, 1.7, TL.u_of(lid, t)); S['focus'] = (700, 700)
    elif n in (3, 5, 7): S['zoom'] = 1.3; S['focus'] = (700, 650)
    elif n in (9, 10): S['zoom'] = lerp(1.5, 1.65, TL.u_of(lid, t)); S['focus'] = (520, 700)
    elif n == 11: S['zoom'] = 1.3; S['focus'] = (WX-250, 620); S['base']['minh'] = dict(pose='stand', eyes='shock', mouth='o')
    elif n >= 12 and TL.LINFO[lid][0] == 'wukong': S['focus'] = (WX, 640)
    elif n >= 12: S['focus'] = (520, 700)
    if lid and n >= 12: S['zoom'] = max(S['zoom'], 1.5)
    if lid in ('l16', 'l20', 'l22'): S['zoom'] *= 1.05
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
