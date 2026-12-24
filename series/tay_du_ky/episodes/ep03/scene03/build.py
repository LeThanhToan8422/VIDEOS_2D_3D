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

cfg = dict(dir=HERE, ep='ep03', sc='scene03', bg='village', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=420, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=700, R=125, kw=dict(staff=False)), bajie=dict(fn=bajie, x=1540, R=125, dy=-46, pose='sit', kw=dict(rake=False)), villager=dict(fn=villager, x=1000, R=118)),
  head=[('walkin', 2.2)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    l16 = SC['l16'][0]; l9 = SC['l9'][0]
    mx, wx = 420, 700
    if t < SC['l1'][0]:
        k = cl(t/SC['walkin'][1]); mx = lerp(60, 420, ease(k)); wx = lerp(340, 700, ease(k))
        if k < 1: S['base']['minh'] = dict(pose=walk(t, 6)); S['base']['wukong'] = dict(pose=walk(t, 6))
    else:
        k = cl((t-SC['l2'][0]-.2)/1.4); mx = lerp(420, 980, ease(k)); wx = lerp(700, 1200, ease(k))
        if t >= l9: mx = lerp(980, 1330, ease(cl((t-l9)/1.0)))
        mv = (SC['l2'][0]+.2 < t < SC['l3'][0]+.2) or (l9 <= t < l9+1.0)
        if mv: S['base']['minh'] = dict(pose=walk(t, 7))
        if SC['l2'][0]+.2 < t < SC['l3'][0]+.2: S['base']['wukong'] = dict(pose=walk(t, 7))
    X.update(minh=mx, wukong=wx, villager=1000)
    if t >= SC['l3'][0]: S['show'].discard('villager')
    if t < l16-.1:
        S['items'].append((hammock_front, 0, 0, 1)); S['base']['bajie'] = dict(pose='sit', eyes='closed') if t < SC['l10'][0]-.3 else dict(pose='sit')
        S['items'].append((lambda cr, x, y, s: drumstick(cr, x, y, s, -.9), 1468, 706, .95))
    else:
        S['base']['bajie'] = dict(pose='stand'); D['bajie'] = (-46)*(1-ease(cl((t-l16+.1)/.25))) - (-46)
    cam(S, TL, t, {'minh': mx, 'wukong': wx, 'bajie': 1540, 'villager': 1000}, wide=(1.2, 1.3))
    if lid in ('l1', 'l2'): S['zoom'] = 1.25; S['focus'] = (700, 680)
    if lid is None: S['zoom'] = 1.15; S['focus'] = (900, 660)
    if lid in ('l16', 'l17', 'l18'):
        S['zoom'] = 1.3; S['focus'] = (1350, 680)
        if lid != 'l16': S['items'].append((lambda cr, x, y, s, t=t: bolt(cr, 1270, 640, 1470, 640, t), 0, 0, 1))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
