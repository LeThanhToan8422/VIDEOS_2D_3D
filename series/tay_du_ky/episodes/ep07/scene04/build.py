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

cfg = dict(dir=HERE, ep='ep07', sc='scene04', bg='forest_deep', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=700, R=125, kw=dict(staff=True)), bachcot=dict(fn=bachcot, x=1250, R=125, kw=dict(cup=False)), sys=dict(fn=system_orb, x=980, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l11'])
    X.update(minh=700, bachcot=1250)
    for w in ('minh', 'bachcot'): S['base'][w] = dict(pose='stand')
    S['items'].append((lambda cr, x, y, s: stick(cr, x, y, s), 880, 640, 1.0)) if False else None
    if t < SC['l2'][0]-.2: S['items'].append((lambda cr, x, y, s, k=cl((t-.2)/1.8): smoke(cr, 980, 700, 1.4, k), 0, 0, 1))
    if t < 1.2: S['screen'].append(lambda cr, a=1-cl(t/1.2): (cr.set_source_rgba(1, 1, 1, .8*a), cr.rectangle(0, 0, W, HH), cr.fill()))
    if lid in ('l1',): S['base']['minh'] = dict(pose='stand', eyes='dots', mouth='smirk', sweat=1)
    if lid in ('l3', 'l7'): S['base']['minh'] = dict(pose='hips', eyes='smug', mouth='smirk')
    if lid in ('l5', 'l14', 'l16'): S['base']['minh'] = dict(pose='shrug' if lid == 'l5' else 'tantrum', eyes='open', mouth='vO' if lid == 'l14' else 'smile', sweat=1)
    if lid in ('l9',): S['base']['minh'] = dict(pose='stand', eyes='shock', mouth='vO', sweat=1)
    if lid in ('l12',): S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO', sweat=1)
    if lid in ('l2', 'l6', 'l8', 'l10', 'l15'): S['base']['bachcot'] = dict(pose='cross' if lid != 'l10' else 'stand', eyes='open', mouth='smirk', brow=(.1, .5))
    if lid in ('l17',): S['base']['bachcot'] = dict(pose='stand', eyes='happy', mouth='smile')
    # bachcot steps forward a little as she grows closer
    if t >= SC['l6'][0]: X['bachcot'] = lerp(1250, 1050, ease(cl((t-SC['l6'][0])/2.0)))
    if lid in ('l11',): panel(S, 340, 40, 1240, 400, 'CẢNH BÁO CẤP CAO', ['NHẬN THỨC DỊ THƯỜNG KHÔNG GIAN', 'DANH TÍNH NGƯỜI DÙNG BỊ LỘ'], R=38, warn=True); glitch(S, t, .6); S['zoom'] = 1.05; S['focus'] = (900, 650)
    wx = {'minh': 700, 'bachcot': X['bachcot']}
    cam(S, TL, t, wx, z0=1.15, z1=1.3, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.05; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
