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

cfg = dict(dir=HERE, ep='ep14', sc='scene01', bg='lang_tieu', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(tbkt=dict(fn=tbkt, x=560, R=118, kw=dict(elder=True)), ngochoang=dict(fn=ngochoang, x=1000, R=122, dy=-120), thienvuong=dict(fn=thienvuong, x=1340, R=125), nhilang=dict(fn=nhilang, x=1600, R=125), haotk=dict(fn=haotk, x=1780, R=108, kw=dict(flip=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    X.update(tbkt=560, ngochoang=1000, thienvuong=1340, nhilang=1600, haotk=1780)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['ngochoang'] = dict(pose='sit')
    if t < SC['l10'][0]-.4: S['show'].discard('nhilang'); S['show'].discard('haotk')
    if lid == 'l1': S['base']['ngochoang'] = dict(pose='sit', eyes='angry', mouth='vA')
    if lid == 'l2': S['base']['tbkt'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l3': S['base']['ngochoang'] = dict(pose='sit', eyes='angry', mouth='vA')
    if lid == 'l4': S['base']['thienvuong'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l5': S['base']['tbkt'] = dict(pose='pray', eyes='open', mouth='vO')
    if lid == 'l6': S['base']['ngochoang'] = dict(pose='sit', eyes='open', mouth='flat')
    if lid == 'l7': S['base']['tbkt'] = dict(pose='pray', eyes='open', mouth='vO')
    if lid == 'l8': S['base']['ngochoang'] = dict(pose='sit', eyes='shock', mouth='vO')
    if lid == 'l9': S['base']['tbkt'] = dict(pose='shrug', eyes='open', mouth='frown')
    if lid == 'l10': S['base']['nhilang'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l11': S['base']['ngochoang'] = dict(pose='sit', eyes='open', mouth='flat')
    if lid == 'l12': S['base']['nhilang'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l13': S['base']['ngochoang'] = dict(pose='sit', eyes='open', mouth='flat')
    if lid == 'l14': S['base']['haotk'] = dict(pose='stand', eyes='smug', mouth='grin')
    if lid == 'l15': S['base']['nhilang'] = dict(pose='point', eyes='angry', mouth='vA')
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.05, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
