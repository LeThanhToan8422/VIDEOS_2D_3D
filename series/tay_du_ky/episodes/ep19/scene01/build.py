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

cfg = dict(dir=HERE, ep='ep19', sc='scene01', bg='cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=200, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=370, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=540, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=690, R=100), minh=dict(fn=tang, x=880, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=1050, R=122), r001=dict(fn=robot, x=1220, R=118), wukong=dict(fn=wukong, x=1520, R=125, kw=dict(staff=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l5', 'l7', 'l9', 'l11', 'l13'])
    X.update(satang=200, bachlong=370, bajie=540, honghai=690, minh=880, trankha=1050, r001=1220, wukong=1520)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['screen'].append(lambda cr: (cr.set_source_rgba(.02, .02, .1, .18), cr.rectangle(0, 0, W, HH), cr.fill()))
    S['base']['bajie'] = dict(pose='sit', eyes='smug', mouth='smirk'); D['bajie'] = 0
    S['base']['minh'] = dict(pose='sit')
    S['base']['trankha'] = dict(pose='sit')
    S['base']['r001'] = dict(pose='kneel', eyes='closed', mouth='flat'); S.setdefault('ckw', {})['r001'] = dict(core='off')
    if lid == 'l1': S['base']['honghai'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l2': S['base']['bajie'] = dict(pose='sit', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['wukong'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l4': S['base']['bajie'] = dict(pose='sit', eyes='smug', mouth='smirk')
    if lid == 'l6': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l8': S['base']['minh'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l10': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l12': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l14': S['base']['wukong'] = dict(pose='cross', eyes='angry', mouth='flat')
    if lid == 'l15': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l16': S['base']['honghai'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l17': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid in ('l5', 'l7', 'l9', 'l11', 'l13'): glitch(S, t, .35)
    if lid in ('l15', 'l16', 'l17') or lid is None and t > SC['l17'][0]: S['screen'].append(lambda cr, t=t: silhouette(cr, 1780, 900, 460, .0 if t < SC['l17'][0]+1.2 else .55))
    if lid == 'l18': S['base']['bajie'] = dict(pose='pray', eyes='open', mouth='vO')
    if lid == 'l19': S['base']['minh'] = dict(pose='point', eyes='angry', mouth='flat')
    if lid == 'l20': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l21': S['base']['honghai'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l5': panel(S, 340, 40, 1240, 400, 'BẢO MẬT', ['DỮ LIỆU NỘI BỘ', 'BỊ TRUY XUẤT TRÁI PHÉP'], R=38, warn=True)
    if lid == 'l7': panel(S, 340, 40, 1240, 400, 'BẢO MẬT', ['TỌA ĐỘ VÙNG CẤM PHÍA BẮC', 'HỒ SƠ CORE REGULATOR', 'DANH SÁCH THÀNH VIÊN'], R=38, warn=True)
    if lid == 'l9': panel(S, 340, 40, 1240, 400, 'BẢO MẬT', ['NGƯỜI TRUY CẬP: KHÔNG XÁC ĐỊNH'], R=38, warn=True)
    if lid == 'l11': panel(S, 340, 40, 1240, 400, 'BẢO MẬT', ['ĐỀ NGHỊ KHÔNG XÚC PHẠM', 'THIẾT BỊ ĐANG BẢO VỆ'], R=38, warn=True)
    if lid == 'l13': panel(S, 340, 40, 1240, 400, 'BẢO MẬT', ['DỮ LIỆU ĐÃ TRUYỀN RA NGOÀI'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
