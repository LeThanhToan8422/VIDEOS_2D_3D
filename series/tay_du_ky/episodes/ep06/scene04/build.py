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

cfg = dict(dir=HERE, ep='ep06', sc='scene04', bg='heifeng', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(impscout=dict(fn=imp, x=430, R=108, kw=dict(club=False)), impb=dict(fn=imp, x=760, R=108, kw=dict(club=False)), hacnha=dict(fn=hacnha, x=1420, R=120), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    X.update(impscout=430, impb=760, hacnha=1420)
    l7 = SC['l7']; l8 = SC['l8'][0]; l12 = SC['l12'][0]
    for w in ('impscout', 'impb', 'hacnha'): S['base'][w] = dict(pose='stand')
    S['base']['impscout'] = dict(pose='stand'); S['base']['impb'] = dict(pose='stand')
    # drone hovers above the tower during the chase of the story
    if t < l8: S['items'].append((lambda cr, x, y, s, t=t: drone_item(cr, x, y, s, t, 0, math.sin(t*2)*.08), 560+math.sin(t*.7)*140, 280+math.sin(t*1.6)*22, .55))
    else: S['items'].append((lambda cr, x, y, s, t=t: drone_item(cr, x, y, s, t, 0, math.sin(t*2)*.08), 1020+math.sin(t*.7)*60, 250, .5))
    if t < SC['l5'][0]: S['items'].append((chess, 590, 915, 1.0))
    if SC['l5'][0] <= t < l8:
        k = cl((t-SC['l5'][0])/.25); S['screen'].append(lambda cr, k=k, t=t: (cr.set_source_rgba(.9, .1, .1, .22*k*(.5+.5*math.sin(t*12))), cr.rectangle(0, 0, W, HH), cr.fill()))
        S['items'].append((lambda cr, x, y, s, t=t: bell(cr, x, y, s, math.sin(t*16)*.5), 430, 250, 1.1))
        S['base']['impscout'] = dict(pose='shrug', eyes='shock', mouth='vO'); S['base']['impb'] = dict(pose='shrug', eyes='shock', mouth='vO')
    if lid in ('l1', 'l3'): S['base']['impscout'] = dict(pose='point')
    if lid in ('l6',): S['base']['impb'] = dict(pose='headhold', eyes='shock', mouth='vO')
    if lid in ('l9', 'l11', 'l13'): S['base']['impscout' if lid != 'l11' else 'impb'] = dict(pose='point', eyes='shock', mouth='vO', sweat=1)
    if lid in ('l14',): S['base']['hacnha'] = dict(pose='stand', eyes='angry', mouth='vA'); S['screen'].append(lambda cr: None); S['shake'] = 3
    if lid in ('l16', 'l18'): S['base']['hacnha'] = dict(pose='cross' if lid == 'l16' else 'point')
    if lid in ('l19', 'l20'): S['base']['impb'] = dict(pose='kneel') if lid == 'l19' else dict(pose='shrug')
    if lid in ('l20', 'l21'): S['base']['impscout'] = dict(pose='shrug')
    # Hac Nha walks in from the right when he is first addressed
    if t < l8: X['hacnha'] = 2250; D['hacnha'] = 0
    else:
        k = ease(cl((t-l8+.6)/1.0)); X['hacnha'] = lerp(2250, 1420, k)
        if k < 1: S['base']['hacnha'] = dict(pose=walk(t, 6))
    if t < l8-.2: S['show'].discard('hacnha')
    cam(S, TL, t, {'impscout': 430, 'impb': 760, 'hacnha': X['hacnha']}, z0=1.2, z1=1.35, wide=(1.0, 1.1))
    if lid is None: S['zoom'] = 1.05; S['focus'] = (860, 650)
    if t < l8 and lid in ('l1', 'l2', 'l3', 'l4', 'l5', 'l6', 'l7'): S['zoom'] = lerp(1.15, 1.25, TL.u_of(lid, t)); S['focus'] = (560, 560)
    if lid in ('l9', 'l10', 'l11', 'l12', 'l13', 'l14', 'l15', 'l16', 'l17', 'l18', 'l19', 'l20', 'l21'): S['focus'] = (900, 620); S['zoom'] = min(S.get('zoom', 1.2), 1.12)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
