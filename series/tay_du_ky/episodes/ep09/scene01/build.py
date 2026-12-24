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

cfg = dict(dir=HERE, ep='ep09', sc='scene01', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=250, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=520, R=125, kw=dict(rake=True), pose='sit'), wukong=dict(fn=wukong, x=800, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=1080, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1300, R=118), bachlong=dict(fn=horse, x=1560, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l17'])
    X.update(satang=250, bajie=520, wukong=800, minh=1080, r001=1300, bachlong=1560)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['bajie'] = dict(pose='sit'); S['base']['wukong'] = dict(pose='cross'); S['base']['r001'] = dict(pose='stand')
    if lid == 'l1': S['base']['bajie'] = dict(pose='sit', eyes='dots', mouth='frown')
    if lid == 'l2': S['base']['minh'] = dict(pose='cross', eyes='smug', mouth='flat')
    if lid == 'l3': S['base']['bajie'] = dict(pose='sit', eyes='smug', mouth='smirk')
    if lid == 'l4': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l5': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l6': S['base']['minh'] = dict(pose='shock', eyes='shock', mouth='vO')
    if lid == 'l7': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l9': S['base']['bajie'] = dict(pose='point', eyes='happy', mouth='grin')
    if lid == 'l10': S['base']['minh'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l11': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l12': S['base']['bachlong'] = dict(pose='stand', eyes='smug', mouth='smirk')
    if lid == 'l13': S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l15': S['base']['wukong'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l16': S['base']['bajie'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l18': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l19': S['base']['minh'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l20': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l20': S['zoom'] = 1.12; S['focus'] = (X['bajie'], 650); S['items'].append((lambda cr, x, y, s: caption_tmp, 0, 0, 1)) if False else None
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
