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

cfg = dict(dir=HERE, ep='ep04', sc='scene04', bg='riverbank', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=420, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=680, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=890, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=1280, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l1', 'l18', 'l20'])
    cam(S, TL, t, {'minh': 420, 'wukong': 680, 'bajie': 890, 'satang': 1280}, z0=1.35, z1=1.5, wide=(1.1, 1.2))
    if lid is None: S['zoom'] = 1.15; S['focus'] = (860, 650)
    if lid == 'l1': panel(S, 360, 40, 1200, 400, 'HỒ SƠ ĐỊNH DANH', ['Tên: SA NGỘ TĨNH', 'Cấp bậc: [BỊ XÓA]', 'Đơn vị: [BỊ PHONG TỎA]'], R=40, warn=True); S['zoom'] = 1.1; S['focus'] = (900, 640)
    if lid == 'l18': panel(S, 360, 40, 1200, 340, 'DỮ LIỆU BỊ KHÓA', ['Cấp độ truy cập: TỐI CAO', 'Trạng thái: TỪ CHỐI'], R=40, warn=True); S['zoom'] = 1.1; S['focus'] = (900, 640)
    if lid in ('l3', 'l13', 'l15', 'l17'): S['base']['satang'] = dict(pose='stand', eyes='closed') if lid == 'l3' else dict(pose='stand')
    if lid in ('l4', 'l6', 'l8', 'l9'): S['base']['wukong'] = dict(pose='stand')
    if lid == 'l21': S['base']['minh'] = dict(pose='tantrum')
    if lid in ('l12',): S['base']['bajie'] = dict(pose='shrug')
    if lid == 'l19': S['base']['minh'] = dict(pose='point')
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
