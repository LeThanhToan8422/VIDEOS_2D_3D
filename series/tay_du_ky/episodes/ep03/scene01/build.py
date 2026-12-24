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

cfg = dict(dir=HERE, ep='ep03', sc='scene01', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=380, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=700, R=125, kw=dict(staff=False)), sys=dict(fn=system_orb, x=1050, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l18', 'l19', 'l21', 'l23', 'l25'])
    k = cl(t/SC['l10'][1]); mx = lerp(300, 830, k); wx = mx+300; X.update(minh=mx, wukong=wx)
    if k < 1: S['base']['minh'] = dict(pose=walk(t, 6), sweat=1); S['base']['wukong'] = dict(pose=walk(t, 6))
    if t < SC['l17'][1]: S['items'].append((bun, wx+92, 735, 1.0))
    cam(S, TL, t, {'minh': mx, 'wukong': wx})
    if lid is None: S['zoom'] = 1.2; S['focus'] = (mx+150, 660)
    if lid in ('l11', 'l12', 'l13'): S['zoom'] = 1.65
    if lid == 'l18': panel(S, 300, 60, 1320, 480, 'TÌNH TRẠNG ĐỘI HÌNH', ['Thành viên: 02', 'Ngân sách: 0', 'Lương thực: 0', 'Nước uống: 0', 'Tinh thần: ĐANG SUY GIẢM'], R=40, warn=True, k=ease(cl((t-SC['l18'][0])/.4))); S['zoom'] = 1.2; S['focus'] = (mx+150, 650)
    if lid == 'l23':
        panel(S, 220, 60, 900, 560, 'MỤC TIÊU PHÙ HỢP', ['Trư Bát Giới', 'Tiêu thụ: RẤT CAO', 'Sức mạnh: TỐT'], R=38); S['zoom'] = 1.2; S['focus'] = (mx+150, 650)
        def holo(cr):
            bajie(cr, 1450, 600, 100, dict(eyes='closed', mouth='smile'), rake=False, pouch=False)
        S['screen'].append(holo)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
