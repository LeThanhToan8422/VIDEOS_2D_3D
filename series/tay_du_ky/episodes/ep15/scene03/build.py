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

cfg = dict(dir=HERE, ep='ep15', sc='scene03', bg='ancient_cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(hacphong=dict(fn=hacphong, x=380, R=125), impb=dict(fn=imp, x=1520, R=108, kw=dict(club=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    X.update(hacphong=380, impb=1520)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['screen'].append(lambda cr: (cr.set_source_rgba(.05, .08, .2, .1), cr.rectangle(0, 0, W, HH), cr.fill()))
    gl = lerp(.25, 1.0, cl(t/ max(SC['l9'][0], 1)))
    S['items'].append((lambda cr, xx, yy, ss, t=t, gl=gl: bigmachine(cr, xx, yy, ss, t, gl, 0, True, (.2, 1, .7)), 960, 880, 1.3))
    S['items'].append((lambda cr, xx, yy, ss: coreitem(cr, xx, yy, ss, 1.0), X['impb']-100, 680, 1.0))
    if t >= SC['l9'][0]: S['shake'] = 4
    S.setdefault('ckw', {})['hacphong'] = dict(glow=cl((t-SC['l7'][0])/3.0))
    if lid == 'l1': S['base']['hacphong'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l2': S['base']['impb'] = dict(pose='kneel', eyes='open', mouth='frown')
    if lid == 'l3': S['base']['hacphong'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l4': S['base']['impb'] = dict(pose='kneel', eyes='open', mouth='frown')
    if lid == 'l5': S['base']['hacphong'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l7': S['base']['hacphong'] = dict(pose='cheer', eyes='smug', mouth='grin')
    if lid == 'l9': S['base']['hacphong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l11': S['base']['hacphong'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid in ('l6', 'l8', 'l10'): panel(S, 340, 40, 1240, 400, 'GUARDIAN NETWORK', ['CORE REGULATOR: DETECTED', 'ENERGY FLOW: UNSTABLE'] if lid == 'l6' else ['CẢNH BÁO: VƯỢT GIỚI HẠN AN TOÀN', 'YÊU CẦU XÁC NHẬN NGƯỜI ĐIỀU KHIỂN'] if lid == 'l8' else ['CORE NETWORK: ACTIVE', 'GUARDIAN UNIT: STANDBY'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
