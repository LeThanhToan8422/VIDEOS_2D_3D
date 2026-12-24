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

cfg = dict(dir=HERE, ep='ep19', sc='scene07', bg='cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=190, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=340, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=490, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=640, R=100), wukong=dict(fn=wukong, x=800, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=980, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=1160, R=122), r001=dict(fn=robot, x=1380, R=118), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l4', 'l5', 'l7', 'l9', 'l11', 'l13', 'l19', 'l21', 'l23'])
    X.update(satang=190, bachlong=340, bajie=490, honghai=640, wukong=800, minh=980, trankha=1160, r001=1380)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['screen'].append(lambda cr: (cr.set_source_rgba(.02, .02, .1, .1), cr.rectangle(0, 0, W, HH), cr.fill()))
    S['base']['r001'] = dict(pose='kneel', eyes='closed', mouth='flat'); S.setdefault('ckw', {})['r001'] = dict(core='off')
    if lid == 'l1': S['base']['wukong'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l2': S['base']['trankha'] = dict(pose='cross', eyes='angry', mouth='flat')
    if lid == 'l3': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l6': S['base']['bajie'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l8': S['base']['minh'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid == 'l10': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l12': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l14': S['base']['wukong'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l15': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l16': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l17': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l18': S['base']['honghai'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l20': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l22': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l24': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l25': S['base']['wukong'] = dict(pose='cheer', eyes='smug', mouth='grin')
    if lid in ('l4', 'l5', 'l7', 'l9', 'l11', 'l13', 'l19', 'l21', 'l23'): glitch(S, t, .3)
    if lid == 'l5': panel(S, 340, 40, 1240, 400, 'COMMAND ORIGIN', ['WESTWARD INTERNAL', 'COMMANDER LEVEL', 'SIGNATURE: ORIGINAL OPERATOR'], R=38, warn=True)
    if lid == 'l7': panel(S, 340, 40, 1240, 400, 'COMMAND ORIGIN', ['LỆNH ĐƯỢC TẠO TRƯỚC KHI', 'LÊ MINH KÍCH HOẠT HỆ THỐNG'], R=38, warn=True)
    if lid == 'l19': panel(S, 340, 40, 1240, 400, 'COMMAND ORIGIN', ['PHẢN ĐỐI'], R=38, warn=True)
    if lid == 'l21': panel(S, 340, 40, 1240, 400, 'COMMAND ORIGIN', ['CƠ CHẾ BẢO MẬT'], R=38, warn=True)
    if lid == 'l23': panel(S, 340, 40, 1240, 400, 'COMMAND ORIGIN', ['KHÁC VỀ MẶT KỸ THUẬT'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
