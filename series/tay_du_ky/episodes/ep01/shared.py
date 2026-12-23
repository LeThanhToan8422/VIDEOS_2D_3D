"""Helpers shared by ep01 scenes 4-8 (props, overlays)."""
import numpy as np, cairo
from stage import W, HH
from bg import H, rrect, ell, fs, poly
from dialogue import ease, lerp


def rock(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for ox, oy, rx, ry, col in ((-120, 10, 170, 95, '#7A5638'), (90, 0, 190, 105, '#8A6240'), (0, -30, 150, 80, '#9A7048')):
        ell(cr, ox, oy, rx, ry); fs(cr, H(col), 6)
        ell(cr, ox-30, oy-25, rx*.45, ry*.25); cr.set_source_rgba(1, .9, .7, .25); cr.fill()
    cr.restore()


def small_rock(cr, x, y, s, rot=0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    poly(cr, [(-40, 10), (-26, -30), (16, -38), (44, -6), (34, 24), (-18, 30)], H('#8A6240'), 6); cr.restore()


def orb_for(S, t, TL, names):
    v = 0
    for n in names:
        if n in TL.SCHED:
            a, b, _ = TL.SCHED[n]; v = max(v, min(1, max(0, (t-a+.45)/.5))*min(1, max(0, (b+.45-t)/.5)))
    S['orb'] = ease(v)


def tint(S, rgba):
    def f(cr): cr.set_source_rgba(*rgba); cr.rectangle(0, 0, W, HH); cr.fill()
    S['screen'].append(f)


def caption(S, text, a=1.0, y=120, size=44, col=(1, .84, .24)):
    def f(cr):
        cr.select_font_face('Verdana', 0, 1); cr.set_font_size(size); ext = cr.text_extents(text)
        x = (W-ext.width)/2; cr.move_to(x, y); cr.text_path(text); cr.set_source_rgba(.04, .02, .02, a); cr.set_line_width(10); cr.stroke_preserve(); cr.set_source_rgba(*col, a); cr.fill()
    S['screen'].append(f)
