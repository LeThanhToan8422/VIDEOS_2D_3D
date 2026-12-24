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

cfg = dict(dir=HERE, ep='ep06', sc='scene01', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(bachlong=dict(fn=horse, x=300, R=105, kw=dict(flip=False, saddle=False)), satang=dict(fn=satang, x=620, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=850, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=1070, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=1290, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=1100, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    d = 13*t
    X.update(bachlong=300+d, satang=620+d, bajie=850+d, wukong=1070+d, minh=1290+d)
    for w in ('bachlong', 'satang', 'bajie', 'wukong', 'minh'): S['base'][w] = dict(pose=walk(t, 6))
    S['base']['minh'] = dict(pose=walk(t, 5), sweat=1)
    S['base']['bachlong'] = dict(pose=walk(t, 4))
    S['items'].append((sack_big, X['satang']-95, 880, .62)); S['items'].append((sack_big, X['satang']-140, 880, .5))
    if t < SC['l10'][1]: S['items'].append((lambda cr, x, y, s, t=t: drumstick(cr, x, y, s, -.9+math.sin(t*8)*.15), X['bajie']+70, 705, .9))
    halt = lid in ('l12', 'l13', 'l14', 'l16', 'l17', 'l18', 'l19', 'l20', 'l21')
    if halt:
        for w in ('bachlong', 'satang', 'bajie', 'wukong'): S['base'][w] = dict(pose='stand')
    if lid in ('l17', 'l18', 'l19'): S['base']['minh'] = dict(pose='stand')
    if lid in ('l15',): S['items'].append((lambda cr, x, y, s, t=t: [ (stroke_curve(cr, [(x-80+k*16, y-18+math.sin(t*20+k)*6), (x+80+k*16, y-18)], 4, (1, .7, .2))) for k in range(3)] and None, X['bajie'], 960, 1))
    if lid in ('l4', 'l5', 'l6', 'l7'):
        k = ease(cl((t-SC['l4'][0])/.4)); kk = 1 if lid != 'l7' else 1-ease(cl((t-SC['l7'][0])/.25))
        bubble(S, X['minh']-420, 300, 150, wheel_icon, k*kk)
    if lid in ('l23', 'l24', 'l25', 'l26', 'l27'):
        bubble(S, 960, 300, 170, drone_icon, ease(cl((t-SC['l25'][0]+.6)/.4)) if lid in ('l25', 'l26', 'l27') else 0)
    if lid == 'l22': S['flash'] = max(S.get('flash', 0), .35*(1-cl((t-SC['l22'][0])/.3)))
    cam(S, TL, t, {'bachlong': X['bachlong'], 'satang': X['satang'], 'bajie': X['bajie'], 'wukong': X['wukong'], 'minh': X['minh']}, z0=1.15, z1=1.3, wide=(1.0, 1.1))
    if lid is None: S['zoom'] = 1.05; S['focus'] = (X['minh']-300, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
