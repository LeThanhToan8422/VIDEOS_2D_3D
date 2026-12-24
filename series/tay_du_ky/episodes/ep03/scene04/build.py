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

def cl(x, a=0, b=1): return max(a, min(b, x))
def run_pose(t, r=9): return 'run_a' if int(t*r) % 2 == 0 else 'run_b'
def only(S, names): S['show'] = set(n for n in S['show'] if n in names)
def FALL(**k): return dict(pose='fall', eyes='x', mouth='vO', **k)

cfg = dict(dir=HERE, ep='ep03', sc='scene04', bg='village', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=900, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=620, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=1250, R=125, pose='sit', kw=dict(rake=False))),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    cam(S, TL, t, {'minh': 900, 'wukong': 620, 'bajie': 1250}, wide=(1.2, 1.3))
    if lid is None: S['zoom'] = 1.2; S['focus'] = (940, 660)
    S['items'].append((book, 990, 745, 1.0))
    cap = {'l6': '500 LƯỢNG VÀNG / THÁNG', 'l8': '499 LƯỢNG!', 'l10': '550 LƯỢNG!', 'l21': 'NĂM BỮA / NGÀY', 'l29': 'THƯỞNG GẤP BA'}
    if lid in cap: caption(S, cap[lid], y=95, size=52, a=ease(cl((t-SC[lid][0])/.2)))
    standing = n in (19, 20, 21, 22, 23, 24)
    S['base']['bajie'] = dict(pose='stand') if standing else dict(pose='sit')
    if lid == 'l14': S['base']['bajie'] = dict(pose='tantrum')
    if lid in ('l15', 'l16', 'l17'): S['items'].append((lambda cr, x, y, s: staff_big(cr, x, y, s, .5, .75), 700, 860, 1.0)); S['base']['wukong'] = dict(pose='tantrum')
    if lid == 'l25': S['base']['bajie'] = dict(pose='headhold')
    if lid == 'l32': S['zoom'] = 1.3; S['focus'] = (940, 560)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
