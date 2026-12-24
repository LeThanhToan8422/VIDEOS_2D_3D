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

cfg = dict(dir=HERE, ep='ep18', sc='scene01', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=170, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=330, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=500, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=650, R=100), wukong=dict(fn=wukong, x=800, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=970, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=1130, R=122), quanam=dict(fn=quanam, x=1580, R=122), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l14', 'l16'])
    X.update(satang=170, bachlong=330, bajie=500, honghai=650, wukong=800, minh=970, trankha=1130, quanam=1580)
    for w in list(X): S['base'][w] = dict(pose='stand')
    if lid is None or lid in (None, 'l1','l2','l3','l4','l5','l6','l7','l8','l9','l10','l11','l12','l13'):
        for w in X: S['base'][w] = dict(pose=walk(t, 3))
    l14 = SC['l14'][0]
    if t >= l14-.2: S['screen'].append(lambda cr: (cr.set_source_rgba(1, .92, .55, .16), cr.rectangle(0, 0, W, HH), cr.fill()))
    if t < SC['l18'][0]-.4: S['show'].discard('quanam')
    else: D['quanam'] = -70+math.sin(t*2)*10 - 400*(1-ease(cl((t-SC['l18'][0]+.4)/1.2)))
    if lid == 'l1': S['base']['bajie'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l2': S['base']['wukong'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l4': S['base']['honghai'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l5': S['base']['bajie'] = dict(pose='headhold', eyes='shock', mouth='vO')
    if lid == 'l6': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l7': S['base']['bajie'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l9': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l10': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l11': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l12': S['base']['wukong'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l13': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l15': S['base']['minh'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l17': S['base']['wukong'] = dict(pose='stand', eyes='shock', mouth='flat')
    if lid == 'l18': S['base']['bajie'] = dict(pose='pray', eyes='shock', mouth='vO')
    if lid == 'l19': S['base']['wukong'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l20': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l21': S['base']['quanam'] = dict(pose='stand', eyes='smug', mouth='smile')
    if lid == 'l22': S['base']['minh'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l23': S['base']['wukong'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid in ('l14', 'l16'): glitch(S, t, .3)
    if lid == 'l14': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['NGUỒN NĂNG LƯỢNG CẤP CAO', 'ĐANG TIẾP CẬN'], R=38, warn=True)
    if lid == 'l16': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['NGUỒN NĂNG LƯỢNG', 'THUỘC NHÓM THẦN LỰC'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
