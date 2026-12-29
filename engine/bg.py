"""Tay Du Ky 4.0 - painted 2D backgrounds (1920x1080), pycairo + numpy post."""
import math, random, cairo
import numpy as np
from chibi import H, sh, INK, ell, rrect, poly, stroke_curve, fs

W, HH = 1920, 1080
FLOOR = 880      # y where characters' feet sit in most backgrounds

def surf():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH); return s, cairo.Context(s)

def OL(c, k=.42): return sh(c, k)      # soft coloured outline for backgrounds

def vgrad(cr, x, y, w, h, stops):
    g = cairo.LinearGradient(x, y, x, y+h)
    for t, c in stops: g.add_color_stop_rgb(t, *H(c) if isinstance(c, str) else c)
    cr.rectangle(x, y, w, h); cr.set_source(g); cr.fill()

def rgrad(cr, x, y, r, c, a0=.8, a1=0, rx=1.0, ry=1.0):
    cr.save(); cr.translate(x, y); cr.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, r); g.add_color_stop_rgba(0, *c, a0); g.add_color_stop_rgba(1, *c, a1)
    cr.set_source(g); cr.arc(0, 0, r, 0, 2*math.pi); cr.fill(); cr.restore()

def shape(cr, pts, fill, lw=4, smooth=False, ol=None):
    cr.new_path(); cr.move_to(*pts[0])
    if smooth:
        n = len(pts)
        for i in range(n):
            p0, p1, p2, p3 = pts[(i-1) % n], pts[i], pts[(i+1) % n], pts[(i+2) % n]
            cr.curve_to(p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6, p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6, *p2)
    else:
        for p in pts[1:]: cr.line_to(*p)
    cr.close_path()
    cr.set_source_rgb(*fill); cr.fill_preserve()
    if lw:
        cr.set_source_rgb(*(ol or OL(fill))); cr.set_line_width(lw); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
    else: cr.new_path()

def cloud(cr, x, y, s, col, shade=None, ol=True):
    parts = [(0, 0, 60), (55, -20, 50), (110, 0, 58), (-55, 10, 42), (160, 12, 40), (50, 20, 55)]
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    for k in range(2):
        for px, py, r in parts:
            cr.new_sub_path(); cr.arc(px, py+(0 if k == 0 else 0), r, 0, 2*math.pi)
        if k == 0 and ol:
            cr.set_source_rgb(*OL(col, .55)); cr.set_line_width(7/s); cr.stroke_preserve()
        cr.set_source_rgb(*col); cr.fill()
        break
    if shade:
        for px, py, r in parts:
            cr.new_sub_path(); cr.arc(px+r*.12, py+r*.28, r*.85, 0, 2*math.pi)
        cr.clip_preserve(); cr.new_path()
        cr.rectangle(-200, -100, 500, 250); cr.set_source_rgb(*col); cr.fill()
    cr.restore()

def cloud2(cr, x, y, s, col, shade):
    """two-tone cartoon cloud with flat bottom"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    def blob():
        cr.new_path()
        for px, py, r in [(0, 0, 55), (60, -28, 62), (125, -5, 52), (-55, 8, 40), (170, 10, 38)]:
            cr.new_sub_path(); cr.arc(px, py, r, 0, 2*math.pi)
        cr.rectangle(-60, 10, 235, 45)
    blob(); cr.set_source_rgb(*shade); cr.fill()
    cr.save(); blob(); cr.clip(); cr.translate(-8, -12); blob(); cr.set_source_rgb(*col); cr.fill(); cr.restore()
    cr.restore()

def pine(cr, x, y, h, col, trunk=None, ol=True):
    trunk = trunk or H('#5B3A22')
    w = h*.16
    rrect(cr, x-w*.5, y-h*.25, w, h*.25, w*.2); cr.set_source_rgb(*trunk); cr.fill()
    for i in range(4):
        by = y-h*.22-i*h*.2; bw = h*.42*(1-i*.17); bh = h*.34
        shape(cr, [(x-bw, by), (x, by-bh), (x+bw, by)], sh(col, 1+.04*i), 3 if ol else 0)

def roundtree(cr, x, y, h, col, trunk=None):
    trunk = trunk or H('#6B4528')
    rrect(cr, x-h*.05, y-h*.45, h*.1, h*.45, h*.03); cr.set_source_rgb(*trunk); cr.fill()
    for dx, dy, r in [(0, -.62, .3), (-.22, -.5, .22), (.22, -.5, .22), (.0, -.8, .2)]:
        ell(cr, x+dx*h, y+dy*h, r*h, r*h*.9); cr.set_source_rgb(*col); cr.fill_preserve()
        cr.set_source_rgb(*OL(col, .5)); cr.set_line_width(3); cr.stroke()
    ell(cr, x-h*.1, y-h*.72, h*.12, h*.08); cr.set_source_rgb(*sh(col, 1.2)); cr.fill()

def hills(cr, base, amp, col, seed, step=130, ol=False, fogc=None):
    rnd = random.Random(seed); pts = [(-50, HH)]
    x = -50; y = base
    while x < W+120:
        pts.append((x, base+rnd.uniform(-amp, amp))); x += step+rnd.uniform(-30, 30)
    pts += [(W+100, HH)]
    shape(cr, pts, col, 3 if ol else 0, smooth=True)

def peak_range(cr, base, amp, col, seed, n=6, lw=0, snow=None):
    rnd = random.Random(seed); pts = [(-50, HH), (-50, base)]
    x = -50; k = 0
    while x < W+150:
        w = rnd.uniform(220, 380)
        pts += [(x+w*.5, base-amp*rnd.uniform(.6, 1.0)), (x+w, base-amp*rnd.uniform(.05, .3))]
        x += w
    pts.append((W+150, HH))
    shape(cr, pts, col, lw)

def fog(cr, y, h, col, a=.5):
    g = cairo.LinearGradient(0, y, 0, y+h)
    g.add_color_stop_rgba(0, *col, 0); g.add_color_stop_rgba(.5, *col, a); g.add_color_stop_rgba(1, *col, 0)
    cr.rectangle(0, y, W, h); cr.set_source(g); cr.fill()

def lantern(cr, x, y, s=1.0, glow=True, col='#D9261C'):
    if glow: rgrad(cr, x, y+30*s, 150*s, (1, .75, .3), .55, 0)
    limb = lambda a, b, lw: (cr.new_path(), cr.move_to(*a), cr.line_to(*b), cr.set_source_rgb(*INK), cr.set_line_width(lw), cr.stroke())
    limb((x, y-70*s), (x, y-40*s), 4)
    rrect(cr, x-22*s, y-44*s, 44*s, 12*s, 4); fs(cr, H('#E8B63A'), 3)
    ell(cr, x, y, 40*s, 46*s); fs(cr, H(col), 4, keep=True)
    cr.save(); cr.clip(); ell(cr, x-14*s, y-8*s, 22*s, 34*s); cr.set_source_rgba(1, .8, .5, .35); cr.fill(); cr.restore()
    for k in (-.5, 0, .5):
        cr.new_path(); cr.save(); cr.translate(x, y); cr.scale(40*s*abs(k)+.1, 46*s); cr.arc(0, 0, 1, 0, 2*math.pi); cr.restore()
        cr.set_source_rgba(.4, 0, 0, .5); cr.set_line_width(2.5); cr.stroke()
    rrect(cr, x-22*s, y+36*s, 44*s, 12*s, 4); fs(cr, H('#E8B63A'), 3)
    for i in (-1, 0, 1):
        limb((x+i*8*s, y+48*s), (x+i*10*s, y+78*s), 3.5)

def pillar(cr, x, y0, y1, w, col=None):
    col = col or H('#C8232C')
    g = cairo.LinearGradient(x-w/2, 0, x+w/2, 0)
    g.add_color_stop_rgb(0, *sh(col, 1.15)); g.add_color_stop_rgb(.45, *col); g.add_color_stop_rgb(1, *sh(col, .62))
    rrect(cr, x-w/2, y0, w, y1-y0, 4); cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*OL(col, .35)); cr.set_line_width(4); cr.stroke()
    rrect(cr, x-w*.72, y1-w*.5, w*1.44, w*.5, 5); fs(cr, H('#B9AE9A'), 4)
    rrect(cr, x-w*.62, y0, w*1.24, w*.3, 4); fs(cr, H('#E8B63A'), 3)

def roof(cr, cx, y, w, h, tile, ridge='#E8B63A', eave=70):
    """Chinese roof: top ridge at y, eave bottom at y+h, upturned corners."""
    L, R_ = cx-w/2, cx+w/2
    top = [(cx-w*.28, y), (cx+w*.28, y)]
    cr.new_path(); cr.move_to(*top[0]); cr.line_to(*top[1])
    cr.curve_to(cx+w*.36, y+h*.45, R_-eave*.4, y+h*.78, R_+eave*.3, y+h*.82)
    cr.curve_to(R_+eave*.5, y+h*.72, R_+eave*.55, y+h*.76, R_+eave*.5, y+h*.9)   # upturned tip
    cr.curve_to(R_-eave*.2, y+h*1.02, R_-eave*1.0, y+h*1.02, cx, y+h*1.02)
    cr.curve_to(L+eave*1.0, y+h*1.02, L+eave*.2, y+h*1.02, L-eave*.5, y+h*.9)
    cr.curve_to(L-eave*.55, y+h*.76, L-eave*.5, y+h*.72, L-eave*.3, y+h*.82)
    cr.curve_to(L+eave*.4, y+h*.78, cx-w*.36, y+h*.45, *top[0]); cr.close_path()
    g = cairo.LinearGradient(0, y, 0, y+h); g.add_color_stop_rgb(0, *sh(tile, 1.25)); g.add_color_stop_rgb(1, *sh(tile, .8))
    cr.set_source(g); cr.fill_preserve(); cr.save(); cr.clip()
    cr.set_source_rgba(0, 0, 0, .22); cr.set_line_width(3)
    for i in range(-14, 15):    # tile columns fan
        cr.new_path(); cr.move_to(cx+i*w*.02, y); cr.line_to(cx+i*w*.037, y+h*1.02); cr.stroke()
    for j in range(1, 7):
        cr.new_path(); cr.move_to(L-100, y+h*j/7); cr.line_to(R_+100, y+h*j/7); cr.stroke()
    cr.restore()
    cr.new_path(); cr.move_to(*top[0]); cr.line_to(*top[1])
    cr.curve_to(cx+w*.36, y+h*.45, R_-eave*.4, y+h*.78, R_+eave*.3, y+h*.82)
    cr.curve_to(R_+eave*.5, y+h*.72, R_+eave*.55, y+h*.76, R_+eave*.5, y+h*.9)
    cr.curve_to(R_-eave*.2, y+h*1.02, R_-eave*1.0, y+h*1.02, cx, y+h*1.02)
    cr.curve_to(L+eave*1.0, y+h*1.02, L+eave*.2, y+h*1.02, L-eave*.5, y+h*.9)
    cr.curve_to(L-eave*.55, y+h*.76, L-eave*.5, y+h*.72, L-eave*.3, y+h*.82)
    cr.curve_to(L+eave*.4, y+h*.78, cx-w*.36, y+h*.45, *top[0]); cr.close_path()
    cr.set_source_rgb(*OL(tile, .3)); cr.set_line_width(5); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
    rrect(cr, cx-w*.3, y-14, w*.6, 20, 8); fs(cr, H(ridge), 4)
    for s in (-1, 1):
        ell(cr, cx+s*w*.3, y-8, 16, 24); fs(cr, H(ridge), 4)

def flagstones(cr, y0, y1, vp, col, seed, rows=7):
    vgrad(cr, 0, y0, W, y1-y0, [(0, sh(col, 1.0)), (1, sh(col, .78))])
    rnd = random.Random(seed)
    cr.set_source_rgba(0, 0, 0, .28); cr.set_line_width(3)
    ys = [y0+(y1-y0)*((i/rows)**1.7) for i in range(rows+1)]
    for y in ys:
        cr.new_path(); cr.move_to(0, y); cr.line_to(W, y); cr.stroke()
    for r in range(rows):
        ya, yb = ys[r], ys[r+1]
        n = 6+r*2
        for i in range(-n, n+1):
            xa = vp[0]+(i*W*.16/ (1))*((ya-vp[1])/(y1-vp[1]))*1.0
            xb = vp[0]+(i*W*.16/ (1))*((yb-vp[1])/(y1-vp[1]))*1.0
            cr.new_path(); cr.move_to(xa+rnd.uniform(-6, 6), ya); cr.line_to(xb, yb); cr.stroke()
    # moss / speckle
    for _ in range(160):
        x, y = rnd.uniform(0, W), rnd.uniform(y0, y1)
        ell(cr, x, y, rnd.uniform(6, 16), rnd.uniform(2, 5)); cr.set_source_rgba(.25, .45, .2, .25); cr.fill()

def sparkle_dust(cr, n, seed, ymin=0, ymax=HH, a=.5, r=(2, 5), col=(1, 1, 1)):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, rr = rnd.uniform(0, W), rnd.uniform(ymin, ymax), rnd.uniform(*r)
        ell(cr, x, y, rr, rr); cr.set_source_rgba(*col, rnd.uniform(.2, a)); cr.fill()

def finish(s, vig=.55, grain=.025, warm=None, name=None):
    buf = np.frombuffer(s.get_data(), np.uint8).reshape(HH, W, 4).astype(np.float32)/255
    rgb = buf[..., [2, 1, 0]]
    yy, xx = np.mgrid[0:HH, 0:W]
    d = np.sqrt(((xx-W/2)/(W*.62))**2+((yy-HH/2)/(HH*.68))**2)
    v = 1-vig*np.clip(d-.35, 0, 1)**1.6
    rgb = rgb*v[..., None]
    if warm: rgb = rgb*np.array(warm, np.float32)
    rng = np.random.default_rng(3)
    rgb = rgb+rng.normal(0, grain, rgb.shape[:2])[..., None]
    out = (np.clip(rgb, 0, 1)*255).astype(np.uint8)
    from PIL import Image
    im = Image.fromarray(out);
    if name: im.save(name)
    return im

def apoly(cr, pts, rgba):
    cr.new_path(); cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.close_path(); cr.set_source_rgba(*rgba); cr.fill()

# ================================================================= v2 toolkit: depth, light, texture
import cv2, os
def shadow(cr, x, y, rx, ry, a=.35):
    cr.save(); cr.translate(x, y); cr.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(.6, 0, 0, 0, a*.55); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(g); cr.arc(0, 0, 1, 0, 2*math.pi); cr.fill(); cr.restore()

def layer():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH); return s, cairo.Context(s)

def paste(cr, ls, sigma=0, alpha=1.0):
    """composite a layer surface onto cr, optionally gaussian-blurred (depth of field)"""
    if sigma > 0:
        a = np.frombuffer(ls.get_data(), np.uint8).reshape(HH, W, 4).copy()
        a = cv2.GaussianBlur(a, (0, 0), sigma)
        ls = cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, W, HH)
    cr.set_source_surface(ls, 0, 0); cr.paint_with_alpha(alpha)

def wood(cr, x, y, w, h, base, seed, n=70, a=.22):
    rnd = random.Random(seed)
    cr.save(); cr.rectangle(x, y, w, h); cr.clip()
    for _ in range(n):
        yy = y+rnd.uniform(0, h); amp = rnd.uniform(1, 4)
        cr.new_path(); cr.move_to(x, yy)
        for k in range(1, 9): cr.line_to(x+w*k/8, yy+math.sin(k*1.3+rnd.random())*amp)
        cr.set_source_rgba(*(sh(base, rnd.choice([.6, .7, 1.25]))), rnd.uniform(.05, a)); cr.set_line_width(rnd.uniform(1, 3)); cr.stroke()
    cr.restore()

def bokeh(cr, n, seed, box, rr, cols, a=.35):
    rnd = random.Random(seed); x0, y0, x1, y1 = box
    for _ in range(n):
        x, y, r = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(*rr); c = rnd.choice(cols)
        ell(cr, x, y, r, r); cr.set_source_rgba(*c, a*rnd.uniform(.4, 1)); cr.fill_preserve()
        cr.set_source_rgba(*c, a*.9); cr.set_line_width(2); cr.stroke()

def leaf(cr, x, y, L, ang, col, vein=True):
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    cr.new_path(); cr.move_to(0, 0); cr.curve_to(L*.25, -L*.34, L*.75, -L*.3, L, 0); cr.curve_to(L*.75, L*.3, L*.25, L*.34, 0, 0); cr.close_path()
    g = cairo.LinearGradient(0, -L*.3, 0, L*.3); g.add_color_stop_rgb(0, *sh(col, 1.25)); g.add_color_stop_rgb(1, *sh(col, .72))
    cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*sh(col, .35)); cr.set_line_width(max(2, L*.015)); cr.stroke()
    if vein:
        cr.new_path(); cr.move_to(0, 0); cr.line_to(L*.92, 0); cr.set_source_rgba(*sh(col, .45), .7); cr.set_line_width(max(1.5, L*.012)); cr.stroke()
    cr.restore()

def finish2(s, vig=.5, grain=.02, shadow_tint=(.03, .02, .10), hi_tint=(1.04, 1.0, .94), bloom=.5, thr=.62, sat=1.12, name=None, extra=None, exposure=1.0):
    buf = np.frombuffer(s.get_data(), np.uint8).reshape(HH, W, 4).astype(np.float32)/255
    rgb = buf[..., [2, 1, 0]].copy()
    rgb = rgb*exposure
    lum = rgb.mean(2)
    # colour grade: cool/purple lifted shadows, warm highlights, saturation
    k = np.clip(1-lum*2.2, 0, 1)[..., None]
    rgb = rgb+k*np.array(shadow_tint, np.float32)
    gray = rgb.mean(2, keepdims=True); rgb = gray+(rgb-gray)*sat
    rgb = rgb*np.array(hi_tint, np.float32)
    # bloom
    br = np.clip((rgb-thr)/(1-thr), 0, 1)
    bl = cv2.GaussianBlur(br, (0, 0), 38)*.8+cv2.GaussianBlur(br, (0, 0), 12)*.6
    rgb = rgb+bl*bloom
    # soft-contrast S-curve
    rgb = np.clip(rgb, 0, 1); rgb = rgb*rgb*(3-2*rgb)*.55+rgb*.45
    yy, xx = np.mgrid[0:HH, 0:W]
    d = np.sqrt(((xx-W/2)/(W*.62))**2+((yy-HH/2)/(HH*.68))**2)
    rgb = rgb*(1-vig*np.clip(d-.35, 0, 1)**1.6)[..., None]
    rgb = rgb+np.random.default_rng(3).normal(0, grain, (HH, W))[..., None]
    out = (np.clip(rgb, 0, 1)*255).astype(np.uint8)
    from PIL import Image
    im = Image.fromarray(out)
    if name: im.save(name)
    return im

def stone_lion(cr, x, y, s=1.0, flip=1):
    st = H('#C9C0AE'); shadow(cr, x, y, 95*s, 16*s, .4)
    rrect(cr, x-70*s, y-34*s, 140*s, 34*s, 4); fs(cr, sh(st, .9), 4)
    rrect(cr, x-58*s, y-60*s, 116*s, 28*s, 4); fs(cr, st, 4)
    poly(cr, [(x-44*s, y-60*s), (x+44*s, y-60*s), (x+34*s, y-130*s), (x-34*s, y-130*s)], st, 4)
    ell(cr, x, y-150*s, 62*s, 60*s); fs(cr, st, 5)
    for k in range(9):    # mane curls
        a = math.pi*(1.0+k/8)
        ell(cr, x+math.cos(a)*58*s, y-150*s+math.sin(a)*52*s*.9+8*s, 20*s, 20*s); fs(cr, sh(st, .95), 3.5)
    ell(cr, x, y-146*s, 44*s, 40*s); fs(cr, sh(st, 1.05), 4)
    for sx in (-1, 1):
        ell(cr, x+sx*16*s, y-154*s, 7*s, 5*s); cr.set_source_rgb(.1, .08, .07); cr.fill()
        stroke_curve(cr, [(x+sx*30*s, y-176*s), (x+sx*18*s, y-166*s), (x+sx*5*s, y-160*s)], 7*s)
    ell(cr, x, y-136*s, 11*s, 8*s); fs(cr, sh(st, .75), 3)
    stroke_curve(cr, [(x-22*s, y-124*s), (x-8*s, y-116*s), (x+8*s, y-116*s), (x+22*s, y-124*s)], 4*s)
    for sx in (-1, 1): poly(cr, [(x+sx*10*s, y-117*s), (x+sx*16*s, y-117*s), (x+sx*13*s, y-107*s)], (1, 1, .95), 2.5)
    ell(cr, x+30*s*flip, y-70*s, 14*s, 14*s); fs(cr, sh(st, .85), 4)   # paw ball

def apoly2(cr, pts, rgba):
    apoly(cr, pts, rgba)

# ================================================================= v3: layers + split grade/post
import json
def grade(rgb, exposure=1.0, shadow_tint=(.03, .02, .10), hi_tint=(1.04, 1.0, .94), sat=1.12, **_):
    rgb = rgb*exposure; lum = rgb.mean(-1, keepdims=True)
    rgb = rgb+np.clip(1-lum*2.2, 0, 1)*np.array(shadow_tint, np.float32)
    gray = rgb.mean(-1, keepdims=True); rgb = gray+(rgb-gray)*sat
    rgb = np.clip(rgb*np.array(hi_tint, np.float32), 0, 1)
    return rgb*rgb*(3-2*rgb)*.55+rgb*.45

_POST = {}                                  # vien toi + nhieu hat giong het o moi khung: tinh mot lan
def post(rgb, bloom=.4, thr=.7, vig=.5, grain=.018, seed=3, **_):
    br = np.clip((rgb-thr)/(1-thr), 0, 1)
    small = cv2.resize(br, (W//4, HH//4), interpolation=cv2.INTER_AREA)      # quang sang rat mem: lam mo o 1/4 khung la du
    if bloom and small.max() > 0:
        bl = cv2.GaussianBlur(small, (0, 0), 38/4)*.8+cv2.GaussianBlur(small, (0, 0), 12/4)*.6
        rgb = np.clip(rgb+cv2.resize(bl, (W, HH), interpolation=cv2.INTER_LINEAR)*bloom, 0, 1)
    key = (vig, grain, seed)
    if key not in _POST:
        yy, xx = np.mgrid[0:HH, 0:W].astype(np.float32); d = np.sqrt(((xx-W/2)/(W*.62))**2+((yy-HH/2)/(HH*.68))**2)
        _POST[key] = ((1-vig*np.clip(d-.35, 0, 1)**1.6).astype(np.float32)[..., None], np.random.default_rng(seed).normal(0, grain, (HH, W)).astype(np.float32)[..., None])
    v, g = _POST[key]
    return np.clip(rgb*v+g, 0, 1)

def surf_to_rgba(sf):
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(HH, W, 4).astype(np.float32)/255
    al = a[..., 3:4]; rgb = np.where(al > 1e-4, a[..., [2, 1, 0]]/np.maximum(al, 1e-4), 0)
    return np.clip(rgb, 0, 1), al[..., 0]

class Layers:
    def __init__(self): self.names = []; self.surfs = []
    def begin(self, name):
        sf, cr = layer(); self.names.append(name); self.surfs.append(sf); return cr
    def finish(self, scene, extra_meta=None, **kw):
        import paths; os.makedirs(paths.BG_DIR/'layers', exist_ok=True)
        comp = np.zeros((HH, W, 3), np.float32); acc = np.zeros((HH, W), np.float32)
        out = np.zeros((HH, W, 3), np.float32)
        for nm, sf in zip(self.names, self.surfs):
            rgb, al = surf_to_rgba(sf); g = grade(rgb, **kw)
            out = out*(1-al[..., None])+g*al[..., None]
            im = np.dstack([(g*255).astype(np.uint8), (al*255).astype(np.uint8)])
            from PIL import Image; Image.fromarray(im, 'RGBA').save(f'{paths.BG_DIR}/layers/{scene}_{nm}.png')
        final = post(out, **kw)
        from PIL import Image
        im = Image.fromarray((final*255).astype(np.uint8)); im.save(f'{paths.BG_DIR}/{scene}.png')
        meta = dict(layers=self.names, kw={k: v for k, v in kw.items()}, **(extra_meta or {}))
        json.dump(meta, open(f'{paths.BG_DIR}/layers/{scene}.json', 'w'))
        return im

# ================= stone lion v2: stern guardian (shi), squared jaw, brow ridge, fangs, spiral mane
def stone_lion(cr, x, y, s=1.0, flip=1):
    st = H('#C4BAA6'); dk = sh(st, .72); lt = sh(st, 1.12)
    shadow(cr, x, y, 100*s, 16*s, .45)
    rrect(cr, x-76*s, y-40*s, 152*s, 40*s, 3); fs(cr, sh(st, .88), 4)          # plinth
    rrect(cr, x-64*s, y-66*s, 128*s, 26*s, 3); fs(cr, st, 4)
    # haunches / chest block
    poly(cr, [(x-46*s, y-66*s), (x+46*s, y-66*s), (x+38*s, y-122*s), (x-38*s, y-122*s)], st, 4)
    apoly(cr, [(x+6*s, y-66*s), (x+46*s, y-66*s), (x+38*s, y-122*s), (x+6*s, y-122*s)], (0, 0, 0, .16))
    # mane: ring of angular flame curls behind head
    for k in range(10):
        a = math.pi*2*k/10
        cx_, cy_ = x+math.cos(a)*60*s, y-156*s+math.sin(a)*56*s
        poly(cr, [(cx_+math.cos(a+1.0)*26*s, cy_+math.sin(a+1.0)*26*s), (cx_+math.cos(a+.2)*30*s, cy_+math.sin(a+.2)*30*s), (cx_+math.cos(a-1.0)*26*s, cy_+math.sin(a-1.0)*26*s), (x+math.cos(a)*40*s, y-158*s+math.sin(a)*38*s)], sh(st, .92 if k % 2 else 1.0), 3.5)
    # face block
    rrect(cr, x-46*s, y-196*s, 92*s, 84*s, 20*s); fs(cr, lt, 5)
    apoly(cr, [(x+10*s, y-196*s), (x+46*s, y-190*s), (x+46*s, y-120*s), (x+10*s, y-112*s)], (0, 0, 0, .13))
    # heavy brow ridge + deep eye sockets
    for sx in (-1, 1):
        poly(cr, [(x+sx*6*s, y-170*s), (x+sx*40*s, y-182*s), (x+sx*42*s, y-168*s), (x+sx*8*s, y-160*s)], dk, 3.5)
        ell(cr, x+sx*22*s, y-160*s, 8*s, 6*s); cr.set_source_rgb(.08, .06, .05); cr.fill()
        ell(cr, x+sx*24*s, y-161*s, 2.5*s, 2.5*s); cr.set_source_rgb(.95, .9, .8); cr.fill()
    # snout, nostrils, open mouth with fangs
    rrect(cr, x-28*s, y-152*s, 56*s, 38*s, 12*s); fs(cr, st, 4)
    for sx in (-1, 1): ell(cr, x+sx*9*s, y-141*s, 4*s, 3*s); cr.set_source_rgb(.15, .1, .08); cr.fill()
    rrect(cr, x-22*s, y-128*s, 44*s, 12*s, 4*s); fs(cr, (.25, .08, .08), 3)
    for sx in (-1, 1): poly(cr, [(x+sx*16*s, y-128*s), (x+sx*8*s, y-128*s), (x+sx*12*s, y-114*s)], (1, 1, .95), 2.2)
    stroke_curve(cr, [(x-2*s, y-168*s), (x-2*s, y-152*s)], 3*s)   # nose bridge
    # ball under paw
    ell(cr, x+34*s*flip, y-76*s, 15*s, 15*s); fs(cr, dk, 4)
