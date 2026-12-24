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

cfg = dict(dir=HERE, ep='ep03', sc='scene05', bg='village', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=420, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=640, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=250, R=125, kw=dict(rake=True)), villager=dict(fn=villager, x=1000, R=118), imp1=dict(fn=imp, x=1560, R=112, kw=dict(club=True)), imp2=dict(fn=imp, x=1700, R=112, kw=dict(club=True)), impboss=dict(fn=imp, x=1350, R=130, dy=-62, kw=dict(boss=True))),
  head=[('bell', 2.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    l8 = SC['l8'][0]
    if t < l8: S['show'].discard('bajie')
    else:
        X['bajie'] = lerp(-120, 250, ease(cl((t-l8)/.6)))
        if t < l8+.6: S['base']['bajie'] = dict(pose=walk(t, 8))
    if t < SC['l1'][0]:
        k = cl(t/1.6); X.update(imp1=lerp(2200, 1560, ease(k)), imp2=lerp(2350, 1700, ease(k)), impboss=lerp(2100, 1350, ease(k)))
        S['base']['imp1'] = dict(pose=run_pose(t) if k < 1 else 'stand'); S['base']['imp2'] = dict(pose=run_pose(t+.1) if k < 1 else 'stand')
    S['items'].append((rock, 1350, 960, .5))
    if lid == 'l2': S['base']['villager'] = dict(pose='kneel')
    if t < SC['l1'][0]: S['zoom'] = 1.15; S['focus'] = (1100, 650)
    else:
        cam(S, TL, t, {'minh': 420, 'wukong': 640, 'bajie': 250, 'villager': 1000, 'impboss': 1350}, z0=1.45, z1=1.62, wide=(1.1, 1.2))
        if lid in ('l1', 'l2', 'l3'): S['zoom'] = 1.35; S['focus'] = (1220, 700)
    if lid == 'l1': S['base']['impboss'] = dict(pose='cheer')
    if lid == 'l3': S['base']['impboss'] = dict(pose='point')
    if lid == 'l13': S['base']['bajie'] = dict(pose='tantrum'); S['shake'] = 5; tint(S, (1, .2, .1, .1))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
