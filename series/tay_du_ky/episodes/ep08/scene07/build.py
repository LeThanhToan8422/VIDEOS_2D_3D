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

cfg = dict(dir=HERE, ep='ep08', sc='scene07', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=220, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=470, R=125, kw=dict(rake=True)), bachlong=dict(fn=horse, x=1450, R=105, kw=dict(flip=True, saddle=False)), wukong=dict(fn=wukong, x=760, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=1060, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1250, R=118, core='off'), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l12', 'l14'])
    X.update(satang=300, bajie=540, wukong=800, minh=1060, bachlong=1450, r001=1280)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['wukong'] = dict(pose='cross', eyes='angry', mouth='flat'); S['base']['minh'] = dict(pose='kneel', eyes='dots', mouth='frown')
    S['ckw'] = {'r001': dict(core='off')}
    S['base']['r001'] = dict(pose='kneel')
    if lid == 'l1': S['base']['wukong'] = dict(pose='cross', eyes='angry', mouth='vA')
    if lid == 'l2': S['base']['minh'] = dict(pose='kneel', eyes='dots', mouth='frown')
    if lid == 'l3': S['base']['wukong'] = dict(pose='shrug', eyes='dots', mouth='frown')
    if lid == 'l5': S['base']['wukong'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l7': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l8': S['base']['minh'] = dict(pose='stand', eyes='smug', mouth='smirk')
    if lid == 'l9': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l10': S['base']['minh'] = dict(pose='stand', eyes='smug', mouth='flat')
    if lid == 'l11': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l13': S['base']['minh'] = dict(pose='kneel', eyes='dots', mouth='frown')
    if lid == 'l15': S['base']['wukong'] = dict(pose='stand', eyes='dots', mouth='frown')
    if lid == 'l16': S['base']['minh'] = dict(pose='pray', eyes='dots', mouth='frown')
    if lid == 'l17': S['base']['minh'] = dict(pose='point', eyes='open', mouth='smile')
    if lid == 'l18': S['base']['minh'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l19': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l20': S['base']['minh'] = dict(pose='stand', eyes='smug', mouth='flat')
    if lid == 'l21': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l22': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l23': S['base']['wukong'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l24': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l25': S['base']['wukong'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l26': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l12': panel(S, 340, 40, 1240, 400, 'PHÂN TÍCH SỰ CỐ', ['THIẾU DỮ LIỆU NHẬN DIỆN', 'TỰ VỆ ƯU TIÊN QUÁ CAO', 'LỆNH HỦY KHÔNG ĐỘC LẬP', 'CHƯA KIỂM THỬ AN TOÀN'], R=36, warn=True)
    if lid in ('l21', 'l23', 'l25'): panel(S, 560, 60, 800, 200, 'PHỤ CẤP AN NINH', ['x%s' % {'l21': '2.0', 'l23': '2.0', 'l25': '1.5'}[lid]], R=44)
    if lid in ('l22', 'l24'): panel(S, 560, 60, 800, 200, 'PHỤ CẤP AN NINH', ['x%s' % {'l22': '1.2', 'l24': '1.3'}[lid]], R=44)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
