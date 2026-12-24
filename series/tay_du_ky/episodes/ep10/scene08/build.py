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

cfg = dict(dir=HERE, ep='ep10', sc='scene08', bg='nam_thien_mon', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=220, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=400, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=600, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=800, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=1000, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1180, R=118), quanam=dict(fn=quanam, x=1520, R=122), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  beats_after={'l18': [('cut1', .8)], 'l20': [('black', 1.0), ('title', 4.5)]}, head=[('open', 1.0)], tail=[('end', .6)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l11', 'l18'])
    c1 = SC['cut1']
    def black(a): S['screen'].append(lambda cr, a=a: (cr.set_source_rgba(0, 0, 0, a), cr.rectangle(0, 0, W, HH), cr.fill()))
    for w in ('minh', 'wukong', 'bajie', 'satang', 'bachlong', 'r001', 'quanam'): S['base'][w] = dict(pose='stand')
    S['base']['wukong'] = dict(pose='cross')
    if t >= c1[0]:
        S['bg'] = 'ancient_cave'; only(S, ('none',))
        if t < c1[1]+.4: black(1.0)
        S['zoom'] = 1.0; S['focus'] = (960, 650)
        S['screen'].append(lambda cr: silhouette(cr, 960, 880, 700, .8))
        S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.4, .9, 1, .08+.05*math.sin(t*6)), cr.rectangle(0, 0, W, HH), cr.fill()))
    else:
        X.update(satang=220, bachlong=400, bajie=600, wukong=800, minh=1000, r001=1180, quanam=1520)
        l4 = SC['l4'][0]; l15 = SC['l15']
        if t < l4-.5 or t >= l15[1]+.3: S['show'].discard('quanam')
        else: D['quanam'] = -60+math.sin(t*2)*8
        if lid == 'l1': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
        if lid == 'l2': S['base']['bachlong'] = dict(pose='stand', eyes='smug', mouth='smirk')
        if lid == 'l3': S['base']['wukong'] = dict(pose='hips', eyes='angry', mouth='vA')
        if lid in ('l5', 'l7', 'l14'): S['base']['minh'] = dict(pose='shrug', eyes='smug', mouth='smirk')
        if lid in ('l9', 'l17'): S['base']['minh'] = dict(pose='point', eyes='open', mouth='smile')
        if lid in ('l12',): S['base']['minh'] = dict(pose='pray', eyes='open', mouth='flat')
        if lid == 'l16': S['base']['bajie'] = dict(pose='pray', eyes='open', mouth='vO')
        if lid == 'l18': panel(S, 340, 40, 1240, 400, 'MAIN QUEST UPDATED', ['TIẾP TỤC HÀNH TRÌNH THỈNH KINH', 'ĐIỀU TRA PROJECT: GUARDIAN', 'XÁC MINH HỒ SƠ BỊ CHỈNH SỬA', 'CẢNH BÁO: CÓ THẾ LỰC THEO DÕI'], R=34, warn=True)
        cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.1, wide=(1.0, 1.05))
        if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if 'black' in SC and t >= SC['black'][0]: black(1.0); S['show'] = set()
    if 'title' in SC and t >= SC['title'][0]:
        aa = ease(cl((t-SC['title'][0])/.8))
        caption(S, 'HẾT MÙA 1 – ARC 2', y=420, size=54, a=aa, col=(.9, .9, .9)); caption(S, 'CÔNG NGHỆ ĐỐI ĐẦU YÊU GIỚI', y=500, size=44, a=aa, col=(.9, .9, .9))
        caption(S, 'TẬP 11', y=640, size=84, a=aa); caption(S, 'HỒNG HÀI NHI KHÔNG PHẢI TRẺ CON BÌNH THƯỜNG', y=730, size=44, a=aa)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
