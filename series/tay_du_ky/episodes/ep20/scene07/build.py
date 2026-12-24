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

cfg = dict(dir=HERE, ep='ep20', sc='scene07', bg='data_space', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(bajie=dict(fn=bajie, x=180, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=320, R=100), wukong=dict(fn=wukong, x=470, R=125, kw=dict(staff=False)), satang=dict(fn=satang, x=650, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=820, R=105, kw=dict(flip=True, saddle=False)), trankha=dict(fn=trankha, x=990, R=122), minh=dict(fn=tang, x=1180, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l9', 'l18', 'l22'])
    X.update(bajie=180, honghai=320, wukong=470, satang=650, bachlong=820, trankha=990, minh=1180)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['items'].append((lambda cr, x, y, s, t=t: coreitem(cr, x, y, s, .8+.2*math.sin(t*3)), 1620, 560, 4.0))
    if SC['l10'][0] <= t < SC['l24'][0]: S['screen'].append(lambda cr: silhouette(cr, 1620, 760, 480, .75))
    l25 = SC['l25'][0]
    if t >= l25: X['minh'] = lerp(1180, 1330, ease(cl((t-l25)/1.2))); S['base']['minh'] = dict(pose='point', eyes='angry', mouth='vA')
    if t >= l25+1.8: S['flash'] = min(1.0, (t-l25-1.8)*.9); S['shake'] = 6
    if lid == 'l1': S['base']['trankha'] = dict(pose='shrug', eyes='shock', mouth='flat')
    if lid == 'l2': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l3': S['base']['trankha'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l4': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l5': S['base']['trankha'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l6': S['base']['satang'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l7': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l8': S['base']['satang'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l11': S['base']['wukong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l13': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l15': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l20': S['base']['honghai'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l21': S['base']['wukong'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l23': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l24': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid in ('l9', 'l18', 'l22'): glitch(S, t, .5)
    if lid == 'l9': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['PHÁT HIỆN DỮ LIỆU', 'BỊ CAN THIỆP'], R=38, warn=True)
    if lid == 'l18': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['GIAI ĐOẠN TIẾP THEO:', 'RECONSTRUCTION'], R=38, warn=True)
    if lid == 'l22': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['KHÔNG THỂ PHÁ HỦY LÕI DỮ LIỆU'], R=38, warn=True)
    if lid == 'l1' or (lid is None and t < SC['l1'][0]): panel(S, 340, 40, 1240, 400, 'PROJECT: WESTWARD', ['ORIGINAL OPERATOR: LÊ MINH', 'SECONDARY SUBJECT: TRẦN KHA', 'SUBJECT 04: SA NGỘ TĨNH'], R=38, warn=False)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
