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

cfg = dict(dir=HERE, ep='ep05', sc='scene06', bg='lake', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=560, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=300, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=420, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=180, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=1130, R=105, kw=dict(flip=True, saddle=False)), longve=dict(fn=naga, x=1760, R=118, kw=dict(guard=True, spear=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l14', 'l16'])
    X.update(minh=700, wukong=420, bajie=540, satang=240, bachlong=1130)
    l3 = SC['l3']
    if t >= l3[1]-.2:
        k = cl((t-l3[1]+.2)/.8); X['longve'] = lerp(1700, 2000, ease(k)); D['longve'] = lerp(0, 90, ease(k)); S['base']['longve'] = dict(pose='stand')
        if k >= 1: S['show'].discard('longve')
    else: X['longve'] = 1700
    if t < l3[1]-.2: S['base']['longve'] = dict(pose='stand', sweat=1)
    S['items'].append((book, 790, 745, 1.0))
    if lid in ('l8', 'l10', 'l12'): S['base']['minh'] = dict(pose='stand')
    if lid == 'l15': S['base']['minh'] = dict(pose='tantrum')
    if lid in ('l22', 'l24'): S['base']['bajie'] = dict(pose='tantrum')
    if lid == 'l25': S['base']['wukong'] = dict(pose='stand'); S['base']['bachlong'] = dict(pose='stand')
    if t >= SC['l25'][1]-.8: D['wukong'] = 0
    if lid in ('l8', 'l9', 'l10', 'l11', 'l12', 'l13', 'l18', 'l19', 'l20', 'l21'):
        S['items'].append((lambda cr, x, y, s, t=t: (rrect(cr, 600, 70+math.sin(t*3)*5, 700, 120, 14), cr.set_source_rgba(.4, .9, 1, .18), cr.fill_preserve(), cr.set_source_rgba(.4, .9, 1, .9), cr.set_line_width(5), cr.stroke()), 0, 0, 1)) if False else None
    cam(S, TL, t, {'minh': 700, 'wukong': 420, 'bajie': 540, 'satang': 240, 'bachlong': 1060, 'longve': X.get('longve', 1700)}, z0=1.25, z1=1.4, wide=(1.0, 1.1))
    if lid is None: S['zoom'] = 1.05; S['focus'] = (860, 650)
    if lid in ('l14', 'l16'): panel(S, 360, 40, 1200, 340, 'NGÂN SÁCH', ['HIỆN TẠI: -128 LƯỢNG'], R=44, warn=True); S['zoom'] = 1.05; S['focus'] = (860, 650)
    if lid == 'l25': S['base']['bachlong'] = dict(pose='stand')
    if SC['l25'][1]-1.2 <= t:
        D['wukong'] = 0
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
