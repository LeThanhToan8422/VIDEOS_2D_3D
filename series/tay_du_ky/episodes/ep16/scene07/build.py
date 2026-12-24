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

cfg = dict(dir=HERE, ep='ep16', sc='scene07', bg='data_space', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=900, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    only(S, ('none',))
    S['zoom'] = 1.0; S['focus'] = (960, 650)
    S['screen'].append(lambda cr, t=t: (silhouette(cr, 560, 900, 620, .7)))
    if lid in ('l2', 'l4', 'l6'): S['screen'].append(lambda cr: silhouette(cr, 1380, 900, 560, .7))
    if lid in ('l1', 'l3', 'l5', 'l7'): S['screen'].append(lambda cr: silhouette(cr, 1380, 900, 560, .25))
    if lid in ('l2', 'l4', 'l6'): pass
    glitch(S, t, .25)
    panel(S, 440, 40, 1040, 400, 'MEMORY BLOCK 07 - UNSTABLE', ['ORIGINAL OPERATOR: UNKNOWN', 'CURRENT OPERATOR: LÊ MINH', 'AUTHORIZATION: PARTIAL'], R=38, warn=True)
    if lid in ('l8', 'l9'): panel(S, 440, 330, 1040, 400, 'PROJECT: WESTWARD', ['ORIGINAL OPERATOR: UNKNOWN', 'SUBJECT LÊ MINH: MEMORY SEALED'], R=38, warn=True)
    if lid == 'l9': S['shake'] = 4
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
