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

cfg = dict(dir=HERE, ep='ep20', sc='scene01', bg='cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(bajie=dict(fn=bajie, x=200, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=360, R=100), trankha=dict(fn=trankha, x=530, R=122), minh=dict(fn=tang, x=700, R=125, kw=dict(staff=True)), satang=dict(fn=satang, x=1000, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=1250, R=125, kw=dict(staff=False)), bachlong=dict(fn=horse, x=1520, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l2', 'l4', 'l5'])
    X.update(bajie=200, honghai=360, trankha=530, minh=700, satang=1000, wukong=1250, bachlong=1520)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['screen'].append(lambda cr: (cr.set_source_rgba(.02, .02, .1, .12), cr.rectangle(0, 0, W, HH), cr.fill()))
    l15 = SC['l15'][0]
    if t >= l15-.2: S['base']['satang'] = dict(pose='kneel', eyes='shock', mouth='vO')
    if t >= l15+1.0: S['items'].append((lambda cr, x, y, s, t=t: (cr.set_source_rgba(.3, .8, 1, .7+.3*math.sin(t*8)), cr.arc(x-22, y, 12, 0, 6.3), cr.fill(), cr.arc(x+22, y, 12, 0, 6.3), cr.fill()), 1000, 700, 1.0))
    if lid == 'l1': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l3': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l6': S['base']['bajie'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid == 'l7': S['base']['wukong'] = dict(pose='point', eyes='shock', mouth='vA')
    if lid == 'l8': S['base']['satang'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l9': S['base']['honghai'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l10': S['base']['satang'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l11': S['base']['wukong'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l12': S['base']['minh'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l13': S['base']['satang'] = dict(pose='headhold', eyes='sad', mouth='frown')
    if lid == 'l15': S['base']['satang'] = dict(pose='kneel', eyes='shock', mouth='vO')
    if lid in ('l2', 'l4', 'l5', 'l14'): glitch(S, t, .5 if lid != 'l2' else .3)
    if lid in ('l14', 'l15'): S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.2, .6, 1, .14+.06*math.sin(t*12)), cr.rectangle(0, 0, W, HH), cr.fill()))
    if t < SC['l2'][0]: panel(S, 340, 40, 1240, 400, 'UNKNOWN SUBJECT', ['CONNECTION: ACTIVE', 'DATA TRANSFER: 73%'], R=38, warn=True)
    if lid == 'l2': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ĐANG XÁC ĐỊNH DANH TÍNH'], R=38, warn=True)
    if lid == 'l4': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['KẾT QUẢ TRUY XUẤT...'], R=38, warn=True)
    if lid == 'l5': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['SUBJECT 04', 'IDENTITY: SHATTERED', 'STATUS: ACTIVE'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
