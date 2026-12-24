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

cfg = dict(dir=HERE, ep='ep10', sc='scene01', bg='market', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=260, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=520, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=800, R=125, kw=dict(rake=True), pose='sit'), minh=dict(fn=tang, x=1080, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1300, R=118), bachlong=dict(fn=horse, x=1520, R=105, kw=dict(flip=True, saddle=False)), impscout=dict(fn=imp, x=2100, R=100, kw=dict(club=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l6', 'l9'])
    X.update(satang=260, wukong=520, bajie=800, minh=1080, r001=1300, bachlong=1520, impscout=1700)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['bajie'] = dict(pose='sit'); S['base']['wukong'] = dict(pose='cross')
    l1 = SC['l1'][0]
    if t < l1-.8: S['show'].discard('impscout')
    else: X['impscout'] = lerp(2100, 1700, ease(cl((t-l1+.8)/1.0)))
    if t < 4.5: panel(S, 340, 40, 1240, 400, 'TRƯ THỊ CÔNG NGHE', ['KHAI TRƯƠNG ƯU ĐÃI 20%'], R=40)
    if lid == 'l6': panel(S, 340, 40, 1240, 400, 'GIẤY TRIỆU TẬP 404-TĐ', ['THIÊN ĐÌNH - BỘ GIÁM SÁT TRẬT TỰ TAM GIỚI', 'THỜI HẠN CÓ MẶT: 3 NGÀY'], R=36, warn=True)
    if lid == 'l7': panel(S, 340, 40, 1240, 400, 'LÝ DO TRIỆU TẬP', ['TỰ Ý GIẢI PHÓNG NGỘ KHÔNG', 'TẬP HỢP ĐỐI TƯỢNG BẤT THƯỜNG', 'DÙNG CÔNG NGHỆ CHƯA ĐĂNG KÝ'], R=36, warn=True)
    if lid == 'l1': S['base']['impscout'] = dict(pose='cheer', eyes='open', mouth='smile')
    if lid == 'l2': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l3': S['base']['bajie'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid == 'l4': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l5': S['base']['bachlong'] = dict(pose='stand', eyes='smug', mouth='smirk')
    if lid == 'l7': S['base']['minh'] = dict(pose='shock', eyes='shock', mouth='vO')
    if lid == 'l8': S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l10': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l11': S['base']['bajie'] = dict(pose='pray', eyes='open', mouth='vO')
    if lid == 'l12': S['base']['minh'] = dict(pose='cross', eyes='smug', mouth='flat')
    if lid == 'l13': S['base']['bajie'] = dict(pose='pray', eyes='dots', mouth='frown')
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
