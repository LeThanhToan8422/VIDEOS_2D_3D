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

cfg = dict(dir=HERE, ep='ep06', sc='scene03', bg='foothill', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=520, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=300, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=900, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=1150, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=1480, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l10', 'l12', 'l23'])
    X.update(minh=520, wukong=300, bajie=900, satang=1150, bachlong=1480)
    for w in ('minh', 'wukong', 'bajie', 'satang', 'bachlong'): S['base'][w] = dict(pose='stand')
    l5 = SC['l5'][0]; l7 = SC['l7'][0]; l15 = SC['l15'][0]; l16 = SC['l16'][0]
    dx, dy, tl_ = 700, 905, 0.0
    land = (760, 905)
    if t < l5: pass
    elif t < l7: k = cl((t-l5)/(l7-l5)); dx = 700+200*ease(k); dy = 905-430*ease(k); tl_ = -.35*math.sin(k*3)
    elif t < l7+1.1: k = cl((t-l7)/1.1); dx = lerp(900, 800, k); dy = 475+430*k*k; tl_ = 6.28*k
    elif t < l15: dx, dy, tl_ = 800, 905, .15
    elif t < l16+3.5: k = cl((t-l15)/1.3); dx = lerp(800, 900, ease(k)); dy = lerp(905, 380, ease(k)); tl_ = math.sin(t*3)*.05
    else:
        k = cl((t-l16-3.5)/3.0); dx = lerp(900, 1000, k); dy = lerp(380, 130, ease(k)); tl_ = math.sin(t*3)*.05
    S['items'].append((lambda cr, x, y, s, t=t, tl_=tl_: drone_item(cr, x, y, s, 0.0 if t < l5 or l7+1.1 <= t < l15 else t, 0, tl_), dx, dy, 1.0))
    if l7 <= t < l7+.9: S['base']['bajie'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid == 'l1': S['base']['minh'] = dict(pose='cheer')
    if lid in ('l5', 'l6'): S['base']['minh'] = dict(pose='point', eyes='shock', mouth='vO', sweat=1)
    if lid == 'l7': S['base']['bajie'] = dict(pose='tantrum')
    if lid == 'l8': S['base']['wukong'] = dict(pose='cheer')
    if lid in ('l9', 'l11'): S['base']['minh'] = dict(pose='tantrum')
    if lid in ('l14', 'l15'): S['base']['minh'] = dict(pose='kneel') if lid == 'l14' else dict(pose='stand')
    if lid in ('l16', 'l17', 'l18', 'l19', 'l20', 'l21'): cam_view(S, 'heads', t, ease(cl((t-l16+.2)/.3)))
    if lid in ('l22',): cam_view(S, 'heads', t, 1.0)
    if lid in ('l23', 'l24', 'l25', 'l26', 'l27'): cam_view(S, 'valley', t, 1.0)
    if lid == 'l24': S['shake'] = 2
    if lid in ('l26',): S['base']['wukong'] = dict(pose='tantrum')
    if lid == 'l27': S['base']['minh'] = dict(pose='hips', eyes='angry', mouth='vA')
    cam(S, TL, t, {'minh': 520, 'wukong': 300, 'bajie': 900, 'satang': 1150, 'bachlong': 1400}, z0=1.15, z1=1.3, wide=(1.0, 1.1))
    if lid is None: S['zoom'] = 1.05; S['focus'] = (860, 650)
    if lid in ('l16', 'l17', 'l18', 'l19', 'l20', 'l21', 'l22', 'l23', 'l24', 'l25', 'l26', 'l27'): S['zoom'] = 1.05; S['focus'] = (860, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
