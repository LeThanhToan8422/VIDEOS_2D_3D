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

cfg = dict(dir=HERE, ep='ep17', sc='scene07', bg='inn_room', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(trankha=dict(fn=trankha, x=1000, R=122), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    X['trankha'] = 1000; S['base']['trankha'] = dict(pose='sit' if False else 'stand', eyes='open', mouth='flat')
    S['zoom'] = 1.0; S['focus'] = (960, 650)
    S['screen'].append(lambda cr: (cr.set_source_rgba(.03, .03, .12, .35), cr.rectangle(0, 0, W, HH), cr.fill()))
    if lid in ('l4', 'l8'): S['base']['trankha'] = dict(pose='headhold', eyes='open', mouth='frown')
    if lid in ('l6',): S['base']['trankha'] = dict(pose='stand', eyes='shock', mouth='vO')
    S['items'].append((lambda cr, x, y, s, t=t: circuit_gadget(cr, x, y, s, .7+.3*math.sin(t*5)), 1220, 680, 1.4))
    if lid in ('l2', 'l3', 'l5', 'l7'):
        glitch(S, t, .35)
    if lid in ('l2', 'l3'): panel(S, 340, 40, 1240, 400, 'BẢN GHI CÁ NHÂN', ['ĐANG PHÁT LẠI DỮ LIỆU LƯU TRỮ', 'HÌNH ẢNH NHIỄU - KHÔNG RÕ MẶT'], R=38, warn=False)
    if lid == 'l5': panel(S, 340, 40, 1240, 400, 'SUBJECT: LÊ MINH', ['IDENTITY: CONFIRMED', 'STATUS: MEMORY SEALED'], R=38, warn=True)
    if lid == 'l7': panel(S, 340, 40, 1240, 400, 'PROJECT: WESTWARD', ['SECONDARY SUBJECT: TRAN KHA', 'STATUS: UNREGISTERED'], R=38, warn=True)
    if lid == 'l8' or (lid is None and t > SC['l8'][0]): S['screen'].append(lambda cr: silhouette(cr, 1440, 520, 330, .85))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
