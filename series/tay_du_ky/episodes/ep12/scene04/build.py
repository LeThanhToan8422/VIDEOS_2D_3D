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

cfg = dict(dir=HERE, ep='ep12', sc='scene04', bg='ox_hall', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=200, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=380, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=560, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=760, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=960, R=125, kw=dict(staff=True)), nguu=dict(fn=nguu, x=1480, R=125), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l9'])
    X.update(satang=200, bachlong=380, bajie=560, wukong=760, minh=960, nguu=1480)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['nguu'] = dict(pose='sit', eyes='open', mouth='flat'); D['nguu'] = -40
    S['base']['wukong'] = dict(pose='cross')
    if lid == 'l1': S['base']['bajie'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['bajie'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l4': S['base']['nguu'] = dict(pose='sit', eyes='open', mouth='frown')
    if lid == 'l5': S['base']['bajie'] = dict(pose='cheer', eyes='smug', mouth='grin')
    if lid == 'l6': S['base']['minh'] = dict(pose='cross', eyes='open', mouth='flat')
    if lid == 'l7': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l8': S['base']['nguu'] = dict(pose='sit', eyes='smug', mouth='smirk')
    if lid == 'l10': S['base']['nguu'] = dict(pose='sit', eyes='open', mouth='flat')
    if lid == 'l11': S['base']['bajie'] = dict(pose='pray', eyes='happy', mouth='grin')
    if lid == 'l12': S['base']['nguu'] = dict(pose='sit', eyes='open', mouth='flat')
    if lid == 'l13': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l14': S['base']['minh'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid == 'l9': panel(S, 340, 40, 1240, 400, 'NHẬN DẠNG', ['CORE REGULATOR', 'BỘ ĐIỀU TIẾT NĂNG LƯỢNG CỔ ĐẠI'], R=38, warn=False)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
