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

cfg = dict(dir=HERE, ep='ep08', sc='scene06', bg='forest', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(wukong=dict(fn=wukong, x=700, R=125, kw=dict(staff=False)), r001=dict(fn=robot, x=1150, R=118, core='red'), minh=dict(fn=tang, x=300, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=1550, R=125, kw=dict(rake=True)), bachlong=dict(fn=horse, x=1750, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l13'])
    X.update(wukong=700, r001=1150, minh=300, bajie=1550, bachlong=1750)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['ckw'] = {'r001': dict(core='red' if t < SC['l18'][0]-8 else 'off')}
    sw = math.sin(t*9)
    X['wukong'] = 700+60*sw; X['r001'] = 1150-30*sw
    S['base']['wukong'] = dict(pose='point' if int(t*3) % 2 == 0 else 'cross', eyes='smug', mouth='smirk'); S['base']['r001'] = dict(pose='point' if int(t*4) % 2 == 0 else 'stand')
    if lid in ('l3', 'l10', 'l12', 'l14'): S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO', sweat=1)
    if lid in ('l6', 'l13'): S['base']['r001'] = dict(pose='stand', eyes='angry', mouth='flat')
    if lid in ('l16', 'l17', 'l18'): X['bajie'] = lerp(2300, 1550, ease(cl((t-SC['l16'][0]+1)/1.0))); S['base']['bajie'] = dict(pose=run_pose(t) if t < SC['l16'][0]+1 else 'cheer', eyes='happy', mouth='grin')
    if lid in ('l17', 'l18'): X['bachlong'] = 1750; S['base']['bachlong'] = dict(pose='stand', eyes='smug', mouth='smirk')
    if lid == 'l13': panel(S, 340, 40, 1240, 400, 'BỘ ĐIỀU KHIỂN TRUNG TÂM', ['DƯỚI GIÁP NGỰC', 'NGẮT 3 ĐIỂM DẪN NĂNG LƯỢNG', 'THEO THỨ TỰ'], R=38, warn=True)
    if lid in ('l15',): S['base']['wukong'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid in ('l1', 'l2', 'l4', 'l5', 'l7', 'l8', 'l9', 'l11'): S['base']['wukong'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid in ('l8', 'l9'): S['base']['wukong'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if t < SC['l16'][0]-1: S['show'].discard('bajie'); S['show'].discard('bachlong')
    if t >= SC['l12'][0]: S['shake'] = 2
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
