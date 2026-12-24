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

cfg = dict(dir=HERE, ep='ep14', sc='scene04', bg='foothill', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=180, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=340, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=500, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=660, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=820, R=125, kw=dict(staff=True)), honghai=dict(fn=honghai, x=990, R=100), nhilang=dict(fn=nhilang, x=1420, R=125), haotk=dict(fn=haotk, x=1650, R=108, kw=dict(flip=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l1', 'l3', 'l7'])
    X.update(satang=180, bachlong=340, bajie=500, wukong=660, minh=820, honghai=990, nhilang=1420, haotk=1650)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S.setdefault('ckw', {})['nhilang'] = dict(eye3=1.0)
    S['base']['nhilang'] = dict(pose='stand', eyes='open', mouth='flat')
    if SC['l1'][0] <= t < SC['l8'][0]: S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(1, .85, .2, .14+.06*math.sin(t*10)), cr.rectangle(0, 0, W, HH), cr.fill()))
    if SC['l7'][0] <= t < SC['l8'][0]: S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(1, 1, 1, .2*(math.sin(t*40) > 0)), cr.rectangle(0, 0, W, HH), cr.fill()))
    if lid == 'l1': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l2': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l4': S['base']['nhilang'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid == 'l5': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l6': S['base']['nhilang'] = dict(pose='point', eyes='angry', mouth='flat')
    if lid == 'l8': S['base']['nhilang'] = dict(pose='stand', eyes='open', mouth='frown')
    if lid == 'l9': S['base']['minh'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l10': S['base']['nhilang'] = dict(pose='cross', eyes='open', mouth='flat')
    if lid == 'l11': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l12': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l13': S['base']['bajie'] = dict(pose='pray', eyes='open', mouth='vO')
    if lid == 'l14': S['base']['wukong'] = dict(pose='cross', eyes='dots', mouth='flat')
    if lid == 'l15': S['base']['haotk'] = dict(pose='stand', eyes='smug', mouth='grin')
    if lid == 'l16': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid in ('l1', 'l3', 'l7'): panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['QUÉT NHẬN DẠNG CẤP CAO', 'DỮ LIỆU DANH TÍNH BỊ TRUY CẬP'] if lid != 'l7' else ['THIÊN NHÃN TIẾP CẬN', 'VÙNG DỮ LIỆU BỊ KHÓA'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
