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

cfg = dict(dir=HERE, ep='ep08', sc='scene08', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(bachlong=dict(fn=horse, x=330, R=105, kw=dict(flip=False, saddle=False)), satang=dict(fn=satang, x=620, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=850, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=1070, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=1290, R=125, kw=dict(staff=True)), r001=dict(fn=robot, x=1500, R=118), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  beats_after={'l24': [('cut1', .8)], 'l26': [('black', 1.0), ('title', 3.8)]}, head=[('open', 1.0)], tail=[('end', .6)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l16'])
    c1 = SC['cut1']
    for w in ('minh', 'wukong', 'bajie', 'satang', 'bachlong', 'r001'): S['base'][w] = dict(pose='stand')
    def black(a): S['screen'].append(lambda cr, a=a: (cr.set_source_rgba(0, 0, 0, a), cr.rectangle(0, 0, W, HH), cr.fill()))
    S['ckw'] = {'r001': dict(core='blue')}
    if lid in ('l25', 'l26') or t >= c1[0]:
        S['bg'] = 'ancient_cave'; only(S, ('mys',))
        if t < c1[1]+.4 and t >= c1[0]: black(1.0)
        S['zoom'] = 1.0; S['focus'] = (960, 650)
        if lid in ('l25', 'l26'): S['screen'].append(lambda cr, t=t: (cr.save(), cr.translate(960, 420), cr.scale(1, 1), [(cr.arc(0, 0, (70+10*math.sin(t*5))*m, 0, 6.3), cr.set_source_rgba(.7, .5, 1, a_), cr.fill()) for m, a_ in ((2.6, .1), (1.9, .15), (1.3, .25), (.8, .6), (.4, .95))], cr.restore())); S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.5, .3, 1, .12+.08*math.sin(t*5)), cr.rectangle(0, 0, W, HH), cr.fill()))
    else:
        X.update(bachlong=330, satang=620, bajie=850, wukong=1070, minh=1290, r001=1500)
        S['base']['r001'] = dict(pose='stand', eyes='open')
        if lid in ('l3', 'l10'): S['base']['minh'] = dict(pose='point', eyes='smug', mouth='smirk')
        if lid in ('l5', 'l12', 'l14', 'l20', 'l22'): S['base']['bajie'] = dict(pose='cheer' if lid in ('l5', 'l20', 'l22') else 'tantrum', eyes='happy' if lid in ('l5', 'l20', 'l22') else 'open', mouth='grin' if lid in ('l5', 'l20', 'l22') else 'vO')
        if lid in ('l6', 'l8', 'l23'): S['base']['wukong'] = dict(pose='cross' if lid == 'l6' else 'tantrum', eyes='smug' if lid == 'l6' else 'angry', mouth='smirk' if lid == 'l6' else 'vA')
        if lid in ('l13', 'l21', 'l24'): S['base']['minh'] = dict(pose='stand', eyes='dots', mouth='flat')
        if lid in ('l17', 'l19'): S['base']['minh'] = dict(pose='stand', eyes='open', mouth='smirk')
        if lid == 'l18': S['base']['wukong'] = dict(pose='shrug', eyes='dots', mouth='frown')
        if lid in ('l15', 'l16'): S['base']['r001'] = dict(pose='stand', eyes='angry', mouth='flat'); glitch(S, t, .3)
        if lid == 'l11': S['base']['bajie'] = dict(pose='stand', eyes='shock', mouth='vO')
        cam(S, TL, t, {w: X[w] for w in X}, z0=1.05, z1=1.18, wide=(1.0, 1.05))
        if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if 'black' in SC and t >= SC['black'][0]: black(1.0); S['show'] = set()
    if 'title' in SC and t >= SC['title'][0]:
        aa = ease(cl((t-SC['title'][0])/.8))
        caption(S, 'TẬP 09', y=480, size=84, a=aa); caption(S, 'TRƯ TỔNG MỞ CÔNG TY', y=590, size=58, a=aa); caption(S, 'HẾT TẬP 08', y=900, size=36, a=aa, col=(.9, .9, .9))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
