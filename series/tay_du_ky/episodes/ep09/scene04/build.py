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

cfg = dict(dir=HERE, ep='ep09', sc='scene04', bg='shop', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=260, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=480, R=105, kw=dict(flip=True, saddle=False)), wukong=dict(fn=wukong, x=700, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=960, R=125, kw=dict(rake=True)), minh=dict(fn=tang, x=1220, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l12', 'l15'])
    X.update(satang=260, bachlong=480, wukong=700, bajie=960, minh=1220)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['wukong'] = dict(pose='cross')
    S['items'].append((lambda cr, x, y, s: sack_big(cr, x, y, s, 0), 1450, 738, .42))
    if t >= SC['l12'][0]:
        S['shake'] = 2
        S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.4, .9, 1, .14*(.5+.5*math.sin(t*16))), cr.rectangle(0, 0, W, HH), cr.fill()))
    if lid == 'l1': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l2': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l4': S['base']['bachlong'] = dict(pose='stand', eyes='smug', mouth='smirk')
    if lid == 'l5': S['base']['bajie'] = dict(pose='point', eyes='happy', mouth='grin')
    if lid == 'l6': S['base']['satang'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l7': S['base']['bajie'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid == 'l8': S['base']['minh'] = dict(pose='cross', eyes='smug', mouth='flat')
    if lid == 'l9': S['base']['bajie'] = dict(pose='pray', eyes='dots', mouth='frown')
    if lid == 'l10': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l11': S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l13': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l14': S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l16': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
