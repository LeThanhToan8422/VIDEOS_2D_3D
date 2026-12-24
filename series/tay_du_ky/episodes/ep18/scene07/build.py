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

cfg = dict(dir=HERE, ep='ep18', sc='scene07', bg='barrier', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=170, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=330, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=500, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=650, R=100), wukong=dict(fn=wukong, x=800, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=970, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=1130, R=122), quanam=dict(fn=quanam, x=1580, R=122), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    X.update(satang=170, bachlong=330, bajie=500, honghai=650, wukong=800, minh=970, trankha=1130, quanam=1580)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['quanam'] = dict(pose='stand', eyes='open', mouth='smile')
    S['screen'].append(lambda cr: (cr.set_source_rgba(1, .85, .4, .16), cr.rectangle(0, 0, W, HH), cr.fill()))
    l13 = SC['l13'][0]
    if t >= l13-1.4: D['quanam'] = -70*(ease(cl((t-l13+1.4)/1.0)))-max(0, (t-l13+.4))*140; X['quanam'] = 1580
    if t >= l13+3.2: S['show'].discard('quanam')
    if lid == 'l1': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l3': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l4': S['base']['quanam'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l7': S['base']['minh'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l8': S['base']['quanam'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l9': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l11': S['base']['minh'] = dict(pose='pray', eyes='open', mouth='vO')
    if lid == 'l13': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l14': S['base']['quanam'] = dict(pose='stand', eyes='smug', mouth='smile')
    if lid == 'l15': S['base']['bajie'] = dict(pose='pray', eyes='open', mouth='vO')
    if lid == 'l16': S['base']['quanam'] = dict(pose='stand', eyes='smug', mouth='smile')
    if lid == 'l17': S['base']['bajie'] = dict(pose='headhold', eyes='sad', mouth='frown')
    if lid == 'l18': S['base']['wukong'] = dict(pose='tantrum', eyes='happy', mouth='grin')
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
