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

cfg = dict(dir=HERE, ep='ep15', sc='scene08', bg='tich_loi', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=180, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=330, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=480, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=630, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=780, R=125, kw=dict(staff=True)), honghai=dict(fn=honghai, x=930, R=100), r001=dict(fn=robot, x=1080, R=118), nguu=dict(fn=nguu, x=1380, R=125), impb=dict(fn=imp, x=1620, R=108, kw=dict(club=False)), hacphong=dict(fn=hacphong, x=600, R=125), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  beats_after={'l9': [('cut1', .8)], 'l13': [('cut2', .8)], 'l18': [('black', 1.0), ('title', 3.8)]}, head=[('open', 1.0)], tail=[('end', .6)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l2', 'l14', 'l16', 'l18'])
    c1 = SC['cut1']; c2 = SC['cut2']
    def black(a): S['screen'].append(lambda cr, a=a: (cr.set_source_rgba(0, 0, 0, a), cr.rectangle(0, 0, W, HH), cr.fill()))
    for w in list(X): S['base'][w] = dict(pose='stand')
    if t >= c2[0]:
        S['bg'] = 'mountain_road'; only(S, ('satang', 'bachlong', 'bajie', 'wukong', 'minh', 'honghai', 'r001'))
        X.update(satang=200, bachlong=370, bajie=540, wukong=720, minh=900, honghai=1070, r001=1240)
        S['screen'].append(lambda cr: (cr.set_source_rgba(.03, .05, .16, .55), cr.rectangle(0, 0, W, HH), cr.fill()))
        for w in X: S['base'][w] = dict(pose=walk(t, 3)) if lid in (None, 'l14') else dict(pose='stand')
        if lid in ('l15', 'l16', 'l17', 'l18'): S['base']['minh'] = dict(pose='stand', eyes='shock' if lid in ('l17', 'l18') else 'open', mouth='vO' if lid in ('l17', 'l18') else 'flat')
        if t < c2[1]+.4: black(1.0)
        if lid in ('l14', 'l15', 'l16', 'l17', 'l18'): glitch(S, t, 1.0 if lid in ('l17', 'l18') else .5)
        if lid in ('l14', 'l16'): panel(S, 340, 40, 1240, 400, 'SYSTEM ERROR', ['MEMORY BLOCK 07 - UNSTABLE', 'UNKNOWN COMMAND DETECTED'], R=38, warn=True)
        cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.1, wide=(1.0, 1.05))
        if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    elif t >= c1[0]:
        S['bg'] = 'ancient_cave'; only(S, ('hacphong',))
        X['hacphong'] = 600; S['base']['hacphong'] = dict(pose='hips', eyes='angry', mouth='flat')
        if t < c1[1]+.4: black(1.0)
        S['zoom'] = 1.0; S['focus'] = (960, 650)
        S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.4, .2, 1, .10+.05*math.sin(t*5)), cr.rectangle(0, 0, W, HH), cr.fill()))
        S['screen'].append(lambda cr: silhouette(cr, 1350, 880, 700, .8))
    else:
        only(S, ('satang', 'bachlong', 'bajie', 'wukong', 'minh', 'honghai', 'r001', 'nguu', 'impb'))
        if t > SC['l1'][1]: S['show'].discard('impb')
        X.update(satang=180, bachlong=330, bajie=480, wukong=630, minh=780, honghai=930, r001=1080, nguu=1380, impb=1620)
        S['screen'].append(lambda cr: (cr.set_source_rgba(1, .5, .2, .14), cr.rectangle(0, 0, W, HH), cr.fill()))
        S['items'].append((lambda cr, xx, yy, ss: coreitem(cr, xx, yy, ss, .5), 1150, 790, 1.1))
        if lid in ('l3', 'l5'): S['base']['nguu'] = dict(pose='stand', eyes='open', mouth='flat')
        if lid in ('l4', 'l6'): S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
        if lid == 'l8': S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO')
        if lid == 'l7': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
        if lid == 'l9': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
        if lid == 'l2': panel(S, 340, 40, 1240, 400, 'CORE REGULATOR', ['TÌNH TRẠNG: HƯ HẠI NHẸ', 'KẾT NỐI NETWORK: BỊ NGẮT'], R=38, warn=False)
        cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.0))
        if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if 'black' in SC and t >= SC['black'][0]: black(1.0); S['show'] = set()
    if 'title' in SC and t >= SC['title'][0]:
        aa = ease(cl((t-SC['title'][0])/.8))
        caption(S, 'TẬP 16', y=480, size=84, a=aa); caption(S, 'HỆ THỐNG BỊ LỖI', y=590, size=58, a=aa); caption(S, 'HẾT TẬP 15', y=900, size=36, a=aa, col=(.9, .9, .9))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
