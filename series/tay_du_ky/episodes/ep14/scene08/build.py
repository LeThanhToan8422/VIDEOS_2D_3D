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

cfg = dict(dir=HERE, ep='ep14', sc='scene08', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=200, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=370, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=540, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=720, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=900, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1080, R=118), honghai=dict(fn=honghai, x=1260, R=100), tbkt=dict(fn=tbkt, x=600, R=118, kw=dict(elder=True)), ngochoang=dict(fn=ngochoang, x=1000, R=122, dy=-120), thienvuong=dict(fn=thienvuong, x=1340, R=125), nhilang=dict(fn=nhilang, x=1600, R=125), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  beats_after={'l12': [('cut1', .8)], 'l18': [('cut2', .8)], 'l19': [('black', 1.0), ('title', 3.8)]}, head=[('open', 1.0)], tail=[('end', .6)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l9', 'l11'])
    c1 = SC['cut1']; c2 = SC['cut2']
    def black(a): S['screen'].append(lambda cr, a=a: (cr.set_source_rgba(0, 0, 0, a), cr.rectangle(0, 0, W, HH), cr.fill()))
    for w in list(X): S['base'][w] = dict(pose='stand')
    if t >= c2[0]:
        S['bg'] = 'ancient_cave'; only(S, ('none',))
        if t < c2[1]+.4: black(1.0)
        S['zoom'] = 1.0; S['focus'] = (960, 650)
        S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.2, .5, 1, .10+.04*math.sin(t*5)), cr.rectangle(0, 0, W, HH), cr.fill()))
        panel(S, 340, 120, 1240, 400, 'HỒ SƠ NIÊM PHONG', ['PROJECT: WESTWARD', 'ORIGINAL OPERATOR: UNKNOWN'], R=38, warn=True)
    elif t >= c1[0]:
        S['bg'] = 'lang_tieu'; only(S, ('tbkt', 'ngochoang', 'thienvuong', 'nhilang'))
        if t < c1[1]+.4: black(1.0)
        X.update(tbkt=560, ngochoang=1000, thienvuong=1340, nhilang=1600)
        S['base']['ngochoang'] = dict(pose='sit')
        if lid == 'l15': S['base']['ngochoang'] = dict(pose='sit', eyes='shock', mouth='vO')
        if lid == 'l17': S['base']['tbkt'] = dict(pose='pray', eyes='shock', mouth='vO')
        S['zoom'] = 1.0; S['focus'] = (960, 650)
    else:
        only(S, ('satang', 'bachlong', 'bajie', 'wukong', 'minh', 'r001', 'honghai'))
        X.update(satang=200, bachlong=370, bajie=540, wukong=720, minh=900, r001=1080, honghai=1260)
        if lid in ('l3',): S['base']['bajie'] = dict(pose='shrug', eyes='open', mouth='frown')
        if lid in ('l12', 'l10'): S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
        if lid in ('l4', 'l6'): S['base']['honghai'] = dict(pose='stand', eyes='open', mouth='flat')
        if lid in ('l9', 'l11'): panel(S, 340, 40, 1240, 400, 'WESTWARD', ['MỘT PHẦN DỮ LIỆU DANH TÍNH BỊ TIẾP CẬN'] if lid == 'l9' else ['KHÔNG ĐỦ QUYỀN TRUY CẬP'], R=38, warn=True)
        cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.1, wide=(1.0, 1.05))
        if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if 'black' in SC and t >= SC['black'][0]: black(1.0); S['show'] = set()
    if 'title' in SC and t >= SC['title'][0]:
        aa = ease(cl((t-SC['title'][0])/.8))
        caption(S, 'TẬP 15', y=480, size=84, a=aa); caption(S, 'TRẬN CHIẾN NÚI TÍCH LÔI', y=590, size=58, a=aa); caption(S, 'HẾT TẬP 14', y=900, size=36, a=aa, col=(.9, .9, .9))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
