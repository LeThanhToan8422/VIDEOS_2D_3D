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

cfg = dict(dir=HERE, ep='ep17', sc='scene03', bg='tea_house', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=190, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=340, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=500, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=680, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=880, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1040, R=118), honghai=dict(fn=honghai, x=1180, R=100), trankha=dict(fn=trankha, x=1520, R=122), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l19', 'l21'])
    X.update(satang=190, bachlong=340, bajie=500, wukong=680, minh=880, r001=1040, honghai=1180, trankha=1520)
    for w in list(X): S['base'][w] = dict(pose='stand')
    if lid == 'l1': S['base']['trankha'] = dict(pose='stand', eyes='sad', mouth='flat')
    if lid == 'l2': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l3': S['base']['trankha'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l4': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l5': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l6': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l7': S['base']['trankha'] = dict(pose='headhold', eyes='sad', mouth='frown')
    if lid == 'l8': S['base']['wukong'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l9': S['base']['trankha'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l10': S['base']['wukong'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l11': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l12': S['base']['trankha'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l13': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l14': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l15': S['base']['bachlong'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l16': S['base']['trankha'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l17': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l19': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l20': S['base']['trankha'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l22': S['base']['trankha'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l23': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l24': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l25': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l26': S['base']['trankha'] = dict(pose='point', eyes='angry', mouth='flat')
    if lid in ('l19', 'l21'): glitch(S, t, .3)
    if lid == 'l19': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['NGỪNG CUNG CẤP THÔNG TIN', 'KHÔNG ĐƯỢC XÁC THỰC'], R=38, warn=True)
    if lid == 'l21': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ĐỐI TƯỢNG: TRẦN KHA', 'TIN CẬY: KHÔNG XÁC ĐỊNH', 'NGUY HIỂM: CHƯA ĐÁNH GIÁ'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.06, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
