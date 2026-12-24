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

cfg = dict(dir=HERE, ep='ep03', sc='scene07', bg='village', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=700, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=450, R=125, kw=dict(staff=False), pose='cross'), bajie=dict(fn=bajie, x=1060, R=125, kw=dict(rake=True)), granny=dict(fn=villager, x=1330, R=112, kw=dict(shirt='#6A5A9A', granny=True, hat=False)), sys=dict(fn=system_orb, x=900, R=125, orb=True)),
  beats_after={'l19': [('sign', 2.2)]}, head=[('open', 1.0)], tail=[('end', 1.4)])
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    X = S.setdefault('x', {}); D = S['dy']
    orb_for(S, t, TL, ['l20'])
    l2 = SC['l2'][0]
    if t < l2:
        X['bajie'] = 200; S['items'].append((lambda cr, x, y, s: food_plate(cr, x, y, s, 1.0, True), 1250, 770, .8))
    else:
        kk = cl((t-l2)/.5); X['bajie'] = lerp(200, 1010, ease(kk)); S['base']['bajie'] = dict(pose=run_pose(t, 12)) if kk < 1 else dict(pose='stand')
        full = 1.0 if t < SC['l9'][0] else (.6 if t < SC['l13'][0] else .0)
        S['items'].append((lambda cr, x, y, s, f=full: food_plate(cr, x, y, s, f, True), 1070, 850, 1.0))
        if kk >= 1 and not (lid and TL.LINFO[lid][0] == 'bajie'): D['bajie'] = -7*abs(math.sin(t*11))
    cam(S, TL, t, {'minh': 700, 'wukong': 450, 'bajie': 1030, 'granny': 1330}, wide=(1.15, 1.3))
    if lid == 'l1': S['zoom'] = 1.35; S['focus'] = (1250, 690)
    if lid == 'l2': S['zoom'] = 1.35; S['focus'] = (1050, 700)
    if lid is None and t < l2: S['zoom'] = 1.15; S['focus'] = (850, 660)
    if lid == 'l26': S['base']['minh'] = dict(pose='headhold')
    if lid == 'l20': panel(S, 360, 40, 1200, 460, 'THÀNH VIÊN MỚI', ['Tên: Trư Bát Giới', 'Vai trò: cận chiến, hậu cần', 'Tiêu thụ lương thực: RẤT CAO', 'Độ trung thành: CHƯA XÁC ĐỊNH'], R=38); S['zoom'] = 1.15; S['focus'] = (860, 660)
    if 'sign' in SC and SC['sign'][0] <= t < SC['sign'][1]:
        ks = ease(cl((t-SC['sign'][0])/.4)); st = cl((t-SC['sign'][0]-.8)/.3)
        def paper(cr, ks=ks, st=st):
            cr.save(); cr.translate(960, 540+(1-ks)*500); rrect(cr, -520, -380, 1040, 760, 18); cr.set_source_rgb(.98, .95, .84); cr.fill_preserve(); cr.set_source_rgb(.35, .22, .1); cr.set_line_width(8); cr.stroke()
            cr.select_font_face('Verdana', 0, 1); cr.set_font_size(54); cr.set_source_rgb(.2, .1, .05); cr.move_to(-250, -290); cr.show_text('HỢP ĐỒNG LAO ĐỘNG')
            cr.set_font_size(30)
            for i, tx in enumerate(('Lương: vừa phải', 'Ăn uống: khẩu phần hợp lý', 'Thưởng: tùy nhiệm vụ', 'Chia chiến lợi phẩm theo đóng góp', 'Nghỉ khi bị thương')): cr.move_to(-420, -190+i*62); cr.show_text('- '+tx)
            if st > 0: cr.save(); cr.set_source_rgba(.85, .1, .1, st); stamp(cr, 120, 270, 46, 'TRƯ BÁT GIỚI - ĐÃ KÝ'); cr.restore()
            cr.restore()
        S['screen'].append(paper)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
