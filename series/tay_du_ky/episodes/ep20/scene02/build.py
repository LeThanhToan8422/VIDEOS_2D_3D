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

cfg = dict(dir=HERE, ep='ep20', sc='scene02', bg='cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(bajie=dict(fn=bajie, x=190, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=340, R=100), wukong=dict(fn=wukong, x=510, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=700, R=125, kw=dict(staff=True)), satang=dict(fn=satang, x=930, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=1150, R=122), bachlong=dict(fn=horse, x=1480, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l11', 'l12', 'l15', 'l17'])
    X.update(bajie=190, honghai=340, wukong=510, minh=700, satang=930, trankha=1150, bachlong=1480)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['screen'].append(lambda cr: (cr.set_source_rgba(.02, .02, .1, .1), cr.rectangle(0, 0, W, HH), cr.fill()))
    S['base']['satang'] = dict(pose='sit', eyes='open', mouth='frown')
    if SC['l11'][0] <= t < SC['l15'][0]:
        S['items'].append((lambda cr, x, y, s, t=t: (rrect(cr, x-230, y-190, 460, 380, 18), fs(cr, H('#10243E'), 6), bigmachine(cr, x+40, y+150, .5, t, .8, 0, True, (.4, .9, 1)), silhouette(cr, x-130, y+160, 250, .85)), 1560, 400, 1.0))
    if lid == 'l2': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l4': S['base']['bajie'] = dict(pose='headhold', eyes='shock', mouth='vO')
    if lid == 'l6': S['base']['bajie'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l8': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l9': S['base']['wukong'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l10': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l13': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l14': S['base']['satang'] = dict(pose='sit', eyes='sad', mouth='frown')
    if lid == 'l16': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l18': S['base']['satang'] = dict(pose='sit', eyes='shock', mouth='vO')
    if lid == 'l19': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l20': S['base']['satang'] = dict(pose='sit', eyes='sad', mouth='frown')
    if lid == 'l21': S['base']['minh'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l22': S['base']['satang'] = dict(pose='sit', eyes='sad', mouth='frown')
    if lid == 'l23': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='smile')
    if lid == 'l24': S['base']['wukong'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l25': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l26': S['base']['satang'] = dict(pose='sit', eyes='sad', mouth='smile')
    if lid == 'l27': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l28': S['base']['satang'] = dict(pose='sit', eyes='sad', mouth='smile')
    if lid in ('l11', 'l12', 'l15', 'l17'): glitch(S, t, .25)
    if lid == 'l11': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ĐANG TRUY XUẤT HỒ SƠ', 'SUBJECT 04'], R=38, warn=True)
    if lid == 'l12': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['TÊN GỐC: SA NGỘ TĨNH', 'CHIẾN TƯỚNG BẢO VỆ CORE NETWORK', 'KÝ ỨC BỊ PHÂN MẢNH'], R=38, warn=True)
    if lid == 'l15': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['LỆNH TRUYỀN DỮ LIỆU', 'TRONG KÝ ỨC GỐC'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
