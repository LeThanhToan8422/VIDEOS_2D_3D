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

cfg = dict(dir=HERE, ep='ep11', sc='scene07', bg='mine_pit', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=220, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=400, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=580, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=1480, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=760, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=960, R=118), honghai=dict(fn=honghai, x=1200, R=100), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l1', 'l10'])
    X.update(satang=220, bachlong=400, bajie=580, wukong=1480, minh=760, r001=960, honghai=1200)
    for w in list(X): S['base'][w] = dict(pose='stand')
    heat(S, t, .08)
    S['base']['wukong'] = dict(pose='cross')
    l7 = SC['l7'][0]
    if t >= l7: S['shake'] = 3
    if t >= SC['l9'][0]-.3: S['items'].append((lambda cr, x, y, s, t=t: fireball(cr, x, y, s, t), lerp(1200, 1330, cl((t-SC['l9'][0]+.3)/.6)), 760, .7))
    if lid == 'l2': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l3': S['base']['honghai'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l4': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l5': S['base']['honghai'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l6': S['base']['r001'] = dict(pose='point', eyes='shock', mouth='vO')
    if lid == 'l8': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l9': S['base']['honghai'] = dict(pose='cheer', eyes='shock', mouth='vO')
    if lid == 'l1': panel(S, 340, 40, 1240, 400, 'CẤU TRÚC CỔ ĐẠI', ['NHÂN TẠO - ĐỒNG BỘ MẠNH HƠN', 'CÓ THIẾT BỊ ĐANG HOẠT ĐỘNG'], R=38, warn=True)
    if lid in ('l10',): panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['HẤP THỤ NĂNG LƯỢNG HỎA HỆ', 'NGUY CƠ MẤT KIỂM SOÁT'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
