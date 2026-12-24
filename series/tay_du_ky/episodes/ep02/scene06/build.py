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

cfg = dict(dir=HERE, ep='ep02', sc='scene06', bg='ngu_hanh_son', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=520, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=WX, R=125, kw=dict(staff=False), dy=95), sys=dict(fn=system_orb, x=860, orb=True)),
  beats_after={'l34': [('contract', 2.4)]}, head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    orb_for(S, t, TL, ['l1', 'l3', 'l5', 'l7', 'l9', 'l11', 'l13', 'l15', 'l17', 'l19', 'l34', 'contract'])
    tint(S, (.9, .3, .25, .17)); cam(S, TL, t, {'minh': 520, 'wukong': WX})
    if lid is None and t < SC['l1'][0]: S['zoom'] = 1.3; S['focus'] = (860, 650)
    if lid in ('l1', 'l3', 'l5', 'l7'):
        S['zoom'] = 1.25; S['focus'] = (1000, 650); S['screen'].append(lambda cr, t=t: (holo_mountain(cr, 1560, 250, .7, t), runes(cr, 1560, 250, 1.0, .3, t)))
    if lid in ('l27', 'l28'): S['base']['minh'] = dict(pose='point')
    if lid in ('l22', 'l23', 'l24', 'l26'): S['zoom'] = 1.6
    if lid in ('l29', 'l31', 'l32'): S['focus'] = (WX-60, 650)
    if lid == 'l34' or ('contract' in SC and SC['contract'][0] <= t < SC['contract'][1]):
        S['zoom'] = 1.2; S['focus'] = (860, 640); panel(S, 300, 60, 1320, 470, 'GIAO ƯỚC ĐỒNG HÀNH', ['ĐƯỢC XÁC NHẬN', 'ĐỐI TƯỢNG: TÔN NGỘ KHÔNG', 'TRẠNG THÁI: TỰ NGUYỆN', 'BẮT ĐẦU CHUYỂN ĐỔI PHONG ẤN'], R=42, k=ease(cl((t-SC['l34'][0])/.4)))
    if 'wukong' in S['show']: S['items'].append((rock, WX, 880+55, 1.15))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
