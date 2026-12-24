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

cfg = dict(dir=HERE, ep='ep06', sc='scene07', bg='foothill', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=330, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=640, R=125, kw=dict(staff=False)), satang=dict(fn=satang, x=900, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=1130, R=125, kw=dict(rake=True)), bachlong=dict(fn=horse, x=1480, R=105, kw=dict(flip=True, saddle=False)), hacnha=dict(fn=hacnha, x=2300, R=120), impscout=dict(fn=imp, x=2100, R=108, kw=dict(club=False)), impb=dict(fn=imp, x=2480, R=108, kw=dict(club=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    X.update(minh=330, wukong=640, satang=900, bajie=1130, bachlong=1480)
    l12 = SC['l12'][0]
    for w in ('minh', 'wukong', 'satang', 'bajie', 'bachlong', 'hacnha', 'impscout', 'impb'): S['base'][w] = dict(pose='stand')
    # drone in Wukong's hand
    if t < l12+4: S['items'].append((lambda cr, x, y, s, t=t: drone_item(cr, x, y, s, t, 1, .35), X['wukong']+150, 640, .45))
    if t < SC['l1'][0]+.8: X['minh'] = lerp(60, 330, ease(cl(t/.8))); S['base']['minh'] = dict(pose=run_pose(t))
    if lid in ('l1',): S['base']['minh'] = dict(pose='headhold', eyes='shock', mouth='vO')
    if lid in ('l2',): S['base']['wukong'] = dict(pose='hips', eyes='angry', mouth='vA')
    if lid in ('l4', 'l6'): S['base']['wukong'] = dict(pose='shrug' if lid == 'l4' else 'cross', eyes='dots' if lid == 'l6' else 'open', mouth='frown')
    if lid in ('l7',): X['satang'] = 720
    if lid in ('l9', 'l11'): S['base']['bajie'] = dict(pose='tantrum' if lid == 'l11' else 'shrug')
    if lid in ('l10',): S['base']['minh'] = dict(pose='tantrum')
    # Hac Nha squad arrives from the right
    if t >= l12-.9:
        k = ease(cl((t-l12+.9)/1.2)); X['hacnha'] = lerp(2300, 1760, k); X['impscout'] = lerp(2100, 1640, k); X['impb'] = lerp(2480, 1930, k)
        if k < 1:
            for w in ('hacnha', 'impscout', 'impb'): S['base'][w] = dict(pose=walk(t, 6))
    else:
        for w in ('hacnha', 'impscout', 'impb'): S['show'].discard(w)
    if lid in ('l12', 'l14', 'l16', 'l18', 'l20', 'l24', 'l26'): S['base']['hacnha'] = dict(pose='point' if lid in ('l14', 'l16') else 'cross', eyes='angry', mouth='vA')
    if lid in ('l12', 'l22'): S['shake'] = 3
    if lid in ('l15', 'l23', 'l19'): S['base']['minh'] = dict(pose='shrug' if lid != 'l19' else 'headhold', sweat=1)
    if lid in ('l17', 'l21', 'l25', 'l27'): S['base']['minh'] = dict(pose='point' if lid in ('l17', 'l25') else 'stand', eyes='smug', mouth='smirk')
    if lid in ('l22', 'l23'):
        S['base']['wukong'] = dict(pose='hips', eyes='angry', mouth='vA'); S['base']['satang'] = dict(pose='stand', eyes='angry', mouth='flat'); S['base']['bajie'] = dict(pose='stand', eyes='angry', mouth='vA')
        S['base']['bachlong'] = dict(pose='stand', eyes='angry', mouth='vA')
        if lid == 'l22': X['wukong'] = lerp(640, 700, ease(cl((t-SC['l22'][0])/.3)))
    if lid == 'l26': S['base']['hacnha'] = dict(pose='stand', eyes='shock', mouth='vO', sweat=1)
    wxs = {'minh': 330, 'wukong': 640, 'satang': 900, 'bajie': 1130, 'bachlong': 1400, 'hacnha': X.get('hacnha', 1760)}
    cam(S, TL, t, wxs, z0=1.1, z1=1.22, wide=(.98, 1.05))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if lid in ('l12', 'l13', 'l14', 'l15', 'l16', 'l17', 'l18', 'l19', 'l20', 'l21', 'l22', 'l23', 'l24', 'l25', 'l26', 'l27'):
        S['focus'] = (S['focus'][0]*.45+1000*.55, 660)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
