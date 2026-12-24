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
import fightfx; sys.path.insert(0, str(HERE.parents[1])); import fights

def cl(x, a=0, b=1): return max(a, min(b, x))
def run_pose(t, r=9): return 'run_a' if int(t*r) % 2 == 0 else 'run_b'
def only(S, names): S['show'] = set(n for n in S['show'] if n in names)
def FALL(**k): return dict(pose='fall', eyes='x', mouth='vO', **k)

cfg = dict(dir=HERE, ep='ep06', sc='scene06', bg='heifeng', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(wukong=dict(fn=wukong, x=560, R=125, kw=dict(staff=False)), hacnha=dict(fn=hacnha, x=1260, R=120), impscout=dict(fn=imp, x=1560, R=108, kw=dict(club=False)), impb=dict(fn=imp, x=1740, R=108, kw=dict(club=False)), minh=dict(fn=tang, x=430, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=700, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=930, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=1350, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  beats_after={'l16': [('cut', .7)]}, head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    cut = SC['cut']; l15 = SC['l15'][0]
    for w in ('wukong', 'hacnha', 'impscout', 'impb', 'minh', 'bajie', 'satang', 'bachlong'): S['base'][w] = dict(pose='stand')
    if t < cut[0]:
        only(S, ('wukong', 'hacnha', 'impscout', 'impb'))
        X.update(wukong=560, hacnha=1260, impscout=1560, impb=1760)
        for w, y0 in (('wukong', -150), ('hacnha', -150), ('impscout', -130), ('impb', -140)): D[w] = y0+math.sin(t*2+y0)*14
        S['base']['wukong'] = dict(pose='stand', staff=True) if False else dict(pose='stand')
        # drone: zigzags, hit, then caught
        if t < SC['l3'][0]: S['items'].append((lambda cr, x, y, s, t=t: drone_item(cr, x, y, s, t, .3, math.sin(t*7)*.4), 880+math.sin(t*2.2)*160, 330+math.sin(t*3)*50, .55))
        elif t < l15: S['items'].append((lambda cr, x, y, s, t=t: drone_item(cr, x, y, s, t, 1, math.sin(t*9)*.6), 800+math.sin(t*2.6)*260, 260+math.sin(t*1.7)*90, .55))
        S['items'].append((lambda cr, x, y, s: cloud_ride(cr, x, y, s), X['wukong'], 880+D['wukong']+25, 1.1))
        S['items'].append((lambda cr, x, y, s: cloud_ride(cr, x, y, s, (.35, .3, .4)), X['hacnha'], 880+D['hacnha']+25, 1.1))
        S['items'].append((lambda cr, x, y, s: cloud_ride(cr, x, y, s, (.5, .45, .55)), X['impscout'], 880+D['impscout']+20, .8))
        S['items'].append((lambda cr, x, y, s: cloud_ride(cr, x, y, s, (.5, .45, .55)), X['impb'], 880+D['impb']+20, .8))
        if lid in ('l1', 'l2'): S['base']['wukong'] = dict(pose='point', eyes='angry', mouth='vA')
        if lid in ('l2',): S['base']['wukong'] = dict(pose='hips', eyes='smug', mouth='smirk')
        if lid in ('l3', 'l5', 'l9', 'l11'): S['base']['hacnha'] = dict(pose='point', eyes='angry', mouth='vA')
        if lid in ('l7',): S['base']['hacnha'] = dict(pose='stand', eyes='shock', mouth='vO')
        if lid in ('l4', 'l6', 'l8', 'l10', 'l12'): S['base']['wukong'] = dict(pose='shrug' if lid in ('l4', 'l12') else 'cross', eyes='smug' if lid != 'l12' else 'dots', mouth='smirk' if lid != 'l12' else 'frown')
        if lid in ('l13', 'l14'):
            S['base']['impscout'] = dict(pose='fall'); S['base']['impb'] = dict(pose='headhold', eyes='shock', mouth='vO')
            D['impscout'] = -130+cl((t-SC[lid][0])/1.0)*260
        if lid == 'l12': S['shake'] = 2
        if t >= l15: S['items'].append((lambda cr, x, y, s, t=t: drone_item(cr, x, y, s, t, 1, .5), X['wukong']+110, 560, .4)); S['base']['wukong'] = dict(pose='cheer', mouth='grin')
        if lid in ('l16',): S['base']['wukong'] = dict(pose='shrug', eyes='dots', mouth='frown')
        cam(S, TL, t, {'wukong': 560, 'hacnha': 1260, 'impscout': 1560, 'impb': 1760}, z0=1.0, z1=1.1, wide=(1.0, 1.0), fy=560)
        if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 540)
    else:
        S['bg'] = 'foothill'
        only(S, ('minh', 'bajie', 'satang', 'bachlong', 'sys'))
        X.update(minh=620, bajie=900, satang=1140, bachlong=1480)
        for w in ('minh', 'bajie', 'satang', 'bachlong'): S['base'][w] = dict(pose='stand')
        S['base']['minh'] = dict(pose='stand')
        if t < cut[1]: S['screen'].append(lambda cr, a=1-cl((t-cut[0])/(cut[1]-cut[0])): (cr.set_source_rgba(0, 0, 0, a), cr.rectangle(0, 0, W, HH), cr.fill()))
        if lid in ('l17', 'l19', 'l21'): S['base']['minh'] = dict(pose='tantrum' if lid != 'l19' else 'headhold')
        if lid == 'l18': S['base']['bajie'] = dict(pose='pray', eyes='closed', mouth='smile')
        if lid in ('l20',): S['base']['bachlong'] = dict(pose='stand', mouth='smirk')
        cam(S, TL, t, {'minh': 620, 'bajie': 900, 'satang': 1140, 'bachlong': 1400}, z0=1.15, z1=1.3, wide=(1.0, 1.1))
        if lid is None: S['zoom'] = 1.05; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
    fightfx.hook(S, t, TL, fights.ep06_s6)
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
