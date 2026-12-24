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

cfg = dict(dir=HERE, ep='ep11', sc='scene03', bg='hoa_van', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=220, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=400, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=580, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=780, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=980, R=125, kw=dict(staff=True)), honghai=dict(fn=honghai, x=1420, R=100), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    X.update(satang=220, bachlong=400, bajie=580, wukong=780, minh=980, honghai=1420)
    for w in list(X): S['base'][w] = dict(pose='stand')
    heat(S, t, .08)
    S['base']['wukong'] = dict(pose='cross')
    S['base']['honghai'] = dict(pose='sit', eyes='smug', mouth='smirk')
    D['honghai'] = -60
    if t >= SC['l11'][0]: D['honghai'] = 0
    if lid == 'l1': S['base']['honghai'] = dict(pose='sit', eyes='smug', mouth='smirk')
    if lid == 'l2': S['base']['bajie'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l3': S['base']['honghai'] = dict(pose='sit', eyes='smug', mouth='smirk')
    if lid == 'l4': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l5': S['base']['honghai'] = dict(pose='sit', eyes='smug', mouth='vA')
    if lid == 'l6': S['base']['wukong'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l7': S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l8': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l9': S['base']['honghai'] = dict(pose='sit', eyes='smug', mouth='smirk')
    if lid == 'l10': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l11': S['base']['honghai'] = dict(pose='stand', eyes='angry', mouth='vA')
    if lid == 'l12': S['base']['wukong'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l13': S['base']['honghai'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid == 'l14': S['base']['wukong'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l15': S['base']['honghai'] = dict(pose='cheer', eyes='angry', mouth='vA')
    S['items'].append((lambda cr, x, y, s, t=t: fireball(cr, x, y, s, t), X['honghai']-110, 760, .55))
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
