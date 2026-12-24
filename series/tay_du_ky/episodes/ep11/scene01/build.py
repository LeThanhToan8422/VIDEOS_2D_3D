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

cfg = dict(dir=HERE, ep='ep11', sc='scene01', bg='hoa_van', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=250, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=470, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=690, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=900, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=1110, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1320, R=118), villager=dict(fn=villager, x=2100, R=110, kw=dict(shirt='#7A6A9A', hat=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l9'])
    X.update(satang=250, bachlong=470, bajie=690, wukong=900, minh=1110, r001=1320, villager=1700)
    for w in list(X): S['base'][w] = dict(pose='stand')
    heat(S, t, .12)
    S['base']['wukong'] = dict(pose='cross')
    S['base']['bajie'] = dict(pose=walk(t, 3) if lid is None else 'tantrum', sweat=1, eyes='open', mouth='vO')
    l10 = SC['l10'][0]
    if t < l10-.8: S['show'].discard('villager')
    else: X['villager'] = lerp(2100, 1700, ease(cl((t-l10+.8)/1.0)))
    if lid == 'l1': S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l2': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['bajie'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l4': S['base']['bachlong'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l5': S['base']['satang'] = dict(pose='kneel', eyes='open', mouth='flat')
    if lid == 'l6': S['base']['r001'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid == 'l7': S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l8': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l10': S['base']['villager'] = dict(pose='cheer', eyes='open', mouth='vO')
    if lid == 'l11': S['base']['bajie'] = dict(pose='pray', eyes='open', mouth='vO')
    if lid == 'l12': S['base']['minh'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l13': S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l9': panel(S, 340, 40, 1240, 400, 'PHÂN TÍCH NGUỒN NHIỆT', ['NĂNG LƯỢNG HỎA HỆ: TẬP TRUNG', 'KHÔNG PHẢI ĐỊA NHIỆT THƯỜNG'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
