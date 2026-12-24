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

cfg = dict(dir=HERE, ep='ep11', sc='scene08', bg='mine_pit', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=220, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=400, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=580, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=760, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=940, R=125, kw=dict(staff=True)), honghai=dict(fn=honghai, x=1160, R=100), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  beats_after={'l17': [('cut1', .8)], 'l18': [('black', 1.0), ('title', 3.8)]}, head=[('open', 1.0)], tail=[('end', .6)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l5'])
    c1 = SC['cut1']
    def black(a): S['screen'].append(lambda cr, a=a: (cr.set_source_rgba(0, 0, 0, a), cr.rectangle(0, 0, W, HH), cr.fill()))
    for w in ('minh', 'wukong', 'bajie', 'satang', 'bachlong', 'honghai'): S['base'][w] = dict(pose='stand')
    S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(1, .3, .1, .08*(.6+.4*math.sin(t*3))), cr.rectangle(0, 0, W, HH), cr.fill()))
    if t >= c1[0]:
        S['bg'] = 'ancient_cave'; only(S, ('none',))
        if t < c1[1]+.4: black(1.0)
        S['zoom'] = 1.0; S['focus'] = (960, 650)
        S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(1, .25, .1, .12+.06*math.sin(t*6)), cr.rectangle(0, 0, W, HH), cr.fill()))
        S['screen'].append(lambda cr: silhouette(cr, 960, 880, 700, .8))
    else:
        X.update(satang=220, bachlong=400, bajie=580, wukong=760, minh=940, honghai=1160)
        if lid in ('l1', 'l2', 'l3', 'l4', 'l5', 'l6'): S['shake'] = 3
        if lid == 'l2': S['base']['honghai'] = dict(pose='fall', eyes='shock', mouth='vO')
        if lid == 'l3': S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO')
        if lid in ('l4', 'l6'): S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO')
        if lid == 'l7': S['base']['honghai'] = dict(pose='stand', eyes='shock', mouth='vO')
        if lid == 'l8': S['base']['minh'] = dict(pose='point', eyes='open', mouth='smile')
        if lid in ('l9', 'l11', 'l13', 'l16'): S['base']['honghai'] = dict(pose='hips', eyes='angry', mouth='vA' if lid != 'l9' else 'frown')
        if lid == 'l10': S['base']['minh'] = dict(pose='stand', eyes='smug', mouth='smile')
        if lid in ('l12', 'l14'): S['base']['wukong'] = dict(pose='cross' if lid == 'l12' else 'hips', eyes='smug' if lid == 'l12' else 'angry', mouth='smirk' if lid == 'l12' else 'vA')
        if lid in ('l15', 'l17'): S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
        if lid == 'l5': panel(S, 340, 40, 1240, 400, 'ĐƯỜNG DẪN NĂNG LƯỢNG', ['BA ĐIỂM Ở MẶT NGOÀI CỬA', 'RỦI RO PHẢN CHẤN: RẤT CAO'], R=38, warn=True)
        cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.1, wide=(1.0, 1.05))
        if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if 'black' in SC and t >= SC['black'][0]: black(1.0); S['show'] = set()
    if 'title' in SC and t >= SC['title'][0]:
        aa = ease(cl((t-SC['title'][0])/.8))
        caption(S, 'TẬP 12', y=480, size=84, a=aa); caption(S, 'NGƯU MA VƯƠNG ĐÒI NỢ', y=590, size=58, a=aa); caption(S, 'HẾT TẬP 11', y=900, size=36, a=aa, col=(.9, .9, .9))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
