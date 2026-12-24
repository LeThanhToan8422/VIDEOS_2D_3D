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

cfg = dict(dir=HERE, ep='ep03', sc='scene08', bg='mountain_road', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(wukong=dict(fn=wukong, x=700, R=125, kw=dict(staff=False)), minh=dict(fn=tang, x=480, R=125, kw=dict(staff=True)), bajie=dict(fn=bajie, x=300, R=125, kw=dict(rake=True)), impscout=dict(fn=imp, x=700, R=125, kw=dict(club=False)), sys=dict(fn=system_orb, x=1100, R=125, orb=True)),
  beats_after={'l23': [('cut', .9)], 'l28': [('black', 1.0), ('title', 3.6)]}, head=[('open', 1.0)], tail=[('end', .6)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l12', 'l14', 'l16', 'l18'])
    cut = SC['cut']
    if t < cut[0]:
        only(S, ('wukong', 'minh', 'bajie', 'sys')); tint(S, (1, .5, .15, .16))
        wx = 900+12*t; mx = 590+12*t; bx = 250+12*t; X.update(wukong=wx, minh=mx, bajie=bx)
        for w in ('wukong', 'minh', 'bajie'): S['base'][w] = dict(pose=walk(t, 6))
        if lid in ('l10', 'l11', 'l23'): S['base']['minh'] = dict(pose='stand')
        S['items'].append((book, mx+80, 745, 1.0)); S['items'].append((sack_big, bx-95, 880, .62))
        S['items'].append((lambda cr, x, y, s, t=t: drumstick(cr, x, y, s, -.9+math.sin(t*8)*.15), bx+70, 705, .9))
        cam(S, TL, t, {'minh': mx, 'wukong': wx, 'bajie': bx}, z0=1.15, z1=1.3, wide=(1.1, 1.2))
        if lid is None: S['zoom'] = 1.15; S['focus'] = (mx, 650)
        if lid == 'l12': panel(S, 280, 40, 1360, 460, 'ĐỘI HÌNH HIỆN TẠI', ['Đường Tăng: Chỉ huy', 'Tôn Ngộ Không: Chiến đấu chủ lực', 'Trư Bát Giới: Cận chiến, hậu cần', 'Ngân sách: ÂM'], R=38, warn=True); S['zoom'] = 1.1; S['focus'] = (mx, 640)
        if lid == 'l18': panel(S, 300, 40, 1320, 520, 'THỐNG KÊ ĂN UỐNG', ['Bánh bao: 27 cái', 'Thịt quay: 8 phần', 'Bánh hấp: 16 cái', 'Trái cây: 42 quả', 'Khác: KHÔNG THỂ THỐNG KÊ'], R=38, warn=True); S['zoom'] = 1.1; S['focus'] = (mx, 640)
    elif t < cut[1]:
        S['screen'].append(lambda cr: (cr.set_source_rgb(0, 0, 0), cr.rectangle(0, 0, W, HH), cr.fill()))
    else:
        S['bg'] = 'cave'; only(S, ('impscout',)); X['impscout'] = 640; S['base']['impscout'] = dict(pose='kneel')
        S['zoom'] = 1.35; S['focus'] = (960, 700)
        a_ = .95 if lid in ('l25', 'l27', 'l28') else .8
        S['screen'].append(lambda cr, a=a_: silhouette(cr, 1360, 1030, 860, a)); fog(S, .35)
        if 'black' in SC and t >= SC['black'][0]: S['screen'].append(lambda cr: (cr.set_source_rgb(0, 0, 0), cr.rectangle(0, 0, W, HH), cr.fill()))
    if 'title' in SC and t >= SC['title'][0]:
        aa = ease(cl((t-SC['title'][0])/.8))
        caption(S, 'TẬP 04', y=480, size=84, a=aa); caption(S, 'SA TĂNG VÀ CÚ ĐẬP LỊCH SỬ', y=590, size=58, a=aa); caption(S, 'HẾT TẬP 03', y=900, size=36, a=aa, col=(.9, .9, .9))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
