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

cfg = dict(dir=HERE, ep='ep04', sc='scene05', bg='riverbank', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=430, R=125, kw=dict(staff=True), dy=-30, pose='sit'), wukong=dict(fn=wukong, x=690, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=920, R=125, kw=dict(rake=True), pose='hips'), satang=dict(fn=satang, x=1230, R=125, kw=dict(staff=True))),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    S['items'].append((lambda cr, x, y, s: rock(cr, x, y, s), 430, 925, .5))
    cam(S, TL, t, {'minh': 430, 'wukong': 690, 'bajie': 920, 'satang': 1230}, z0=1.2, z1=1.35, wide=(1.0, 1.1))
    if lid is None: S['zoom'] = 1.15; S['focus'] = (880, 650)
    if lid in ('l7', 'l18'): S['base']['bajie'] = dict(pose='tantrum')
    if lid in ('l12',): S['base']['wukong'] = dict(pose='tantrum')
    if lid == 'l13': S['base']['minh'] = dict(pose='headhold')
    if lid in ('l2', 'l4', 'l9'): S['base']['satang'] = dict(pose='cross')
    if lid in ('l20', 'l15'): S['base']['satang'] = dict(pose='stand')
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
