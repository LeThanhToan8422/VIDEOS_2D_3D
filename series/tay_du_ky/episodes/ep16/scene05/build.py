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

cfg = dict(dir=HERE, ep='ep16', sc='scene05', bg='cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=200, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=360, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=520, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=700, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=980, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1180, R=118), honghai=dict(fn=honghai, x=1360, R=100), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l9', 'l16', 'l18'])
    X.update(satang=200, bachlong=360, bajie=520, wukong=700, minh=980, r001=1180, honghai=1360)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['r001'] = dict(pose='kneel', eyes='closed', mouth='flat')
    S['base']['minh'] = dict(pose='kneel')
    S.setdefault('ckw', {})['r001'] = dict(core='off')
    S['base']['wukong'] = dict(pose='cross', eyes='angry', mouth='flat')
    if lid == 'l1': S['base']['wukong'] = dict(pose='cross', eyes='angry', mouth='vA')
    if lid == 'l2': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l4': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l5': S['base']['bajie'] = dict(pose='pray', eyes='open', mouth='vO')
    if lid == 'l6': S['base']['minh'] = dict(pose='kneel', eyes='open', mouth='flat')
    if lid == 'l10': S['base']['minh'] = dict(pose='kneel', eyes='open', mouth='flat')
    if lid == 'l14': S['base']['minh'] = dict(pose='kneel', eyes='shock', mouth='vO')
    if lid == 'l17': S['base']['minh'] = dict(pose='kneel', eyes='angry', mouth='vA')
    if lid == 'l19': S['base']['minh'] = dict(pose='kneel', eyes='open', mouth='flat')
    if lid == 'l21': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l22': S['base']['wukong'] = dict(pose='cross', eyes='open', mouth='flat')
    if lid == 'l23': S['base']['honghai'] = dict(pose='cross', eyes='open', mouth='flat')
    if SC['l13'][0] <= t < SC['l16'][0]: S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.5, .3, 1, .22+.1*math.sin(t*14)), cr.rectangle(0, 0, W, HH), cr.fill())); glitch(S, t, 1.0)
    if lid == 'l9': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['BỘ NHỚ 07: BỊ KHÓA'], R=38, warn=True)
    if lid == 'l16': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['TRUY CẬP TRÁI PHÉP', 'ĐANG XÓA DỮ LIỆU TẠM'], R=38, warn=True)
    if lid == 'l18': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['KHÔI PHỤC HOẠT ĐỘNG BÌNH THƯỜNG'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
