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

cfg = dict(dir=HERE, ep='ep16', sc='scene06', bg='cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=1250, R=125, kw=dict(staff=True)), satang=dict(fn=satang, x=180, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=340, R=125, kw=dict(rake=True)), r001=dict(fn=robot, x=520, R=118), honghai=dict(fn=honghai, x=680, R=100), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    X.update(minh=1250, satang=180, bajie=340, r001=520, honghai=680)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['minh'] = dict(pose='sit', eyes='open', mouth='flat'); S['base']['r001'] = dict(pose='kneel', eyes='closed'); S.setdefault('ckw', {})['r001'] = dict(core='off')
    S['base']['satang'] = dict(pose='kneel'); S['base']['bajie'] = dict(pose='kneel')
    if lid == 'l1': S['base']['minh'] = dict(pose='sit', eyes='open', mouth='flat')
    if lid == 'l9': S['base']['minh'] = dict(pose='sit', eyes='angry', mouth='flat')
    if lid == 'l13': S['base']['minh'] = dict(pose='sit', eyes='open', mouth='flat')
    if lid == 'l20': S['base']['minh'] = dict(pose='sit', eyes='sad', mouth='frown')
    if lid == 'l22': S['base']['minh'] = dict(pose='sit', eyes='open', mouth='smile')
    if lid == 'l24': S['base']['minh'] = dict(pose='sit', eyes='shock', mouth='vO')
    if lid == 'l26': S['base']['minh'] = dict(pose='sit', eyes='smug', mouth='smirk')
    if lid in ('l10', 'l12', 'l14', 'l19', 'l21'): glitch(S, t, .25)
    if lid == 'l6': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['KHÔNG ĐỦ QUYỀN TRUY CẬP'], R=38, warn=False)
    if lid == 'l12': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['MỘT SỐ DỮ LIỆU', 'KHÔNG THỂ TIẾT LỘ'], R=38, warn=False)
    if lid == 'l15': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ĐỀ XUẤT: KHÔI PHỤC TOÀN BỘ', 'BỘ NHỚ KHÓA'], R=38, warn=False)
    if lid == 'l19': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['CẤU HÌNH HIỆN TẠI', 'CÓ THỂ KHÔNG CÒN HOẠT ĐỘNG'], R=38, warn=False)
    if lid == 'l23': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['CẢM ƠN, NGƯỜI ĐIỀU KHIỂN'], R=38, warn=False)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
