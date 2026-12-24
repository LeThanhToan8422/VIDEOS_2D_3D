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

cfg = dict(dir=HERE, ep='ep07', sc='scene06', bg='forest_deep', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(wukong=dict(fn=wukong, x=300, R=125, kw=dict(staff=False)), fakem=dict(fn=ghost_tang, x=700, R=125, kw=dict(staff=True)), fk2=dict(fn=ghost_tang, x=1180, R=125, kw=dict(staff=True)), minh=dict(fn=tang, x=940, R=125, kw=dict(staff=True)), bachcot=dict(fn=bachcot, x=1560, R=125, kw=dict(cup=False)), bajie=dict(fn=bajie, x=-300, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=-520, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=-760, R=105, kw=dict(flip=True, saddle=False)), sys=dict(fn=system_orb, x=980, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, [])
    l7 = SC['l7'][0]; l8 = SC['l8'][0]; l11 = SC['l11']; l14 = SC['l14'][0]; l21 = SC['l21']
    for w in ('wukong', 'fakem', 'fk2', 'minh', 'bachcot', 'bajie', 'satang', 'bachlong'): S['base'][w] = dict(pose='stand')
    X.update(wukong=300, minh=940, bachcot=1560)
    # Wukong drops in
    k = ease(cl(t/.5)); D['wukong'] = -(1-k)*700
    if t < .1: S['show'].discard('wukong')
    # clones appear at l7
    clones = ('fakem', 'fk2')
    if t < l7-.2:
        for w in clones: S['show'].discard(w)
    elif t < l11[1]:
        pos = {'fakem': 640, 'fk2': 1240}
        if lid == 'l8': pos = {'fakem': 640, 'fk2': 1240}
        if lid == 'l9': pos = {'fakem': 1240, 'fk2': 640}
        if lid == 'l10': pos = {'fakem': 790, 'fk2': 1090}
        for w in clones: X[w] = pos[w]; S['base'][w] = dict(pose='point', eyes='angry', mouth='vA') if TL.LINFO.get(lid, ('',))[0] == w else dict(pose='stand', eyes='smug', mouth='smirk')
        S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.85, 1, .95, .18*(.5+.5*math.sin(t*10))), cr.rectangle(0, 0, W, HH), cr.fill())) if lid in ('l7',) else None
    else:
        for w in clones: S['show'].discard(w)
        if t < l11[1]+.7: S['items'].append((lambda cr, x, y, s, k=cl((t-l11[1])/.7): (smoke(cr, 650, 700, 1.0, k, 4), smoke(cr, 1240, 700, 1.0, k, 5)), 0, 0, 1))
    # real Minh lines
    if lid in ('l12',): S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid in ('l18',): S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA')
    if lid in ('l1',): S['base']['wukong'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid in ('l2', 'l4', 'l6', 'l11', 'l13', 'l21'): S['base']['wukong'] = dict(pose='hips', eyes='angry' if lid in ('l2', 'l13') else 'smug', mouth='vA' if lid in ('l2', 'l13') else 'smirk')
    if lid in ('l3', 'l5', 'l20'): S['base']['bachcot'] = dict(pose='cross' if lid != 'l5' else 'stand', eyes='open', mouth='smirk', brow=(.1, .5))
    if lid in ('l7',): S['base']['wukong'] = dict(pose='stand', eyes='shock', mouth='vO')
    if lid in ('l8', 'l9', 'l10'): S['base']['wukong'] = dict(pose='stand', eyes='dots', mouth='flat')
    # friends arrive running
    if t >= l14-.9:
        kk = ease(cl((t-l14+.9)/1.0))
        X['bajie'] = lerp(-300, 380, kk); X['satang'] = lerp(-520, 160, kk); X['bachlong'] = lerp(-760, 620, kk)
        if kk < 1:
            for w in ('bajie', 'satang', 'bachlong'): S['base'][w] = dict(pose=run_pose(t))
    else:
        for w in ('bajie', 'satang', 'bachlong'): S['show'].discard(w)
    if lid in ('l15',): S['base']['bajie'] = dict(pose='shrug', eyes='open', mouth='vO', sweat=1)
    if lid in ('l17', 'l19'): S['base']['bachlong'] = dict(pose='stand', eyes='smug', mouth='smirk')
    if lid in ('l16',): S['base']['satang'] = dict(pose='stand', eyes='open', mouth='flat')
    # Wukong lunges at the end; Bach Cot Tinh dissolves, a bone is left
    if t >= l21[0]:
        kk = ease(cl((t-l21[0])/.45)); X['wukong'] = lerp(300, 1400, kk); S['base']['wukong'] = dict(pose=run_pose(t), eyes='angry', mouth='vA')
    if t >= l21[0]+.4:
        S['show'].discard('bachcot'); S['items'].append((lambda cr, x, y, s, k=cl((t-l21[0]-.4)/1.4): smoke(cr, 1540, 700, 1.3, k, 8), 0, 0, 1))
        S['items'].append((bone_piece, 1520, 930, .8))
    wx = {'wukong': X['wukong'], 'fakem': 640, 'minh': 940, 'bachcot': 1560, 'bajie': X.get('bajie', 380), 'satang': 160, 'bachlong': 620}
    cam(S, TL, t, wx, z0=1.05, z1=1.18, wide=(1.0, 1.05))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
