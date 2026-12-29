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

cfg = dict(dir=HERE, ep='ep09', sc='scene02', bg='market', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=230, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=1000, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=560, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=780, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=380, R=118), bachlong=dict(fn=horse, x=1500, R=105, kw=dict(flip=True, saddle=False)), impscout=dict(fn=imp, x=1700, R=100, kw=dict(club=False)), sys=dict(fn=system_orb, x=1760, R=125, orb=True, orb_dy=-560)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l10'])
    X.update(satang=230, bajie=1000, wukong=560, minh=780, r001=380, bachlong=1440, impscout=1700)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['wukong'] = dict(pose='cross')
    if t < SC['l14'][0]-.4: S['show'].discard('impscout')
    if lid in ('l4', 'l5'): panel(S, 460, 20, 1000, 207, 'KHAI TRƯƠNG', ['TRƯ THỊ CÔNG NGHỆ', 'PHÁP BẢO - THIẾT BỊ - GIẢI PHÁP TOÀN DIỆN'], R=38)
    if lid in ('l10',): panel(S, 460, 20, 1000, 246, 'SẢN PHẨM THỬ NGHIỆM', ['ĐÈN CẢNH BÁO NĂNG LƯỢNG', 'ĐỊNH VỊ VẬT THỂ GẦN', 'KHUẾCH ĐẠI TÍN HIỆU CƠ BẢN'], R=38)
    if lid in ('l13', 'l14', 'l15', 'l16', 'l17', 'l18', 'l19'): X['bajie'] = 1100
    if lid == 'l1': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l2': S['base']['minh'] = dict(pose='cross', eyes='smug', mouth='flat')
    if lid == 'l3': S['base']['bajie'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l4': S['base']['wukong'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l5': S['base']['bajie'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l6': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l7': S['base']['bajie'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l8': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l9': S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid == 'l11': S['base']['minh'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l12': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l13': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l14': S['base']['impscout'] = dict(pose='cheer', eyes='open', mouth='smile')
    if lid == 'l15': S['base']['bajie'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid == 'l16': S['base']['impscout'] = dict(pose='shrug', eyes='open', mouth='smile')
    if lid == 'l17': S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l18': S['base']['minh'] = dict(pose='hips', eyes='dots', mouth='frown')
    if lid == 'l19': S['base']['bajie'] = dict(pose='shrug', eyes='dots', mouth='flat')
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
