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

cfg = dict(dir=HERE, ep='ep08', sc='scene04', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=240, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=440, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=640, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=1400, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=860, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1130, R=118), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l18'])
    X.update(satang=240, bachlong=440, bajie=640, wukong=1400, minh=860, r001=1130)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    l8 = SC['l8'][0]; l14 = SC['l14'][0]
    if lid in ('l1', 'l2'): S['items'].append((lambda cr, x, y, s: rock(cr, x, y, s), 1280, 920, .22))
    if lid in ('l4', 'l5', 'l6', 'l7'):
        for i in range(3): S['items'].append((lambda cr, x, y, s, i=i: apple(cr, x, y, s, t*3+i), 760+((t*260+i*140) % 420), 700+i*40-60*abs(math.sin(t*5+i)), .9))
    if t >= l8: S['ckw'] = {'r001': dict(core='red' if t >= l14 else 'blue')}
    if t >= SC['l10'][0]: X['r001'] = lerp(1130, 700, ease(cl((t-SC['l10'][0])/1.5))); S['base']['r001'] = dict(pose='walk_a' if int(t*6) % 2 == 0 else 'walk_b')
    if t >= SC['l11'][0]: X['bajie'] = lerp(600, 250, ease(cl((t-SC['l11'][0])/1.2)))
    if t >= l14: X['r001'] = lerp(700, 1050, ease(cl((t-l14)/1.2))); S['shake'] = 2 if lid in ('l14', 'l15', 'l16') else 0
    if lid == 'l1': S['base']['minh'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['minh'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l4': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l6': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l7': S['base']['bajie'] = dict(pose='tantrum', eyes='happy', mouth='vO')
    if lid == 'l9': S['base']['bajie'] = dict(pose='shrug', eyes='dots', mouth='frown')
    if lid == 'l11': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l12': S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l13': S['base']['wukong'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l15': S['base']['wukong'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid == 'l16': S['base']['wukong'] = dict(pose='hips', eyes='angry', mouth='smirk')
    if lid == 'l17': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l19': S['base']['minh'] = dict(pose='headhold', eyes='shock', mouth='vO')
    if lid == 'l18': S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.9, .1, .1, .18*(.5+.5*math.sin(t*14))), cr.rectangle(0, 0, W, HH), cr.fill()))
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
