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
import fightfx; sys.path.insert(0, str(HERE.parents[1])); import fights

def cl(x, a=0, b=1): return max(a, min(b, x))
def run_pose(t, r=9): return 'run_a' if int(t*r) % 2 == 0 else 'run_b'
def only(S, names): S['show'] = set(n for n in S['show'] if n in names)
def FALL(**k): return dict(pose='fall', eyes='x', mouth='vO', **k)

cfg = dict(dir=HERE, ep='ep12', sc='scene06', bg='tich_loi', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(wukong=dict(fn=wukong, x=800, R=125, kw=dict(staff=False)), bajie=dict(fn=bajie, x=230, R=125, kw=dict(rake=True)), minh=dict(fn=tang, x=420, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=610, R=118), impscout=dict(fn=imp, x=1280, R=100, kw=dict(club=False)), impboss=dict(fn=imp, x=1450, R=118, kw=dict(boss=True, club=True)), nguu=dict(fn=nguu, x=1680, R=125), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    X.update(wukong=800, bajie=230, minh=420, r001=610, impscout=1280, impboss=1450, nguu=1680)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['nguu'] = dict(pose='cross', eyes='smug', mouth='smirk')
    l3 = SC['l3'][0]
    if t >= l3: X['wukong'] = lerp(800, 1100, ease(cl((t-l3)/1.2)))
    if t >= SC['l8'][0]-.5: X['wukong'] = 1100
    if t >= l3 and t < SC['l6'][0]: S['shake'] = 3; S['base']['impscout'] = dict(pose='kneel' if t > l3+2 else 'stand', eyes='x' if t > l3+2 else 'angry', mouth='frown'); S['base']['impboss'] = dict(pose='stand', eyes='angry', mouth='vA')
    if t >= SC['l8'][0]: S['base']['impscout'] = dict(pose='kneel', eyes='x', mouth='frown'); S['base']['impboss'] = dict(pose='kneel', eyes='x', mouth='frown')
    if lid == 'l1': S['base']['nguu'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l2': S['base']['wukong'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['wukong'] = dict(pose='point', eyes='angry', mouth='grin')
    if lid == 'l4': S['base']['bajie'] = dict(pose='cheer', eyes='shock', mouth='vO')
    if lid == 'l5': S['base']['r001'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l6': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l7': S['base']['nguu'] = dict(pose='cross', eyes='open', mouth='flat')
    if lid == 'l9': S['base']['bajie'] = dict(pose='headhold', eyes='shock', mouth='vO')
    if lid == 'l10': S['base']['nguu'] = dict(pose='stand', eyes='smug', mouth='smirk')
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
    fightfx.hook(S, t, TL, fights.ep12_s6)
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
