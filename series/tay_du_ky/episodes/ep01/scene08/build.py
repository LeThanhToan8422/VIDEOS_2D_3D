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
cfg = dict(dir=HERE, sc='scene08', bg='ngu_hanh_son', feet=880, LINES=LINES, KIND=KIND,
  cast=dict(minh=dict(fn=tang, x=560, R=125, kw=dict(staff=True)), wukong=dict(fn=wukong, x=WX, R=125, kw=dict(staff=False), dy=95)),
  beats_after={'l11': [('anomaly', 4.2)], 'l12': [('black', .8), ('title', 2.0)]}, head=[('open', 1.6)], tail=[('end', 1.8)])
def anomaly(cr):
    hud_panel2(cr, 330, 60, 1260, 680, 'WESTWARD SYSTEM  //  ANOMALY', ['TIMELINE UNSTABLE', 'Unexpected host behavior detected.', 'ORIGINAL TIMELINE: ACTIVE', 'CURRENT TIMELINE: DEVIATION DETECTED', 'UNKNOWN MEMORY FRAGMENT FOUND...', 'LÊ MINH   HOST ID MATCH: 100%'], R=38, warn=True)
def titlecard(cr, a):
    cr.set_source_rgba(0, 0, 0, 1); cr.rectangle(0, 0, W, HH); cr.fill()
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(66); s = 'TẬP 02: LÃO TÔN KHÔNG CẦN SƯ PHỤ!'; e = cr.text_extents(s)
    cr.move_to((W-e.width)/2, 520); cr.text_path(s); cr.set_source_rgba(.04, .02, .02, a); cr.set_line_width(10); cr.stroke_preserve(); cr.set_source_rgba(1, .84, .24, a); cr.fill()
def stage(S, t, TL, u):
    SC = TL.SCHED; lid = S['lid']; n = int(lid[1:]) if lid else 0
    S['base']['minh'] = dict(pose='stand'); who = TL.LINFO[lid][0] if lid else None
    tint(S, (1, .35, .1, .12))
    if lid and n <= 11: S['zoom'] = lerp(1.5, 1.35, min(1, (t-SC['l1'][0])/(SC['l11'][1]-SC['l1'][0]))); S['focus'] = (WX-40, 700) if who == 'wukong' else (560, 700)
    if t < SC['l1'][0]: S['zoom'] = lerp(1.9, 1.5, u('open')); S['focus'] = (700, 700)
    if lid and n >= 7 and n <= 11:
        k = ease(min(1, max(0, (t-SC['l7'][0])/(SC['l11'][1]-SC['l7'][0])))); S.setdefault('x', {})['minh'] = lerp(560, 330, k)
        S['base']['minh'] = dict(pose=walk(t, 6) if k < .95 else 'cheer')
        S['zoom'] = lerp(1.4, 1.1, k); S['focus'] = (760, 680)
    if lid == 'l11': S['base']['minh'] = dict(pose='point'); S.setdefault('x', {})['minh'] = 330
    if 'anomaly' in SC and SC['anomaly'][0] <= t < SC['anomaly'][1]:
        k = ease(min(1, (t-SC['anomaly'][0])/.5)); S['zoom'] = 1.1; S['focus'] = (760, 680)
        S['base']['minh'] = dict(pose='stand'); S.setdefault('x', {})['minh'] = 330
        S['screen'].append(lambda cr: (cr.set_source_rgba(0, 0, 0, .55), cr.rectangle(0, 0, W, HH), cr.fill()))
        if int(t*14) % 11 != 0: S['screen'].append(lambda cr, k=k: (cr.save(), cr.translate(0, (1-k)*-50), anomaly(cr), cr.restore()))
    if lid == 'l12': S['screen'].append(lambda cr: (cr.set_source_rgba(0, 0, 0, .7), cr.rectangle(0, 0, W, HH), cr.fill())); S['screen'].append(lambda cr: anomaly(cr))
    if 'black' in SC and t >= SC['black'][0]:
        S['screen'].append(lambda cr: (cr.set_source_rgba(0, 0, 0, 1), cr.rectangle(0, 0, W, HH), cr.fill()))
    if 'title' in SC and t >= SC['title'][0]:
        a_ = ease(min(1, (t-SC['title'][0])/.5)); S['screen'].append(lambda cr, a_=a_: titlecard(cr, a_))
    if t >= SC['end'][0]:
        S['screen'].append(lambda cr: (cr.set_source_rgba(0, 0, 0, 1), cr.rectangle(0, 0, W, HH), cr.fill()))
        S['screen'].append(lambda cr: (cr.select_font_face('Verdana', 0, 1), cr.set_font_size(60), cr.move_to(780, 560), cr.set_source_rgba(1, 1, 1, 1), cr.show_text('HẾT TẬP 01')))
    if t < SC['l1'][0]: pass
NS = play.run(dict(cfg, stage=stage))

if __name__ == '__main__':
    play.main(NS)
