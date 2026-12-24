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

cfg = dict(dir=HERE, ep='ep05', sc='scene04', bg='lake', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=300, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=520, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=740, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=960, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=1220, R=105, kw=dict(flip=True, saddle=False)), longve=dict(fn=naga, x=1900, R=118, kw=dict(guard=True, spear=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l5', 'l19'])
    X.update(minh=300, wukong=520, bajie=740, satang=960, bachlong=1220)
    l6 = SC['l6'][0]
    # whirlpools on the lake
    for i, (rx, ry) in enumerate(((1100, 790), (1400, 770), (800, 800))):
        S['items'].append((lambda cr, x, y, s, rx=rx, ry=ry, t=t, i=i: [ (ell(cr, rx, ry, 70-k*14+math.sin(t*5+i)*4, (70-k*14)*.2), cr.set_source_rgba(1, 1, 1, .8-k*.2), cr.set_line_width(5), cr.stroke()) for k in range(3)] and None, 0, 0, 1)) if t > SC['l1'][0]-.5 else None
    if t < l6-.3: S['show'].discard('longve')
    else:
        k = cl((t-l6+.3)/1.0); X['longve'] = lerp(1880, 1700, ease(k)); D['longve'] = lerp(60, 0, ease(k))
        if k < 1: S['items'].append((lambda cr, x, y, s, kk=k: splash2(cr, 1860, 840, kk, 1.4), 0, 0, 1))
        S['items'].append((lambda cr, x, y, s, t=t: shield_ring(cr, 1700, 890, .0, t), 0, 0, 1))
    S['base']['longve'] = dict(pose='stand')
    if lid in ('l7', 'l9', 'l14', 'l12'): S['base']['bachlong'] = dict(pose='stand')
    if lid == 'l25': S['base']['bachlong'] = dict(pose='kneel')
    if lid == 'l19': panel(S, 300, 40, 1320, 400, 'TỪ KHÓA LIÊN QUAN', ['CỔ ĐẠI', 'HÚT NĂNG LƯỢNG', 'LONG MẠCH'], R=40, warn=True); S['zoom'] = 1.05; S['focus'] = (960, 650)
    if lid == 'l5': S['shake'] = 3
    if lid in ('l13', 'l20'): S['base']['bajie'] = dict(pose='cheer') if lid == 'l13' else S['base'].get('bajie', dict(pose='stand'))
    cam(S, TL, t, {'minh': 300, 'wukong': 520, 'bajie': 740, 'satang': 960, 'bachlong': 1100, 'longve': X.get('longve', 1700)}, z0=1.2, z1=1.35, wide=(1.0, 1.1))
    if lid is None: S['zoom'] = 1.05; S['focus'] = (1000, 650)
    if lid in ('l6', 'l8', 'l10', 'l13'): S['zoom'] = lerp(1.1, 1.2, TL.u_of(lid, t)); S['focus'] = (1100, 660)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
