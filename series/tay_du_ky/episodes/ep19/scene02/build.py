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

cfg = dict(dir=HERE, ep='ep19', sc='scene02', bg='cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=190, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=350, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=510, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=650, R=100), wukong=dict(fn=wukong, x=800, R=125, kw=dict(staff=False)), trankha=dict(fn=trankha, x=980, R=122), r001=dict(fn=robot, x=1150, R=118), minh=dict(fn=tang, x=1450, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l6', 'l7'])
    X.update(satang=190, bachlong=350, bajie=510, honghai=650, wukong=800, trankha=980, r001=1150, minh=1450)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['screen'].append(lambda cr: (cr.set_source_rgba(.02, .02, .1, .1), cr.rectangle(0, 0, W, HH), cr.fill()))
    S['base']['r001'] = dict(pose='kneel', eyes='closed', mouth='flat'); S.setdefault('ckw', {})['r001'] = dict(core='off')
    if lid == 'l1': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l2': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l3': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l4': S['base']['wukong'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l5': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l8': S['base']['minh'] = dict(pose='point', eyes='shock', mouth='flat')
    if lid == 'l9': S['base']['satang'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l10': S['base']['bajie'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l11': S['base']['honghai'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l12': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l13': S['base']['trankha'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l14': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l15': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l16': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l17': S['base']['trankha'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l18': S['base']['trankha'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l19': S['base']['minh'] = dict(pose='cross', eyes='open', mouth='flat')
    S['items'].append((lambda cr, x, y, s: circuit_gadget(cr, x, y, s, 0), 1300, 905, 1.1))
    if lid in ('l6', 'l7'): glitch(S, t, .25)
    if lid == 'l20': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l21': S['base']['wukong'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l22': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l23': S['base']['trankha'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l7': panel(S, 340, 40, 1240, 400, 'ACCESS LOG', ['CORE REGULATOR: 02:13', 'TEAM IDENTIFICATION: 02:14', 'NORTHERN ZONE: 02:15', 'MEMORY BLOCK 07: DENIED'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
