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
cfg = dict(dir=HERE, sc='scene06', bg='ngu_hanh_son', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=560, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=WX, R=125, kw=dict(staff=False), dy=95), sys=dict(fn=system_orb, x=860, orb=True)),
  beats_after={'l34': [('panel', 3.4)]}, head=[('open', 1.2)], tail=[('end', 1.4)])
def analysis(cr, a):
    hud_panel2(cr, 430, 90, 1060, 560, 'TARGET ANALYSIS', ['TÔN NGỘ KHÔNG   [EXTREME]', 'Sức mạnh: Cực cao', 'Khả năng chiến đấu: Cực cao', 'Tính cách: Kiêu ngạo, nóng tính', 'Mức độ phục tùng: 0%', 'Khả năng đập ký chủ: 99,9%'], R=36, warn=False)
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    orb_for(S, t, TL, ['l34', 'l36', 'panel'])
    S['items'].append((rock, WX, 880+55, 1.15))
    S['base']['minh'] = dict(pose='sit') if n < 21 or n > 25 else dict(pose='stand')
    if n == 21: S['base']['minh'] = dict(pose='stand')
    S['dy']['minh'] = 30 if S['base']['minh']['pose'] == 'sit' else 0
    who = TL.LINFO[lid][0] if lid else None
    if lid: S['zoom'] = lerp(1.5, 1.68, TL.u_of(lid, t)); S['focus'] = (WX-40, 700) if who == 'wukong' else (560, 700)
    else: S['zoom'] = 1.25; S['focus'] = (860, 680)
    if lid in ('l20', 'l21'): S['shake'] = 4
    if lid in ('l26', 'l27', 'l28'): S['zoom'] = lerp(1.6, 1.8, TL.u_of(lid, t)); S['focus'] = (700, 700)
    if 'panel' in SC and SC['panel'][0] <= t < SC['panel'][1]:
        k = ease(min(1, (t-SC['panel'][0])/.5)); S['zoom'] = 1.15; S['focus'] = (860, 640)
        S['screen'].append(lambda cr, k=k: (cr.save(), cr.translate(0, (1-k)*-60), analysis(cr, k), cr.restore()))
    if lid in ('l35', 'l36'): S['screen'].append(lambda cr: analysis(cr, 1))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
