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

cfg = dict(dir=HERE, ep='ep04', sc='scene08', bg='cave', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(wimp=dict(fn=naga, x=640, R=125, kw=dict(spear=False)), minh=dict(fn=tang, x=620, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=880, R=125, kw=dict(staff=False)), bajie=dict(fn=bajie, x=340, R=125, kw=dict(rake=True)), satang=dict(fn=satang, x=1150, R=125, kw=dict(staff=True)), sys=dict(fn=system_orb, x=1100, R=125, orb=True)),
  beats_after={'l4': [('cut', .9)], 'l5': [('black', 1.0), ('title', 3.6)]}, head=[('open', 1.0)], tail=[('end', .6)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    cut = SC['cut']
    orb_for(S, t, TL, ['l5'])
    if t < cut[0]:
        only(S, ('wimp',)); X['wimp'] = 640; S['base']['wimp'] = dict(pose='kneel', sweat=1) if lid != 'l1' else dict(pose='kneel', sweat=1)
        tint(S, (.1, .45, .85, .22)); S['zoom'] = 1.3; S['focus'] = (960, 700)
        S['items'].append((lambda cr, x, y, s, t=t: metal_box(cr, x, y, s, t, 1.0 if t > SC['l3'][1] else .5), 1000, 900, 1.0))
        for i in range(10):
            bx_ = 200+i*170; by_ = 900-((t*60+i*97) % 900); S['items'].append((lambda cr, x, y, s, bx_=bx_, by_=by_: (ell(cr, bx_, by_, 9, 9), cr.set_source_rgba(.8, 1, 1, .45), cr.set_line_width(3), cr.stroke()), 0, 0, 1))
        a_ = .95 if lid in ('l2', 'l4') else .75
        S['screen'].append(lambda cr, a=a_: silhouette(cr, 1500, 1030, 860, a)); fog(S, .3)
        if lid == 'l4': S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(.4, 1, 1, .12+.08*math.sin(t*6)), cr.rectangle(0, 0, W, HH), cr.fill()))
    elif t < cut[1]:
        S['screen'].append(lambda cr: (cr.set_source_rgb(0, 0, 0), cr.rectangle(0, 0, W, HH), cr.fill()))
    else:
        S['bg'] = 'mountain_road'; only(S, ('wukong', 'minh', 'bajie', 'satang', 'sys')); tint(S, (1, .5, .15, .16))
        tt = t-cut[1]; wx = 1000+12*tt; mx = 700+12*tt; bx = 440+12*tt; sx_ = 1230+12*tt; X.update(wukong=wx, minh=mx, bajie=bx, satang=sx_)
        for w in ('wukong', 'minh', 'bajie', 'satang'): S['base'][w] = dict(pose=walk(t, 6))
        S['items'].append((book, mx+80, 745, 1.0)); S['items'].append((sack_big, bx-95, 880, .62))
        S['zoom'] = 1.15; S['focus'] = (mx+120, 660)
        if lid == 'l5': panel(S, 300, 40, 1320, 340, 'CẢNH BÁO', ['PHÁT HIỆN KÝ ỨC BỊ PHONG ẤN'], R=44, warn=True); S['zoom'] = 1.1; S['focus'] = (mx+120, 650)
        if 'black' in SC and t >= SC['black'][0]: S['screen'].append(lambda cr: (cr.set_source_rgb(0, 0, 0), cr.rectangle(0, 0, W, HH), cr.fill()))
    if 'title' in SC and t >= SC['title'][0]:
        aa = ease(cl((t-SC['title'][0])/.8))
        caption(S, 'TẬP 05', y=480, size=84, a=aa); caption(S, 'BẠCH LONG MÃ ĐÒI LƯƠNG', y=590, size=58, a=aa); caption(S, 'HẾT TẬP 04', y=900, size=36, a=aa, col=(.9, .9, .9))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
