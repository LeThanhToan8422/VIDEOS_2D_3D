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

cfg = dict(dir=HERE, ep='ep17', sc='scene06', bg='inn_room', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=180, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=330, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=480, R=100), wukong=dict(fn=wukong, x=650, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=870, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=1260, R=122), r001=dict(fn=robot, x=1500, R=118), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l25', 'l28'])
    X.update(satang=180, bajie=330, honghai=480, wukong=650, minh=870, trankha=1260, r001=1500)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['items'].append((lambda cr, x, y, s: sphere_spy(cr, x, y, s, 0, 0, 0), 1650, 850, 1.1))
    if lid == 'l1': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l2': S['base']['trankha'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l3': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l4': S['base']['trankha'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l5': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l6': S['base']['trankha'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l8': S['base']['trankha'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l9': S['base']['minh'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l10': S['base']['trankha'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid == 'l11': S['base']['minh'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l12': S['base']['trankha'] = dict(pose='stand', eyes='sad', mouth='flat')
    if lid == 'l13': S['base']['minh'] = dict(pose='headhold', eyes='sad', mouth='frown')
    if lid == 'l14': S['base']['wukong'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l15': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l16': S['base']['wukong'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l18': S['base']['wukong'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l19': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l20': S['base']['honghai'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l21': S['base']['bajie'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l22': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l24': S['base']['minh'] = dict(pose='stand', eyes='open', mouth='smile')
    if lid == 'l26': S['base']['trankha'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l27': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l29': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if SC['l24'][0] <= t < SC['l25'][0]: X['trankha'] = 1060; X['minh'] = 1010
    if lid in ('l25', 'l28'): glitch(S, t, .35)
    if lid == 'l25': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['THÊM ĐỐI TƯỢNG: TRẦN KHA', 'VÀO PHẠM VI THEO DÕI'], R=38, warn=True)
    if lid == 'l28': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['YÊU CẦU ĐÃ GHI NHẬN', 'KHÔNG CÓ THAY ĐỔI NÀO'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.06, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
