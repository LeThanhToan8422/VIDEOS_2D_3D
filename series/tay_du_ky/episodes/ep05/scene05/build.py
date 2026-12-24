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

cfg = dict(dir=HERE, ep='ep05', sc='scene05', bg='lake', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=260, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=480, R=125, kw=dict(staff=False)), bajie=dict(fn=bajie, x=700, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=920, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=1200, R=105, kw=dict(flip=True, saddle=False)), longve=dict(fn=naga, x=1700, R=118, kw=dict(guard=True, spear=False)), g1=dict(fn=naga, x=1560, R=118, kw=dict(guard=True, spear=False)), g2=dict(fn=naga, x=1860, R=118, kw=dict(guard=True, spear=False)), g3=dict(fn=naga, x=1950, R=118, kw=dict(guard=True, spear=False))),
  beats_after={'l19': [('morph', 2.6)]}, head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    l5 = SC['l5']; l15 = SC['l15']; mp = SC['morph']
    X.update(minh=260, wukong=480, bajie=700, satang=920, bachlong=1200, longve=1700, g1=1560, g2=1860, g3=1950)
    for k in ('g1', 'g2', 'g3'): S['base'][k] = dict(pose='stand')
    S['base']['longve'] = dict(pose='stand')
    if t < l5[1]:
        for k in ('g1', 'g2', 'g3'): S['show'].discard(k)
    else:
        kk = cl((t-l5[1]-0.1)/1.0)
        for k, x0 in (('g1', 1560), ('g2', 1860), ('g3', 1950)):
            D[k] = lerp(70, 0, ease(kk))
        if kk < 1: S['items'].append((lambda cr, x, y, s, kk=kk: splash2(cr, 1760, 850, kk, 2.2), 0, 0, 1))
    if lid in ('l6', 'l8', 'l9', 'l10'): S['base']['bajie'] = dict(pose='cheer') if lid == 'l6' else dict(pose='stand')
    if lid in ('l8', 'l10'): S['base']['bajie'] = dict(pose='shrug')
    if t >= l15[0] and t < mp[0]:
        kf = cl((t-l15[0])/.9)
        X['g1'] = lerp(1560, 820, ease(kf)); S['base']['g1'] = dict(pose=run_pose(t, 10)) if kf < 1 else dict(pose='tantrum')
        X['g2'] = lerp(1860, 1050, ease(kf)); S['base']['g2'] = dict(pose=run_pose(t+.1, 10)) if kf < 1 else dict(pose='tantrum')
        S['base']['wukong'] = dict(pose='tantrum'); S['base']['bajie'] = dict(pose='tantrum')
        S['items'].append((lambda cr, x, y, s, t=t: shield_ring(cr, 590, 890, .9, t, 330), 0, 0, 1))
        S['shake'] = 5
    cam(S, TL, t, {'minh': 260, 'wukong': 480, 'bajie': 700, 'satang': 920, 'bachlong': 1100, 'longve': 1700}, z0=1.2, z1=1.35, wide=(1.0, 1.1))
    if lid is None: S['zoom'] = 1.05; S['focus'] = (1000, 650)
    if t >= l15[0] and t < mp[0] and lid not in (None,): S['zoom'] = 1.05; S['focus'] = (1000, 650)
    # ---- morph beat: Bach Long Ma leaps, flash, dragon surges from the lake and sweeps the guards back
    if mp[0] <= t < mp[1]:
        u2 = (t-mp[0])/(mp[1]-mp[0]); S['zoom'] = 1.05; S['focus'] = (1000, 600)
        if u2 < .3:
            k = u2/.3; D['bachlong'] = -300*math.sin(k*math.pi*.9); X['bachlong'] = 1200
        else:
            S['show'].discard('bachlong')
        if .28 <= u2 < .45: S['flash'] = .9*(1-(u2-.28)/.17)
        if u2 >= .3:
            rise = ease(cl((u2-.3)/.35)); S['items'].append((lambda cr, x, y, s, rise=rise, t=t: dragon_white(cr, 1000, 800, 1.55, t, rise), 0, 0, 1))
        if u2 >= .55:
            kk = cl((u2-.55)/.35)
            for k, x0 in (('g1', 820), ('g2', 1050), ('longve', 1700), ('g3', 1950)): X[k] = lerp(x0, 2300, ease(kk)); D[k] = -220*math.sin(kk*math.pi); S['base'][k] = FALL()
            S['shake'] = 14*(1-kk)
    if t >= mp[1]:
        S['show'].discard('bachlong')
        for k in ('g1', 'g2', 'g3'): S['show'].discard(k)
        X['longve'] = 1500+ (0)
        S['items'].append((lambda cr, x, y, s, t=t: dragon_white(cr, 1000, 800, 1.55, t, 1.0), 0, 0, 1))
        S['base']['longve'] = dict(pose='fall', eyes='dots', mouth='vO', sweat=1); X['longve'] = 1750; D['longve'] = 0
        if lid in ('l20',): S['base']['bajie'] = dict(pose='shock') if False else dict(pose='cheer')
        if lid in ('l20', 'l21', 'l22'): S['zoom'] = 1.05; S['focus'] = (1000, 600)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
    fightfx.hook(S, t, TL, fights.ep05_s5)
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
