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

cfg = dict(dir=HERE, ep='ep09', sc='scene07', bg='shop', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=260, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=500, R=105, kw=dict(flip=True, saddle=False)), wukong=dict(fn=wukong, x=740, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=980, R=125, kw=dict(rake=True), pose='sit'), minh=dict(fn=tang, x=1220, R=125, kw=dict(staff=True)), cuuvi=dict(fn=cuuvi, x=2200, R=122, tails=0), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l10'])
    X.update(satang=260, bachlong=500, wukong=740, bajie=980, minh=1220, cuuvi=1600)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['bajie'] = dict(pose='sit', eyes='dots', mouth='frown'); S['base']['wukong'] = dict(pose='cross')
    l5 = SC['l5'][0]
    if t < l5-.8: S['show'].discard('cuuvi')
    else:
        k = ease(cl((t-l5+.8)/1.0)); X['cuuvi'] = lerp(2000, 1600, k); S['base']['cuuvi'] = dict(pose=walk(t, 3) if k < 1 else 'stand', eyes='open', mouth='smile')
    if t >= SC['l6'][0]: S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l10': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO RIÊNG', ['NĂNG LƯỢNG TƯƠNG ĐỒNG', 'PROJECT: GUARDIAN'], R=38, warn=True)
    if lid == 'l1': S['base']['bajie'] = dict(pose='sit', eyes='dots', mouth='frown')
    if lid == 'l2': S['base']['minh'] = dict(pose='stand', eyes='smug', mouth='flat')
    if lid == 'l3': S['base']['bajie'] = dict(pose='sit', eyes='dots', mouth='frown')
    if lid == 'l4': S['base']['bachlong'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l5': S['base']['cuuvi'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l6': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l7': S['base']['cuuvi'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l8': S['base']['minh'] = dict(pose='point', eyes='open', mouth='smile')
    if lid == 'l9': S['base']['cuuvi'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l11': S['base']['minh'] = dict(pose='shock', eyes='shock', mouth='vO')
    if lid == 'l12': S['base']['cuuvi'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l13': S['base']['cuuvi'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l14': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l15': S['base']['minh'] = dict(pose='cross', eyes='open', mouth='flat')
    if lid == 'l16': S['base']['cuuvi'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if t >= SC['l16'][1]+.3: X['cuuvi'] = lerp(1600, 2300, ease(cl((t-SC['l16'][1]-.3)/1.4)))
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
