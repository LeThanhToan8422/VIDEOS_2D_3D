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

cfg = dict(dir=HERE, ep='ep14', sc='scene02', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=200, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=370, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=540, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=720, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=900, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1070, R=118), honghai=dict(fn=honghai, x=1250, R=100), haotk=dict(fn=haotk, x=1660, R=108, kw=dict(flip=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l8', 'l10', 'l17'])
    X.update(satang=200, bachlong=370, bajie=540, wukong=720, minh=900, r001=1070, honghai=1250, haotk=1660)
    for w in list(X): S['base'][w] = dict(pose='stand')
    if t < SC['l15'][1]+.2: S['show'].discard('haotk')
    else: D['haotk'] = -70
    if lid == 'l1': S['base']['bajie'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l2': S['base']['honghai'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l3': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l5': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l6': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l7': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l9': S['base']['wukong'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l11': S['base']['wukong'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l12': S['base']['minh'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l13': S['base']['satang'] = dict(pose='stand', eyes='dots', mouth='frown')
    if lid == 'l14': S['base']['bachlong'] = dict(pose='stand', eyes='smug', mouth='smirk')
    if lid == 'l15': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l16': S['base']['honghai'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l18': S['base']['bajie'] = dict(pose='headhold', eyes='shock', mouth='vO')
    if lid == 'l19': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid in ('l8', 'l10', 'l17'): panel(S, 340, 40, 1240, 400, 'PHÁT HIỆN', ['NĂNG LƯỢNG: THIÊN ĐÌNH', 'ĐANG TIẾP CẬN'] if lid != 'l17' else ['SINH VẬT THIÊN ĐÌNH', 'HAO THIÊN KHUYỂN'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
