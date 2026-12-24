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

cfg = dict(dir=HERE, ep='ep09', sc='scene08', bg='shop', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(satang=dict(fn=satang, x=300, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=520, R=105, kw=dict(flip=True, saddle=False)), wukong=dict(fn=wukong, x=760, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=1000, R=125, kw=dict(rake=True), pose='sit'), minh=dict(fn=tang, x=1240, R=125, kw=dict(staff=True)), impb=dict(fn=imp, x=520, R=108, kw=dict(club=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  beats_after={'l13': [('cut1', .8)], 'l18': [('black', 1.0), ('title', 3.8)]}, head=[('open', 1.0)], tail=[('end', .6)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l10', 'l12'])
    c1 = SC['cut1']
    def black(a): S['screen'].append(lambda cr, a=a: (cr.set_source_rgba(0, 0, 0, a), cr.rectangle(0, 0, W, HH), cr.fill()))
    for w in ('minh', 'wukong', 'bajie', 'satang', 'bachlong', 'impb'): S['base'][w] = dict(pose='stand')
    S['base']['bajie'] = dict(pose='sit', eyes='dots', mouth='frown'); S['base']['wukong'] = dict(pose='cross')
    if t >= c1[0]:
        S['bg'] = 'cave'; only(S, ('impb',)); X['impb'] = 760; S['base']['impb'] = dict(pose='kneel', eyes='open', mouth='flat')
        if t < c1[1]+.4: black(1.0)
        S['screen'].append(lambda cr: silhouette(cr, 1250, 880, 700, .75))
        S['zoom'] = 1.0; S['focus'] = (960, 650)
        if lid in ('l14', 'l15', 'l16', 'l17', 'l18'): S['base']['impb'] = dict(pose='kneel', eyes='open', mouth='vO' if lid == 'l15' else 'flat')
    else:
        X.update(satang=300, bachlong=520, wukong=760, bajie=1000, minh=1240); S['show'].discard('impb')
        if lid == 'l1': S['base']['bajie'] = dict(pose='sit', eyes='dots', mouth='vO', sweat=1)
        if lid in ('l3', 'l5'): S['base']['bajie'] = dict(pose='cheer' if lid == 'l3' else 'tantrum', eyes='happy' if lid == 'l3' else 'angry', mouth='grin' if lid == 'l3' else 'vA')
        if lid == 'l4': S['base']['bachlong'] = dict(pose='stand', eyes='smug', mouth='smirk')
        if lid in ('l7', 'l9'): S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
        if lid == 'l6': S['base']['satang'] = dict(pose='point', eyes='open', mouth='smile')
        if lid in ('l2', 'l8', 'l13'): S['base']['minh'] = dict(pose='point' if lid == 'l8' else 'cross', eyes='smug', mouth='flat')
        if lid in ('l10', 'l12'): panel(S, 340, 40, 1240, 400, 'ĐÁNH GIÁ' if lid == 'l10' else 'KẾT LUẬN', ['DOANH THU: CÓ | LỢI NHUẬN: THẤP', 'RỦI RO: CAO | QUẢN TRỊ: YẾU'] if lid == 'l10' else ['KIẾM TIỀN KHÓ HƠN ĂN TIỀN'], R=38)
        if lid in ('l11',): S['base']['bajie'] = dict(pose='tantrum', eyes='open', mouth='vO')
        cam(S, TL, t, {w: X[w] for w in X}, z0=1.0, z1=1.12, wide=(1.0, 1.05))
        if lid is None: S['zoom'] = 1.0; S['focus'] = (960, 650)
    if 'black' in SC and t >= SC['black'][0]: black(1.0); S['show'] = set()
    if 'title' in SC and t >= SC['title'][0]:
        aa = ease(cl((t-SC['title'][0])/.8))
        caption(S, 'TẬP 10', y=480, size=84, a=aa); caption(S, 'THIÊN ĐÌNH GỬI GIẤY TRIỆU TẬP', y=590, size=58, a=aa); caption(S, 'HẾT TẬP 09', y=900, size=36, a=aa, col=(.9, .9, .9))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
