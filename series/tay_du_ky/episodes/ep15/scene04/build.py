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

cfg = dict(dir=HERE, ep='ep15', sc='scene04', bg='ox_hall', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=180, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=330, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=480, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=630, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=780, R=125, kw=dict(staff=True)), honghai=dict(fn=honghai, x=930, R=100), r001=dict(fn=robot, x=1080, R=118), nguu=dict(fn=nguu, x=1380, R=125), impb=dict(fn=imp, x=1620, R=108, kw=dict(club=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l5', 'l22', 'l24'])
    X.update(satang=180, bachlong=330, bajie=480, wukong=630, minh=780, honghai=930, r001=1080, nguu=1380, impb=1620)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['base']['nguu'] = dict(pose='stand')
    if t > SC['l2'][1]: S['show'].discard('impb')
    if t < SC['l1'][1]+1.0: S['shake'] = 3
    if lid == 'l1': S['base']['impb'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid == 'l2': S['base']['nguu'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid == 'l3': S['base']['r001'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l4': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l6': S['base']['nguu'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l7': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l8': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l9': S['base']['wukong'] = dict(pose='cheer', eyes='happy', mouth='grin')
    if lid == 'l10': S['base']['bachlong'] = dict(pose='stand', eyes='smug', mouth='smirk')
    if lid == 'l11': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l12': S['base']['satang'] = dict(pose='stand', eyes='open', mouth='flat')
    if lid == 'l13': S['base']['bajie'] = dict(pose='shrug', eyes='open', mouth='vO')
    if lid == 'l14': S['base']['minh'] = dict(pose='cross', eyes='open', mouth='flat')
    if lid == 'l15': S['base']['bajie'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l16': S['base']['minh'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l17': S['base']['honghai'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l18': S['base']['minh'] = dict(pose='cross', eyes='open', mouth='flat')
    if lid == 'l19': S['base']['honghai'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid == 'l20': S['base']['minh'] = dict(pose='pray', eyes='open', mouth='smile')
    if lid == 'l21': S['base']['honghai'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l23': S['base']['minh'] = dict(pose='shrug', eyes='open', mouth='flat')
    if lid == 'l25': S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid in ('l5', 'l22', 'l24'): panel(S, 340, 40, 1240, 400, 'PHÂN TÍCH', ['NGUỒN: SÂU DƯỚI LÒNG NÚI', 'LINH MẠCH CÓ THỂ MẤT ỔN ĐỊNH'] if lid == 'l5' else ['TỶ LỆ THÀNH CÔNG: 46%'] if lid == 'l22' else ['PHƯƠNG ÁN KHÁC: RỜI KHỎI NÚI'], R=38, warn=(lid != 'l24'))
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
