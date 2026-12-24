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

cfg = dict(dir=HERE, ep='ep05', sc='scene01', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=330, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=560, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=800, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=1030, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=1100, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l12', 'l14', 'l16'])
    sx_ = 330+14*t; bx = 560+14*t; wx = 800+14*t; mx = 1030+14*t
    X.update(satang=sx_, bajie=bx, wukong=wx, minh=mx)
    for w in ('satang', 'bajie', 'wukong', 'minh'): S['base'][w] = dict(pose=walk(t, 6))
    S['base']['minh'] = dict(pose=walk(t, 5), sweat=1)
    if lid in ('l11', 'l12', 'l13', 'l14', 'l15', 'l16', 'l17'): S['base']['minh'] = dict(pose='sit'); D['minh'] = -40
    if lid in ('l12', 'l14', 'l16', 'l17', 'l18', 'l19'): S['base']['minh'] = dict(pose='stand') if lid in ('l18', 'l19') else dict(pose='sit')
    if lid in ('l11', 'l12', 'l13', 'l14', 'l15', 'l16', 'l17', 'l18', 'l19'):
        for w in ('satang', 'bajie', 'wukong'): S['base'][w] = dict(pose='stand')
    if lid in ('l11', 'l12', 'l13', 'l14', 'l15', 'l16', 'l17'): S['items'].append((lambda cr, x, y, s: rock(cr, x, y, s), mx, 930, .55)) if False else None
    S['items'].append((sack_big, bx-95, 880, .62)); S['items'].append((sack_big, sx_-95, 880, .62))
    if t < SC['l10'][1]: S['items'].append((lambda cr, x, y, s, t=t: drumstick(cr, x, y, s, -.9+math.sin(t*8)*.15), bx+70, 705, .9))
    cam(S, TL, t, {'satang': sx_, 'bajie': bx, 'wukong': wx, 'minh': mx}, z0=1.15, z1=1.3, wide=(1.0, 1.1))
    if lid is None: S['zoom'] = 1.05; S['focus'] = (mx-300, 650)
    if lid == 'l6':
        k = ease(cl((t-SC['l6'][0])/.4)); bubble(S, 560, 280, 170, lambda cr, cx, cy, r: horse(cr, cx+60, cy+70, 38, dict(eyes='open', mouth='smile'), flip=False), k)
    if lid in ('l11',): S['zoom'] = 1.3
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
