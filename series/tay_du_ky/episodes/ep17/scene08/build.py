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

cfg = dict(dir=HERE, ep='ep17', sc='scene08', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=190, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=340, R=105, kw=dict(flip=True, saddle=False)), wukong=dict(fn=wukong, x=490, R=125, kw=dict(staff=False)), honghai=dict(fn=honghai, x=640, R=100), minh=dict(fn=tang, x=830, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=1050, R=125, kw=dict(rake=True)), trankha=dict(fn=trankha, x=1270, R=122), r001=dict(fn=robot, x=1470, R=118), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l13', 'l15', 'l18', 'l20'])
    X.update(satang=190, bachlong=340, wukong=490, honghai=640, minh=830, bajie=1050, trankha=1270, r001=1470)
    for w in list(X): S['base'][w] = dict(pose='stand')
    if lid is None or lid in (None, 'l1','l2','l3','l4','l5','l6','l7','l8','l9','l10','l11','l12'):
        for w in X: S['base'][w] = dict(pose=walk(t, 3))
    if lid == 'l1': S['base']['bajie'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l5': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l6': S['base']['trankha'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l7': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l9': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l14': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l16': S['base']['trankha'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l17': S['base']['minh'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l19': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l21': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l22': S['base']['trankha'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l23': S['base']['minh'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid == 'l24': S['base']['trankha'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid in ('l13', 'l15', 'l18', 'l20'): glitch(S, t, .35)
    if lid in ('l24', 'l25'): glitch(S, t, 1.0); S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.1, .05, .3, .35), cr.rectangle(0, 0, W, HH), cr.fill()))
    if lid == 'l13': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['TỌA ĐỘ KHÔNG TƯƠNG THÍCH', 'VÙNG CẤM PHÍA BẮC'], R=38, warn=True)
    if lid == 'l15': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['KHÔNG CÓ DỮ LIỆU'], R=38, warn=True)
    if lid == 'l20': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['NEW SUBJECT DETECTED', 'SECONDARY SUBJECT: TRAN KHA', 'AUTHORIZATION: DENIED'], R=38, warn=True)
    if lid in ('l24', 'l25'): panel(S, 340, 40, 1240, 400, 'PROJECT: WESTWARD', ['SUBJECTS: 02', 'NEXT PHASE: INITIATED'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
