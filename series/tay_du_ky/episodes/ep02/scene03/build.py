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

cfg = dict(dir=HERE, ep='ep02', sc='scene03', bg='ngu_hanh_son', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=560, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=WX, R=125, kw=dict(staff=False), dy=95), sys=dict(fn=system_orb, x=900, orb=True)),
  beats_after={'l1': [('quest', 2.2)]}, head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    orb_for(S, t, TL, ['l1', 'quest', 'l3', 'l5', 'l7', 'l9', 'l11', 'l15', 'l17', 'l19', 'l20', 'l22'])
    S['base']['wukong'] = dict(eyes='closed')
    mx = 560; l13 = SC['l13'][0]
    if t >= l13:
        kk = cl((t-l13)/1.6); mx = lerp(560, 930, ease(kk)); S.setdefault('x', {})['minh'] = mx
        if kk < 1: S['base']['minh'] = dict(pose=walk(t, 8))
    cam(S, TL, t, {'minh': mx, 'wukong': WX})
    if lid is None and t < SC['l1'][0]: S['zoom'] = 1.25; S['focus'] = (860, 650)
    if lid in ('l1',) or ('quest' in SC and SC['quest'][0] <= t < SC['quest'][1]):
        S['zoom'] = 1.2; S['focus'] = (860, 640); kq = ease(cl((t-SC['l1'][0])/.5))
        panel(S, 300, 40, 1320, 700, 'NHIỆM VỤ PHỤ', ['GIẢI PHÓNG ĐỐI TƯỢNG: TÔN NGỘ KHÔNG', 'Độ khó: RẤT CAO', '1. Xác định cấu trúc phong ấn', '2. Tìm phương thức phá giải hợp lệ', '3. Đối tượng tự nguyện chấp nhận giao ước', 'Thưởng: Basic Tech Pack, mở khóa Tech 01, 100 CP', 'CẢNH BÁO: không dùng sức mạnh vật lý'], R=40, k=kq)
    if lid == 'l14':
        tz = t-SC['l14'][0]
        if tz < 1.6: S['items'].append((lambda cr, x, y, s, tz=tz: zap(cr, x, y, s, tz), mx+10, 700, 1.7)); S['shake'] = 9; S['flash'] = .25 if int(tz*14) % 2 == 0 else 0
    if lid in ('l19', 'l20'):
        S['zoom'] = 1.25; S['focus'] = (1000, 640)
        panel(S, 90, 90, 1000, 560, 'PHÂN TÍCH PHONG ẤN', ['Phong ấn chính: Ngũ Hành', 'Năng lượng: Pháp lực cấp cao', 'Khóa phụ: Giao ước + Danh tính', 'Dấu vết bất thường: ???'], R=38, warn=(lid == 'l20'))
        S['screen'].append(lambda cr, t=t: holo_mountain(cr, 1480, 470, 1.1, t))
        if lid == 'l20': glitch(S, t, .7)
    if lid == 'l22' and TL.u_of(lid, t) < .5: glitch(S, t, .5)
    if 'wukong' in S['show']: S['items'].append((rock, WX, 880+55, 1.15))
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
