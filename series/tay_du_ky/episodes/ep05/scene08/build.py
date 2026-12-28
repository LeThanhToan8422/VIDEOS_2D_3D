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

cfg = dict(dir=HERE, ep='ep05', sc='scene08', bg='heaven_room', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(tquan=dict(fn=tbkt, x=560, R=118, kw=dict(elder=False, robe='#9FB4E8')), tbkt=dict(fn=tbkt, x=1060, R=125, kw=dict(elder=True)), bachlong=dict(fn=horse, x=1430, R=105, kw=dict(flip=False, saddle=False)), minh=dict(fn=tang, x=1280, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=1100, R=125, orb=True)),
  beats_after={'l10': [('cut', .9)], 'l14': [('black', 1.0), ('title', 3.6)]}, head=[('open', 1.0)], tail=[('end', .6)])
def holo(cr, t):
    """3 man hinh o Thien Dinh: vien/khung giu nguyen, ben trong song + cot bieu do chay that (thay hinh bake dung yen)"""
    for k, (x0, y0, x1, y1) in enumerate(((322, 112, 728, 368), (848, 52, 1246, 330), (1366, 112, 1792, 368))):
        w, h = x1-x0, y1-y0
        cr.save(); cr.rectangle(x0, y0, w, h); cr.clip()
        cr.set_source_rgba(.03, .09, .28, .96); cr.paint()
        cr.set_source_rgba(.2, .7, 1, .16); cr.set_line_width(1.5)
        for i in range(1, 6): cr.move_to(x0, y0+h*i/6); cr.line_to(x1, y0+h*i/6)
        for i in range(1, 9): cr.move_to(x0+w*i/9, y0); cr.line_to(x0+w*i/9, y1)
        cr.stroke()
        for j, col in enumerate(((.3, .85, 1), (1, .55, .75))):
            cr.new_path()
            for i in range(0, 61):
                xx = x0+w*i/60; yy = y0+h*(.36+.12*j)+h*.16*math.sin(i*.33+t*(2.2+k*.7)+j*2)*(.6+.4*math.sin(t*.9+k))+h*.05*math.sin(i*.9-t*5)
                (cr.move_to if i == 0 else cr.line_to)(xx, yy)
            cr.set_source_rgba(col[0], col[1], col[2], .9); cr.set_line_width(3.2); cr.stroke()
        for i in range(9):
            bh = h*(.12+.22*abs(math.sin(t*(1.3+.2*i)+i*1.7+k)))
            cr.rectangle(x0+w*(.05+i*.105), y1-h*.06-bh, w*.06, bh); cr.set_source_rgba(.25, .75, 1, .8); cr.fill()
        sw = (t*.55+k*.3) % 1.0; cr.set_source_rgba(.5, 1, 1, .16); cr.rectangle(x0, y0+h*sw-4, w, 8); cr.fill()
        cr.restore()


def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    cut = SC['cut']
    orb_for(S, t, TL, ['l9', 'l11', 'l13'])
    X.update(tquan=560, tbkt=1060)
    S['base']['tquan'] = dict(pose='stand'); S['base']['tbkt'] = dict(pose='stand')
    if t < cut[0]:
        S['show'].discard('minh'); S['show'].discard('bachlong')
        S['zoom'] = 1.15; S['focus'] = (860, 680); S['screen'].insert(0, lambda cr, t=t: holo(cr, t))
        if lid in ('l4', 'l10'): S['base']['tbkt'] = dict(pose='tantrum')
        if lid == 'l6': S['base']['tbkt'] = dict(pose='cross')
        if lid == 'l7': S['screen'].append(lambda cr: silhouette(cr, 1560, 1030, 860, .6)); fog(S, .2); glitch(S, t, .3)
        if lid in ('l8', 'l9'): S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.4, .9, 1, .08+.06*math.sin(t*14)), cr.rectangle(0, 0, W, HH), cr.fill()))
        if lid == 'l9': glitch(S, t, .8)
        if lid == 'l10': S['base']['tbkt'] = dict(pose='stand', sweat=1); S['screen'].append(lambda cr: (cr.set_source_rgba(0, 0, 0, .75), cr.rectangle(0, 0, W, HH), cr.fill()))
    elif t < cut[1]:
        S['screen'].append(lambda cr: (cr.set_source_rgb(0, 0, 0), cr.rectangle(0, 0, W, HH), cr.fill()))
        S['show'] = set()
    else:
        S['bg'] = 'mountain_road'; S['show'] = set(w for w in S['show'] if w in ('minh', 'bachlong', 'sys')); tint(S, (1, .5, .15, .16))
        S['show'].discard('tquan'); S['show'].discard('tbkt'); S['show'].add('minh'); S['show'].add('bachlong')
        dr = 14*(t-cut[1]); X.update(bachlong=1100+dr, minh=932+dr); S['base']['bachlong'] = dict(pose=walk(t, 3)); S['base']['minh'] = dict(pose='sit'); D['minh'] = -150
        bob = abs(math.sin((t-cut[1])*5.8)); D['bachlong'] = -11*bob; D['minh'] = -150-11*abs(math.sin((t-cut[1])*5.8-.5))
        ex = S.setdefault('ex', {}); ex.setdefault('minh', {})['tilt'] = .045*math.sin((t-cut[1])*2.9); ex.setdefault('bachlong', {})['tilt'] = .018*math.sin((t-cut[1])*5.8+1)
        S['items'].append((book, 932+dr+40, 600-11*bob, .9))
        S['zoom'] = 1.15; S['focus'] = (900+dr, 650)
    if 'black' in SC and t >= SC['black'][0]: S['screen'].append(lambda cr: (cr.set_source_rgb(0, 0, 0), cr.rectangle(0, 0, W, HH), cr.fill()))
    if 'title' in SC and t >= SC['title'][0]:
        aa = ease(cl((t-SC['title'][0])/.8))
        caption(S, 'TẬP 06', y=480, size=84, a=aa); caption(S, 'DRONE ĐẦU TIÊN ĐẠI NÁO NÚI YÊU', y=590, size=58, a=aa); caption(S, 'HẾT TẬP 05', y=900, size=36, a=aa, col=(.9, .9, .9))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
