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

cfg = dict(dir=HERE, ep='ep05', sc='scene03', bg='lake', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=620, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=300, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=450, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=130, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=1230, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l16', 'l18', 'l20', 'l34'])
    X.update(minh=760, wukong=420, bajie=560, satang=230, bachlong=1230)
    S['items'].append((book, 850, 745, 1.0))
    cap = {'l8': 'ĐIỀU 1: KHÔNG GỌI LÀ NGỰA', 'l10': 'ĐIỀU 2: KHÔNG CHỞ QUÁ TẢI', 'l12': 'ĐIỀU 3: ĂN UỐNG RIÊNG', 'l22': 'ĐIỀU 4: GIỮ VỆ SINH', 'l27': 'KHÔNG LINH QUẢ = KHÔNG VẬN CHUYỂN', 'l28': 'CỔ PHẦN!'}
    if lid in cap: caption(S, cap[lid], y=95, size=52, a=ease(cl((t-SC[lid][0])/.2)))
    if lid in ('l11', 'l23', 'l21'): S['base']['bajie'] = dict(pose='tantrum')
    if lid in ('l13', 'l26', 'l35'): S['base']['minh'] = dict(pose='tantrum' if lid != 'l26' else 'headhold')
    if lid == 'l14': S['base']['bachlong'] = dict(pose='stand')
    if SC['l24'][0] <= t < SC['l25'][1]: S['items'].append((lambda cr, x, y, s, k=cl((t-SC['l24'][0])/.8): ell(cr, 600, 760+k*120, 14, 10) and None or (cr.set_source_rgb(.8, .5, .2), cr.fill()), 0, 0, 1))
    cam(S, TL, t, {'minh': 760, 'wukong': 420, 'bajie': 560, 'satang': 230, 'bachlong': 1140}, z0=1.25, z1=1.4, wide=(1.0, 1.1))
    if lid is None: S['zoom'] = 1.05; S['focus'] = (860, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
