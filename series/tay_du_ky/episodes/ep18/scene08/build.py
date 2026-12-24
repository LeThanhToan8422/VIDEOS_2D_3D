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

cfg = dict(dir=HERE, ep='ep18', sc='scene08', bg='ancient_cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=170, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=330, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=500, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=650, R=100), wukong=dict(fn=wukong, x=800, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=970, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=1130, R=122), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l8', 'l10', 'l12', 'l14', 'l15'])
    X.update(satang=170, bachlong=330, bajie=500, honghai=650, wukong=800, minh=970, trankha=1130)
    for w in list(X): S['base'][w] = dict(pose='stand')
    l8, l15 = SC['l8'][0], SC['l15'][0]
    if t < l8-.3:
        only(S, ('none',))
        S['items'].append((lambda cr, x, y, s, t=t: coreitem(cr, x, y, s, .8+.2*math.sin(t*3)), 960, 560, 3.0))
        S['screen'].append(lambda cr: (silhouette(cr, 470, 900, 620, .8), silhouette(cr, 1450, 900, 560, .8)))
        glitch(S, t, .2)
    else:
        S['bg'] = 'mountain_road'
        if lid in ('l8', 'l9', 'l10', 'l11', 'l12', 'l13', 'l14'):
            for w in X: S['base'][w] = dict(pose=walk(t, 3))
    if lid == 'l9': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l11': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l13': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l15': S['base']['minh'] = dict(pose='stand', eyes='shock', mouth='flat')
    if lid == 'l16': S['base']['trankha'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l17': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l18': S['base']['trankha'] = dict(pose='stand', eyes='sad', mouth='frown')
    if SC['l1'][0] <= t < l8-.3 and lid == 'l1': panel(S, 340, 40, 1240, 400, 'UNAUTHORIZED ACCESS', ['INTERVENTION SOURCE: GUANYIN', 'SECURITY LEVEL: HIGH'], R=38, warn=True)
    if lid in ('l6', 'l7'): panel(S, 340, 40, 1240, 400, 'PROJECT: WESTWARD', ['CURRENT OPERATOR: LÊ MINH', 'SECONDARY SUBJECT: TRẦN KHA', 'MEMORY SEAL: ACTIVE'], R=38, warn=True)
    if lid in ('l8', 'l10', 'l12', 'l14'): glitch(S, t, .3)
    if lid in ('l15', 'l16', 'l17', 'l18'): glitch(S, t, .6 if lid == 'l15' else .25)
    if lid == 'l10': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['NHIỆM VỤ MỚI:', 'ĐẾN VÙNG CẤM PHÍA BẮC'], R=38, warn=True)
    if lid == 'l12': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['NGUỒN: BÊN NGOÀI'], R=38, warn=True)
    if lid in ('l15', 'l16', 'l17', 'l18') or (lid is None and t > l15): panel(S, 340, 40, 1240, 400, 'WELCOME BACK', ['ORIGINAL OPERATOR'], R=60, warn=True)
    if t >= SC['l8'][0]-.3: cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    else: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
