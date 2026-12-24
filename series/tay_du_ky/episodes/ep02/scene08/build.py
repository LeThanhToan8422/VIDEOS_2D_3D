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

WX = 1180
def cl(x, a=0, b=1): return max(a, min(b, x))

cfg = dict(dir=HERE, ep='ep02', sc='scene08', bg='ngu_hanh_son', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=480, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=760, R=125, kw=dict(staff=False), dy=0), sys=dict(fn=system_orb, x=860, orb=True)),
  beats_after={'l30': [('flyaway', 1.4), ('black', 1.0), ('title', 3.6)]}, head=[('open', 1.0)], tail=[('end', .6)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    orb_for(S, t, TL, ['l15', 'l16', 'l17', 'l18', 'l19', 'l20'])
    tint(S, (.9, .35, .2, .15)); wk = 760; mx = 480; nl = lambda k: int(SC[k][0]*100)
    if t >= SC['l23'][0]:
        kk = cl((t-SC['l23'][0])/(SC['l27'][1]-SC['l23'][0])); wk = lerp(760, 1180, kk); mx = lerp(480, 860, kk) if kk < 1 else 860
        if kk < 1: S['base']['wukong'] = dict(pose=walk(t, 6)); S['base']['minh'] = dict(pose=walk(t, 6))
    S.setdefault('x', {}).update(wukong=wk, minh=mx)
    if SC['l8'][0] <= t < SC['l13'][0]: S['items'].append((bun, 585, 735, 1.0)) if t < SC['l9'][0] else S['items'].append((bun, 760-70, 735, 1.0))
    if SC['l13'][0] <= t < SC['l23'][0]: S['items'].append((lambda cr, x, y, s: bun(cr, x, y, s, True), 690, 735, 1.0))
    if lid in ('l15', 'l16'): panel(S, 270, 40, 1380, 560, 'PHÁT HIỆN DẤU VẾT BẤT THƯỜNG', ['Phong ấn Ngũ Hành Sơn: ĐÃ BỊ CAN THIỆP', 'Dữ liệu nguồn: không thuộc Thiên Đình', 'Không thuộc Linh Sơn', 'Niên đại: KHÔNG XÁC ĐỊNH', 'ĐỐI TƯỢNG LÊ MINH – ĐÃ ĐƯỢC GHI NHẬN'], R=38, warn=True); glitch(S, t, .6); S['zoom'] = 1.2; S['focus'] = (700, 640)
    else: cam(S, TL, t, {'minh': mx, 'wukong': wk})
    if lid in ('l15', 'l16', 'l17', 'l18', 'l19', 'l20'): S['zoom'] = 1.2 if lid in ('l15', 'l16') else 1.45; S['focus'] = (620, 650)
    if lid is None and t < SC['l1'][0]: S['zoom'] = 1.3; S['focus'] = (620, 650)
    if t >= SC['l20'][1]-.3: S['items'].append((lambda cr, x, y, s: crow(cr, x, y, s, .2), 1560, 230, 1.0))
    if lid == 'l21':
        uu = TL.u_of(lid, t); S['zoom'] = lerp(1.2, 2.6, ease(uu)); S['focus'] = (lerp(700, 1580, ease(uu)), lerp(650, 270, ease(uu))); S['items'] = [i for i in S['items'] if True]
        S['items'].append((lambda cr, x, y, s, g=uu: crow(cr, x, y, s, g), 1560, 230, 1.0)); S['screen'].append(lambda cr, a=.4*uu: (cr.set_source_rgba(0, 0, .06, a), cr.rectangle(0, 0, W, HH), cr.fill()))
    if lid == 'l22':
        uu = TL.u_of(lid, t); S['screen'].append(lambda cr: (cr.set_source_rgba(.01, .01, .04, .93), cr.rectangle(0, 0, W, HH), cr.fill())); fog(S, .7)
        S['screen'].append(lambda cr, a=ease(cl(uu*4)): silhouette(cr, 960, 1060, 900, a))
    if lid in ('l28', 'l29', 'l30') or ('flyaway' in SC and t >= SC['flyaway'][0]):
        S['base']['wukong'] = dict(pose='cheer'); S['x']['minh'] = wk-130; dy = 0
        if lid == 'l28': dy = -260*ease(TL.u_of(lid, t))
        elif lid == 'l29': dy = -260+math.sin(t*30)*8
        elif lid == 'l30': dy = -260-200*ease(TL.u_of(lid, t))
        else: tf = t-SC['flyaway'][0]; dy = -460-1300*cl(tf/1.0)**2; S['x']['minh'] = wk-130+tf*320
        S['dy']['minh'] = dy; S['base']['minh'] = dict(pose='fall' if dy < -200 else 'stand', eyes='shock', mouth='o', sweat=1)
        if 'flyaway' in SC and t >= SC['flyaway'][0]: S['zoom'] = 1.15; S['focus'] = (wk, 500)
    if 'black' in SC and t >= SC['black'][0]:
        S['screen'].append(lambda cr: (cr.set_source_rgb(0, 0, 0), cr.rectangle(0, 0, W, HH), cr.fill()))
    if 'title' in SC and t >= SC['title'][0]:
        caption(S, 'TẬP 03', y=480, size=84, a=ease(cl((t-SC['title'][0])/.8))); caption(S, 'TUYỂN DỤNG TRƯ BÁT GIỚI', y=590, size=58, a=ease(cl((t-SC['title'][0])/.8)))
        caption(S, 'HẾT TẬP 02', y=900, size=36, a=ease(cl((t-SC['title'][0])/.8)), col=(.9, .9, .9))
    if lid in ('l21', 'l22') or ('title' in SC and t >= SC['title'][0]): S['screen'] = [f for f in S['screen']] 
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
