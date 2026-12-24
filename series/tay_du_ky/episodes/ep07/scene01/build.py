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

cfg = dict(dir=HERE, ep='ep07', sc='scene01', bg='forest', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=200, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=430, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=700, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=960, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=1300, R=105, kw=dict(flip=True, saddle=False)), granny=dict(fn=villager, x=2300, R=112, kw=dict(shirt='#6A5A9A', granny=True, hat=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l12', 'l14', 'l19'])
    X.update(satang=200, bajie=430, wukong=700, minh=960, bachlong=1300)
    l15 = SC['l15'][0]
    for w in ('satang', 'bajie', 'wukong', 'minh', 'bachlong', 'granny'): S['base'][w] = dict(pose='stand')
    S['base']['wukong'] = dict(pose='cross'); S['base']['minh'] = dict(pose='kneel')
    S['items'].append((lambda cr, x, y, s, t=t: drone_item(cr, x, y, s, 0.0, 1, .1), 1150, 900, .9))
    if lid in ('l1', 'l3', 'l10'): S['base']['wukong'] = dict(pose='shrug' if lid != 'l3' else 'hips', eyes='smug', mouth='smirk')
    if lid in ('l2', 'l5', 'l13'): S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid in ('l4', 'l6'): S['base']['bajie'] = dict(pose='shrug', eyes='smug', mouth='smirk')
    if lid in ('l8',): S['base']['bachlong'] = dict(pose='stand', mouth='smirk')
    if lid in ('l9', 'l11'): S['base']['minh'] = dict(pose='kneel', eyes='dots', mouth='frown')
    if lid == 'l19': S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.9, .1, .1, .2*(.5+.5*math.sin(t*14))), cr.rectangle(0, 0, W, HH), cr.fill())); glitch(S, t, .5)
    if t < l15-1.2: S['show'].discard('granny')
    else:
        k = ease(cl((t-l15+1.2)/1.6)); X['granny'] = lerp(2300, 1640, k)
        if k < 1: S['base']['granny'] = dict(pose=walk(t, 3))
        else: S['base']['granny'] = dict(pose='stand')
    if lid in ('l15', 'l17', 'l21'): S['base']['granny'] = dict(pose='stand', eyes='open', mouth='frown', brow=(.2, -.5))
    if lid in ('l18',): S['base']['wukong'] = dict(pose='cross', eyes='angry', mouth='flat')
    if lid in ('l20', 'l22', 'l24'): S['base']['minh'] = dict(pose='stand', eyes='shock', mouth='smirk') if lid != '24' else S['base']['minh']
    if lid in ('l22', 'l23', 'l24', 'l25', 'l26'): S['base']['minh'] = dict(pose='stand', eyes='smug' if lid == 'l22' else 'open', mouth='smile')
    if lid == 'l26': S['base']['minh'] = dict(pose='hips', eyes='dots', mouth='frown')
    wx = {'satang': 200, 'bajie': 430, 'wukong': 700, 'minh': 960, 'bachlong': 1300, 'granny': X.get('granny', 1640)}
    cam(S, TL, t, wx, z0=1.1, z1=1.25, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if lid in ('l15', 'l16', 'l17', 'l18', 'l19', 'l20', 'l21', 'l22', 'l23', 'l24', 'l25', 'l26'): S['focus'] = (S['focus'][0]*.5+1100*.5, 660)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
