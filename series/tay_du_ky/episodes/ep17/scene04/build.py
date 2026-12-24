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

cfg = dict(dir=HERE, ep='ep17', sc='scene04', bg='alley', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=170, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=350, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=540, R=100), wukong=dict(fn=wukong, x=710, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=920, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=1300, R=122), r001=dict(fn=robot, x=1540, R=118), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l2', 'l3', 'l4', 'l6', 'l7', 'l9', 'l11'])
    X.update(satang=170, bajie=350, honghai=540, wukong=710, minh=920, trankha=1300, r001=1540)
    for w in list(X): S['base'][w] = dict(pose='stand')
    if lid == 'l1': S['base']['minh'] = dict(pose='point', eyes='angry', mouth='flat')
    if lid == 'l5': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l8': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l10': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l12': S['base']['trankha'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l13': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l14': S['base']['trankha'] = dict(pose='shrug', eyes='sad', mouth='frown')
    if lid == 'l15': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l16': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l17': S['base']['minh'] = dict(pose='shrug', eyes='sad', mouth='frown')
    if lid == 'l18': S['base']['trankha'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l19': S['base']['wukong'] = dict(pose='cross', eyes='angry', mouth='vA')
    if lid == 'l20': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l21': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l22': S['base']['honghai'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l23': S['base']['trankha'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if SC['l7'][0] <= t < SC['l11'][1]: S['items'].append((lambda cr, x, y, s, t=t: circuit_gadget(cr, x, y, s, .6+.4*math.sin(t*12)), 1100, 650, 1.1)); glitch(S, t, .5)
    if lid == 'l3': panel(S, 340, 40, 1240, 400, 'QUÉT ĐỐI TƯỢNG', ['TRẦN KHA - NHÂN LOẠI', 'NGUỒN GỐC: KHÔNG XÁC ĐỊNH', 'DẤU ẤN DANH TÍNH: KHÔNG TƯƠNG THÍCH', 'DỮ LIỆU KÝ ỨC: BỊ CAN THIỆP'], R=38, warn=True)
    if lid == 'l7': panel(S, 340, 40, 1240, 400, 'QUÉT ĐỐI TƯỢNG', ['MÃ DỮ LIỆU KHÔNG HỢP LỆ', 'PHÁT HIỆN KHÓA TRUY CẬP CŨ'], R=38, warn=True)
    if lid == 'l9': panel(S, 340, 40, 1240, 400, 'QUÉT ĐỐI TƯỢNG', ['ORIGINAL OPERATOR...'], R=38, warn=True)
    if lid == 'l11': panel(S, 340, 40, 1240, 400, 'QUÉT ĐỐI TƯỢNG', ['TRUY CẬP BỊ TỪ CHỐI'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
