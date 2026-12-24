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

cfg = dict(dir=HERE, ep='ep15', sc='scene05', bg='tich_loi', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(wukong=dict(fn=wukong, x=760, R=125, kw=dict(staff=False)), bachlong=dict(fn=horse, x=400, R=105, kw=dict(flip=True, saddle=False)), hacphong=dict(fn=hacphong, x=1380, R=125), impscout=dict(fn=imp, x=1120, R=100, kw=dict(club=False)), impboss=dict(fn=imp, x=1560, R=118, kw=dict(boss=True, club=True)), satang=dict(fn=satang, x=700, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=950, R=125, kw=dict(rake=True)), villager=dict(fn=villager, x=1180, R=80, kw=dict(shirt='#7A9A6A', hat=False)), minh=dict(fn=tang, x=700, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=920, R=118), honghai=dict(fn=honghai, x=1130, R=100), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    for w in list(X): S['base'][w] = dict(pose='stand')
    segA = t < SC['l8'][0]-.2; segB = (not segA) and t < SC['l12'][0]-.2
    S['shake'] = 2
    if segA:
        only(S, ('wukong', 'bachlong', 'hacphong', 'impscout', 'impboss'))
        X.update(wukong=760, bachlong=400, hacphong=1380, impscout=1120, impboss=1560)
        D['bachlong'] = -230
        S['base']['bachlong'] = dict(pose=walk(t, 4))
        S['base']['wukong'] = dict(pose='point' if lid in ('l1', 'l3', 'l6') else 'hips', eyes='angry', mouth='vA')
        S['base']['hacphong'] = dict(pose='hips' if lid not in ('l7',) else 'cheer', eyes='angry', mouth='vA')
        S.setdefault('ckw', {})['hacphong'] = dict(glow=.8 if lid in ('l4', 'l7') else 0)
        if lid in ('l4', 'l5', 'l6'): S['base']['impscout'] = dict(pose=run_pose(t), eyes='angry', mouth='vA'); X['impscout'] = lerp(1250, 900, cl((t-SC['l4'][0])/4.0))
    elif segB:
        S['bg'] = 'village'
        only(S, ('satang', 'bajie', 'villager'))
        X.update(satang=700, bajie=950, villager=1200)
        S['base']['satang'] = dict(pose='kneel' if lid in ('l8', 'l9') else 'stand', eyes='angry', mouth='flat')
        S['base']['bajie'] = dict(pose='point' if lid in ('l8', 'l9') else ('pray' if lid == 'l11' else 'cheer'), eyes='open', mouth='vO')
        S['base']['villager'] = dict(pose='kneel' if lid == 'l10' else 'stand', eyes='happy', mouth='smile')
    else:
        S['bg'] = 'ancient_cave'
        only(S, ('minh', 'r001', 'honghai'))
        X.update(minh=700, r001=920, honghai=1130)
        S['base']['r001'] = dict(pose='stand', eyes='open', mouth='flat'); S['base']['minh'] = dict(pose='point' if lid == 'l13' else 'stand', eyes='open', mouth='flat')
        S['base']['honghai'] = dict(pose='cross', eyes='smug' if lid == 'l15' else 'angry', mouth='smirk' if lid == 'l15' else 'flat')
        S['screen'].append(lambda cr: (cr.set_source_rgba(.2, 1, .8, .10), cr.rectangle(0, 0, W, HH), cr.fill()))
        if lid == 'l12': panel(S, 340, 40, 1240, 400, 'R001', ['BẢN ĐỒ KHÔNG ỔN ĐỊNH', 'CẢM BIẾN TRÁI: MẤT KẾT NỐI'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.08, wide=(1.0, 1.05))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
