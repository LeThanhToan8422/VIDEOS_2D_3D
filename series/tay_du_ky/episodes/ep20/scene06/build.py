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

cfg = dict(dir=HERE, ep='ep20', sc='scene06', bg='white_void', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(bajie=dict(fn=bajie, x=200, R=125, kw=dict(rake=True)), honghai=dict(fn=honghai, x=360, R=100), wukong=dict(fn=wukong, x=520, R=125, kw=dict(staff=False)), satang=dict(fn=satang, x=690, R=125, kw=dict(staff=True)), trankha=dict(fn=trankha, x=870, R=122), minh=dict(fn=tang, x=1050, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=1300, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l2', 'l3', 'l5', 'l7', 'l9', 'l13', 'l16'])
    X.update(bajie=200, honghai=360, wukong=520, satang=690, trankha=870, minh=1050, bachlong=1300)
    for w in list(X): S['base'][w] = dict(pose='stand')
    if lid == 'l1': S['base']['minh'] = dict(pose='point', eyes='shock', mouth='vO')
    if lid == 'l4': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l6': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l8': S['base']['minh'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l10': S['base']['wukong'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l11': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l12': S['base']['bajie'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l14': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l15': S['base']['honghai'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l17': S['base']['honghai'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l18': S['base']['wukong'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l19': S['base']['minh'] = dict(pose='shrug', eyes='sad', mouth='frown')
    if lid == 'l20': S['base']['wukong'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l21': S['base']['minh'] = dict(pose='stand', eyes='sad', mouth='frown')
    if lid == 'l22': S['base']['wukong'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l23': S['base']['minh'] = dict(pose='stand', eyes='sad', mouth='smile')
    if lid in ('l2', 'l3', 'l5', 'l7', 'l9', 'l13', 'l16'): glitch(S, t, .2)
    if lid in ('l7',): S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(1, .2, .2, .12+.05*math.sin(t*10)), cr.rectangle(0, 0, W, HH), cr.fill()))
    if lid == 'l2': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['DỮ LIỆU KỊCH BẢN GỐC'], R=38, warn=True)
    if lid == 'l3': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['ĐƯỜNG TĂNG: ĐỆ TỬ', 'NGỘ KHÔNG: NGƯỜI BẢO HỘ', 'BÁT GIỚI - SA TĂNG: ĐỒNG HÀNH', 'BẠCH LONG MÃ: VẬT CƯỠI'], R=38, warn=True)
    if lid == 'l7': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['SCRIPT DEVIATION DETECTED', 'NGỘ KHÔNG: ĐỐI TÁC HỢP ĐỒNG', 'BÁT GIỚI: CHỦ DOANH NGHIỆP', 'HỒNG HÀI NHI: LIÊN MINH MỚI', 'TRẦN KHA: ĐỐI TƯỢNG PHỤ'], R=38, warn=True)
    if lid == 'l9': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['BIẾN SỐ NGOÀI DỰ KIẾN'], R=38, warn=True)
    if lid == 'l13': panel(S, 340, 40, 1240, 400, 'WESTWARD', ['KHÔNG CÓ DỮ LIỆU VỀ CÔNG TY'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
