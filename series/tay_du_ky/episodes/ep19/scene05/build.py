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

cfg = dict(dir=HERE, ep='ep19', sc='scene05', bg='cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=190, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=350, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=510, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=660, R=100), minh=dict(fn=tang, x=850, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=1010, R=122), r001=dict(fn=robot, x=1250, R=118), wukong=dict(fn=wukong, x=1560, R=125, kw=dict(staff=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l1', 'l13', 'l17'])
    X.update(satang=190, bachlong=350, bajie=510, honghai=660, minh=850, trankha=1010, r001=1250, wukong=1560)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['screen'].append(lambda cr: (cr.set_source_rgba(.02, .02, .1, .15), cr.rectangle(0, 0, W, HH), cr.fill()))
    S['base']['r001'] = dict(pose='kneel', eyes='closed', mouth='flat'); S.setdefault('ckw', {})['r001'] = dict(core='off')
    S['base']['r001'] = dict(pose='stand', eyes='open', mouth='flat'); S.setdefault('ckw', {})['r001'] = dict(core='blue')
    l21, l22 = SC['l21'][0], SC['l22'][0]
    if t >= l21-.2: S.setdefault('ckw', {})['r001'] = dict(core='red'); S['base']['r001'] = dict(pose='point', eyes='angry', mouth='flat')
    if l21 <= t < l21+.8: X['wukong'] = 1560 + 110*ease(cl((t-l21)/.3)); S['shake'] = 5
    if t >= l21+.8: X['wukong'] = 1670
    if lid == 'l2': S['base']['bajie'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid == 'l3': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l4': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l5': S['base']['r001'] = dict(pose='stand', eyes='open', mouth='smile')
    if lid == 'l6': S['base']['honghai'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l7': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l8': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l10': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l12': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l14': S['base']['minh'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid == 'l15': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l16': S['base']['minh'] = dict(pose='point', eyes='angry', mouth='flat')
    if lid == 'l18': S['base']['wukong'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l19': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l20': S['base']['minh'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l22': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid in ('l1', 'l13', 'l17', 'l21'): glitch(S, t, .35)
    if lid == 'l23': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l24': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l25': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l1': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['TÍN HIỆU TƯƠNG THÍCH', 'THIẾT BỊ ĐIỀU KHIỂN R001'], R=38, warn=True)
    if lid == 'l13': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['COMMAND ORIGIN: INTERNAL', 'AUTHORIZATION: COMMANDER', 'SIGNATURE: UNKNOWN'], R=38, warn=True)
    if lid == 'l17': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['PHỦ NHẬN PHÁT LỆNH'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
