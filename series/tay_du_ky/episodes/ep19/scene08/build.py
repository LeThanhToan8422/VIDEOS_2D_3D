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

cfg = dict(dir=HERE, ep='ep19', sc='scene08', bg='ancient_cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=200, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=370, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=540, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=700, R=100), wukong=dict(fn=wukong, x=880, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=1050, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=1250, R=122), r001=dict(fn=robot, x=1430, R=118), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l6', 'l8', 'l10', 'l12'])
    X.update(satang=200, bachlong=370, bajie=540, honghai=700, wukong=880, minh=1050, trankha=1250, r001=1430)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['screen'].append(lambda cr: (cr.set_source_rgba(.02, .02, .1, .1), cr.rectangle(0, 0, W, HH), cr.fill()))
    l6 = SC['l6'][0]
    if t < l6-.3:
        only(S, ('none',))
        S['items'].append((lambda cr, x, y, s, t=t: sphere_spy(cr, x, y, s, t, 1.0, 1.0), 960, 560, 3.2))
        S['screen'].append(lambda cr: silhouette(cr, 560, 900, 600, .85))
        glitch(S, t, .2)
        panel(S, 340, 40, 1240, 400, 'PROJECT: WESTWARD', ['TEAM DATA: RECEIVED', 'SUBJECT 04: IDENTITY SHATTERED', 'STATUS: ACTIVE'], R=38, warn=True)
    else:
        S['bg'] = 'cave'
        S['base']['r001'] = dict(pose='kneel', eyes='closed', mouth='flat'); S.setdefault('ckw', {})['r001'] = dict(core='off')
    if lid == 'l7': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l9': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l11': S['base']['minh'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l13': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l14': S['base']['honghai'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l15': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if t >= l6 and lid in ('l6', 'l8', 'l10', 'l12'): glitch(S, t, .5)
    if lid == 'l10': S['base']['wukong'] = dict(pose='cross', eyes='angry', mouth='flat'); S['base']['bajie'] = dict(pose='stand', eyes='shock', mouth='vO'); S['base']['honghai'] = dict(pose='cross', eyes='angry', mouth='flat'); S['base']['trankha'] = dict(pose='stand', eyes='shock', mouth='flat'); X['trankha'] = 1300
    if lid in ('l11', 'l12', 'l13', 'l14', 'l15'): S['base']['wukong'] = dict(pose='cross', eyes='angry', mouth='flat'); S['base']['bajie'] = dict(pose='stand', eyes='shock', mouth='vO'); S['base']['honghai'] = dict(pose='cross', eyes='angry', mouth='flat'); S['base']['trankha'] = dict(pose='stand', eyes='shock', mouth='flat'); X['trankha'] = 1300
    if lid in ('l11', 'l12', 'l13', 'l14', 'l15') or (lid is None and t > SC['l12'][0]): panel(S, 340, 40, 1240, 400, 'UNKNOWN SUBJECT', ['CONNECTION: ACTIVE', 'DATA TRANSFER: IN PROGRESS'], R=38, warn=True)
    if t >= SC['l6'][0]-.3: cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    else: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
