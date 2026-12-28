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
from chibi import INK, stroke_curve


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


# ---------------------------------------------------------------- ep03 props
def hammock_front(cr, x, y, s):
    """front fabric of the village hammock (same curve as the background) so Bat Gioi seems to lie IN it"""
    x0, y0, x1, y1, sag = 1300, 690, 1782, 700, 60
    cr.new_path(); cr.move_to(x0+(x1-x0)*.12, y0+sag*.55); cr.curve_to(x0+(x1-x0)*.2, y0+sag*1.5, x1-(x1-x0)*.2, y1+sag*1.5, x1-(x1-x0)*.12, y1+sag*.55)
    cr.set_source_rgb(*INK); cr.set_line_width(40); cr.stroke_preserve(); cr.set_source_rgb(*H('#E5604A')); cr.set_line_width(32); cr.stroke_preserve()
    cr.set_source_rgb(*H('#FFE9B8')); cr.set_line_width(32); cr.set_dash([12, 22]); cr.stroke_preserve(); cr.set_dash([])

def drumstick(cr, x, y, s, rot=0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    ell(cr, 0, 0, 34, 24); fs(cr, H('#C6732A'), 4); rrect(cr, 24, -7, 46, 14, 6); fs(cr, H('#F6EEDC'), 3); ell(cr, 72, -9, 8, 8); fs(cr, H('#F6EEDC'), 3); ell(cr, 72, 9, 8, 8); fs(cr, H('#F6EEDC'), 3)
    ell(cr, -10, -8, 12, 6, -.4); cr.set_source_rgba(1, .85, .6, .5); cr.fill(); cr.restore()

def food_plate(cr, x, y, s, full=1.0, big=False):
    cr.save(); cr.translate(x, y); cr.scale(s, s); ell(cr, 0, 0, 70*(1.5 if big else 1), 16*(1.5 if big else 1)); fs(cr, H('#F4F0E6'), 4)
    if full > .05:
        for i, c in enumerate(('#C6732A', '#E8C66A', '#F6EEDC', '#B85A2A', '#7BA05B', '#E8C66A', '#C6732A')[:7 if big else 4]):
            ell(cr, (-36+i*12)*(1.4 if big else 1)*1.0, -12-(i % 2)*8, 16, 12); fs(cr, H(c), 3)
    cr.restore()

def smell(cr, x, y, s, ang, t):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    for k in range(3):
        cr.new_path(); cr.move_to(0, k*14-14)
        for i in range(1, 13): cr.line_to(i*12, k*14-14+math.sin(i*.9+t*9+k)*7)
        cr.set_source_rgba(1, .95, .5, .85-k*.15); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    cr.restore()

def staff_big(cr, x, y, s, ang, L=1.0):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    for w, col in ((30, INK), (22, H('#C8232C'))): cr.move_to(0, 0); cr.line_to(0, -420*L); cr.set_source_rgb(*col); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    for yy in (-30, -400*L): rrect(cr, -17, yy-14, 34, 28, 6); fs(cr, H('#F5C842'), 4)
    cr.restore()

def jar(cr, x, y, s, splash=0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.new_path(); cr.move_to(-36, -70); cr.curve_to(-70, -40, -60, 0, -34, 0); cr.line_to(34, 0); cr.curve_to(60, 0, 70, -40, 36, -70); cr.close_path(); fs(cr, H('#A8643A'), 4)
    ell(cr, 0, -70, 36, 10); fs(cr, H('#5A8FB0'), 3)
    if splash > 0:
        for k in range(9): a = -math.pi/2+(k-4)*.3; ell(cr, math.cos(a)*100*splash, -70+math.sin(a)*120*splash, 8, 8); cr.set_source_rgba(.5, .8, 1, .9); cr.fill()
    cr.restore()

def hay(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    poly(cr, [(-130, 0), (-100, -80), (-40, -130), (40, -130), (100, -80), (130, 0)], H('#E8C75A'), 5)
    r = random.Random(2)
    for i in range(30): xx = r.uniform(-110, 110); cr.new_path(); cr.move_to(xx, -r.uniform(10, 110)); cr.line_to(xx+r.uniform(-14, 14), -r.uniform(10, 110)); cr.set_source_rgba(.6, .45, .1, .6); cr.set_line_width(3); cr.stroke()
    cr.restore()

def dark_hands(cr, x, y, s, k, t):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ell(cr, 0, 0, 110*k, 22*k); cr.set_source_rgba(.05, .02, .1, .85); cr.fill()
    for sx in (-1, 1):
        cr.new_path(); cr.move_to(sx*60, 0)
        for i in range(1, 6): cr.line_to(sx*(60-i*6)+math.sin(t*10+i+sx)*6, -i*26*k)
        cr.set_source_rgba(.08, .03, .15, .95); cr.set_line_width(26); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        for f in range(4): ex = sx*(30+f*6); ey = -135*k-f*4; cr.new_path(); cr.move_to(sx*30, -130*k); cr.line_to(ex+sx*6, ey-22*k); cr.set_source_rgba(.08, .03, .15, .95); cr.set_line_width(9); cr.stroke()
    cr.restore()

def talisman(cr, x, y, s, rot=0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s); rrect(cr, -22, -40, 44, 80, 4); fs(cr, H('#161018'), 3)
    cr.set_source_rgb(.9, .15, .15); cr.set_line_width(4)
    for yy in (-24, -4, 16): cr.move_to(-12, yy); cr.line_to(12, yy+5); cr.stroke()
    cr.restore()

def bolt(cr, x1, y1, x2, y2, t):
    r = random.Random(int(t*16)); cr.new_path(); cr.move_to(x1, y1)
    for i in range(1, 9): u = i/9; cr.line_to(x1+(x2-x1)*u+r.uniform(-20, 20), y1+(y2-y1)*u+r.uniform(-24, 24))
    cr.line_to(x2, y2); cr.set_source_rgba(1, .95, .3, .95); cr.set_line_width(7); cr.stroke_preserve(); cr.set_source_rgb(1, 1, 1); cr.set_line_width(2.5); cr.stroke()

def sack_big(cr, x, y, s, rot=0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s*1.6, s*1.6)
    cr.new_path(); cr.move_to(-42, 0); cr.curve_to(-60, -40, -42, -75, -20, -86); cr.line_to(20, -86); cr.curve_to(42, -75, 60, -40, 42, 0); cr.close_path(); fs(cr, H('#CDB98A'), 4)
    stroke_curve(cr, [(-22, -84), (0, -74), (22, -84)], 5, (.45, .3, .15)); cr.restore()

def stamp(cr, x, y, s, text):
    cr.save(); cr.translate(x, y); cr.rotate(-.12); cr.select_font_face('Verdana', 0, 1); cr.set_font_size(s)
    e = cr.text_extents(text); cr.rectangle(-e.width/2-20, -e.height-14, e.width+40, e.height+34); cr.set_source_rgba(.85, .1, .1, .9); cr.set_line_width(8); cr.stroke()
    cr.move_to(-e.width/2, 0); cr.show_text(text); cr.restore()


# ---------------------------------------------------------------- ep04 props
def raft(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for i in range(6):
        rrect(cr, -150+i*50, -14, 46, 34, 14); fs(cr, H(['#8A5A2E', '#9A6A38'][i % 2]), 4)
    for sx in (-120, 120): rrect(cr, sx-4, -40, 8, 30, 3); fs(cr, H('#6A4425'), 3)
    cr.restore()


def wave_strip(cr, x0, x1, y, t, h=34, a=.92):
    cr.new_path(); cr.move_to(x0, y+h)
    for i in range(0, int(x1-x0)+1, 20): cr.line_to(x0+i, y+math.sin((x0+i)*.03+t*4)*6)
    cr.line_to(x1, y+h); cr.close_path(); cr.set_source_rgba(.35, .75, .92, a); cr.fill_preserve(); cr.set_source_rgba(1, 1, 1, .8); cr.set_line_width(4); cr.stroke()


def splash2(cr, x, y, k, s=1.0):
    """k 0..1 splash burst (blue droplets + ring)"""
    if k <= 0 or k >= 1: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for i in range(12):
        a = -math.pi*(i+.5)/12; d = 160*k; ell(cr, math.cos(a)*d, math.sin(a)*d*1.4+k*k*60, 11*(1-k)+3, 11*(1-k)+3); cr.set_source_rgba(.6, .9, 1, .95*(1-k)); cr.fill()
    ell(cr, 0, 0, 40+150*k, 10+24*k); cr.set_source_rgba(1, 1, 1, .8*(1-k)); cr.set_line_width(6); cr.stroke()
    cr.restore()


def waterwall(cr, x, y, s, t, k=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.new_path(); cr.move_to(-80, 0)
    cr.line_to(-80, -420*k)
    for i in range(0, 17):
        xx = -80+i*10; cr.line_to(xx, -420*k+math.sin(i*.9+t*8)*16)
    cr.line_to(80, 0); cr.close_path(); cr.set_source_rgba(.3, .7, .95, .82); cr.fill_preserve(); cr.set_source_rgba(1, 1, 1, .9); cr.set_line_width(5); cr.stroke()
    for i in range(5): stroke_curve(cr, [(-60+i*30, -30), (-50+i*30, -200*k), (-60+i*30, -380*k)], 4, (1, 1, 1))
    cr.restore()


def conch(cr, x, y, s, rot=0, glow=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    if glow > 0:
        g = cairo.RadialGradient(0, 0, 4, 0, 0, 90); g.add_color_stop_rgba(0, .4, 1, 1, .85*glow); g.add_color_stop_rgba(1, .4, 1, 1, 0); cr.arc(0, 0, 90, 0, 7); cr.set_source(g); cr.fill()
    poly(cr, [(-50, 12), (-30, -26), (30, -38), (62, 0), (30, 30), (-30, 28)], H('#F2D9B8'), 5)
    for i in range(3): stroke_curve(cr, [(-26+i*20, -24+i*3), (-18+i*20, 24)], 3, (.7, .45, .3))
    ell(cr, -52, 14, 14, 18); fs(cr, H('#C8704A'), 4)
    cr.restore()


def holo_war(cr, x, y, s, t, k=1.0):
    """gold hologram of an ancient battle (rows of heavenly soldiers + a general with a crescent staff)"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -330, -200, 660, 400, 18); cr.set_source_rgba(1, .85, .3, .16*k); cr.fill_preserve(); cr.set_source_rgba(1, .85, .3, .9*k); cr.set_line_width(5); cr.stroke()
    for r in range(3):
        for i in range(9):
            sx = -280+i*70+(r % 2)*30; sy = 40+r*50; cr.set_source_rgba(1, .86, .35, (.85-r*.2)*k)
            ell(cr, sx, sy-34, 11, 11); cr.fill(); rrect(cr, sx-12, sy-22, 24, 40, 5); cr.fill(); stroke_curve(cr, [(sx+14, sy-40), (sx+14, sy+16)], 3, (1, .86, .35))
    cr.set_source_rgba(1, .95, .6, k); ell(cr, 0, -70, 20, 20); cr.fill(); rrect(cr, -22, -48, 44, 70, 8); cr.fill()
    stroke_curve(cr, [(40, -120), (40, 30)], 6, (1, .95, .6)); cr.new_path(); cr.arc(40, -126, 22, math.pi*.1, math.pi*.9); cr.set_line_width(7); cr.stroke()
    for i in range(10): yy = -190+((i*37+t*90) % 380); cr.rectangle(-330, yy, 660, 2); cr.set_source_rgba(1, .9, .5, .18*k); cr.fill()
    cr.restore()


def shield_ring(cr, x, y, k, t, R=330):
    """dark-gold rune barrier dome around (x,y) feet"""
    if k <= 0: return
    cr.save(); cr.translate(x, y); r = R*k
    g = cairo.RadialGradient(0, -r*.35, r*.2, 0, -r*.35, r); g.add_color_stop_rgba(0, .8, .6, .1, .02); g.add_color_stop_rgba(.8, .85, .62, .12, .22); g.add_color_stop_rgba(1, 1, .78, .2, .6)
    cr.new_path(); cr.save(); cr.scale(1, 1.1); cr.arc(0, 0, r, math.pi, 2*math.pi); cr.restore(); cr.close_path(); cr.set_source(g); cr.fill()
    cr.new_path(); cr.save(); cr.scale(1, 1.1); cr.arc(0, 0, r, math.pi, 2*math.pi); cr.restore(); cr.set_source_rgba(1, .85, .3, .95); cr.set_line_width(6); cr.stroke()
    for i in range(7):
        a = math.pi+(i+.5)*math.pi/7+math.sin(t*2)*.02; px = math.cos(a)*r*.86; py = math.sin(a)*r*.95
        ell(cr, px, py, 16, 16); cr.set_source_rgba(1, .85, .3, .9); cr.set_line_width(3); cr.stroke(); stroke_curve(cr, [(px-8, py), (px+8, py)], 3, (1, .85, .3)); stroke_curve(cr, [(px, py-8), (px, py+8)], 3, (1, .85, .3))
    cr.restore()


def crack(cr, x, y, s, k=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for sx, pts in ((1, [(0, 0), (80, 8), (150, -4), (240, 14), (330, 4)]), (-1, [(0, 0), (-70, 10), (-150, 0), (-230, 16)])):
        cr.new_path(); cr.move_to(0, 0)
        n = max(1, int(len(pts)*k))
        for p_ in pts[1:n+1]: cr.line_to(*p_)
        cr.set_source_rgb(*INK); cr.set_line_width(12); cr.stroke_preserve(); cr.set_source_rgb(.45, .3, .15); cr.set_line_width(4); cr.stroke()
    cr.restore()


def water_spear(cr, x1, y1, x2, y2, t, k=1.0):
    ang = math.atan2(y2-y1, x2-x1); L = math.hypot(x2-x1, y2-y1)*k
    cr.save(); cr.translate(x1, y1); cr.rotate(ang)
    cr.new_path(); cr.move_to(0, -26); cr.line_to(L-70, -26); cr.line_to(L, 0); cr.line_to(L-70, 26); cr.line_to(0, 26); cr.close_path()
    cr.set_source_rgba(.3, .72, .95, .85); cr.fill_preserve(); cr.set_source_rgba(1, 1, 1, .95); cr.set_line_width(5); cr.stroke()
    for i in range(6): stroke_curve(cr, [(i*(L/6), -10+math.sin(t*9+i)*8), (i*(L/6)+40, 10)], 3, (1, 1, 1))
    cr.restore()


def water_ring(cr, x, y, s, t):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for i, yy in enumerate((-20, -80, -140)):
        ell(cr, 0, yy, 70-i*4, 16); cr.set_source_rgba(.4, .8, 1, .85); cr.set_line_width(9); cr.stroke(); ell(cr, math.sin(t*6+i)*6, yy, 70-i*4, 16); cr.set_source_rgba(1, 1, 1, .8); cr.set_line_width(3); cr.stroke()
    cr.restore()


def metal_box(cr, x, y, s, t, glow=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    g = cairo.RadialGradient(0, -50, 10, 0, -50, 260); g.add_color_stop_rgba(0, .3, .9, 1, .5*glow); g.add_color_stop_rgba(1, .3, .9, 1, 0); cr.arc(0, -50, 260, 0, 7); cr.set_source(g); cr.fill()
    ell(cr, 0, 6, 150, 16); cr.set_source_rgba(0, 0, 0, .35); cr.fill()
    rrect(cr, -110, -110, 220, 110, 10); fs(cr, H('#5A6772'), 5); rrect(cr, -110, -130, 220, 36, 10); fs(cr, H('#77848F'), 5)
    for sx in (-80, 80): rrect(cr, sx-8, -128, 16, 128, 3); cr.set_source_rgb(*H('#3E4851')); cr.fill()
    ell(cr, 0, -60, 34, 34); cr.set_source_rgba(.4, 1, 1, .5+.4*glow*(.5+.5*math.sin(t*5))); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(30); cr.set_source_rgb(*INK); cr.move_to(-14, -49); cr.show_text('W')
    cr.restore()


# ---------------------------------------------------------------- ep06 helpers
from characters import drone as _drone


def drone_item(cr, x, y, s, t=0.0, dmg=0.0, tilt=0.0): _drone(cr, x, y, s, t, dmg, tilt)


def mats(cr, x, y, s, built=0.0, t=0.0):
    """cloth with drone materials; built 0..1 fades the parts into a finished drone"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ell(cr, 0, 12, 330, 46); cr.set_source_rgba(0, 0, 0, .18); cr.fill()
    rrect(cr, -300, -14, 600, 38, 10); fs(cr, H('#B8402E'), 5)
    if built < 1:
        a = 1-built
        cr.push_group()
        for i in range(4): stroke_curve(cr, [(-250+i*34, -26-i*3), (-140+i*34, -34+i*2)], 14, INK); stroke_curve(cr, [(-250+i*34, -26-i*3), (-140+i*34, -34+i*2)], 8, H('#C9A25A'))
        ell(cr, -20, -26, 36, 9); fs(cr, H('#8A6A32'), 3)
        for k in range(3): stroke_curve(cr, [(40+k*8, -18), (80+k*14, -30+k*6), (120+k*8, -20)], 5, H('#D18A4A'))
        for i in range(3): ell(cr, 180+i*40, -22, 22, 6, i*.5); cr.set_source_rgb(*H('#C9CFD6')); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(3); cr.stroke()
        poly(cr, [(250, -20), (264, -34), (278, -20), (264, -6)], H('#6FF0DA'), 3)
        rrect(cr, -90, -22, 50, 14, 4); fs(cr, H('#E3D0A0'), 3)
        cr.pop_group_to_source(); cr.paint_with_alpha(a)
    if built > 0:
        cr.save(); cr.translate(0, -95); cr.scale(1.0, 1.0); cr.push_group(); _drone(cr, 0, 0, 1.0, t, 0, 0); cr.pop_group_to_source(); cr.paint_with_alpha(min(1, built)); cr.restore()
    cr.restore()


def wheel_icon(cr, cx, cy, r):
    ell(cr, cx, cy, r*.6, r*.6); cr.set_source_rgb(*H('#3A3A44')); cr.set_line_width(14); cr.stroke()
    for i in range(6):
        a = i*math.pi/3; stroke_curve(cr, [(cx, cy), (cx+math.cos(a)*r*.3, cy+math.sin(a)*r*.3), (cx+math.cos(a)*r*.45, cy+math.sin(a)*r*.45), (cx+math.cos(a)*r*.6, cy+math.sin(a)*r*.6)], 5, (.3, .3, .35))
    ell(cr, cx, cy, r*.1, r*.1); cr.set_source_rgb(.3, .3, .35); cr.fill()


def drone_icon(cr, cx, cy, r): _drone(cr, cx, cy, r*.0075, 0.3, 0, 0)


def chess(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ell(cr, 0, 30, 130, 14); cr.set_source_rgba(0, 0, 0, .25); cr.fill()
    rrect(cr, -110, -60, 220, 90, 8); fs(cr, H('#C8924A'), 5)
    for i in range(6):
        for j in range(2):
            if (i+j) % 2: rrect(cr, -105+i*35, -55+j*40, 35, 40, 0); cr.set_source_rgba(.25, .15, .08, .7); cr.fill()
    for (px, py, c) in ((-70, -35, '#B02A2A'), (0, -30, '#111111'), (60, -38, '#B02A2A'), (30, 5, '#111111')): ell(cr, px, py, 12, 12); fs(cr, H(c), 3)
    cr.restore()


def bell(cr, x, y, s, swing=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(swing); cr.scale(s, s)
    stroke_curve(cr, [(0, -80), (0, -50), (0, -30), (0, -20)], 6, INK)
    cr.new_path(); cr.move_to(-40, 40); cr.curve_to(-40, -20, 40, -20, 40, 40); cr.close_path(); fs(cr, H('#D9A82E'), 5)
    ell(cr, 0, 46, 14, 12); fs(cr, H('#8A6A22'), 4)
    cr.restore()


def cloud_ride(cr, x, y, s, col=(1, 1, 1)):
    for dx, dy, rx, ry in ((0, 0, 120, 34), (-60, -10, 60, 34), (50, -16, 70, 38), (0, -26, 56, 32)):
        ell(cr, x+dx*s, y+dy*s, rx*s, ry*s); cr.set_source_rgb(*col); cr.fill_preserve(); cr.set_source_rgba(.1, .1, .2, .8); cr.set_line_width(4); cr.stroke()


def yao_slash(cr, x, y, s, t, k=1.0):
    for i in range(3):
        a = 1-i*.28
        cr.new_path(); cr.arc(x-i*40*s, y, (180-i*18)*s, -.95, .95); cr.set_source_rgba(.08, .04, .14, .8*a*k); cr.set_line_width((26-i*6)*s); cr.stroke()
        cr.new_path(); cr.arc(x-i*40*s, y, (180-i*18)*s, -.95, .95); cr.set_source_rgba(.6, .3, .9, .7*a*k); cr.set_line_width(5*s); cr.stroke()


def cam_view(S, kind, t, k=1.0, x=1250, y=60, w=600, h=360, noise=0.0, lens='REC'):
    """inset 'drone camera' monitor (screen space)"""
    def f(cr):
        if k <= 0: return
        cr.save(); cr.translate(0, (1-k)*-80)
        rrect(cr, x-14, y-14, w+28, h+28, 22); cr.set_source_rgb(*H('#171A22')); cr.fill_preserve(); cr.set_source_rgb(*H('#6FF0DA')); cr.set_line_width(5); cr.stroke()
        cr.save(); rrect(cr, x, y, w, h, 12); cr.clip()
        g = cairo.LinearGradient(0, y, 0, y+h); g.add_color_stop_rgb(0, .45, .72, .95); g.add_color_stop_rgb(1, .92, .95, .85); cr.set_source(g); cr.paint()
        if kind == 'heads':
            for hx, hy, hr, nm in ((x+w*.5, y+h*.52, 120, 1), (x+w*.18, y+h*.78, 72, 2), (x+w*.82, y+h*.8, 70, 0)):
                ell(cr, hx, hy, hr, hr*.92); fs(cr, H('#F2D2A8') if nm == 1 else (H('#F0B050') if nm == 2 else H('#F0A8B0')), 4)
                for sx_ in (-1, 1): ell(cr, hx+sx_*hr*.3, hy+hr*.22, hr*.1, hr*.12); cr.set_source_rgb(*INK); cr.fill()
                if nm == 1: ell(cr, hx, hy-hr*.55, hr*.35, hr*.12); cr.set_source_rgba(1, 1, 1, .6); cr.fill()
        elif kind in ('valley', 'tower', 'shot'):
            poly(cr, [(x, y+h*.7), (x+w*.2, y+h*.42), (x+w*.35, y+h*.6), (x+w*.5, y+h*.3), (x+w*.7, y+h*.58), (x+w*.85, y+h*.36), (x+w, y+h*.6), (x+w, y+h), (x, y+h)], H('#8F9CC4'), 4)
            poly(cr, [(x+w*.3, y+h*.7), (x+w*.5, y+h*.18), (x+w*.7, y+h*.34), (x+w*.88, y+h*.12), (x+w, y+h*.4), (x+w, y+h*.8), (x+w*.3, y+h*.8)], H('#3C3450'), 4)
            ell(cr, x+w*.62, y+h*.5, w*.4, 34); cr.set_source_rgba(.05, .04, .1, .55); cr.fill()
            rrect(cr, x+w*.56, y+h*.56, w*.22, h*.34, 4); fs(cr, H('#241E30'), 3); rrect(cr, x+w*.62, y+h*.66, w*.1, h*.24, 3); cr.set_source_rgb(.05, .04, .08); cr.fill(); ell(cr, x+w*.67, y+h*.53, 20, 16); fs(cr, H('#15121E'), 3)
            if kind in ('tower', 'shot'):
                rrect(cr, x+w*.2, y+h*.4, 50, 120, 4); fs(cr, H('#6A4630'), 4); poly(cr, [(x+w*.2-8, y+h*.42), (x+w*.2+25, y+h*.3), (x+w*.2+58, y+h*.42)], H('#2E2A3C'), 3)
                for dx in (-10, 30): ell(cr, x+w*.2+20+dx, y+h*.72, 14, 16); fs(cr, H('#7B5AA0'), 3)
            if kind == 'shot': yao_slash(cr, x+w*.7, y+h*.5, .7, t, k)
        elif kind == 'static': pass
        if noise > 0:
            r = random.Random(int(t*20))
            for _ in range(int(40*noise)): yy = r.uniform(y, y+h); cr.rectangle(x, yy, w, r.uniform(2, 14)); cr.set_source_rgba(1, 1, 1, r.uniform(.1, .5)); cr.fill()
            for _ in range(int(160*noise)): cr.rectangle(r.uniform(x, x+w), r.uniform(y, y+h), r.uniform(4, 30), 3); cr.set_source_rgba(0, 0, 0, .5); cr.fill()
        cr.restore()
        if int(t*2) % 2 == 0: ell(cr, x+34, y+34, 10, 10); cr.set_source_rgb(1, .15, .15); cr.fill()
        cr.select_font_face('Verdana', 0, 1); cr.set_font_size(26); cr.move_to(x+56, y+43); cr.set_source_rgb(1, 1, 1); cr.show_text(lens)
        cr.restore()
    S['screen'].append(f)


# ---------------------------------------------------------------- ep07 helpers
def claw(cr, x, y, s, k=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    bone = H('#F1EAD6')
    stroke_curve(cr, [(120, 40), (60, 20), (20, 10), (0, 0)], 22, INK); stroke_curve(cr, [(120, 40), (60, 20), (20, 10), (0, 0)], 14, bone)
    ell(cr, 0, 0, 30, 26); fs(cr, bone, 5)
    for i in range(4):
        a = -.9+i*.55; fx = -math.cos(a)*50*k; fy = math.sin(a)*40
        stroke_curve(cr, [(-8, i*6-10), (-30*k, fy*.6), (fx*.8, fy), (fx*1.1-10, fy+8)], 12, INK); stroke_curve(cr, [(-8, i*6-10), (-30*k, fy*.6), (fx*.8, fy), (fx*1.1-10, fy+8)], 7, bone)
    cr.restore()


def smoke(cr, x, y, s, k, seed=3):
    r = random.Random(seed)
    for i in range(14):
        a = r.uniform(0, 6.28); d = r.uniform(.2, 1.0)*k*150*s; rr = (60+r.uniform(0, 50))*s*(.4+k)
        ell(cr, x+math.cos(a)*d, y+math.sin(a)*d*.7-k*40*s, rr, rr*.85); cr.set_source_rgba(.96, .97, 1, max(0, .85*(1-k*.55))); cr.fill()


def bone_piece(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    stroke_curve(cr, [(-50, 0), (-20, 3), (20, -3), (50, 0)], 22, INK); stroke_curve(cr, [(-50, 0), (-20, 3), (20, -3), (50, 0)], 14, H('#F1EAD6'))
    for sx_ in (-1, 1):
        for dy in (-9, 9): ell(cr, sx_*52, dy, 11, 11); fs(cr, H('#F1EAD6'), 3)
    cr.restore()


# ---------------------------------------------------------------- ep08 helpers


def apple(cr, x, y, s, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, s)
    ell(cr, 0, 0, 20, 19); fs(cr, H('#D8332C'), 3); ell(cr, -7, -7, 6, 4); cr.set_source_rgba(1, 1, 1, .5); cr.fill()
    stroke_curve(cr, [(0, -17), (2, -24), (3, -28), (5, -31)], 3, H('#4A2A10')); ell(cr, 10, -26, 9, 4, -.5); cr.set_source_rgb(*H('#4CA83A')); cr.fill()
    cr.restore()


def blueprint(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ell(cr, 0, 6, 200, 20); cr.set_source_rgba(0, 0, 0, .18); cr.fill()
    poly(cr, [(-190, 0), (-150, -48), (170, -48), (210, 0)], H('#D9E8F5'), 4)
    for k in range(5): stroke_curve(cr, [(-150+k*80, -44), (-190+k*80+(k*3), -4)], 1.5, (.55, .7, .85))
    rrect(cr, -48, -36, 96, 22, 6); cr.set_source_rgb(*H('#3C6FB0')); cr.set_line_width(3); cr.stroke()
    rrect(cr, -28, -42, 56, 32, 8); cr.set_source_rgb(*H('#3C6FB0')); cr.stroke()
    for sx_ in (-1, 1): stroke_curve(cr, [(sx_*30, -22), (sx_*56, -18), (sx_*62, -8)], 3, H('#3C6FB0'))
    cr.restore()


def crater(cr, x, y, s):
    ell(cr, x, y, 120*s, 26*s); cr.set_source_rgb(*H('#6A5238')); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    ell(cr, x, y+4*s, 90*s, 16*s); cr.set_source_rgb(*H('#3A2A1C')); cr.fill()


# ---------------------------------------------------------------- ep11 helpers
def fireball(cr, x, y, s, t=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 90); g.add_color_stop_rgba(0, 1, .95, .5, .9); g.add_color_stop_rgba(.5, 1, .45, .1, .6); g.add_color_stop_rgba(1, 1, .3, .05, 0)
    cr.set_source(g); cr.arc(0, 0, 90, 0, 6.3); cr.fill()
    for k in range(7):
        a = k*.9+t*7; ell(cr, math.cos(a)*22, math.sin(a)*22-8, 16, 30, a*.3); cr.set_source_rgba(1, .55+.3*(k % 2), .1, .85); cr.fill()
    ell(cr, 0, 4, 20, 24); cr.set_source_rgb(1, .95, .6); cr.fill()
    cr.restore()


def flamewave(cr, x, y, s, k):
    """horizontal flame sweep, k 0..1 grows rightwards from (x,y)"""
    n = 12
    for i in range(n):
        u = i/n
        if u > k: break
        fx = x+u*700*s; ell(cr, fx, y-20*math.sin(u*9)*s, 46*s*(1-u*.4), 70*s*(1-u*.3)); cr.set_source_rgba(1, .35+.4*u, .08, .75); cr.fill()
    cr.set_source_rgba(1, .9, .5, .5)


def heat(S, t, a=.10):
    S['screen'].append(lambda cr, t=t: (cr.set_source_rgba(1, .45, .1, a*(.6+.4*math.sin(t*3))), cr.rectangle(0, 0, W, HH), cr.fill()))


def bird(cr, x, y, s=1.0):
    """Chim giấy (thông báo nợ) – bay lượn."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_source_rgba(0, 0, 0, .25); cr.move_to(-40, 30); cr.line_to(60, 30); cr.line_to(10, 40); cr.close_path(); cr.fill()
    cr.set_source_rgb(.96, .94, .85); cr.move_to(-70, -10); cr.line_to(50, 0); cr.line_to(-10, 20); cr.close_path(); cr.fill()
    cr.set_source_rgb(.85, .8, .68); cr.move_to(-10, 20); cr.line_to(50, 0); cr.line_to(10, -50); cr.close_path(); cr.fill()
    cr.set_source_rgb(.8, .15, .1); cr.arc(-20, 2, 7, 0, 6.3); cr.fill()
    cr.set_source_rgb(.3, .25, .2); cr.set_line_width(2); cr.move_to(50, 0); cr.line_to(72, 8); cr.stroke()
    cr.restore()


def guardarm(cr, x, y, s=1.0, t=0.0, glow=1.0, reach=1.0, length=520):
    """Cánh tay máy Guardian vươn từ phải sang trái (gốc ở x). reach 0..1."""
    L = length*reach
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    # đế ở cửa
    cr.set_source_rgb(.16, .17, .21); cr.rectangle(-20, -190, 130, 380); cr.fill()
    cr.set_source_rgb(.3, .31, .38); cr.rectangle(-4, -170, 100, 340); cr.fill()
    cr.set_source_rgba(1, .3, .12, .25+.55*glow); cr.set_line_width(5); cr.rectangle(-4, -170, 100, 340); cr.stroke()
    cr.set_source_rgb(.12, .12, .16)
    for ry in (-140, -70, 70, 140):
        cr.arc(10, ry, 6, 0, 6.3); cr.fill(); cr.arc(80, ry, 6, 0, 6.3); cr.fill()
    cr.set_source_rgba(1, .3, .12, .3+.6*glow); cr.set_line_width(4)
    cr.move_to(45, -165); cr.line_to(45, -100); cr.move_to(45, 100); cr.line_to(45, 165); cr.stroke()
    if L > 20:
        # cánh tay (hai đoạn)
        for i, (a, b, hh, col) in enumerate(((0, .55, 56, (.32, .34, .40)), (.55, 1, 44, (.4, .42, .5)))):
            x0, x1 = -L*a, -L*b
            cr.set_source_rgb(*col); cr.rectangle(x1, -hh, x0-x1, 2*hh); cr.fill()
            cr.set_source_rgb(.12, .12, .16); cr.set_line_width(5); cr.rectangle(x1, -hh, x0-x1, 2*hh); cr.stroke()
            # đường dẫn sáng
            cr.set_source_rgba(1, .3, .15, .35+.5*glow); cr.set_line_width(5)
            cr.move_to(x0, -hh+14); cr.line_to(x1, -hh+14); cr.move_to(x0, hh-14); cr.line_to(x1, hh-14); cr.stroke()
        # khớp
        cr.set_source_rgb(.18, .18, .22); cr.arc(-L*.55, 0, 40, 0, 6.3); cr.fill()
        # bàn tay (hai ngón)
        cr.set_source_rgb(.4, .42, .5)
        for dy in (-34, 34):
            cr.move_to(-L, dy-16); cr.line_to(-L-70, dy); cr.line_to(-L, dy+16); cr.close_path(); cr.fill()
        # lõi đỏ
        p = .75+.25*math.sin(t*8)
        g = cairo.RadialGradient(-L+10, 0, 2, -L+10, 0, 70)
        g.add_color_stop_rgba(0, 1, .9, .6, glow); g.add_color_stop_rgba(.35, 1, .25, .1, .9*glow*p); g.add_color_stop_rgba(1, 1, .1, .05, 0)
        cr.set_source(g); cr.arc(-L+10, 0, 70, 0, 6.3); cr.fill()
        cr.set_source_rgba(.7, .08, .05, .4+.6*glow); cr.arc(-L+10, 0, 24, 0, 6.3); cr.fill()
    cr.restore()


def bigmachine(cr, x, y, s=1.0, t=0.0, glow=1.0, open_=0.0, core=True, col=(.2, 1, .7)):
    """Cỗ máy cổ đại khổng lồ (Core Network): thân kim loại, ba trụ dẫn, khe lõi ở giữa, vòng sáng quay."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    r_, g_, b_ = col
    # đế
    cr.set_source_rgb(.16, .17, .22); cr.rectangle(-330, -40, 660, 70); cr.fill()
    cr.set_source_rgb(.1, .1, .14); cr.set_line_width(5); cr.rectangle(-330, -40, 660, 70); cr.stroke()
    # ba trụ dẫn (trái, phải/sau, giữa)
    for px, ph in ((-250, 330), (250, 330), (0, 250)):
        cr.set_source_rgb(.26, .28, .35); cr.rectangle(px-34, -40-ph, 68, ph); cr.fill()
        cr.set_source_rgb(.1, .1, .14); cr.set_line_width(5); cr.rectangle(px-34, -40-ph, 68, ph); cr.stroke()
        cr.set_source_rgba(r_, g_, b_, .25+.6*glow); cr.set_line_width(6)
        cr.move_to(px-14, -40); cr.line_to(px-14, -40-ph+14); cr.move_to(px+14, -40); cr.line_to(px+14, -40-ph+14); cr.stroke()
        cr.set_source_rgba(r_, g_, b_, .3+.6*glow); cr.arc(px, -40-ph, 20, 0, 6.3); cr.fill()
    # thân giữa
    cr.set_source_rgb(.2, .21, .27); cr.rectangle(-150, -330, 300, 290); cr.fill()
    cr.set_source_rgb(.1, .1, .14); cr.rectangle(-150, -330, 300, 290); cr.stroke()
    # vòng sáng quanh lõi
    for k, rr in enumerate((120, 90, 60)):
        cr.set_source_rgba(r_, g_, b_, (.25+.55*glow)*(.6+.4*math.sin(t*3+k)))
        cr.set_line_width(7); cr.arc(0, -190, rr, t*(1.2-.5*k), t*(1.2-.5*k)+4.2); cr.stroke()
    if core:
        gr = cairo.RadialGradient(0, -190, 4, 0, -190, 80)
        gr.add_color_stop_rgba(0, 1, 1, 1, glow); gr.add_color_stop_rgba(.4, r_, g_, b_, .8*glow); gr.add_color_stop_rgba(1, r_, g_, b_, 0)
        cr.set_source(gr); cr.arc(0, -190, 80, 0, 6.3); cr.fill()
        cr.set_source_rgb(.08, .09, .12); rrect(cr, -22, -224, 44, 68, 10); cr.fill()
        cr.set_source_rgba(.4, 1, 1, .5+.5*glow); rrect(cr, -14, -216, 28, 52, 7); cr.fill()
    cr.restore()


def coreitem(cr, x, y, s=1.0, glow=1.0):
    """Core Regulator: trụ kim loại, lõi tinh thể xanh."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_source_rgb(.6, .62, .7); rrect(cr, -18, -50, 36, 100, 8); cr.fill(); cr.set_source_rgb(.12, .12, .16); cr.set_line_width(4); rrect(cr, -18, -50, 36, 100, 8); cr.stroke()
    gr = cairo.RadialGradient(0, 0, 2, 0, 0, 40); gr.add_color_stop_rgba(0, 1, 1, 1, glow); gr.add_color_stop_rgba(.5, .3, .9, 1, .7*glow); gr.add_color_stop_rgba(1, .3, .9, 1, 0)
    cr.set_source(gr); cr.arc(0, 0, 40, 0, 6.3); cr.fill()
    cr.set_source_rgba(.5, 1, 1, .9); cr.move_to(0, -24); cr.line_to(12, 0); cr.line_to(0, 24); cr.line_to(-12, 0); cr.close_path(); cr.fill()
    cr.restore()


from bg import rgrad as _rgrad
def sphere_spy(cr, x, y, s=1.0, t=0.0, open_=0.0, glow=0.0):
    """Quả cầu giám sát (ep17): vỏ kim loại tối, mắt tím; open_>0 mở ra lộ lõi sáng tím."""
    if glow: _rgrad(cr, x, y, 150*s, (.7, .35, 1), .45*glow, 0)
    r = 34*s
    for k in (-1, 1):   # antenna fins
        poly(cr, [(x+k*r*.9, y-r*.2), (x+k*r*1.6, y-r*.9), (x+k*r*1.1, y+r*.2)], H('#3A3548'), 2*s)
    ell(cr, x, y, r, r); fs(cr, H('#4A4560'), 3*s)
    ell(cr, x-r*.3, y-r*.35, r*.35, r*.2); cr.set_source_rgba(1, 1, 1, .25); cr.fill()
    cr.new_path(); cr.arc(x, y, r*.99, 0.15, 3.0); cr.set_source_rgba(.1, .08, .2, .5); cr.set_line_width(3*s); cr.stroke()
    if open_ > 0:
        for k in (-1, 1):
            poly(cr, [(x+k*r*.95, y-r*.5), (x+k*(r*.95+r*.7*open_), y-r*(.5+.5*open_)), (x+k*(r*.95+r*.3*open_), y+r*.1)], H('#3A3548'), 2*s)
        ell(cr, x, y, r*.62, r*.62); fs(cr, H('#B070FF'), 3*s)
        ell(cr, x, y, r*.34, r*.34); cr.set_source_rgba(1, .9, 1, .95); cr.fill()
    else:
        ell(cr, x, y, r*.34, r*.34); fs(cr, H('#1A1030'), 2*s)
        ell(cr, x, y, r*.18, r*.18); cr.set_source_rgba(.75, .4, 1, .6+.4*math.sin(t*6)); cr.fill()


def jade_swirl(cr, x, y, s=1.0, t=0.0, k=1.0):
    """Xoáy sáng trắng-xanh quanh bình ngọc (ep18)."""
    if k <= 0: return
    cr.save(); cr.translate(x, y)
    for i in range(4):
        r = (60+i*34)*s*k; a0 = t*3+i*1.6
        cr.new_path(); cr.arc(0, 0, r, a0, a0+3.2); cr.set_source_rgba(.85, 1, 1, .75-i*.12); cr.set_line_width(7*s); cr.stroke()
    g = cairo.RadialGradient(0, 0, 4, 0, 0, 120*s*k); g.add_color_stop_rgba(0, 1, 1, 1, .7*k); g.add_color_stop_rgba(1, .6, .95, 1, 0)
    cr.set_source(g); cr.arc(0, 0, 120*s*k, 0, 6.3); cr.fill(); cr.restore()


def white_shield(cr, x, y, k, t, R=330):
    """Lá chắn trắng-xanh của Quan Âm; k>0 co giãn, nứt khi k lớn."""
    if k <= 0: return
    cr.save(); cr.translate(x, y); r = R*k
    g = cairo.RadialGradient(0, -r*.35, r*.2, 0, -r*.35, r); g.add_color_stop_rgba(0, .8, .95, 1, .04); g.add_color_stop_rgba(.8, .8, .95, 1, .22); g.add_color_stop_rgba(1, 1, 1, 1, .6)
    cr.new_path(); cr.save(); cr.scale(1, 1.1); cr.arc(0, 0, r, math.pi, 2*math.pi); cr.restore(); cr.close_path(); cr.set_source(g); cr.fill()
    cr.new_path(); cr.save(); cr.scale(1, 1.1); cr.arc(0, 0, r, math.pi, 2*math.pi); cr.restore(); cr.set_source_rgba(.9, 1, 1, .95); cr.set_line_width(6); cr.stroke()
    for i in range(5):
        a = math.pi+(i+.5)*math.pi/5+math.sin(t*2)*.02; px = math.cos(a)*r*.86; py = math.sin(a)*r*.95
        ell(cr, px, py, 14, 14); cr.set_source_rgba(1, 1, 1, .9); cr.set_line_width(3); cr.stroke()
    cr.restore()


def dark_beam(cr, x1, y1, x2, y2, t, k=1.0):
    """Luồng năng lượng đen từ giao diện WESTWARD."""
    if k <= 0: return
    for w, a, c in ((38, .25, (.5, .1, .8)), (20, .6, (.15, .05, .3)), (8, 1, (.02, .0, .06))):
        cr.new_path(); cr.move_to(x1, y1)
        for i in range(1, 9):
            f = i/8; cr.line_to(x1+(x2-x1)*f*k, y1+(y2-y1)*f*k+math.sin(t*30+i*1.7)*14*(1-f*.4))
        cr.set_source_rgba(*c, a); cr.set_line_width(w*k); cr.stroke()
