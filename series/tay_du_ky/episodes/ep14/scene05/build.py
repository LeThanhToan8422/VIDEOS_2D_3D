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

cfg = dict(dir=HERE, ep='ep14', sc='scene05', bg='foothill', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=180, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=340, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=500, R=125, kw=dict(rake=True)), minh=dict(fn=tang, x=660, R=125, kw=dict(staff=True)), honghai=dict(fn=honghai, x=830, R=100), wukong=dict(fn=wukong, x=1000, R=125, kw=dict(staff=False)), nhilang=dict(fn=nhilang, x=1420, R=125), haotk=dict(fn=haotk, x=1650, R=108, kw=dict(flip=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    X.update(satang=180, bachlong=340, bajie=500, minh=660, honghai=830, wukong=1000, nhilang=1420, haotk=1650)
    for w in list(X): S['base'][w] = dict(pose='stand')
    l1 = SC['l1'][0]; l5 = SC['l5'][0]; l13 = SC['l13'][0]
    if t >= l1: X['wukong'] = lerp(1000, 1250, ease(cl((t-l1)/1.6)))
    if t >= l1+1.6: X['wukong'] = 1250 + 40*math.sin(t*9)
    if t >= l1+1.6: S['shake'] = 3
    if t >= l5 and t < l5+2.5: D['wukong'] = -180*math.sin(cl((t-l5)/2.5)*math.pi)
    if t >= SC['l6'][0]: X['haotk'] = lerp(1650, 560, ease(cl((t-SC['l6'][0])/.8))); S['base']['haotk'] = dict(pose=walk(t, 8), eyes='angry', mouth='vA')
    if t >= SC['l9'][0]: X['haotk'] = lerp(560, 1500, ease(cl((t-SC['l9'][0])/.9)))
    if t >= SC['l11'][0]: D['bachlong'] = -220; S['base']['bachlong'] = dict(pose='run_a')
    if t >= l13: S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(1, .85, .2, .25), cr.rectangle(0, 0, W, HH), cr.fill())); X['wukong'] = 1100
    S['base']['nhilang'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l1': S['base']['wukong'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l2': S['base']['nhilang'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l3': S['base']['wukong'] = dict(pose='tantrum', eyes='happy', mouth='grin')
    if lid == 'l4': S['base']['nhilang'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l5': S['base']['wukong'] = dict(pose='point', eyes='smug', mouth='grin')
    if lid == 'l6': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l7': S['base']['bajie'] = dict(pose='pray', eyes='shock', mouth='vO')
    if lid == 'l8': S['base']['honghai'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l9': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l10': S['base']['honghai'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l12': S['base']['satang'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l13': S['base']['nhilang'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l14': S['base']['wukong'] = dict(pose='fall', eyes='shock', mouth='vO')
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.05, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
    fightfx.hook(S, t, TL, fights.ep14_s5)
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
