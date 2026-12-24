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

cfg = dict(dir=HERE, ep='ep06', sc='scene05', bg='foothill', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=380, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=640, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=870, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=1120, R=125, kw=dict(staff=False), pose='cross'), bachlong=dict(fn=horse, x=1500, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l2', 'l4', 'l6', 'l8', 'l10', 'l23'])
    X.update(minh=380, bajie=640, satang=870, wukong=1120, bachlong=1500)
    for w in ('minh', 'bajie', 'satang', 'wukong', 'bachlong'): S['base'][w] = dict(pose='stand')
    l12 = SC['l12'][0]; l15 = SC['l15'][0]; l17 = SC['l17']
    S['base']['minh'] = dict(pose='stand')
    if lid in ('l1',): S['base']['minh'] = dict(pose='cheer')
    if lid in ('l3', 'l5'): S['base']['minh'] = dict(pose='shrug')
    if lid in ('l7', 'l9', 'l16', 'l22'): S['base']['minh'] = dict(pose='tantrum')
    if lid in ('l11',): S['base']['minh'] = dict(pose='headhold')
    # monitor: valley -> tower -> noise
    if t < l12 - .1:
        nz = 0 if lid in ('l1', 'l2', 'l3') else (.25 if lid in ('l4', 'l5', 'l6') else .55 if lid in ('l7', 'l8') else .85)
        cam_view(S, 'tower' if lid not in ('l1',) else 'valley', t, ease(cl(t/.4)), noise=nz)
    elif t < l12 + 2.2: cam_view(S, 'shot', t, 1.0, noise=.9); S['shake'] = 4
    elif t < l15: cam_view(S, 'static', t, 1.0, noise=1.0, lens='NO SIGNAL')
    # Wukong launches
    if t >= l15:
        k = cl((t-l15)/.5)
        if t < l17[1]+.3:
            D['wukong'] = -ease(k)*60 if t < l17[0] else -60-ease(cl((t-l17[0])/.4))*900
            S['base']['wukong'] = dict(pose='point' if t < l17[0] else 'cheer', mouth='grin')
        else: S['show'].discard('wukong')
    if t >= l17[0]+.3 and t < l17[1]+.3: S['items'].append((lambda cr, x, y, s: cloud_ride(cr, x, y, s), 1120, 540, 1.0))
    if lid in ('l13', 'l14'): S['base']['wukong'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid in ('l18', 'l19', 'l20', 'l21', 'l22', 'l23'):
        S['base']['bajie'] = dict(pose='shrug', sweat=1) if lid in ('l18',) else S['base']['bajie']
    if lid == 'l21': S['base']['bachlong'] = dict(pose='stand', mouth='smirk')
    cam(S, TL, t, {'minh': 380, 'bajie': 640, 'satang': 870, 'wukong': 1120, 'bachlong': 1400}, z0=1.15, z1=1.3, wide=(1.0, 1.1))
    if lid is None: S['zoom'] = 1.05; S['focus'] = (860, 650)
    if t < l15 and lid not in ('l1',): S['zoom'] = 1.1; S['focus'] = (700, 660)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
