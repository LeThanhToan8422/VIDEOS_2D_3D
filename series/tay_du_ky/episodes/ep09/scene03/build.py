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

cfg = dict(dir=HERE, ep='ep09', sc='scene03', bg='shop', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=260, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=500, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=780, R=125, kw=dict(rake=True)), minh=dict(fn=tang, x=1020, R=125, kw=dict(staff=True)), hacnha=dict(fn=hacnha, x=1450, R=118), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l12'])
    X.update(satang=260, wukong=500, bajie=780, minh=1020, hacnha=1450)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk'); S['base']['hacnha'] = dict(pose='stand', eyes='open', mouth='smirk')
    if lid in ('l7', 'l8', 'l9'): S['zoom'] = 1.08; S['focus'] = (900, 650)
    if lid == 'l12': panel(S, 340, 40, 1240, 400, 'PHÂN TÍCH KHÁCH HÀNG', ['MỤC ĐÍCH CUỐI: KHÔNG XÁC ĐỊNH', 'ĐỀ XUẤT: KHÔNG BÁN THEO DÕI DIỆN RỘNG'], R=38, warn=True)
    if lid in ('l14', 'l15', 'l16'): S['items'].append((lambda cr, x, y, s: sack_big(cr, x, y, s, 0), 1250, 905, .55))
    if lid == 'l1': S['base']['hacnha'] = dict(pose='stand', eyes='smug', mouth='smirk')
    if lid == 'l2': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l3': S['base']['minh'] = dict(pose='point', eyes='open', mouth='smile')
    if lid == 'l4': S['base']['hacnha'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l5': S['base']['minh'] = dict(pose='cross', eyes='open', mouth='flat')
    if lid == 'l6': S['base']['hacnha'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l7': S['base']['bajie'] = dict(pose='pray', eyes='open', mouth='vO')
    if lid == 'l8': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l9': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l10': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l11': S['base']['hacnha'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l13': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l14': S['base']['hacnha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l15': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l16': S['base']['minh'] = dict(pose='stand', eyes='dots', mouth='frown')
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
