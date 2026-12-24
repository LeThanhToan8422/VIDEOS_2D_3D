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

cfg = dict(dir=HERE, ep='ep05', sc='scene07', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=380, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=620, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=1020, R=125, kw=dict(staff=False)), bachlong=dict(fn=horse, x=1430, R=105, kw=dict(flip=False, saddle=False)), minh=dict(fn=tang, x=1280, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l8', 'l9'])
    tint(S, (1, .55, .2, .16))
    dr = 14*t; X.update(satang=380+dr, bajie=620+dr, wukong=1020+dr, bachlong=1430+dr, minh=1262+dr)
    for w in ('satang', 'bajie', 'wukong', 'bachlong'): S['base'][w] = dict(pose=walk(t, 5))
    S['base']['minh'] = dict(pose='sit'); D['minh'] = -150
    if lid in ('l1', 'l2', 'l3', 'l4', 'l5', 'l6', 'l7', 'l8', 'l9', 'l10', 'l11', 'l12', 'l13', 'l14', 'l15', 'l16', 'l17', 'l18', 'l19', 'l20'):
        S['base']['bachlong'] = dict(pose=walk(t, 3))
    S['items'].append((book, 1262+dr+40, 600, .9))
    S['items'].append((sack_big, 620+dr-95, 880, .62))
    cam(S, TL, t, {'satang': 380+dr, 'bajie': 620+dr, 'wukong': 1020+dr, 'bachlong': 1430+dr, 'minh': 1262+dr}, z0=1.15, z1=1.25, wide=(1.0, 1.05))
    if lid is None: S['zoom'] = .98; S['focus'] = (900+dr, 640)
    if lid in ('l8',): panel(S, 280, 40, 1360, 520, 'CẬP NHẬT ĐỘI HÌNH', ['Đường Tăng: Chỉ huy', 'Tôn Ngộ Không: Tiên phong', 'Trư Bát Giới: Cận chiến, hậu cần', 'Sa Tăng: Phòng thủ', 'Bạch Long Mã: Vận chuyển, Long tộc'], R=34); S['zoom'] = 1.0; S['focus'] = (900+dr, 640)
    if lid == 'l19': S['base']['bajie'] = dict(pose='cheer')
    if lid in ('l20',): S['base']['minh'] = dict(pose='cheer')
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
