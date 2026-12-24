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

cfg = dict(dir=HERE, ep='ep06', sc='scene02', bg='foothill', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=330, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=560, R=125, kw=dict(staff=False)), bajie=dict(fn=bajie, x=790, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=1020, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=1380, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.6)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l8', 'l10', 'l11', 'l13', 'l15', 'l17', 'l19'])
    X.update(minh=330, wukong=560, bajie=790, satang=1020, bachlong=1380)
    built = ease(cl((t-SC['l28'][0])/1.2)) if 'l28' in SC else 0
    if t >= SC['l20'][0] and t < SC['l28'][0]: built = 0
    S['items'].append((lambda cr, x, y, s, b=built, t=t: mats(cr, x, y, s, b, t), 760, 925, 1.0))
    for w in ('minh', 'wukong', 'bajie', 'satang', 'bachlong'): S['base'][w] = dict(pose='stand')
    if lid in ('l1', 'l3', 'l5'): S['base']['wukong'] = dict(pose='shrug')
    if lid in ('l2', 'l4'): S['base']['minh'] = dict(pose='point')
    if lid in ('l7',): S['base']['bajie'] = dict(pose='tantrum')
    if lid in ('l20', 'l21', 'l22'): S['base']['wukong'] = dict(pose='tantrum' if lid == 'l20' else 'cross')
    if lid in ('l23', 'l24', 'l25', 'l26', 'l27'): S['base']['bachlong'] = dict(pose='stand', mouth='smirk')
    if lid in ('l28', 'l29'): S['base']['bajie'] = dict(pose='cheer')
    if lid in ('l8', 'l9', 'l10'): panel(S, 340, 40, 1240, 400, 'BẢN THIẾT KẾ', ['DRONE D001', 'KHUNG: TRE', '4 CÁNH QUẠT'], R=38); S['zoom'] = 1.05; S['focus'] = (960, 650)
    if lid in ('l11', 'l13', 'l15'): panel(S, 340, 40, 1240, 400, 'YÊU CẦU' if lid == 'l11' else 'GIỚI HẠN', (['TRE + MẠCH ĐỒNG', 'TINH THẠCH CẤP THẤP', 'DÂY DẪN TÍN HIỆU'] if lid == 'l11' else ['BAY 6-8 PHÚT', 'KHÔNG CHỐNG NHIỄU', 'KHÔNG CHỐNG NƯỚC']), R=38, warn=(lid != 'l11')); S['zoom'] = 1.05; S['focus'] = (960, 650)
    cam(S, TL, t, {'minh': 330, 'wukong': 560, 'bajie': 790, 'satang': 1020, 'bachlong': 1300}, z0=1.2, z1=1.35, wide=(1.0, 1.1))
    if lid is None: S['zoom'] = 1.05; S['focus'] = (860, 650)
    if lid in ('l16', 'l17', 'l18'): S['base']['minh'] = dict(pose='hips', eyes='angry', mouth='vA')
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
