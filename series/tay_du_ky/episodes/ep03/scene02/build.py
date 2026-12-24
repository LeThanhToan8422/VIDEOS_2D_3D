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

cfg = dict(dir=HERE, ep='ep03', sc='scene02', bg='village', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(bajie=dict(fn=bajie, x=1540, R=125, dy=-46, pose='sit', kw=dict(rake=False)), villager=dict(fn=villager, x=1000, R=118, pose='stand')),
  head=[('open', 1.2)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    l9 = SC['l9'][0]; l10 = SC['l10'][0]
    if t < l10-.2:
        S['items'].append((hammock_front, 0, 0, 1)); S['base']['bajie'] = dict(pose='sit')
        if t < SC['l8'][1]+.3: S['items'].append((lambda cr, x, y, s, t=t: drumstick(cr, x, y, s, -.9+math.sin(t*3)*.2), 1468, 700+math.sin(t*3)*6, .95))
        S['items'].append((lambda cr, x, y, s, f=(1.0 if t < l9 else 0.0): food_plate(cr, x, y, s, f), 1660, 770, .8))
    else:
        S['base']['bajie'] = dict(pose='stand'); D['bajie'] = -46*(1-ease(cl((t-l10+.2)/.3)))+88*0 - (-46)*0
        D['bajie'] = (-46)*(1-ease(cl((t-l10+.2)/.3))) - (-46)
    if t >= SC['l6'][0]+.4:
        k = cl((t-SC['l6'][0]-.4)/2.4); X['villager'] = lerp(1000, -150, ease(k))
        if k < 1: S['base']['villager'] = dict(pose=walk(t, 6))
    if 'l7' in SC and t >= SC['l7'][0]: S['show'].discard('villager')
    if lid is None: S['zoom'] = 1.15; S['focus'] = (1250, 650)
    elif n <= 6: S['zoom'] = 1.4; S['focus'] = (1300, 700)
    else: S['zoom'] = lerp(1.55, 1.72, TL.u_of(lid, t)); S['focus'] = (1540, 720)
    if lid == 'l9': S['shake'] = 5
    if lid in ('l11', 'l12'):
        uu = TL.u_of(lid, t) if lid == 'l11' else 1.0
        for i, ang in enumerate((-.1, .9, 3.2)):
            if uu > i*.33: S['items'].append((lambda cr, x, y, s, a=ang, t=t: smell(cr, x, y, s, a, t), 1540+(-30 if ang > 2 else 40), 650, 1.2))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
