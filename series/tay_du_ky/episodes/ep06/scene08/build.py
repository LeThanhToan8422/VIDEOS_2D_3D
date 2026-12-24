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

cfg = dict(dir=HERE, ep='ep06', sc='scene08', bg='foothill', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=330, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=560, R=125, kw=dict(staff=False)), satang=dict(fn=satang, x=790, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=1020, R=125, kw=dict(rake=True)), bachlong=dict(fn=horse, x=1360, R=105, kw=dict(flip=True, saddle=False)), hacnha=dict(fn=hacnha, x=1700, R=120), impscout=dict(fn=imp, x=1900, R=108, kw=dict(club=False)), impb=dict(fn=imp, x=560, R=108, kw=dict(club=False)), bachcot=dict(fn=bachcot, x=980, R=125, kw=dict(cup=True)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  beats_after={'l8': [('cut1', .6)], 'l15': [('cut2', .6)], 'l28': [('cut3', .6)], 'l29': [('black', 1.0), ('title', 3.8)]}, head=[('open', 1.0)], tail=[('end', .6)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l17', 'l19', 'l26', 'l28'])
    c1 = SC['cut1']; c2 = SC['cut2']; c3 = SC['cut3']
    for w in ('minh', 'wukong', 'satang', 'bajie', 'bachlong', 'hacnha', 'impscout', 'impb', 'bachcot'): S['base'][w] = dict(pose='stand')
    def black(a): S['screen'].append(lambda cr, a=a: (cr.set_source_rgba(0, 0, 0, a), cr.rectangle(0, 0, W, HH), cr.fill()))
    if t < c1[0]:
        only(S, ('minh', 'wukong', 'satang', 'bajie', 'bachlong', 'hacnha', 'impscout'))
        X.update(minh=330, wukong=560, satang=790, bajie=1020, bachlong=1330, hacnha=1700, impscout=1900)
        if lid in ('l2', 'l8'): S['base']['minh'] = dict(pose='point' if lid == 'l2' else 'hips', eyes='smug' if lid == 'l2' else 'angry', mouth='smirk' if lid == 'l2' else 'vA')
        if lid in ('l4',): S['base']['minh'] = dict(pose='cross', eyes='smug', mouth='smirk')
        if lid in ('l5',): S['base']['bajie'] = dict(pose='shrug')
        if lid in ('l7',): S['base']['wukong'] = dict(pose='hips', eyes='smug', mouth='smirk')
        if lid in ('l1', 'l3', 'l6'): S['base']['hacnha'] = dict(pose='cross' if lid != 'l6' else 'point', eyes='angry' if lid != 'l3' else 'open', mouth='flat' if lid != 'l6' else 'vA')
        if t >= SC['l6'][1]: X['hacnha'] = lerp(1700, 2150, ease(cl((t-SC['l6'][1])/2.0))); X['impscout'] = lerp(1900, 2350, ease(cl((t-SC['l6'][1])/2.0)))
        if lid == 'l8': X['minh'] = 330; X['wukong'] = lerp(560, 360, ease(cl((t-SC['l8'][0])/.8))); S['base']['wukong'] = dict(pose=walk(t, 8), eyes='angry', mouth='vA')
        cam(S, TL, t, {'minh': 330, 'wukong': X['wukong'], 'satang': 790, 'bajie': 1020, 'hacnha': X['hacnha']}, z0=1.1, z1=1.22, wide=(.98, 1.05))
        if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    elif t < c1[1]: black(1.0); S['show'] = set()
    elif t < c2[0]:
        S['bg'] = 'bone_cave'; only(S, ('bachcot', 'impb', 'sys'))
        X.update(bachcot=1000, impb=560); S['base']['impb'] = dict(pose='kneel')
        if lid in ('l12', 'l14', 'l15'): S['base']['bachcot'] = dict(pose='stand', eyes='open', mouth='smile')
        if lid in ('l12',): S['base']['bachcot'] = dict(pose='shrug')
        if t < c1[1]+.4: black(1-cl((t-c1[1])/.4))
        if lid in ('l14', 'l15'):
            gl = ease(cl((t-SC['l14'][0])/.5))
            S['items'].append((lambda cr, x, y, s, t=t: drone_item(cr, x, y, s, t, 1, .3), 690, 330, .22*gl))
        cam(S, TL, t, {'bachcot': 1000, 'impb': 560}, z0=1.15, z1=1.3, wide=(1.0, 1.1), fy=640)
        if lid is None: S['zoom'] = 1.05; S['focus'] = (860, 650)
    elif t < c2[1]: black(1.0); S['show'] = set()
    elif t < c3[0]:
        S['bg'] = 'foothill'; only(S, ('minh', 'wukong', 'satang', 'bajie', 'bachlong', 'sys'))
        X.update(minh=660, wukong=380, satang=1060, bajie=1300, bachlong=1560)
        S['base']['minh'] = dict(pose='kneel')
        S['items'].append((lambda cr, x, y, s, t=t: mats(cr, x, y, s, 0.0, t), 840, 960, .8))
        if t < c2[1]+.4: black(1-cl((t-c2[1])/.4))
        if lid in ('l16', 'l20'): S['base']['minh'] = dict(pose='headhold', eyes='dots', mouth='frown') if lid == 'l16' else dict(pose='tantrum')
        if lid in ('l18', 'l25'): S['base']['minh'] = dict(pose='kneel', eyes='open', mouth='flat')
        if lid in ('l21', 'l22'): S['base']['wukong'] = dict(pose='cross', eyes='dots', mouth='frown') if lid == 'l21' else S['base']['wukong']
        if lid == 'l22': S['base']['bajie'] = dict(pose='cheer')
        if lid == 'l24': S['base']['bachlong'] = dict(pose='stand', mouth='smirk')
        if lid in ('l25', 'l26', 'l27'): S['base']['minh'] = dict(pose='stand', eyes='smug' if lid == 'l25' else 'shock', mouth='smirk' if lid == 'l25' else 'vO')
        if lid in ('l25',): S['base']['minh'] = dict(pose='point', eyes='open', mouth='smile')
        if lid in ('l27', 'l28'): S['base']['minh'] = dict(pose='stand', eyes='shock', mouth='vO', sweat=1)
        cam(S, TL, t, {'minh': 660, 'wukong': 380, 'satang': 1060, 'bajie': 1300, 'bachlong': 1500}, z0=1.1, z1=1.25, wide=(.98, 1.05))
        if lid is None: S['zoom'] = 1.05; S['focus'] = (960, 650)
    elif t < c3[1]: black(1.0); S['show'] = set()
    else:
        S['bg'] = 'bone_cave'; only(S, ('bachcot',)); X['bachcot'] = 960
        S['base']['bachcot'] = dict(pose='stand', eyes='open', mouth='smirk', brow=(.1, .5))
        S['zoom'] = lerp(1.35, 1.7, ease(cl((t-c3[1])/4.0))); S['focus'] = (960, 520)
        if t < c3[1]+.4: black(1-cl((t-c3[1])/.4))
    if 'black' in SC and t >= SC['black'][0]: black(1.0); S['show'] = set()
    if 'title' in SC and t >= SC['title'][0]:
        aa = ease(cl((t-SC['title'][0])/.8))
        caption(S, 'TẬP 07', y=480, size=84, a=aa); caption(S, 'BẠCH CỐT TINH VÀ CÚ LỪA THẾ KỶ', y=590, size=58, a=aa); caption(S, 'HẾT TẬP 06', y=900, size=36, a=aa, col=(.9, .9, .9))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
