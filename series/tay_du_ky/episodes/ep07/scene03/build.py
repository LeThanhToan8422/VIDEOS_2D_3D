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

cfg = dict(dir=HERE, ep='ep07', sc='scene03', bg='forest_deep', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=100, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=350, R=105, kw=dict(flip=True, saddle=False)), bajie=dict(fn=bajie, x=620, R=125, kw=dict(rake=True)), wukong=dict(fn=wukong, x=820, R=125, kw=dict(staff=False), pose='cross'), minh=dict(fn=tang, x=1030, R=125, kw=dict(staff=True)), granny=dict(fn=villager, x=1280, R=112, kw=dict(shirt='#6A5A9A', granny=True, hat=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.7)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l5'])
    l16 = SC['l16']; l19 = SC['l19']; l20 = SC['l20']; l21 = SC['l21']; l22 = SC['l22']; l23 = SC['l23']
    X.update(satang=100, bachlong=350, bajie=620, wukong=820, minh=1030, granny=1280)
    for w in ('satang', 'bachlong', 'bajie', 'wukong', 'minh', 'granny'): S['base'][w] = dict(pose='stand')
    S['base']['wukong'] = dict(pose='cross')
    d = 3*t
    if t < SC['l9'][0]:
        for w, x0 in (('satang', 100), ('bachlong', 350), ('bajie', 620), ('wukong', 820), ('minh', 1030), ('granny', 1280)): X[w] = x0+d; S['base'][w] = dict(pose=walk(t, 4 if w != 'bachlong' else 3))
        S['base']['granny'] = dict(pose=walk(t, 3))
    else:
        for w, x0 in (('satang', 100), ('bachlong', 350), ('bajie', 620), ('wukong', 820), ('minh', 1030), ('granny', 1280)): X[w] = x0+3*SC['l9'][0]
    if lid in ('l4',): S['base']['granny'] = dict(pose='stand', eyes='open', mouth='smile', sweat=1)
    if lid in ('l5', 'l6'): S['base']['minh'] = dict(pose='stand')
    if lid in ('l6', 'l8'): S['base']['minh'] = dict(pose='stand', eyes='smug', mouth='smirk', sweat=(lid == 'l8'))
    if lid == 'l5': S['screen'].append(lambda cr: None); panel(S, 340, 40, 1240, 400, 'BẢN ĐỒ', ['KHU VỰC: RỪNG SÂU', 'DÂN CƯ: KHÔNG CÓ', 'TÊN "THANH BÌNH": 0 KẾT QUẢ'], R=38, warn=True); S['zoom'] = 1.05; S['focus'] = (900, 650)
    if lid in ('l9',): S['base']['granny'] = dict(pose='shrug', eyes='open', mouth='frown', brow=(.2, -.5))
    if lid in ('l11', 'l13', 'l15'): S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin') if lid != 'l15' else dict(pose='tantrum')
    if lid in ('l12', 'l14'): S['base']['minh'] = dict(pose='tantrum', eyes='angry', mouth='vA') if lid == 'l14' else dict(pose='stand', eyes='shock', mouth='vO')
    if lid == 'l16': S['base']['wukong'] = dict(pose='point', eyes='shock', mouth='vO')
    # bone-ish shadow behind the bush
    if lid in ('l16', 'l17'): S['screen'].append(lambda cr: silhouette(cr, 1700, 1030, 760, .55))
    # Wukong leaves after l18
    if t >= SC['l18'][0]:
        k = cl((t-SC['l18'][0])/.5); X['wukong'] = X['wukong']-0 + 2600*ease(k) if t > SC['l18'][0]+.3 else X['wukong']; S['base']['wukong'] = dict(pose=run_pose(t))
        if t > SC['l18'][0]+1.2: S['show'].discard('wukong')
    # others vanish once the trap starts
    if t >= l19[0]-.2:
        for w in ('satang', 'bachlong', 'bajie'): S['show'].discard(w)
    if t >= SC['l17'][0]-.1: X['granny'] = X['minh']+230; S['base']['granny'] = dict(pose='fall', eyes='open', mouth='vO', brow=(.4, 0)) if lid in ('l17', 'l18', 'l19') else S['base']['granny']
    if t >= l20[0]: S['base']['minh'] = dict(pose='kneel', eyes='open', mouth='smile', sweat=1); S['base']['granny'] = dict(pose='fall', eyes='open', mouth='frown', brow=(.2, -.5))
    if t >= l21[0]: S['base']['granny'] = dict(pose='fall', eyes='smug', mouth='smirk')
    if t >= l22[0]-.1 and t < l23[0]:
        S['items'].append((lambda cr, x, y, s: claw(cr, x, y, s), X['minh']+120, 770, 1.0)); S['base']['minh'] = dict(pose='kneel', eyes='shock', mouth='vO', sweat=1)
        S['base']['granny'] = dict(pose='fall', eyes='angry', mouth='vA')
    if t >= l23[0]: S['screen'].append(lambda cr, k=cl((t-l23[0])/1.0): (cr.set_source_rgba(1, 1, 1, .8*(1-k)), cr.rectangle(0, 0, W, HH), cr.fill())); S['items'].append((lambda cr, x, y, s, k=cl((t-l23[0])/1.8): smoke(cr, X['minh']+100, 700, 1.4, k), 0, 0, 1)); S['shake'] = 3
    wx = {'satang': 100, 'bachlong': 350, 'bajie': 620, 'wukong': X['wukong'], 'minh': X['minh'], 'granny': X['granny']}
    cam(S, TL, t, wx, z0=1.1, z1=1.25, wide=(1.0, 1.08))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (X['minh']-300, 650)
    if t >= l19[0]: S['zoom'] = lerp(1.05, 1.25, TL.u_of(lid, t) if lid else 0); S['focus'] = (X['minh']+110, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
