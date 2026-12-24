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

cfg = dict(dir=HERE, ep='ep05', sc='scene02', bg='lake', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=290, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=520, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=740, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=960, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=1330, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('walkin', 2.2)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l15'])
    l6 = SC['l6']; l7 = SC['l7']; l8 = SC['l8']
    X.update(wukong=520, bajie=740, satang=960, bachlong=1330)
    if t < SC['l1'][0]:
        k = cl(t/SC['walkin'][1]); sh = lerp(-420, 0, ease(k))
        X.update(minh=290+sh, wukong=520+sh, bajie=740+sh, satang=960+sh)
        if k < 1:
            for w in ('minh', 'wukong', 'bajie', 'satang'): S['base'][w] = dict(pose=walk(t, 6))
    mx = 290
    if t >= l6[0]: mx = lerp(290, 980, ease(cl((t-l6[0])/1.6)))
    if t >= l8[0]: mx = lerp(980, 650, ease(cl((t-l8[0])/.35)))
    X['minh'] = mx if t >= SC['l1'][0] else X['minh']
    if l6[0] <= t < l6[0]+1.7: S['base']['minh'] = dict(pose=walk(t, 7))
    if l8[0] <= t < l8[0]+.5: D['minh'] = -90*math.sin(cl((t-l8[0])/.5)*math.pi); S['base']['minh'] = dict(pose='fall') if False else dict(pose='cheer')
    if lid in ('l9', 'l10', 'l11', 'l12'):
        if lid == 'l9': S['base']['bajie'] = dict(pose='cheer')
    if lid in ('l13', 'l22'): S['base']['wukong'] = dict(pose='stand')
    if lid == 'l1': S['base']['bajie'] = dict(pose='stand')
    S['base']['bachlong'] = dict(pose='stand')
    if lid in ('l7', 'l10', 'l12', 'l17', 'l19', 'l21'): S['base']['bachlong'] = dict(pose='stand')
    if SC['l15'][0]-.2 <= t < SC['l18'][0]:
        S['items'].append((lambda cr, x, y, s, t=t: (ell(cr, 1330, 560, 60+8*math.sin(t*8), 60+8*math.sin(t*8)), cr.set_source_rgba(.3, 1, .85, .35), cr.fill(), ell(cr, 1330, 560, 60, 60), cr.set_source_rgba(.3, 1, .85, .9), cr.set_line_width(5), cr.stroke()), 0, 0, 1))
    cam(S, TL, t, {'minh': X['minh'], 'wukong': 520, 'bajie': 740, 'satang': 960, 'bachlong': 1220}, z0=1.25, z1=1.4, wide=(1.0, 1.1))
    if lid is None: S['zoom'] = 1.05; S['focus'] = (860, 650)
    if lid in ('l6', 'l7', 'l8'): S['zoom'] = 1.15; S['focus'] = (1000, 660)
    if lid == 'l15': panel(S, 300, 40, 1320, 400, 'QUÉT SINH VẬT', ['Loài: CHƯA XÁC ĐỊNH', 'Huyết thống rồng: CAO', 'Danh tính: NGAO LIỆT'], R=40); S['zoom'] = 1.05; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
