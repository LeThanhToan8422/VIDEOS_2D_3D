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


# ---------------------------------------------------------------- ep02 helpers
import math, random
from characters import hud_panel2


def cam(S, TL, t, cast_x, z0=1.5, z1=1.68, wide=(1.25, 1.4), fy=700):
    """camera: dao dien tu dong (engine/director.py); kieu cu van dung duoc o episodes ep01-ep04 da render"""
    import director; director.cam(S, TL, t, cast_x, z0, z1, wide, fy)


def panel(S, x, y, w, h, title, lines, R=36, warn=False, k=1.0):
    h = R*(4.3+1.3*len(lines))
    def f(cr): cr.save(); cr.translate(0, (1-k)*-60); hud_panel2(cr, x, y, w, h, title, lines, R=R, warn=warn); cr.restore()
    S['screen'].append(f)


def book(cr, x, y, s, rot=0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    rrect(cr, -34, -46, 68, 92, 6); cr.set_source_rgb(*H('#C03A2B')); cr.fill_preserve(); cr.set_source_rgb(.2, .05, .05); cr.set_line_width(3); cr.stroke()
    rrect(cr, -24, -34, 48, 28, 3); cr.set_source_rgb(1, .95, .8); cr.fill()
    cr.set_source_rgb(.2, .05, .05)
    for i in range(3): cr.rectangle(-18, -28+i*8, 36 if i < 2 else 22, 3); cr.fill()
    cr.restore()


def bun(cr, x, y, s, bitten=False):
    cr.save(); cr.translate(x, y); cr.scale(s, s); ell(cr, 0, 0, 34, 28); cr.set_source_rgb(1, .97, .9); cr.fill_preserve(); cr.set_source_rgb(.55, .4, .25); cr.set_line_width(3); cr.stroke()
    for a in (-.6, 0, .6): cr.move_to(math.sin(a)*8, -26); cr.line_to(math.sin(a)*20, -6); cr.stroke()
    if bitten: ell(cr, 26, -10, 15, 13); cr.set_source_rgb(0, 0, 0); cr.set_operator(cairo.OPERATOR_CLEAR); cr.fill(); cr.set_operator(cairo.OPERATOR_OVER)
    cr.restore()


def zap(cr, x, y, s, t=0):
    """yellow electric zigzags radiating from (x,y)"""
    cr.save(); cr.translate(x, y); cr.scale(s, s); r = random.Random(int(t*20))
    for k in range(9):
        a = k*math.pi*2/9+r.uniform(-.2, .2); px, py = 0, 0; cr.move_to(0, 0)
        for j in range(5): px += math.cos(a+r.uniform(-.6, .6))*34; py += math.sin(a+r.uniform(-.6, .6))*34; cr.line_to(px, py)
        cr.set_source_rgba(1, .95, .3, .95); cr.set_line_width(7); cr.stroke_preserve(); cr.set_source_rgba(1, 1, 1, .9); cr.set_line_width(2.5); cr.stroke()
    cr.restore()


def beam(cr, x, y, s, t=0):
    """energy beam heading right from (x,y)"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for w, a in ((46, .25), (26, .55), (10, 1)): cr.move_to(0, 0); cr.line_to(520, math.sin(t*20)*8); cr.set_source_rgba(1, .85, .2, a); cr.set_line_width(w); cr.stroke()
    cr.restore()


def runes(cr, x, y, s, k, t):
    """glowing golden glyph circle (k = intensity 0..1)"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for rr in (150, 105):
        cr.arc(0, 0, rr, 0, 7); cr.set_source_rgba(1, .8, .2, .35+.5*k); cr.set_line_width(5); cr.stroke()
    for i in range(12):
        a = i*math.pi/6+t*(.6 if k > .2 else 0); cr.save(); cr.rotate(a); cr.move_to(105, -14); cr.line_to(122, 0); cr.line_to(105, 14); cr.line_to(140, 0); cr.set_source_rgba(1, .9, .4, .5+.5*k); cr.set_line_width(4); cr.stroke(); cr.restore()
    cr.restore()


def holo_mountain(cr, cx, cy, s, t):
    cr.save(); cr.translate(cx, cy); cr.scale(s, s)
    pts = [(-260, 130), (-120, -60), (-40, 20), (60, -170), (160, -20), (230, 130)]
    cr.move_to(*pts[0]); [cr.line_to(*p) for p in pts[1:]]; cr.close_path(); cr.set_source_rgba(.1, .8, 1, .16); cr.fill_preserve(); cr.set_source_rgba(.3, .95, 1, .95); cr.set_line_width(4); cr.stroke()
    for i in range(1, 6): yy = -170+i*50; cr.move_to(-250, yy); cr.line_to(240, yy); cr.set_source_rgba(.3, .95, 1, .25); cr.set_line_width(2); cr.stroke()
    yy = -170+((t*90) % 300); cr.move_to(-260, yy); cr.line_to(250, yy); cr.set_source_rgba(.7, 1, 1, .9); cr.set_line_width(4); cr.stroke()
    cr.restore()


def glitch(S, t, k=1.0):
    r = random.Random(int(t*12))
    def f(cr):
        for _ in range(int(7*k)):
            cr.set_source_rgba(*(r.choice([(1, .2, .3), (.2, 1, 1), (1, 1, 1)])+(.35,))); cr.rectangle(0, r.uniform(0, HH), W, r.uniform(4, 40)); cr.fill()
    S['screen'].append(f)


def crow(cr, x, y, s, glow=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(-420, 70); cr.line_to(200, 58); cr.set_source_rgb(.18, .11, .07); cr.set_line_width(16); cr.stroke()   # branch
    ell(cr, 0, 0, 62, 42); cr.set_source_rgb(.05, .05, .07); cr.fill()
    poly(cr, [(-58, -4), (-120, 8), (-60, 20)], (.05, .05, .07), 0)
    ell(cr, 52, -34, 30, 26); cr.set_source_rgb(.05, .05, .07); cr.fill()
    poly(cr, [(76, -36), (112, -30), (76, -26)], H('#6a5a2a'), 0)
    if glow > 0: cr.arc(58, -38, 26*glow+6, 0, 7); cr.set_source_rgba(1, .1, .1, .35*glow); cr.fill()
    cr.arc(58, -38, 6+3*glow, 0, 7); cr.set_source_rgba(1, .12, .1, 1); cr.fill()
    cr.restore()


def silhouette(cr, cx, base, h, a):
    cr.save(); cr.translate(cx, base); cr.scale(h/600, h/600)
    cr.move_to(-90, 0); cr.curve_to(-110, -250, -70, -380, 0, -400); cr.curve_to(70, -380, 110, -250, 90, 0); cr.close_path(); cr.set_source_rgba(.02, .02, .04, a); cr.fill()
    cr.arc(0, -460, 62, 0, 7); cr.fill()
    for ex in (-22, 22): cr.arc(ex, -466, 8, 0, 7); cr.set_source_rgba(1, .1, .1, a); cr.fill()
    cr.restore()


def fog(S, a=.5):
    def f(cr):
        for i in range(9):
            cr.arc(200+i*200, 760+((i*37) % 5)*40, 260, 0, 7); cr.set_source_rgba(.75, .78, .85, a*.18); cr.fill()
    S['screen'].append(f)


def bubble(S, cx, cy, r, draw, k=1.0):
    """thought bubble (screen space) with a drawing callback draw(cr, cx, cy, r)"""
    def f(cr):
        if k <= 0: return
        for i, (dx, dy, rr) in enumerate(((-r*.95, r*1.05, 18), (-r*1.15, r*1.4, 28), (-r*1.4, r*1.75, 40))): cr.arc(cx+dx, cy+dy, rr*k, 0, 7); cr.set_source_rgba(1, 1, 1, .95); cr.fill_preserve(); cr.set_source_rgba(.3, .3, .35, 1); cr.set_line_width(4); cr.stroke()
        ell(cr, cx, cy, r*1.25*k, r*k); cr.set_source_rgba(1, 1, 1, .96); cr.fill_preserve(); cr.set_source_rgba(.3, .3, .35, 1); cr.set_line_width(6); cr.stroke()
        if k > .6: draw(cr, cx, cy, r)
    S['screen'].append(f)


def ic_lift(cr, cx, cy, r):
    poly(cr, [(cx-170, cy+90), (cx-90, cy-60), (cx-20, cy-120), (cx+60, cy-70), (cx+150, cy+90)], H('#8A6240'), 5)
    cr.move_to(cx-40, cy+90); cr.line_to(cx-40, cy+10); cr.line_to(cx+10, cy-40); cr.set_source_rgb(.15, .1, .1); cr.set_line_width(10); cr.stroke()
    cr.arc(cx-44, cy-8, 18, 0, 7); cr.fill(); cr.select_font_face('Verdana', 0, 1); cr.set_font_size(40); cr.set_source_rgb(.8, .1, .1); cr.move_to(cx+20, cy-90); cr.show_text('CRÁCK!')


def ic_boom(cr, cx, cy, r):
    pts = []
    for i in range(20): a = i*math.pi/10; rr = 130 if i % 2 == 0 else 62; pts.append((cx-30+math.cos(a)*rr, cy+20+math.sin(a)*rr))
    poly(cr, pts, H('#FF9A1F'), 5); cr.arc(cx-30, cy+20, 40, 0, 7); cr.set_source_rgb(1, .95, .4); cr.fill()
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(42); cr.set_source_rgb(.7, .05, .05); cr.move_to(cx-80, cy-110); cr.show_text('ẦM!!')
    cr.move_to(cx+130, cy-60); cr.line_to(cx+190, cy-110); cr.set_source_rgb(.15, .1, .1); cr.set_line_width(9); cr.stroke(); cr.arc(cx+200, cy-120, 16, 0, 7); cr.fill()


def ic_phone(cr, cx, cy, r):
    rrect(cr, cx-70, cy-120, 140, 230, 18); cr.set_source_rgb(.12, .13, .2); cr.fill()
    rrect(cr, cx-56, cy-100, 112, 150, 8); cr.set_source_rgb(.55, .9, 1); cr.fill()
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(26); cr.set_source_rgb(.05, .2, .3)
    cr.move_to(cx-50, cy-62); cr.show_text('THIÊN ĐÌNH'); cr.move_to(cx-50, cy-28); cr.show_text('CHỜ MÁY...'); cr.set_font_size(30); cr.set_source_rgb(.75, .05, .05); cr.move_to(cx-50, cy+20); cr.show_text('300 NĂM')
    cr.arc(cx, cy+82, 18, 0, 7); cr.set_source_rgb(.3, .8, .4); cr.fill()
