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

cfg = dict(dir=HERE, ep='ep11', sc='scene04', bg='hoa_van', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=210, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=380, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=560, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=760, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=940, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1110, R=118), honghai=dict(fn=honghai, x=1500, R=100), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l8'])
    X.update(satang=210, bachlong=380, bajie=560, wukong=760, minh=940, r001=1110, honghai=1500)
    for w in list(X): S['base'][w] = dict(pose='stand')
    heat(S, t, .16)
    S['base']['honghai'] = dict(pose='hips', eyes='angry', mouth='grin')
    S.setdefault('ckw', {})['honghai'] = dict(fire=1.0, tm=t)
    S['ckw']['r001'] = dict(core='red' if t > SC['l6'][0] else 'blue')
    S['items'].append((lambda cr, x, y, s, t=t: fireball(cr, x, y, s, t), 1300-((t*320) % 560), 700, .9))
    if lid in ('l3', 'l5', 'l6', 'l8'): S['shake'] = 3
    if lid == 'l1': S['base']['wukong'] = dict(pose='point', eyes='angry', mouth='grin')
    if lid == 'l2': S['base']['honghai'] = dict(pose='cheer', eyes='angry', mouth='grin')
    if lid == 'l3': S['base']['wukong'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l4': S['base']['bajie'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l5': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l6': S['base']['r001'] = dict(pose='stand', eyes='angry', mouth='flat')
    if lid == 'l7': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l8': S['base']['r001'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid == 'l9': S['base']['honghai'] = dict(pose='hips', eyes='smug', mouth='grin')
    if lid == 'l10': S['base']['wukong'] = dict(pose='cross', eyes='angry', mouth='flat')
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
    fightfx.hook(S, t, TL, fights.ep11_s4)
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
