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
import fightfx; sys.path.insert(0, str(HERE.parents[1])); import fights

def cl(x, a=0, b=1): return max(a, min(b, x))
def run_pose(t, r=9): return 'run_a' if int(t*r) % 2 == 0 else 'run_b'
def only(S, names): S['show'] = set(n for n in S['show'] if n in names)
def FALL(**k): return dict(pose='fall', eyes='x', mouth='vO', **k)

cfg = dict(dir=HERE, ep='ep16', sc='scene04', bg='forest', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=330, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=150, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=480, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=1000, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=760, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1400, R=118), honghai=dict(fn=honghai, x=620, R=100), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l1', 'l3', 'l5', 'l11', 'l17', 'l22'])
    X.update(satang=330, bachlong=150, bajie=480, wukong=1000, minh=760, r001=1400, honghai=620)
    for w in list(X): S['base'][w] = dict(pose='stand')
    l7 = SC['l7'][0]
    if t >= l7-.3: S.setdefault('ckw', {})['r001'] = dict(core='red')
    if t >= l7 and t < SC['l19'][0]:
        X['r001'] = lerp(1400, 1180, ease(cl((t-l7)/1.2))) + (30*math.sin(t*10) if t > l7+1.2 else 0)
        S['shake'] = 3
        S['base']['r001'] = dict(pose='point', eyes='angry', mouth='flat')
    if t >= SC['l19'][0]: S['base']['r001'] = dict(pose='kneel', eyes='closed', mouth='flat')
    if t >= SC['l19'][0]: S.setdefault('ckw', {})['r001'] = dict(core='off')
    if lid == 'l2': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l4': S['base']['wukong'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l6': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l8': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l9': S['base']['wukong'] = dict(pose='run_a', eyes='shock', mouth='vO')
    if lid == 'l10': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l12': S['base']['honghai'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l13': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l14': S['base']['bajie'] = dict(pose='run_a', eyes='shock', mouth='vO')
    if lid == 'l15': S['base']['bachlong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l16': S['base']['minh'] = dict(pose='point', eyes='open', mouth='vO')
    if lid == 'l18': S['base']['minh'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l20': S['base']['bajie'] = dict(pose='shrug', eyes='open', mouth='frown')
    if lid == 'l21': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l23': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid in ('l1', 'l3', 'l5', 'l11', 'l17', 'l22'): glitch(S, t, .5)
    if lid == 'l1': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['MỤC TIÊU NGUY HIỂM: TÔN NGỘ KHÔNG'], R=38, warn=True)
    if lid == 'l5': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['MỨC ĐỘ NGUY HIỂM: CỰC CAO'], R=38, warn=True)
    if lid == 'l11': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['QUYỀN ĐIỀU KHIỂN ĐÃ BỊ KHÓA'], R=38, warn=True)
    if lid == 'l17': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['GIAO THỨC BẢO VỆ CẤP CAO', 'ĐÃ KÍCH HOẠT'], R=38, warn=True)
    if lid == 'l22': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['KHÔNG CÓ DỮ LIỆU XÁC NHẬN'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
    fightfx.hook(S, t, TL, fights.ep16_s4)
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
