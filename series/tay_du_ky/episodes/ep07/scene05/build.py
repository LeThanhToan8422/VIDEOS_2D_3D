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

cfg = dict(dir=HERE, ep='ep07', sc='scene05', bg='forest_deep', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(sk1=dict(fn=skeleton, x=160, R=112), sk2=dict(fn=skeleton, x=380, R=112), sk3=dict(fn=skeleton, x=1570, R=112), sk4=dict(fn=skeleton, x=1790, R=112), minh=dict(fn=tang, x=640, R=125, kw=dict(staff=True)), bachcot=dict(fn=bachcot, x=1230, R=125, kw=dict(cup=False)), fakem=dict(fn=ghost_tang, x=930, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=980, R=125, orb=True)),
  head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l14', 'l16', 'l18'])
    X.update(minh=640, bachcot=1230, fakem=930, sk1=160, sk2=380, sk3=1570, sk4=1790)
    l10 = SC['l10'][0]; l19 = SC['l19']; l20 = SC['l20'][0]
    for w in ('minh', 'bachcot', 'sk1', 'sk2', 'sk3', 'sk4', 'fakem'): S['base'][w] = dict(pose='stand')
    # skeletons rise from the ground after the first line
    k = ease(cl((t-.3)/1.0))
    for w in ('sk1', 'sk2', 'sk3', 'sk4'): D[w] = (1-k)*260
    if t < .3:
        for w in ('sk1', 'sk2', 'sk3', 'sk4'): S['show'].discard(w)
    for w, ph in (('sk1', 0), ('sk2', 1), ('sk3', 2), ('sk4', 3)): S['base'][w] = dict(pose='stand', eyes='angry' if lid in ('l1', 'l2') else 'open', mouth='grin' if int(t*2+ph) % 2 == 0 else 'smile')
    if t < l10: S['show'].discard('fakem')
    elif t < l19[0]:
        kk = ease(cl((t-l10+.3)/.6))
        S['screen'].append(lambda cr, t=t, a=max(0, 1-(t-l10+.3)/1.0): (cr.set_source_rgba(.9, 1, .95, .45*a), cr.rectangle(0, 0, W, HH), cr.fill())) if t < l10+.7 else None
        S['base']['fakem'] = dict(pose='point' if lid == 'l10' else 'stand', eyes='angry' if lid == 'l10' else 'smug', mouth='vA' if lid == 'l10' else 'smirk')
    if t >= l19[0]+.2 and t < l19[0]+.9:
        kk = cl((t-l19[0]-.2)/.5); S['items'].append((lambda cr, x, y, s, kk=kk: bone_piece(cr, lerp(760, 920, kk), lerp(640, 600, kk), .9, kk*9), 0, 0, 1))
    if t >= l19[1]-.4 and t < l20+1.2: S['items'].append((lambda cr, x, y, s, k=cl((t-(l19[1]-.4))/1.6): smoke(cr, 930, 650, 1.3, k), 0, 0, 1))
    if t >= l19[1]-.4: S['show'].discard('fakem')
    if lid in ('l1', 'l3', 'l7', 'l9', 'l11'): S['base']['minh'] = dict(pose='cross' if lid == 'l1' else 'shrug', eyes='open', mouth='flat', sweat=1)
    if lid in ('l11', 'l13', 'l15', 'l17'): S['base']['minh'] = dict(pose='tantrum', eyes='angry' if lid == 'l11' else 'open', mouth='vA' if lid in ('l11', 'l15') else 'vO', sweat=1)
    if lid in ('l5',): S['base']['minh'] = dict(pose='stand', eyes='dots', mouth='frown')
    if lid in ('l19',): S['base']['minh'] = dict(pose='point', eyes='smug', mouth='smirk')
    if lid in ('l2', 'l4', 'l6', 'l8', 'l12'): S['base']['bachcot'] = dict(pose='cross', eyes='open', mouth='smirk', brow=(.1, .5))
    if lid in ('l20', 'l21'): S['base']['bachcot'] = dict(pose='stand', eyes='shock', mouth='vO', sweat=0)
    if lid == 'l14': panel(S, 340, 40, 1240, 400, 'SO SÁNH', ['NGOẠI HÌNH GIỐNG: 99,2%', 'TRAO ĐỔI CHẤT: KHÔNG CÓ'], R=38); S['zoom'] = 1.05; S['focus'] = (900, 650)
    if lid in ('l16', 'l18'): panel(S, 340, 40, 1240, 400, 'KẾT QUẢ' if lid == 'l16' else 'ĐIỂM YẾU', ['ĐỐI TƯỢNG 2: GIẢ'] if lid == 'l16' else ['NĂNG LƯỢNG YÊU THUẬT: NGỰC', 'ĐÁNH TRÚNG = TAN BIẾN HÓA'], R=38, warn=True); S['zoom'] = 1.05; S['focus'] = (900, 650)
    if lid == 'l17': S['base']['minh'] = dict(pose='tantrum', eyes='open', mouth='vO', sweat=1)
    wx = {'minh': 640, 'bachcot': 1230, 'fakem': 930, 'sk1': 160, 'sk3': 1570}
    cam(S, TL, t, wx, z0=1.05, z1=1.18, wide=(1.0, 1.05))
    if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
