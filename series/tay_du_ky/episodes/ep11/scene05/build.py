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

cfg = dict(dir=HERE, ep='ep11', sc='scene05', bg='cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=230, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=430, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=640, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=850, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=1060, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1270, R=118), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l2', 'l4', 'l8'])
    X.update(satang=230, bachlong=430, bajie=640, wukong=850, minh=1060, r001=1270)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['wukong'] = dict(pose='cross'); S['base']['r001'] = dict(pose='kneel')
    if lid == 'l1': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l3': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l5': S['base']['wukong'] = dict(pose='cross', eyes='dots', mouth='flat')
    if lid == 'l6': S['base']['satang'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l7': S['base']['bachlong'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l9': S['base']['bajie'] = dict(pose='cheer', eyes='smug', mouth='smirk')
    if lid == 'l10': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid in ('l2', 'l4', 'l8'): panel(S, 340, 40, 1240, 400, 'PHÂN TÍCH' if lid != 'l8' else 'CẢNH BÁO', ['HỎA LỰC TAM MUỘI', 'KHÔNG PHẢI LỬA THƯỜNG'] if lid != 'l8' else ['TÍN HIỆU PROJECT: GUARDIAN', 'SÂU DƯỚI HỎA VÂN SƠN', 'TƯƠNG ĐỒNG: 63%'], R=38, warn=(lid == 'l8'))
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
