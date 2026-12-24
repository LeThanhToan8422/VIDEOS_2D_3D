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

cfg = dict(dir=HERE, ep='ep17', sc='scene01', bg='village', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=200, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=370, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=540, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=720, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=900, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1070, R=118), honghai=dict(fn=honghai, x=1250, R=100), trankha=dict(fn=trankha, x=1560, R=122), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l6', 'l8', 'l10'])
    X.update(satang=200, bachlong=370, bajie=540, wukong=720, minh=900, r001=1070, honghai=1250, trankha=1560)
    for w in list(X): S['base'][w] = dict(pose='stand')
    if lid is None or lid in ('l1','l2','l3','l4','l5','l6','l7','l8','l9','l10'):
        for w in X: S['base'][w] = dict(pose=walk(t, 3))
    if t < SC['l11'][0]-.3: S['show'].discard('trankha')
    elif t < SC['l15'][0]: D['trankha'] = -230; S['items'].append((lambda cr, x, y, s: (poly(cr, [(1380, 690), (1560, 600), (1740, 690)], H('#B9893C'), 5), rrect(cr, 1400, 690, 320, 28, 6), fs(cr, H('#8A5A2E'), 5)), 1560, 880, 1.0))
    else: D['trankha'] = -230*(1-ease(cl((t-SC['l15'][0])/.5)))
    if t >= SC['l15'][0]: X['trankha'] = lerp(1560, 1420, ease(cl((t-SC['l15'][0])/.5)))
    if lid == 'l1': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l2': S['base']['wukong'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l4': S['base']['honghai'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l5': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l7': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l9': S['base']['minh'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid == 'l11': S['base']['bachlong'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l12': S['base']['trankha'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l13': S['base']['trankha'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l14': S['base']['minh'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l15': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l16': S['base']['trankha'] = dict(pose='hips', eyes='open', mouth='flat')
    if lid == 'l17': S['base']['bajie'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l19': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l20': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l21': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l22': S['base']['bajie'] = dict(pose='shrug', eyes='open', mouth='frown')
    if lid == 'l23': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid in ('l6', 'l8', 'l10'): glitch(S, t, .3)
    if lid == 'l6': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['TÍN HIỆU BẤT THƯỜNG', 'PHÍA TRƯỚC'], R=38, warn=True)
    if lid == 'l8': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['CẤU TRÚC DỮ LIỆU', 'TƯƠNG TỰ CÔNG NGHỆ HIỆN ĐẠI'], R=38, warn=True)
    if lid == 'l10': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['NGUỒN PHÁT: KHÔNG XÁC ĐỊNH'], R=38, warn=True)
    if lid == 'l12': S['flash'] = max(S.get('flash', 0), 0)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
