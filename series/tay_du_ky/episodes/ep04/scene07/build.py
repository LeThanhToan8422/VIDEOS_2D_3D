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

cfg = dict(dir=HERE, ep='ep04', sc='scene07', bg='riverbank', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=560, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=830, R=125, kw=dict(staff=False), pose='stand'), bajie=dict(fn=bajie, x=260, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=1230, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l19', 'l20'])
    tint(S, (1, .45, .12, .2))
    X.update(minh=560, wukong=830, bajie=260, satang=1230)
    if t < SC['l1'][0]: S['base']['bajie'] = dict(pose='sad')
    if lid and TL.LINFO[lid][0] != 'bajie': S['base']['bajie'] = dict(pose='headhold') if n < 15 else dict(pose='stand')
    if lid in ('l15',):
        k = TL.u_of(lid, t); X['bajie'] = lerp(260, 1090, ease(cl(k*3))); S['base']['bajie'] = dict(pose=run_pose(t, 12)) if k*3 < 1 else dict(pose='cheer')
    if lid == 'l16': X['bajie'] = lerp(1090, 700, ease(TL.u_of(lid, t))); S['base']['bajie'] = dict(pose='fall') if TL.u_of(lid, t) < .5 else dict(pose='stand')
    if lid in ('l17', 'l18', 'l19', 'l20', 'l21', 'l22', 'l23', 'l24', 'l25'): X['bajie'] = 700
    if lid in ('l12', 'l13', 'l14'): S['base']['satang'] = dict(pose='stand', eyes='closed') if lid == 'l12' else dict(pose='stand')
    cam(S, TL, t, {'minh': 560, 'wukong': 830, 'bajie': X['bajie'], 'satang': 1230}, z0=1.35, z1=1.5, wide=(1.1, 1.2))
    if lid is None: S['zoom'] = 1.15; S['focus'] = (780, 650)
    if lid == 'l19': panel(S, 300, 40, 1320, 400, 'THÀNH VIÊN MỚI', ['Tên: Sa Ngộ Tĩnh', 'Vai trò: phòng thủ, cận chiến, hộ vệ', 'Độ tin cậy: CHƯA XÁC ĐỊNH'], R=38); S['zoom'] = 1.1; S['focus'] = (880, 650)
    if lid == 'l22': S['base']['bajie'] = dict(pose='tantrum')
    if lid in ('l8', 'l10'): S['base']['minh'] = dict(pose='shrug') if lid == 'l8' else dict(pose='tantrum')
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
