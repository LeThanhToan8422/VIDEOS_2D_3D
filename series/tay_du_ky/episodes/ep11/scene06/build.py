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

cfg = dict(dir=HERE, ep='ep11', sc='scene06', bg='hoa_van', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=760, R=125, kw=dict(staff=True)), honghai=dict(fn=honghai, x=1250, R=100), wukong=dict(fn=wukong, x=360, R=125, kw=dict(staff=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    X.update(minh=760, honghai=1250, wukong=360)
    for w in list(X): S['base'][w] = dict(pose='stand')
    heat(S, t, .06)
    S['base']['honghai'] = dict(pose='sit', eyes='angry', mouth='flat'); D['honghai'] = -50
    S['base']['wukong'] = dict(pose='cross', eyes='angry', mouth='flat')
    if lid in ('l8',): S.setdefault('ckw', {})['honghai'] = dict(fire=.9, tm=t); S['base']['honghai'] = dict(pose='stand', eyes='angry', mouth='vA'); D['honghai'] = 0
    if lid == 'l1': S['base']['minh'] = dict(pose='pray', eyes='open', mouth='flat')
    if lid == 'l2': S['base']['wukong'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l3': S['base']['minh'] = dict(pose='pray', eyes='open', mouth='flat')
    if lid == 'l4': S['base']['honghai'] = dict(pose='sit', eyes='angry', mouth='vA')
    if lid == 'l5': S['base']['minh'] = dict(pose='pray', eyes='open', mouth='flat')
    if lid == 'l6': S['base']['honghai'] = dict(pose='sit', eyes='sad', mouth='frown')
    if lid == 'l7': S['base']['minh'] = dict(pose='pray', eyes='open', mouth='flat')
    if lid == 'l9': S['base']['minh'] = dict(pose='pray', eyes='open', mouth='smile')
    if lid == 'l10': S['base']['honghai'] = dict(pose='sit', eyes='sad', mouth='frown')
    if lid == 'l11': S['base']['minh'] = dict(pose='point', eyes='open', mouth='smile')
    if lid == 'l12': S['base']['honghai'] = dict(pose='sit', eyes='angry', mouth='vA')
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
