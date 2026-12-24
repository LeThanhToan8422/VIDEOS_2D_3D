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

cfg = dict(dir=HERE, ep='ep07', sc='scene08', bg='bone_cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(bachcot=dict(fn=bachcot, x=980, R=125, kw=dict(cup=False)), impb=dict(fn=imp, x=560, R=108, kw=dict(club=False)), minh=dict(fn=tang, x=1290, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=1070, R=125, kw=dict(staff=False)), bajie=dict(fn=bajie, x=850, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=620, R=125, kw=dict(staff=True)), bachlong=dict(fn=horse, x=330, R=105, kw=dict(flip=False, saddle=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  beats_after={'l8': [('cut1', .6)], 'l27': [('black', 1.0), ('title', 3.8)]}, head=[('open', 1.0)], tail=[('end', .6)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l22', 'l24', 'l26'])
    c1 = SC['cut1']
    for w in ('minh', 'wukong', 'bajie', 'satang', 'bachlong', 'bachcot', 'impb'): S['base'][w] = dict(pose='stand')
    def black(a): S['screen'].append(lambda cr, a=a: (cr.set_source_rgba(0, 0, 0, a), cr.rectangle(0, 0, W, HH), cr.fill()))
    if t < c1[0]:
        only(S, ('bachcot', 'impb', 'sys'))
        X.update(bachcot=1000, impb=560); S['base']['impb'] = dict(pose='kneel')
        S['items'].append((lambda cr, x, y, s: bone_piece(cr, x, y, s, -.2), 1160, 820, .5))
        if lid in ('l2', 'l4', 'l5', 'l7'): S['base']['bachcot'] = dict(pose='cross' if lid != 'l7' else 'stand', eyes='open', mouth='smirk' if lid != 'l2' else 'flat', brow=(.1, .5))
        if lid == 'l8': S['base']['bachcot'] = dict(pose='stand', eyes='smug', mouth='smirk')
        if lid == 'l8':
            S['items'].append((lambda cr, x, y, s, t=t: [stroke_curve(cr, [(x-40+k*20, y-30+math.sin(t*4+k)*6), (x-10+k*20, y)], 4, (.5, 1, .85)) for k in range(4)] and None, 1220, 320, 1))
        cam(S, TL, t, {'bachcot': 1000, 'impb': 560}, z0=1.15, z1=1.3, wide=(1.0, 1.1), fy=640)
        if lid is None: S['zoom'] = 1.05; S['focus'] = (860, 650)
    elif t < c1[1]: black(1.0); S['show'] = set()
    else:
        S['bg'] = 'mountain_road'; only(S, ('minh', 'wukong', 'bajie', 'satang', 'bachlong', 'sys'))
        if t < c1[1]+.4: black(1-cl((t-c1[1])/.4))
        dd = 13*(t-c1[1])
        X.update(bachlong=330+dd, satang=620+dd, bajie=850+dd, wukong=1070+dd, minh=1290+dd)
        for w in ('bachlong', 'satang', 'bajie', 'wukong', 'minh'): S['base'][w] = dict(pose=walk(t, 6))
        S['items'].append((lambda cr, x, y, s, t=t: drone_item(cr, x, y, s, 0.0, 1, .15), X['minh']+120, 600, .45))
        if lid in ('l11', 'l13', 'l15', 'l16', 'l20', 'l21', 'l22', 'l24', 'l25', 'l26', 'l27'):
            for w in ('bachlong', 'satang', 'bajie', 'wukong', 'minh'): S['base'][w] = dict(pose='stand')
        if lid in ('l12', 'l14', 'l16'): S['base']['wukong'] = dict(pose='stand', eyes='shock', mouth='vO') if lid == 'l12' else dict(pose='hips', eyes='angry', mouth='vA')
        if lid in ('l17',): S['base']['bajie'] = dict(pose='cheer', eyes='happy', mouth='grin')
        if lid in ('l11', 'l13', 'l15', 'l20', 'l23'): S['base']['minh'] = dict(pose='cheer', eyes='happy', mouth='grin') if lid in ('l11', 'l23') else dict(pose='point', eyes='smug', mouth='smirk')
        if lid in ('l21',): S['base']['wukong'] = dict(pose='stand', eyes='dots', mouth='frown', sweat=1)
        if lid in ('l25',): S['base']['minh'] = dict(pose='stand', eyes='dots', mouth='frown')
        if lid in ('l27',): S['base']['wukong'] = dict(pose='kneel', eyes='dots', mouth='frown', sweat=1)
        if lid in ('l22', 'l24', 'l26'): pass
        cam(S, TL, t, {'bachlong': X['bachlong'], 'satang': X['satang'], 'bajie': X['bajie'], 'wukong': X['wukong'], 'minh': X['minh']}, z0=1.15, z1=1.3, wide=(1.0, 1.1))
        if lid is None: S['zoom'] = 1.05; S['focus'] = (X['minh']-300, 650)
    if 'black' in SC and t >= SC['black'][0]: black(1.0); S['show'] = set()
    if 'title' in SC and t >= SC['title'][0]:
        aa = ease(cl((t-SC['title'][0])/.8))
        caption(S, 'TẬP 08', y=480, size=84, a=aa); caption(S, 'NGỘ KHÔNG BỊ ROBOT CƯỚP VIỆC', y=590, size=58, a=aa); caption(S, 'HẾT TẬP 07', y=900, size=36, a=aa, col=(.9, .9, .9))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
