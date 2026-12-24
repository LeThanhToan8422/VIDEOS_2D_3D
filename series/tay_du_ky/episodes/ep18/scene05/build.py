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

cfg = dict(dir=HERE, ep='ep18', sc='scene05', bg='barrier', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=170, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=330, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=500, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=650, R=100), wukong=dict(fn=wukong, x=800, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=1000, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=1140, R=122), quanam=dict(fn=quanam, x=1400, R=122), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l4', 'l6', 'l8', 'l15'])
    X.update(satang=170, bachlong=330, bajie=500, honghai=650, wukong=800, minh=1000, trankha=1130, quanam=1380)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['quanam'] = dict(pose='stand', eyes='open', mouth='smile')
    l10, l11, l15, l18 = SC['l10'][0], SC['l11'][0], SC['l15'][0], SC['l18'][0]
    if l10 <= t < l15: S['items'].append((lambda cr, x, y, s, t=t: jade_swirl(cr, x, y, s, t, 1.0), 1200, 560, 1.4))
    if l15 <= t < l15+.8: S['items'].append((lambda cr, x, y, s, t=t, k=ease(cl((t-l15)/.5)): jade_swirl(cr, x, y, s, t, 1.0), 1200, 560, 1.4))
    if l15 <= t < l18+.2:
        S['items'].append((lambda cr, x, y, s, t=t, k=ease(cl((t-l15)/.5)): dark_beam(cr, 1200, 520, 1380, 560, t, k), 0, 0, 1.0)); S['shake'] = 4
    if l15 <= t < l18+.1: S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.8, .1, .2, .16+.06*math.sin(t*20)), cr.rectangle(0, 0, W, HH), cr.fill()))
    if t >= l18: S['items'].append((lambda cr, x, y, s, t=t, k=min(1.0, .4+.6*ease(cl((t-l18)/.4))): white_shield(cr, 1380, 890, k, t, 300), 0, 0, 1.0)); S['shake'] = max(S.get('shake', 0), 3 if t < l18+1.2 else 0)
    if t >= l18+.2 and t < l18+1.8: S['items'].append((lambda cr, x, y, s: crack(cr, x, y, s, .8), 1220, 840, 1.0))
    if lid == 'l2': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l9': S['base']['minh'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l10': S['base']['quanam'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l11': S['base']['quanam'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid == 'l12': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l13': S['base']['quanam'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l14': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l16': S['base']['honghai'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l17': S['base']['wukong'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l18': S['base']['quanam'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l20': S['base']['quanam'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid in ('l4', 'l6', 'l8', 'l15'): glitch(S, t, .5 if lid == 'l15' else .3)
    if t >= SC['l19'][0]-.3: S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(0, 0, .05, .3), cr.rectangle(0, 0, W, HH), cr.fill()))
    if lid == 'l4': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['YÊU CẦU TRUY CẬP CẤP CAO'], R=38, warn=True)
    if lid == 'l6': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['KHÔNG ĐỦ QUYỀN'], R=38, warn=True)
    if lid == 'l8': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['TỪ CHỐI'], R=38, warn=True)
    if lid == 'l10': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['MEMORY BLOCK 07 - 08', 'ORIGINAL OPERATOR', 'SECONDARY SUBJECT', 'GUARDIAN CORE NETWORK'], R=38, warn=True)
    if lid == 'l11': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ORIGINAL OPERATOR: UNKNOWN', 'SUBJECT LÊ MINH: CONFIRMED'], R=38, warn=True)
    if lid == 'l15': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['TRUY CẬP TRÁI PHÉP', 'KHỞI ĐỘNG GIAO THỨC BẢO VỆ'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
