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

cfg = dict(dir=HERE, ep='ep08', sc='scene05', bg='forest', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=240, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=440, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=640, R=125, kw=dict(rake=True)), minh=dict(fn=tang, x=860, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=1130, R=125, kw=dict(staff=False)), r001=dict(fn=robot, x=1480, R=118), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l13', 'l15'])
    X.update(satang=240, bachlong=440, bajie=640, minh=860, wukong=1130, r001=1480)
    for w in list(X): S['base'][w] = dict(pose='stand')
    l13 = SC['l13'][0]
    S['ckw'] = {'r001': dict(core='red' if t >= l13 else 'blue')}
    S['base']['r001'] = dict(pose='walk_a' if int(t*6) % 2 == 0 else 'walk_b')
    sw = math.sin(t*5); X['r001'] = 1480-40*sw; X['wukong'] = 1130+30*sw; S['base']['wukong'] = dict(pose=walk(t, 5))
    if lid in ('l7', 'l8'): X['bajie'] = 640; S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO', sweat=1)
    if t >= l13: S['shake'] = 2
    if lid == 'l1': S['base']['wukong'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['wukong'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid == 'l4': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l5': S['base']['wukong'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l6': S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l9': S['base']['satang'] = dict(pose='point', eyes='open', mouth='smile')
    if lid == 'l10': S['base']['bachlong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l12': S['base']['minh'] = dict(pose='headhold', eyes='shock', mouth='vO')
    if lid == 'l14': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l16': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l17': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l18': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid in ('l13', 'l15'): S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.9, .1, .1, .2*(.5+.5*math.sin(t*14))), cr.rectangle(0, 0, W, HH), cr.fill()))
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
    fightfx.hook(S, t, TL, fights.ep08_s5)
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
