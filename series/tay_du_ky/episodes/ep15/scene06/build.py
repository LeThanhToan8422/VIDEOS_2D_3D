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

cfg = dict(dir=HERE, ep='ep15', sc='scene06', bg='ancient_cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=400, R=125, kw=dict(staff=True)), honghai=dict(fn=honghai, x=600, R=100), r001=dict(fn=robot, x=210, R=118), hacphong=dict(fn=hacphong, x=1620, R=125), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l6', 'l13'])
    X.update(minh=400, honghai=600, r001=210, hacphong=1620)
    for w in list(X): S['base'][w] = dict(pose='stand')
    S['screen'].append(lambda cr: (cr.set_source_rgba(.05, .08, .2, .08), cr.rectangle(0, 0, W, HH), cr.fill()))
    S['items'].append((lambda cr, xx, yy, ss, t=t: bigmachine(cr, xx, yy, ss, t, 1.0, 0, True, (.2, 1, .7)), 1100, 880, .95))
    if t >= SC['l9'][0]: S['shake'] = 4; S.setdefault('ckw', {})['honghai'] = dict(fire=.9, tm=t); S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(1, .3, .1, .08+.05*math.sin(t*9)), cr.rectangle(0, 0, W, HH), cr.fill()))
    if SC['l15'][0] <= t < SC['l16'][1]+1.5:
        for k, px in enumerate((850, 1350, 1100)): S['items'].append((lambda cr, x, y, s, t=t, k=k: (cr.set_source_rgba(1, .9, .2, .6+.4*math.sin(t*10+k)), cr.arc(x, y, 18, 0, 6.3), cr.fill()), px, (380, 380, 520)[k], 1.0))
    if lid == 'l1': S['base']['hacphong'] = dict(pose='point', eyes='smug', mouth='grin')
    if lid == 'l2': S['base']['minh'] = dict(pose='cross', eyes='smug', mouth='smirk')
    if lid == 'l3': S['base']['hacphong'] = dict(pose='hips', eyes='open', mouth='flat')
    if lid == 'l4': S['base']['minh'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l5': S['base']['hacphong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l7': S['base']['minh'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid == 'l8': S['base']['hacphong'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l10': S['base']['honghai'] = dict(pose='tantrum', eyes='shock', mouth='vO')
    if lid == 'l11': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
    if lid == 'l12': S['base']['honghai'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid == 'l14': S['base']['minh'] = dict(pose='point', eyes='open', mouth='vO')
    if lid == 'l15': S['base']['r001'] = dict(pose='point', eyes='open', mouth='flat')
    if lid == 'l16': S['base']['minh'] = dict(pose='cheer', eyes='smug', mouth='grin')
    if lid == 'l17': S['base']['hacphong'] = dict(pose='cheer', eyes='smug', mouth='grin')
    if lid == 'l18': S['base']['minh'] = dict(pose='point', eyes='angry', mouth='vA')
    if lid in ('l6', 'l9', 'l13'): panel(S, 340, 40, 1240, 400, 'CẢNH BÁO', ['QUYỀN ĐIỀU KHIỂN: TẠM THỜI'] if lid == 'l6' else ['QUÁ TẢI - ỔN ĐỊNH KHẨN CẤP'] if lid == 'l9' else ['BA ĐIỂM DẪN NĂNG LƯỢNG', 'TRỤ TRÁI - TRỤ SAU - DƯỚI LÕI'], R=38, warn=True)
    cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.0, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
