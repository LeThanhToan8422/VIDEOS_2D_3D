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

cfg = dict(dir=HERE, ep='ep02', sc='scene07', bg='ngu_hanh_son', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=900, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=WX, R=125, kw=dict(staff=False), dy=95), sys=dict(fn=system_orb, x=800, orb=True)),
  beats_after={'l7': [('burst', 2.4)], 'l8': [('fly', 2.8)], 'l11': [('reward', 3.0)]}, head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    orb_for(S, t, TL, ['l1', 'l3', 'l5', 'l11', 'reward', 'l13'])
    b0 = SC['burst'][0]; f0, f1 = SC['fly'][:2]; WK = {'x': WX, 'dy': 95}
    tint(S, (1, .5, .15, .12))
    if t < b0:
        k = cl((t-SC['l1'][0])/(SC['l6'][1]-SC['l1'][0])); S['base']['minh'] = dict(pose='point'); S['base']['wukong'] = dict(eyes='closed')
        S['items'].append((rock, WX, 935, 1.15)); S['items'].append((lambda cr, x, y, s, k=k, t=t: runes(cr, x, y, s, k, t), WX, 800, 1.5))
        S['items'].append((lambda cr, x, y, s, t=t: beam(cr, x, y, s, t), 1010, 690, 1.0)) if t > SC['l5'][0] else None
        S['shake'] = 3+9*k if lid else 0
        cam(S, TL, t, {'minh': 900, 'wukong': WX}); S['zoom'] = max(S['zoom'], 1.25)
        if lid == 'l7': S['flash'] = .3+.3*math.sin(t*40)
        if lid is None and t < SC['l1'][0]: S['zoom'] = 1.25; S['focus'] = (1000, 650)
    else:
        S['items'] = [i for i in S['items'] if i[0] is not rock]; tb = t-b0; S.setdefault('x', {})
        kb = ease(cl(tb/.5)); S['x']['minh'] = lerp(900, 330, kb) if t < f0 or True else 330
        S['base']['minh'] = dict(pose='fall', eyes='x' if tb < 1.4 else 'dots', mouth='o', sweat=1)
        S['base']['wukong'] = dict(pose='cheer')
        wy = lerp(95, 0, ease(cl(tb/.8))); wx = WX
        if t >= f0:
            u2 = (t-f0)/(f1-f0)
            if u2 < .45: wy = -1100*ease(u2/.45)
            else: wy = lerp(-1100, 0, ease(cl((u2-.45)/.45))); wx = 760
            if abs(u2-.45) < .06: S['flash'] = .7
        if t >= f1: wx = 760; wy = 0; S['base']['wukong'] = dict(pose='stand')
        S['x']['wukong'] = wx; S['dy']['wukong'] = wy-95
        S['shake'] = max(S['shake'], 16*max(0, 1-tb/1.6)); S['flash'] = max(S['flash'], max(0, 1-tb*2.2))
        if tb < 1.6:
            for i in range(9):
                vx = (-420+i*110); vy = -700-(i % 3)*160; px = WX+vx*tb*1.1; py = 800+vy*tb+1500*tb*tb
                S['items'].append((lambda cr, x, y, s, i=i, tb=tb: small_rock(cr, x, y, s, tb*(3+i)), px, py, 1.2+(i % 3)*.5))
        cam(S, TL, t, {'minh': 330, 'wukong': wx}); S['zoom'] = max(1.2, S['zoom']-.2) if lid is None else S['zoom']
        if lid is None: S['focus'] = (760, 650)
        if t >= SC['l12'][0]: S['base']['minh'] = dict(pose='cheer')
        if t < f1 and lid is None and t >= f0: S['zoom'] = 1.1; S['focus'] = (860, 520)
    if lid == 'l11' or ('reward' in SC and SC['reward'][0] <= t < SC['reward'][1]):
        S['zoom'] = 1.2; S['focus'] = (860, 640)
        panel(S, 220, 30, 1480, 600, 'NHIỆM VỤ HOÀN THÀNH', ['Basic Tech Pack: Đã nhận', 'CP: +100', 'Nhánh Tech cấp 01: Đã mở khóa', 'Bộ dụng cụ chế tạo cơ bản', 'Nguồn năng lượng dự phòng', 'Bản thiết kế thiết bị trinh sát cấp thấp'], R=38, k=ease(cl((t-SC['l11'][0])/.4)))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
