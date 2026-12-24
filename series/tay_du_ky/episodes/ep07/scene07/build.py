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

cfg = dict(dir=HERE, ep='ep07', sc='scene07', bg='forest_deep', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=160, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=400, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=640, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=880, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=1260, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=1000, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l1', 'l13', 'l15', 'l17', 'l19'])
    X.update(satang=160, bajie=400, wukong=640, minh=880, bachlong=1260)
    for w in ('satang', 'bajie', 'wukong', 'minh', 'bachlong'): S['base'][w] = dict(pose='stand')
    S['items'].append((lambda cr, x, y, s: bone_piece(cr, x, y, s, -.3), 1060, 700, .5))
    if lid in ('l2', 'l4', 'l16', 'l18'): S['base']['minh'] = dict(pose='point' if lid in ('l2', 'l4') else 'cross', eyes='open', mouth='smile')
    if lid in ('l3', 'l6'): S['base']['wukong'] = dict(pose='hips', eyes='angry' if lid == 'l6' else 'open', mouth='vA' if lid == 'l6' else 'flat')
    if lid in ('l5', 'l7', 'l11'): S['base']['bajie'] = dict(pose='shrug', eyes='open', mouth='smile', sweat=(lid == 'l7')) if lid != 'l11' else dict(pose='tantrum')
    if lid in ('l10', 'l12'): S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid in ('l8', 'l9'): S['base']['satang'] = dict(pose='kneel' if lid == 'l8' else 'stand')
    if lid in ('l9',): S['base']['bachlong'] = dict(pose='stand', mouth='smirk')
    if lid == 'l13': panel(S, 340, 40, 1240, 400, 'NHIỆM VỤ MỚI', ['BẢO MẬT DỮ LIỆU: NÂNG CẤP', 'MỤC TIÊU: BẠCH CỐT TINH'], R=38, warn=True); S['zoom'] = 1.05; S['focus'] = (900, 650)
    if lid in ('l14', 'l16'): S['base']['minh'] = dict(pose='headhold', eyes='open', mouth='vO', sweat=1) if lid == 'l14' else dict(pose='stand', eyes='smug', mouth='smirk')
    if lid in ('l17', 'l19'): S['base']['minh'] = dict(pose='stand', eyes='dots', mouth='frown')
    if lid in ('l20',): S['base']['bajie'] = dict(pose='headhold', eyes='shock', mouth='vO', sweat=1)
    if lid in ('l17', 'l19'): glitch(S, t, .25)
    wx = {'satang': 160, 'bajie': 400, 'wukong': 640, 'minh': 880, 'bachlong': 1260}
    cam(S, TL, t, wx, z0=1.05, z1=1.2, wide=(1.0, 1.05))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
