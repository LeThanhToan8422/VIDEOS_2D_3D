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

cfg = dict(dir=HERE, ep='ep09', sc='scene06', bg='alley', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=240, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=1500, R=105, kw=dict(flip=True, saddle=False)), wukong=dict(fn=wukong, x=520, R=125, kw=dict(staff=False)), bajie=dict(fn=bajie, x=250, R=125, kw=dict(rake=True)), minh=dict(fn=tang, x=760, R=125, kw=dict(staff=True)), impb=dict(fn=imp, x=1250, R=108, kw=dict(club=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l4'])
    X.update(satang=240, bachlong=1500, wukong=520, bajie=250, minh=760, impb=1250)
    for w in list(X): S['base'][w] = dict(pose='stand')
    for w in ('bachlong', 'satang'): S['show'].discard(w)
    l8 = SC['l8'][0]; l10 = SC['l10']
    if t < SC['l5'][0]: S['show'].discard('impb'); S['show'].discard('wukong')
    if t >= SC['l5'][0]-.1 and t < l8: X['impb'] = lerp(1700, 1350, ease(cl((t-SC['l5'][0])/1.5))); S['base']['impb'] = dict(pose=run_pose(t) if t < SC['l5'][0]+1.5 else 'stand', eyes='angry', mouth='smirk')
    if t >= l8: S['show'].add('satang'); X['satang'] = 1100; S['show'].add('bachlong'); X['bachlong'] = 1500; S['base']['impb'] = dict(pose='kneel', eyes='angry', mouth='smirk')
    if lid in ('l5','l6','l7'): S['base']['wukong'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l4': panel(S, 340, 40, 1240, 400, 'DÒ NGUỒN PHÁT', ['VỊ TRÍ: MÁI NHÀ PHÍA ĐÔNG', 'CÁCH ĐÂY: 120 BƯỚC'], R=38, warn=True)
    if t >= l10[1]-.5: S['items'].append((lambda cr, x, y, s, k=cl((t-(l10[1]-.5))/1.4): smoke(cr, X['impb'], 760, 1.4, k), 0, 0, 1))
    if t >= l10[1]-.3 and lid is None or (t >= l10[1]-.3 and lid in ('l11', 'l12')): S['show'].discard('impb')
    if lid == 'l1': S['base']['bajie'] = dict(pose='pray', eyes='open', mouth='vO')
    if lid == 'l2': S['base']['minh'] = dict(pose='cross', eyes='angry', mouth='vA')
    if lid == 'l3': S['base']['bajie'] = dict(pose='shrug', eyes='dots', mouth='frown')
    if lid == 'l6': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l7': S['base']['wukong'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l8': S['base']['minh'] = dict(pose='cheer', eyes='open', mouth='smile')
    if lid == 'l9': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l10': S['base']['impb'] = dict(pose='kneel', eyes='smug', mouth='smirk')
    if lid == 'l11': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l12': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
