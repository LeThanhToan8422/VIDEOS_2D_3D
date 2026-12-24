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

cfg = dict(dir=HERE, ep='ep16', sc='scene01', bg='forest', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=200, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=370, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=540, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=720, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=900, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1070, R=118), honghai=dict(fn=honghai, x=1250, R=100), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l10', 'l14', 'l16', 'l22'])
    X.update(satang=200, bachlong=370, bajie=540, wukong=720, minh=900, r001=1070, honghai=1250)
    for w in list(X): S['base'][w] = dict(pose='stand')
    if lid is None or lid in ('l1','l2','l3','l4','l5','l6','l7','l8','l9'):
        for w in X: S['base'][w] = dict(pose=walk(t, 3))
    if lid == 'l1': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l2': S['base']['wukong'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['bajie'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l4': S['base']['honghai'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l5': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l6': S['base']['honghai'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l7': S['base']['bajie'] = dict(pose='pray', eyes='open', mouth='vO')
    if lid == 'l9': S['base']['minh'] = dict(pose='point', eyes='open', mouth='smile')
    if lid == 'l11': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l13': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l15': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l17': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l19': S['base']['wukong'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l20': S['base']['minh'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l21': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l23': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l24': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l26': S['base']['wukong'] = dict(pose='tantrum', eyes='happy', mouth='grin')
    if lid == 'l27': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l29': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid in ('l14', 'l16', 'l18', 'l25', 'l28'): glitch(S, t, .35)
    if lid == 'l10': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['17 LỖI DỮ LIỆU - 6 LỖI BỘ NHỚ', '1 LỖI DANH TÍNH'], R=38, warn=True)
    if lid == 'l14': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['NGƯỜI DÙNG KHÔNG PHẢI', 'NGƯỜI XÁC NHẬN BAN ĐẦU'], R=38, warn=True)
    if lid == 'l16': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['KHÔNG ĐỦ QUYỀN TRUY CẬP'], R=38, warn=True)
    if lid == 'l22': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ĐỊNH GIÁ: TRƯ BÁT GIỚI', 'GIÁ THỊ TRƯỜNG: 12 LƯỢNG'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
