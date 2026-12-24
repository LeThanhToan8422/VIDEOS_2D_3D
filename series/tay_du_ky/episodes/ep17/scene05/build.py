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

cfg = dict(dir=HERE, ep='ep17', sc='scene05', bg='village', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=180, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=340, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=500, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=660, R=100), minh=dict(fn=tang, x=820, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=980, R=118), wukong=dict(fn=wukong, x=1230, R=125, kw=dict(staff=False)), trankha=dict(fn=trankha, x=1620, R=122), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l4', 'l13', 'l15'])
    X.update(satang=180, bachlong=340, bajie=500, honghai=660, minh=820, r001=980, wukong=1230, trankha=1620)
    for w in list(X): S['base'][w] = dict(pose='stand')
    l9, l10, l12, l17, l18 = SC['l9'][0], SC['l10'][0], SC['l12'][0], SC['l17'][0], SC['l18'][0]
    if t < l10: S['items'].append((lambda cr, x, y, s, t=t: sphere_spy(cr, x, y, s, t, 0, 1.0), 1450+40*math.sin(t*2), 300+16*math.sin(t*3), 2.0))
    if l9 <= t < l10: D['wukong'] = -260*math.sin(cl((t-l9)/(l10-l9))*math.pi)
    if l10 <= t < l12+1.5: S['items'].append((lambda cr, x, y, s, t=t: sphere_spy(cr, x, y, s, t, 1.0 if t > SC['l12'][0]-.4 else 0, 1.0 if t > SC['l12'][0]-.4 else .3), 1440, 830, 2.0))
    if t >= l12+1.5: S['items'].append((lambda cr, x, y, s, t=t: sphere_spy(cr, x, y, s, t, 1.0 if t < SC['l18'][0]+.5 else 0, 1.0 if t < SC['l18'][0]+.5 else 0), 1440, 830, 2.0))
    if t >= l17: X['wukong'] = 1320; S['base']['wukong'] = dict(pose='point', eyes='angry', mouth='vA')
    if t >= l17: X['trankha'] = lerp(1620, 1560, ease(cl((t-l17)/.8)))
    if l10 <= t < l10+.5: S['shake'] = 5; S['flash'] = max(S.get('flash', 0), .4*(1-(t-l10)/.5))
    if l12 <= t < l12+.5: S['shake'] = 4
    if l12 <= t < l12+.6:
        for w_ in ('satang', 'bachlong', 'bajie', 'honghai', 'minh', 'r001'): X[w_] -= 30*ease(cl((t-l12)/.3))
    if t >= l12+.6:
        for w_ in ('satang', 'bachlong', 'bajie', 'honghai', 'minh', 'r001'): X[w_] -= 30
    if lid == 'l1': S['base']['r001'] = dict(pose='point', eyes='angry', mouth='flat')
    if lid == 'l2': S['base']['minh'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid == 'l3': S['base']['trankha'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l5': S['base']['minh'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l6': S['base']['trankha'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l7': S['base']['honghai'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l8': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l9': S['base']['wukong'] = dict(pose='cheer', eyes='angry', mouth='vA')
    if lid == 'l11': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l12': S['base']['trankha'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l14': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l16': S['base']['trankha'] = dict(pose='pray', eyes='open', mouth='vO')
    if lid == 'l19': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l20': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l21': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l22': S['base']['trankha'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid in ('l4', 'l13', 'l15'): glitch(S, t, .4)
    if lid in ('l12', 'l13'): S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.6, .3, 1, .18+.08*math.sin(t*14)), cr.rectangle(0, 0, W, HH), cr.fill()))
    if lid == 'l4': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['TÍN HIỆU TRUY CẬP TỪ XA', 'NGUỒN PHÁT: KHÔNG XÁC ĐỊNH'], R=38, warn=True)
    if lid == 'l13': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['THIẾT BỊ ĐANG TRUYỀN DỮ LIỆU'], R=38, warn=True)
    if lid == 'l15': panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['GIAO THỨC NGOÀI QUYỀN QUẢN TRỊ'], R=38, warn=True)
    if l18 <= t < SC['l19'][0]+1.0: panel(S, 340, 40, 1240, 400, 'OBSERVATION', ['TARGET: LÊ MINH', 'TARGET: TRẦN KHA', 'OBSERVATION STATUS: ACTIVE'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
