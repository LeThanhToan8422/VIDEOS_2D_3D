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

cfg = dict(dir=HERE, ep='ep08', sc='scene02', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=290, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=530, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=760, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=1020, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=1400, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l1', 'l3', 'l22'])
    X.update(satang=290, bajie=530, wukong=760, minh=1020, bachlong=1400)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['wukong'] = dict(pose='cross', eyes='angry', mouth='flat')
    if lid in ('l1', 'l3', 'l22'): S['zoom'] = 1.05; S['focus'] = (900, 650)
    if lid == 'l3': panel(S, 340, 40, 1240, 400, 'YÊU CẦU CHẾ TẠO', ['KHUNG KIM LOẠI - KHỚP CƠ KHÍ', 'BỘ ĐIỀU KHIỂN - LÕI NĂNG LƯỢNG', 'CẢM BIẾN - BỘ XỬ LÝ LỆNH'], R=38)
    if lid == 'l1': panel(S, 340, 40, 1240, 400, 'DỰ ÁN R001', ['ROBOT HỖ TRỢ CHIẾN ĐẤU', 'CẤP ĐỘ: CƠ BẢN'], R=38)
    if lid == 'l2': S['base']['minh'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l4': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='smile')
    if lid == 'l6': S['base']['minh'] = dict(pose='shrug', eyes='dots', mouth='frown')
    if lid == 'l8': S['base']['minh'] = dict(pose='kneel', eyes='dots', mouth='frown')
    if lid == 'l10': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l11': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l12': S['base']['bajie'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l15': S['base']['wukong'] = dict(pose='cross', eyes='angry', mouth='vA')
    if lid == 'l16': S['base']['minh'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l17': S['base']['wukong'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l19': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l20': S['base']['minh'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l21': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l23': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
