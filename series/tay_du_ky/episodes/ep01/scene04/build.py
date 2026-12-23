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

cfg = dict(dir=HERE, sc='scene04', bg='courtyard', feet=900, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=820, R=125, kw=dict(staff=True)), monk=dict(fn=little_monk, x=1320, R=100, kw=dict(bao=False)), sys=dict(fn=system_orb, x=1230, orb=True)),
  head=[('open', 1.4)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']
    if t < SC['l2'][0]: S['base']['minh'] = dict(pose='sit', eyes='open', brow=(.2, .6), mouth='flat'); S['dy']['minh'] = 40
    if t < SC['l10'][0]: S['show'].discard('monk')
    else:
        k = ease((t-SC['l10'][0])/.7); S.setdefault('x', {})['monk'] = lerp(1850, 1320, k); S['base']['monk'] = dict(pose=walk(t, 7) if k < .95 else 'stand')
    orb_for(S, t, TL, ['l5', 'l7', 'l9'])
    if lid == 'l8' or lid == 'l9': S['focus'] = (1100, 650); S['zoom'] = 1.3
    if lid is None and t < SC['l1'][0]: S['zoom'] = lerp(1.15, 1.35, u('open')); S['focus'] = (820, 700)
    if lid in ('l10', 'l11', 'l12', 'l13', 'l14', 'l15', 'l16', 'l17', 'l18'):
        who = TL.LINFO[lid][0]; S['zoom'] = lerp(1.35, 1.5, TL.u_of(lid, t)); S['focus'] = (1060 if who == 'minh' else 1100, 700)
    if lid == 'l19': S['zoom'] = 1.7; S['focus'] = (820, 700)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
