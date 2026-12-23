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
cfg = dict(dir=HERE, sc='scene07', bg='ngu_hanh_son', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=560, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=WX, R=125, kw=dict(staff=False), dy=95), sys=dict(fn=system_orb, x=860, orb=True)),
  beats_after={'l1': [('quest', 3.2)], 'l33': [('boom', 1.8)]}, head=[('open', 1.4)], tail=[('end', 1.6)])
def questpanel(cr):
    hud_panel2(cr, 400, 70, 1120, 600, 'HIDDEN QUEST 001-A', ['THU PHỤC TỀ THIÊN ĐẠI THÁNH', '- Thiết lập thỏa thuận hợp tác với Ngộ Không', '- Không sử dụng vũ lực', '- Không tiết lộ thân phận xuyên không', 'Phần thưởng: Basic Tech Pack', 'Thất bại: Mất cơ hội hợp tác'], R=36)
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    orb_for(S, t, TL, ['l1', 'quest', 'l3', 'l5', 'l7', 'l9', 'l11', 'l18'])
    S['items'].append((rock, WX, 880+55, 1.15))
    tint(S, (1, .35, .1, .13))
    S['base']['minh'] = dict(pose='stand'); who = TL.LINFO[lid][0] if lid else None
    if lid: S['zoom'] = lerp(1.5, 1.68, TL.u_of(lid, t)); S['focus'] = (WX-40, 700) if who == 'wukong' else (560, 700)
    if lid in ('l1', 'l3', 'l5', 'l7', 'l9', 'l11', 'l18'): S['zoom'] = 1.25; S['focus'] = (860, 660)
    if lid is None and t < SC['l1'][0]: S['zoom'] = lerp(1.1, 1.25, u('open')); S['focus'] = (860, 660)
    if 'quest' in SC and SC['quest'][0] <= t < SC['quest'][1]:
        k = ease(min(1, (t-SC['quest'][0])/.5)); S['zoom'] = 1.15; S['focus'] = (860, 640); S['screen'].append(lambda cr, k=k: (cr.save(), cr.translate(0, (1-k)*-60), questpanel(cr), cr.restore()))
    if lid in ('l30', 'l32'):
        S['shake'] = 6; S['screen'].append(lambda cr: (cr.set_source_rgba(1, .85, .2, .18), cr.rectangle(0, 0, W, HH), cr.fill()))
    if lid == 'l33':
        k = TL.u_of(lid, t); S.setdefault('x', {})['minh'] = lerp(560, 330, ease(k)); S['base']['minh'] = dict(pose=walk(t, 9) if False else ('run_a' if int(t*8) % 2 == 0 else 'run_b'))
    if 'boom' in SC and SC['boom'][0] <= t < SC['boom'][1]:
        uu = u('boom'); S['zoom'] = 1.3; S['focus'] = (520, 720); S.setdefault('x', {})['minh'] = 330+uu*40
        S['base']['minh'] = dict(pose='fall', eyes='x' if uu > .3 else 'shock', mouth='o'); S['shake'] = 14*(1-uu)
        fy = lerp(-100, 880, min(1, uu*3)**1.5); S['items'].append((lambda cr, x, y, s: small_rock(cr, x, y, s, uu*5), 470, fy, 1.6))
        S['flash'] = max(0, .8-uu*6) if uu < .14 else 0
    if SC.get('boom') and t >= SC['boom'][1]:
        S['base']['minh'] = dict(pose='fall', eyes='dots', mouth='flat', sweat=1); S.setdefault('x', {})['minh'] = 370; S['items'].append((lambda cr, x, y, s: small_rock(cr, x, y, s, 5), 470, 880, 1.6))
        S['zoom'] = 1.4; S['focus'] = (520, 740)
    if t >= SC['end'][0]: S['fade'] = ease(u('end'))
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
