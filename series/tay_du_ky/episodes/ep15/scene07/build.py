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
import fightfx; sys.path.insert(0, str(HERE.parents[1])); import fights

def cl(x, a=0, b=1): return max(a, min(b, x))
def run_pose(t, r=9): return 'run_a' if int(t*r) % 2 == 0 else 'run_b'
def only(S, names): S['show'] = set(n for n in S['show'] if n in names)
def FALL(**k): return dict(pose='fall', eyes='x', mouth='vO', **k)

cfg = dict(dir=HERE, ep='ep15', sc='scene07', bg='ancient_cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=160, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=1500, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=1330, R=125, kw=dict(staff=False)), bachlong=dict(fn=horse, x=700, R=105, kw=dict(flip=True, saddle=False)), minh=dict(fn=tang, x=400, R=125, kw=dict(staff=True)), honghai=dict(fn=honghai, x=560, R=100), hacphong=dict(fn=hacphong, x=1730, R=125), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l8', 'l12', 'l14', 'l18'])
    X.update(satang=160, bajie=1500, wukong=1330, bachlong=700, minh=400, honghai=560, hacphong=1730)
    for w in list(X): S['base'][w] = dict(pose='stand')
    l17 = SC['l17'][0]; l18 = SC['l18'][0]; l18e = SC['l18'][1]
    gl = 1.0 if t < l17 else (max(0.0, 1-(t-l17)/ max(l18e-l17, .1)))
    if t > l18e: gl = 0.0
    S['items'].append((lambda cr, xx, yy, ss, t=t, gl=gl: bigmachine(cr, xx, yy, ss, t, gl, 0, gl > .05, (.2, 1, .7) if gl > .3 else (.8, .3, .2)), 1000, 880, .95))
    if t < l18e: S['shake'] = 3
    D['bachlong'] = -170 if t < l18e else 0
    if SC['l16'][0] <= t < l17+.8: S.setdefault('ckw', {})['honghai'] = dict(fire=.6, tm=t)
    if t > l18e:
        for w_ in ('satang', 'bachlong', 'wukong', 'minh', 'honghai'): S['base'][w_] = dict(pose='kneel', eyes='dots', mouth='frown')
    if SC['l18'][0] <= t < l18e: S['items'].append((lambda cr, xx, yy, ss: coreitem(cr, xx, yy, ss, 1.0), X['minh']+120, 700, 1.0))
    if lid == 'l1': S['base']['minh'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l2': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l3': S['base']['bachlong'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l4': S['base']['satang'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l5': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l6': S['base']['minh'] = dict(pose='point', eyes='open', mouth='vO')
    if lid == 'l7': S['base']['bajie'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l9': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l10': S['base']['hacphong'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l11': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l13': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l15': S['base']['honghai'] = dict(pose='pray', eyes='angry', mouth='vA')
    if lid == 'l16': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l17': S['base']['minh'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l19': S['base']['bajie'] = dict(pose='kneel', eyes='open', mouth='frown')
    if lid == 'l20': S['base']['minh'] = dict(pose='kneel', eyes='dots', mouth='flat')
    if lid == 'l21': S['base']['bajie'] = dict(pose='kneel', eyes='sad', mouth='frown')
    if lid == 'l22': S['base']['wukong'] = dict(pose='kneel', eyes='angry', mouth='vA')
    if lid == 'l23': S['base']['bajie'] = dict(pose='kneel', eyes='happy', mouth='grin')
    if lid in ('l8', 'l12', 'l14', 'l18'): panel(S, 340, 40, 1240, 400, 'WESTWARD' if lid != 'l18' else 'ĐẾM NGƯỢC', ['TRỤ DẪN THỨ HAI: PHÍA TRÊN ĐẦU'] if lid == 'l8' else ['BA ĐIỂM DẪN ĐÃ SUY YẾU', 'THỜI GIAN AN TOÀN: 4 GIÂY'] if lid == 'l12' else ['TÍNH TOÁN: 4 GIÂY'] if lid == 'l14' else ['4 ... 3 ... 2 ... 1'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
    fightfx.hook(S, t, TL, fights.ep15_s7)
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
