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

cfg = dict(dir=HERE, ep='ep08', sc='scene03', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=260, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=480, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=700, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=1000, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=1300, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1560, R=118, core='off'), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l23'])
    X.update(satang=260, bachlong=480, bajie=700, wukong=1000, minh=1300, r001=1560)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk'); S['base']['r001'] = dict(pose='stand')
    l8 = SC['l8'][0]
    core = 'off' if t < l8-.3 else 'blue'
    S.setdefault('ckw', {})['r001'] = dict(core=core)
    if lid == 'l1': S['base']['bajie'] = dict(pose='shrug', eyes='dots', mouth='frown')
    if lid == 'l2': S['base']['minh'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['bachlong'] = dict(pose='stand', eyes='dots', mouth='frown')
    if lid == 'l5': S['base']['wukong'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l6': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l7': S['base']['minh'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l9': S['base']['minh'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l12': S['base']['minh'] = dict(pose='stand', eyes='smug', mouth='smile')
    if lid == 'l14': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l16': S['base']['bajie'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid == 'l19': S['base']['bachlong'] = dict(pose='stand', eyes='smug', mouth='smirk')
    if lid == 'l21': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l22': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid in ('l10', 'l11', 'l13', 'l15', 'l17', 'l18', 'l20'): panel(S, 340, 40, 1240, 400, 'QUÉT MÔI TRƯỜNG', ['ĐANG PHÂN LOẠI SINH VẬT...', 'KẾT QUẢ: ' + {'l10': '5 SINH VẬT', 'l11': 'NGƯỜI ĐIỀU KHIỂN', 'l13': 'NGUY HIỂM CẤP CAO', 'l15': 'TIÊU THỤ CAO', 'l17': 'CHƯA XÁC ĐỊNH', 'l18': 'BIẾN HÌNH', 'l20': 'GIÁM SÁT LIÊN TỤC'}[lid]], R=38, warn=lid in ('l13', 'l20'))
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
