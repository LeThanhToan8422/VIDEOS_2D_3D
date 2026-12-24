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

cfg = dict(dir=HERE, ep='ep20', sc='scene08', bg='foothill', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=200, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=360, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=520, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=680, R=100), wukong=dict(fn=wukong, x=830, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=1080, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=1260, R=122), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l9', 'l10', 'l12', 'l14', 'l15', 'l27'])
    X.update(satang=200, bachlong=360, bajie=520, honghai=680, wukong=830, minh=1080, trankha=1260)
    for w in list(X): S['base'][w] = dict(pose='stand')
    l28 = SC['l28'][0]
    if t < l28-.3:
        if t < SC['l4'][0]:
            for w_ in ('bajie', 'honghai', 'wukong'): S['base'][w_] = dict(pose='sit')
        if t < SC['l16'][0]: S['base']['minh'] = dict(pose='sit', eyes='open', mouth='flat')
        if t >= SC['l16'][0]: S['screen'].append(lambda cr: (cr.set_source_rgba(1, .85, .5, .10), cr.rectangle(0, 0, W, HH), cr.fill()))
    else:
        only(S, ('none',)); S['bg'] = 'data_space'
        S['screen'].append(lambda cr: (silhouette(cr, 560, 900, 620, .8), silhouette(cr, 1380, 900, 560, .8)))
        glitch(S, t, .2)
    if lid == 'l1': S['base']['bajie'] = dict(pose='sit', eyes='shock', mouth='vO')
    if lid == 'l2': S['base']['honghai'] = dict(pose='sit', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l4': S['base']['wukong'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l5': S['base']['trankha'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l6': S['base']['minh'] = dict(pose='sit', eyes='sad', mouth='frown')
    if lid == 'l8': S['base']['minh'] = dict(pose='sit', eyes='sad', mouth='frown')
    if lid == 'l11': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l13': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l16': S['base']['wukong'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l17': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l18': S['base']['bajie'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l19': S['base']['minh'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l20': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l24': S['base']['bachlong'] = dict(pose='stand', eyes='smug', mouth='smirk')
    if lid == 'l25': S['base']['wukong'] = dict(pose='cheer', eyes='smug', mouth='grin')
    if lid == 'l26': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='smile')
    if lid in ('l9', 'l10', 'l12', 'l14', 'l15', 'l27'): glitch(S, t, .3)
    if lid == 'l9': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['KHÔI PHỤC DỮ LIỆU THÀNH CÔNG', 'MỞ KHÓA MỘT PHẦN MEMORY BLOCK 07'], R=38, warn=True)
    if lid == 'l10': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ORIGINAL OPERATOR: LÊ MINH', 'PROJECT STATUS: INTERRUPTED', 'RECONSTRUCTION PHASE: ACTIVE'], R=38, warn=True)
    if lid == 'l12': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ĐÍNH CHÍNH:', 'CHƯA XÁC ĐỊNH ĐỐI TƯỢNG ĐỐI ĐẦU'], R=38, warn=True)
    if lid == 'l14': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ĐANG TÍNH TOÁN...'], R=38, warn=True)
    if lid == 'l27': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['SEASON 01: COMPLETED', 'SCRIPT DEVIATION: 87%', 'ORIGINAL JOURNEY: UNSTABLE', 'NEXT PHASE: UNKNOWN'], R=38, warn=True)
    if lid == 'l28': panel(S, 340, 40, 1240, 400, 'PROJECT: WESTWARD', ['01 - LÊ MINH', '02 - TRẦN KHA', '04 - SA NGỘ TĨNH', 'SUBJECT 03: STATUS UNKNOWN'], R=38, warn=True)
    if lid in ('l29', 'l30'): panel(S, 340, 40, 1240, 400, 'PROJECT: GUARDIAN', ['PHASE 03: AWAKENING'], R=38, warn=True)
    if lid == 'l30' or (lid is None and t > SC['l30'][0]): caption(S, 'HẾT MÙA 1', 1.0, 470, 84)
    if t < SC['l28'][0]-.3: cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    else: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
