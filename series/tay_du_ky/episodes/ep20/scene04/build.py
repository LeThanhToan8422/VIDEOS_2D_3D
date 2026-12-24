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

cfg = dict(dir=HERE, ep='ep20', sc='scene04', bg='cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=200, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=350, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=500, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=650, R=100), wukong=dict(fn=wukong, x=800, R=125, kw=dict(staff=False)), r001=dict(fn=robot, x=990, R=118), trankha=dict(fn=trankha, x=1150, R=122), minh=dict(fn=tang, x=1340, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l2', 'l3', 'l4', 'l8', 'l10', 'l16'])
    X.update(satang=200, bachlong=350, bajie=500, honghai=650, wukong=800, r001=990, trankha=1150, minh=1340)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['screen'].append(lambda cr: (cr.set_source_rgba(.02, .02, .1, .15), cr.rectangle(0, 0, W, HH), cr.fill()))
    S['base']['r001'] = dict(pose='stand', eyes='open', mouth='flat')
    l4, l12, l16, l17 = SC['l4'][0], SC['l12'][0], SC['l16'][0], SC['l17'][0]
    if t >= l4: S['items'].append((lambda cr, x, y, s, t=t, k=min(1.0, .3+.7*ease(cl((t-l4)/2.0))): (rgrad(cr, x, y, 260*k, (.4, 1, .8), .5, 0), [ (cr.new_path(), cr.arc(x, y, (90+i*30)*k, t*2+i, t*2+i+3.6), cr.set_source_rgba(.6, 1, .9, .8), cr.set_line_width(6), cr.stroke()) for i in range(3)]), 1640, 640, 1.0))
    if t >= l16: S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(1, 1, 1, min(.8, (t-SC['l16'][0])*.15)), cr.rectangle(0, 0, W, HH), cr.fill()))
    if t >= l17: S['shake'] = 6
    if t >= l17:
        for w_ in list(X): X[w_] += 30*(t-l17)*(1+X[w_]/1500)
    if lid == 'l1': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l5': S['base']['minh'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l6': S['base']['trankha'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l7': S['base']['minh'] = dict(pose='point', eyes='open', mouth='vO')
    if lid == 'l9': S['base']['minh'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l11': S['base']['trankha'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l12': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l13': S['base']['minh'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid == 'l14': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l15': S['base']['minh'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid == 'l17': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l18': S['base']['honghai'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid in ('l2', 'l3', 'l4', 'l8', 'l10', 'l16'): glitch(S, t, .35)
    if lid in ('l13', 'l14', 'l15'): S['items'].append((lambda cr, x, y, s: (rrect(cr, x-230, y-200, 460, 400, 18), fs(cr, H('#10243E'), 6), silhouette(cr, x, y+190, 330, .9), rrect(cr, x-110, y+10, 220, 40, 6), fs(cr, H('#1C3A5E'), 4)), 1560, 380, 1.0))
    if lid == 'l2': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ĐANG GỬI DỮ LIỆU GIẢ'], R=38, warn=True)
    if lid == 'l3': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['CORE REGULATOR: HƯ HẠI', 'NORTHERN ZONE: COORDINATES LOCKED', 'ORIGINAL OPERATOR: UNKNOWN'], R=38, warn=True)
    if lid == 'l4': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['PHẢN HỒI TỪ NGUỒN BÊN NGOÀI'], R=38, warn=True)
    if lid == 'l8': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ORIGINAL WESTWARD ARCHIVE', 'NORTHERN RESTRICTED ZONE'], R=38, warn=True)
    if lid == 'l10': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['KẾT NỐI VƯỢT GIỚI HẠN AN TOÀN'], R=38, warn=True)
    if lid == 'l16': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ORIGINAL OPERATOR: LÊ MINH', 'IDENTITY MATCH: 100%'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
