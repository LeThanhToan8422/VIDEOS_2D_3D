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

cfg = dict(dir=HERE, ep='ep04', sc='scene01', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(wukong=dict(fn=wukong, x=900, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=620, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=330, R=125, kw=dict(rake=True)), sys=dict(fn=system_orb, x=1100, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l14', 'l16', 'l22'])
    run_t = SC['l24'][0]
    wx = 900+12*t; mx = 620+12*t; bx = 330+12*t
    if t >= run_t: bx = 330+12*t+ease(cl((t-run_t)/1.2))*1700
    X.update(wukong=wx, minh=mx, bajie=bx)
    for w in ('wukong', 'minh', 'bajie'): S['base'][w] = dict(pose=walk(t, 6))
    if t >= run_t: S['base']['bajie'] = dict(pose=run_pose(t, 12)) if t < run_t+1.3 else dict(pose='stand')
    if t >= run_t+1.3: S['show'].discard('bajie')
    if lid in ('l14', 'l15', 'l16', 'l17', 'l22', 'l23', 'l25'): S['base']['minh'] = dict(pose='stand')
    if lid == 'l25': S['base']['minh'] = dict(pose='tantrum')
    S['items'].append((book, mx+80, 745, 1.0)); S['items'].append((sack_big, bx-95, 880, .62))
    if t < SC['l13'][1]+.3: S['items'].append((bun, wx+92, 735, 1.0))
    if t < run_t+.5: S['items'].append((lambda cr, x, y, s, t=t: drumstick(cr, x, y, s, -.9+math.sin(t*8)*.15), bx+70, 705, .9))
    cam(S, TL, t, {'minh': mx, 'wukong': wx, 'bajie': bx}, z0=1.15, z1=1.3, wide=(1.1, 1.2))
    if lid is None: S['zoom'] = 1.15; S['focus'] = (mx, 650)
    if lid == 'l14':
        panel(S, 280, 40, 1360, 340, 'THÔNG BÁO TÀI CHÍNH', ['QUỸ ĐỘI THỈNH KINH: -128 LƯỢNG'], R=44, warn=True, k=ease(cl((t-SC['l14'][0])/.4))); S['zoom'] = 1.1; S['focus'] = (mx, 640); tint(S, (1, .1, .1, .1))
    if lid in ('l15', 'l16'): tint(S, (1, .1, .1, .08))
    if lid in ('l22', 'l23', 'l24', 'l25'):
        wl = lerp(0, 1, ease(cl((t-SC['l22'][0])/2.0)))
        S['items'].append((lambda cr, x, y, s, t=t: (wave_strip(cr, 1500, 1930, 700, t, 40, .0) if False else None), 0, 0, 1))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
