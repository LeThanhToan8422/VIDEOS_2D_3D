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

cfg = dict(dir=HERE, ep='ep16', sc='scene02', bg='foothill', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=200, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=370, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=540, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=720, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=900, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1070, R=118), honghai=dict(fn=honghai, x=1250, R=100), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l2', 'l5', 'l7', 'l9', 'l14', 'l16'])
    X.update(satang=200, bachlong=370, bajie=540, wukong=720, minh=900, r001=1070, honghai=1250)
    for w in list(X): S['base'][w] = dict(pose='stand')
    for w_ in ('bajie', 'wukong', 'satang', 'bachlong', 'honghai'): S['base'][w_] = dict(pose='sit' if w_ in ('bajie', 'honghai') else 'stand')
    D['bajie'] = 0
    if lid == 'l3': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l4': S['base']['minh'] = dict(pose='cross', eyes='open', mouth='flat')
    if lid == 'l6': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l8': S['base']['honghai'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l10': S['base']['bachlong'] = dict(pose='stand', eyes='angry', mouth='vA')
    if lid == 'l11': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l13': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l15': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l17': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l18': S['base']['wukong'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l21': S['base']['minh'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l23': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l25': S['base']['bajie'] = dict(pose='headhold', eyes='shock', mouth='vO')
    if lid in ('l19', 'l20', 'l21', 'l22'): glitch(S, t, .6)
    if lid == 'l2': panel(S, 340, 40, 1240, 400, 'NHIỆM VỤ', ['CHÍNH: TIÊU DIỆT TÔN NGỘ KHÔNG', 'THƯỞNG: 500 CP'], R=38, warn=True)
    if lid == 'l5': panel(S, 340, 40, 1240, 400, 'NHIỆM VỤ', ['PHỤ 1: ĐÁNH CẮP TÀI SẢN TRƯ BÁT GIỚI'], R=38, warn=True)
    if lid == 'l7': panel(S, 340, 40, 1240, 400, 'NHIỆM VỤ', ['PHỤ 2: ĐỐT CHÁY KHU VỰC HỒNG HÀI NHI'], R=38, warn=True)
    if lid == 'l9': panel(S, 340, 40, 1240, 400, 'NHIỆM VỤ', ['PHỤ 3: BÁN BẠCH LONG MÃ'], R=38, warn=True)
    if lid == 'l14': panel(S, 340, 40, 1240, 400, 'NHIỆM VỤ', ['TRẠNG THÁI: TỪ CHỐI', 'HÌNH PHẠT: -100 CP'], R=38, warn=True)
    if lid == 'l16': panel(S, 340, 40, 1240, 400, 'NHIỆM VỤ', ['SỐ DƯ: 0 CP'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
