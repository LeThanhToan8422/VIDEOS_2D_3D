"""Tay Du Ky 4.0 - detailed costumes & identity props (builds on chibi.py)."""
import math, cairo, random
from bg import rgrad
from chibi import *
from rig import *

# ------------------------------------------------------------------ pose helpers
def posed(fn):
    def w(cr, cx, fy, R, e, *a, **k):
        cr.save()
        _t = e.get('tilt', (pose_of(e) or {}).get('tilt', 0)); cr.translate(cx, fy-(R*.9 if abs(_t) > 1.2 else 0)); cr.rotate(_t); cr.scale(e.get('sx', 1), e.get('sy', 1)); cr.translate(-cx, -fy)
        r = fn(cr, cx, fy, R, e, *a, **k)
        cr.restore(); return r
    w.__name__ = fn.__name__      # may quay can biet ai la ngua
    return w
def hb(cr, cx, ty, R, e):
    cr.save(); cr.translate(cx, ty+R*.1); cr.rotate(e.get('ht', 0)); cr.translate(-cx, -(ty+R*.1))
def he(cr): cr.restore()

# ------------------------------------------------------------------ helpers
def grad_v(cr, x, y, w, h, c1, c2):
    g = cairo.LinearGradient(x, y, x, y+h); g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2); return g

def feather(cr, p0, p1, pc, wd, col, vein=INK):
    pts = []
    for i in range(17):
        t = i/16
        x = (1-t)**2*p0[0]+2*(1-t)*t*pc[0]+t*t*p1[0]
        y = (1-t)**2*p0[1]+2*(1-t)*t*pc[1]+t*t*p1[1]
        dx = 2*(1-t)*(pc[0]-p0[0])+2*t*(p1[0]-pc[0]); dy = 2*(1-t)*(pc[1]-p0[1])+2*t*(p1[1]-pc[1])
        n = math.hypot(dx, dy) or 1; nx, ny = -dy/n, dx/n
        w = wd*(math.sin(math.pi*min(1, t*1.05))**0.6)*(1-0.3*t)
        pts.append((x, y, nx, ny, w))
    L = [(x+nx*w, y+ny*w) for x, y, nx, ny, w in pts]; Rr = [(x-nx*w, y-ny*w) for x, y, nx, ny, w in pts]
    poly(cr, L+Rr[::-1], col, wd*.28)
    cr.new_path(); cr.move_to(pts[0][0], pts[0][1])
    for x, y, *_ in pts[1:]: cr.line_to(x, y)
    cr.set_source_rgb(*vein); cr.set_line_width(wd*.14); cr.stroke()
    for i in range(3, 15, 2):                  # barbs
        x, y, nx, ny, w = pts[i]
        for s in (-1, 1):
            cr.new_path(); cr.move_to(x, y); cr.line_to(x+s*nx*w*.8+(pts[i+1][0]-x)*.6, y+s*ny*w*.8+(pts[i+1][1]-y)*.6)
            cr.set_source_rgb(*vein); cr.set_line_width(wd*.08); cr.stroke()

def pole(cr, x, y0, y1, w, col, bands=(), band_col=None, R=1):
    rrect(cr, x-w/2, y0, w, y1-y0, w*.4); fs(cr, col, R*.06, keep=True)
    cr.save(); cr.clip(); cr.rectangle(x+w*.1, y0, w, y1-y0); cr.set_source_rgb(*sh(col, .8)); cr.fill(); cr.restore()
    rrect(cr, x-w/2, y0, w, y1-y0, w*.4); cr.set_source_rgb(*INK); cr.set_line_width(R*.06); cr.stroke()
    for b0, b1 in bands:
        rrect(cr, x-w*.62, b0, w*1.24, b1-b0, w*.25); fs(cr, band_col, R*.05)

def hand2(cr, p, r, col, s=1):
    ell(cr, p[0]-s*r*.75, p[1]-r*.55, r*.42, r*.3, -s*.6); fs(cr, col, r*.3)
    ell(cr, p[0], p[1], r, r*.95); fs(cr, col, r*.3)
    for k in (-1, 0, 1):
        cr.new_path(); cr.move_to(p[0]+s*r*.1+k*r*.28, p[1]+r*.25); cr.line_to(p[0]+s*r*.1+k*r*.28, p[1]+r*.62)
        cr.set_source_rgb(*sh(col, .6)); cr.set_line_width(r*.14); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()

def arms2(cr, cx, sy, R, w, skin, sleeve, pose='down', hold=None, cuff=None, lw=None):
    lw = lw or R*.22; hold = hold or {}
    for s in (-1, 1):
        sx = cx+s*w/2
        e = {'down': (sx+s*R*.28, sy+R*.62), 'up': (sx+s*R*.42, sy-R*.45), 'hips': (sx+s*R*.05, sy+R*.55),
             'cross': (cx-s*R*.2, sy+R*.5), 'wide': (sx+s*R*.7, sy+R*.1)}.get(pose, (sx+s*R*.28, sy+R*.62))
        if s in hold: e = hold[s]
        c = ((sx+e[0])/2+s*R*.2, (sy+e[1])/2+R*.06)
        c1 = (sx+(c[0]-sx)*2/3, sy+(c[1]-sy)*2/3); c2 = (e[0]+(c[0]-e[0])*2/3, e[1]+(c[1]-e[1])*2/3)
        for lw_, col in ((lw+R*.1, INK), (lw, sleeve)):
            cr.new_path(); cr.move_to(sx, sy); cr.curve_to(*c1, *c2, *e)
            cr.set_source_rgb(*col); cr.set_line_width(lw_); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        # sleeve highlight
        cr.new_path(); cr.move_to(sx-s*lw*.2, sy); cr.curve_to(c1[0]-s*lw*.2, c1[1], c2[0]-s*lw*.2, c2[1], e[0]-s*lw*.2, e[1])
        cr.set_source_rgba(1, 1, 1, .2); cr.set_line_width(lw*.22); cr.stroke()
        if cuff:
            m = (e[0]+(c[0]-e[0])*.25, e[1]+(c[1]-e[1])*.25)
            limb(cr, m, e, lw*.92, cuff)
        hand2(cr, e, R*.18, skin, s)

def kasaya_grid(cr, x, y, w, h, col, R):
    cr.save(); rrect(cr, x, y, w, h, R*.28); cr.clip()
    cr.set_source_rgb(*sh(col, .72)); cr.set_line_width(R*.03)
    for i in range(1, 4):
        cr.new_path(); cr.move_to(x+w*i/4, y); cr.line_to(x+w*i/4, y+h); cr.stroke()
    for j in range(1, 4):
        cr.new_path(); cr.move_to(x, y+h*j/4); cr.line_to(x+w, y+h*j/4); cr.stroke()
    cr.restore()

def steam(cr, x, y, R):
    for dx in (-.08, .0, .08):
        stroke_curve(cr, [(x+dx*R, y), (x+dx*R-R*.07, y-R*.1), (x+dx*R+R*.07, y-R*.2), (x+dx*R, y-R*.32)], R*.035, (.85, .85, .9))

def cloud_boot(cr, x, y, R, s, col, trim):
    rrect(cr, x-R*.17, y-R*.1, R*.34, R*.22, R*.08); fs(cr, col, R*.06)
    for i, (dx, r) in enumerate(((-.1, .12), (.1, .13), (.28, .09))):
        ell(cr, x+s*(dx*R), y+R*.1, R*r, R*r*.8); fs(cr, trim, R*.04)

def straw_sandal(cr, x, y, R, s, col):
    rrect(cr, x-R*.2+s*R*.03, y-R*.04, R*.4, R*.14, R*.06); fs(cr, col, R*.055)
    for i in range(3):
        cr.new_path(); cr.move_to(x-R*.12+i*R*.1, y); cr.line_to(x-R*.12+i*R*.1, y+R*.07)
        cr.set_source_rgb(*sh(col, .6)); cr.set_line_width(R*.02); cr.stroke()

# ------------------------------------------------------------------ LE MINH
@posed
def minh(cr, cx, fy, R, e, body='down', mug=True, glasses=True):
    skin = SK_HUMAN; hair = H('#2A2230'); tee = H('#4B5563'); jean = H('#2F4B8A')
    ly = fy-R*.92; ty = ly-R*1.3; cy = ty-R*.85
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    def _shoe(cr, f, s):
        rrect(cr, f[0]-R*.21+s*R*.03, f[1]+R*.0, R*.42, R*.14, R*.07); fs(cr, H('#E8453C'), R*.06)
        ell(cr, f[0], f[1], R*.14, R*.07); fs(cr, H('#F7F2E8'), R*.04)
    draw_legs(cr, cx, ly, fy, R, P, .3, R*.24, jean, _shoe, _nom)
    hold = {1: (cx+R*1.0, ty+R*.9)} if (mug and not P) else None
    hold = pose_hold(P, cx, ty+R*.2, R, R*.84, 1.0, hold)
    _arms = lambda: arms2(cr, cx, ty+R*.2, R, R*.84, skin, tee, body, hold)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*.84, R*1.35, tee)
    # tee print: terminal + cursor
    rrect(cr, cx-R*.28, ty+R*.42, R*.56, R*.34, R*.05); fs(cr, H('#0F1A14'), R*.035)
    cr.set_source_rgb(.45, 1, .65); cr.select_font_face('Consolas', 0, 1); cr.set_font_size(R*.17)
    cr.move_to(cx-R*.23, ty+R*.65); cr.show_text('>_ ')
    rrect(cr, cx+R*.02, ty+R*.55, R*.09, R*.12, 0); cr.set_source_rgb(.45, 1, .65); cr.fill()
    # headphones around neck
    stroke_curve(cr, [(cx-R*.42, ty-R*.02), (cx-R*.38, ty+R*.42), (cx+R*.38, ty+R*.42), (cx+R*.42, ty-R*.02)], R*.1, INK)
    stroke_curve(cr, [(cx-R*.42, ty-R*.02), (cx-R*.38, ty+R*.42), (cx+R*.38, ty+R*.42), (cx+R*.42, ty-R*.02)], R*.055, H('#27D9F5'))
    for s in (-1, 1):
        rrect(cr, cx+s*R*.44-R*.1, ty-R*.1, R*.2, R*.26, R*.07); fs(cr, H('#222831'), R*.05)
    # lanyard + ID badge
    limb(cr, (cx-R*.12, ty+R*.02), (cx-R*.02, ty+R*.9), R*.04, H('#E8453C')); limb(cr, (cx+R*.12, ty+R*.02), (cx+R*.02, ty+R*.9), R*.04, H('#E8453C'))
    rrect(cr, cx-R*.17, ty+R*.88, R*.34, R*.22, R*.04); fs(cr, (1, 1, 1), R*.04)
    rrect(cr, cx-R*.13, ty+R*.91, R*.12, R*.12, R*.02); fs(cr, H('#27D9F5'), R*.02, stroke=False)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    head_shape(cr, cx, cy, R, skin)
    # ears
    for s in (-1, 1):
        ell(cr, cx+s*R*.99, cy+R*.15, R*.1, R*.17); fs(cr, skin, R*.05)
    # stubble
    cr.set_source_rgba(.25, .2, .22, .6)
    for i in range(14):
        a = math.pi*(.15+.7*i/13); rr = .78+.04*((i*7) % 3)
        ell(cr, cx+math.cos(a)*R*rr*.75, cy+R*.34+math.sin(a)*R*.5, R*.014, R*.014); cr.fill()
    spiky_hair(cr, cx, cy, R, hair)
    for dx in (-.55, -.1, .35, .7):
        stroke_curve(cr, [(cx+dx*R, cy-R*.95), (cx+dx*R+R*.05, cy-R*.82), (cx+dx*R-R*.02, cy-R*.7), (cx+dx*R+R*.03, cy-R*.6)], R*.04, (.42, .37, .55))
    # ahoge (antenna hair) + cowlick
    stroke_curve(cr, [(cx+R*.05, cy-R*1.1), (cx-R*.1, cy-R*1.35), (cx+R*.18, cy-R*1.5), (cx+R*.3, cy-R*1.42)], R*.08, hair)
    for s in (-1, 1):
        ell(cr, cx+s*R*.3, cy+R*.2, R*.17, R*.045); cr.set_source_rgba(.45, .3, .5, .75); cr.fill()
    face(cr, cx, cy, R, e, ex=.3, ey=0.0, my=.5, iris=H('#6B4226'))
    if glasses:
        for s in (-1, 1):
            rrect(cr, cx+s*R*.3-R*.22, cy-R*.2, R*.44, R*.38, R*.07); cr.set_source_rgba(.85, .95, 1, .10); cr.fill_preserve()
            cr.set_source_rgb(.22, .18, .2); cr.set_line_width(R*.032); cr.stroke()
            cr.new_path(); cr.move_to(cx+s*R*.3-R*.14, cy-R*.12); cr.line_to(cx+s*R*.3-R*.06, cy-R*.12)
            cr.set_source_rgba(1, 1, 1, .8); cr.set_line_width(R*.035); cr.stroke()
        limb(cr, (cx-R*.08, cy-R*.02), (cx+R*.08, cy-R*.02), R*.05)
    he(cr)
    if _lay == 'late': _arms()
    if mug:
        mx, my_ = (cx+R*1.0, ty+R*.9) if not P else (cx+R*1.0, ty+R*.9)
        rrect(cr, mx-R*.2, my_-R*.28, R*.4, R*.42, R*.07); fs(cr, H('#FAF3E6'), R*.05)
        cr.set_source_rgb(*H('#E8553D')); cr.rectangle(mx-R*.19, my_-R*.12, R*.38, R*.1); cr.fill()
        ell(cr, mx+R*.28, my_-R*.07, R*.11, R*.1); fs(cr, None, R*.05)
        steam(cr, mx, my_-R*.3, R)
        hand(cr, (mx+R*.0, my_+R*.02), R*.15, skin)
    return cy

# ------------------------------------------------------------------ DUONG TANG
@posed
def tang(cr, cx, fy, R, e, body='down', staff=True, pack=True):
    skin = SK_MONK; robe = H('#E39A12'); gold = H('#F5C842'); red = H('#B3261E'); cream = H('#F7EBC8')
    ly = fy-R*.62; ty = ly-R*1.05; cy = ty-R*.85
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    # bundle of sutras on the back (behind)
    if pack:
        ell(cr, cx-R*.62, ty+R*.25, R*.5, R*.55, -.3); fs(cr, H('#8A6A4A'), R*.06)
        for k in range(3):
            rrect(cr, cx-R*.85+k*R*.14, ty-R*.55-k*R*.03, R*.12, R*.55, R*.03); fs(cr, H(['#F2E3B6', '#D8A24A', '#F2E3B6'][k]), R*.04)
        ell(cr, cx-R*.5, ty-R*.08, R*.1, R*.1); fs(cr, red, R*.04)
    def _wrap(cr, pt, s):
        for t in (.3, .5, .7):
            x, y, tx, ty_ = pt(t); cr.new_path(); cr.move_to(x-R*.13, y-R*.02); cr.line_to(x+R*.13, y+R*.05); cr.set_source_rgb(*sh(cream, .7)); cr.set_line_width(R*.03); cr.stroke()
    def _shoe(cr, f, s): straw_sandal(cr, f[0], f[1]+R*.05, R, s, H('#C9A25A'))
    draw_legs(cr, cx, ly, fy, R, P, .3, R*.26, cream, _shoe, _nom, _wrap)
    hold = {1: (cx+R*1.1/1.22, ty+R*.65)} if (staff and not P) else None
    if staff:   # khich truong: pole, gold head with rings
        sx = cx+R*1.1
        pole(cr, sx, ty-R*1.55, fy, R*.13, H('#8B5A2B'), [(ty-R*1.4, ty-R*1.28), (fy-R*.35, fy-R*.25)], gold, R)
        ell(cr, sx, ty-R*1.75, R*.3, R*.3); fs(cr, gold, R*.06)
        ell(cr, sx, ty-R*1.75, R*.15, R*.15); fs(cr, H('#E8553D'), R*.04)
        for dx in (-.28, .28):
            ell(cr, sx+dx*R, ty-R*1.42, R*.09, R*.09); fs(cr, None, R*.05)
            ell(cr, sx+dx*R, ty-R*1.42, R*.07, R*.07); cr.set_source_rgb(*gold); cr.set_line_width(R*.025); cr.stroke()
        poly(cr, [(sx-R*.12, ty-R*2.02), (sx, ty-R*2.2), (sx+R*.12, ty-R*2.02)], gold, R*.04)
    cr.save(); cr.translate(cx, 0); cr.scale(1.22, 1.0); cr.translate(-cx, 0)
    hold = pose_hold(P, cx, ty+R*.2, R, R*1.02, 1.22, hold)
    _arms = lambda: arms2(cr, cx, ty+R*.2, R, R*1.02, skin, robe, body, hold, cuff=red)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*1.02, R*1.2, robe)
    kasaya_grid(cr, cx-R*.51, ty, R*1.02, R*1.2, robe, R)
    # red trim diagonal edge of kasaya + cream undershirt V at neck
    cr.save(); rrect(cr, cx-R*.51, ty, R*1.02, R*1.2, R*.28); cr.clip()
    poly(cr, [(cx-R*.25, ty-R*.02), (cx+R*.25, ty-R*.02), (cx, ty+R*.38)], cream, R*.05)
    cr.new_path(); cr.move_to(cx-R*.3, ty); cr.line_to(cx+R*.52, ty+R*.85)
    cr.set_source_rgb(*red); cr.set_line_width(R*.12); cr.stroke()
    cr.new_path(); cr.move_to(cx-R*.3, ty); cr.line_to(cx+R*.52, ty+R*.85)
    cr.set_source_rgb(*gold); cr.set_line_width(R*.04); cr.stroke()
    cr.restore()
    # gold ring clasp (shoulder) + belt cord with tassel
    ell(cr, cx-R*.3, ty+R*.1, R*.11, R*.11); fs(cr, gold, R*.05); ell(cr, cx-R*.3, ty+R*.1, R*.05, R*.05); fs(cr, H('#E8553D'), R*.02, stroke=False)
    rrect(cr, cx-R*.51, ty+R*.98, R*1.02, R*.1, R*.03); fs(cr, red, R*.05)
    ell(cr, cx+R*.2, ty+R*1.03, R*.07, R*.07); fs(cr, gold, R*.04)
    poly(cr, [(cx+R*.17, ty+R*1.08), (cx+R*.23, ty+R*1.08), (cx+R*.25, ty+R*1.32), (cx+R*.15, ty+R*1.32)], red, R*.03)
    # prayer beads: long loop to belly with guru bead
    for i in range(11):
        a = math.pi*(0.08+0.84*i/10)
        ell(cr, cx+math.cos(a)*R*.4, ty+R*.0+math.sin(a)*R*.95, R*.075, R*.075); fs(cr, H('#6B3F1D'), R*.03)
    ell(cr, cx, ty+R*.97, R*.12, R*.12); fs(cr, gold, R*.04)
    if _lay == 'front': _arms()
    cr.restore()
    hb(cr, cx, ty, R, e)
    head_shape(cr, cx, cy, R, skin, 1.02, .95)
    for s in (-1, 1):
        ell(cr, cx+s*R*1.0, cy+R*.1, R*.11, R*.2); fs(cr, skin, R*.05)
        ell(cr, cx+s*R*1.0, cy+R*.3, R*.045, R*.045); fs(cr, gold, R*.025)
    for dx in (-.28, 0, .28):
        ell(cr, cx+dx*R, cy-R*.62, R*.035, R*.035); cr.set_source_rgb(.55, .3, .2); cr.fill()
    ell(cr, cx-R*.35, cy-R*.55, R*.16, R*.08, -.5); cr.set_source_rgba(1, 1, 1, .8); cr.fill()
    face(cr, cx, cy, R, e, ex=.3, ey=-.02, my=.52, brow_col=H('#5A3A22'), brow_thick=2.0, brow_w=.23, eye_s=.95, iris=H('#5A3418'))
    mc = H('#7B4A28'); my = cy+R*.43
    for s in (-1, 1):
        cr.new_path(); cr.move_to(cx, my)
        cr.curve_to(cx+s*R*.18, my-R*.06, cx+s*R*.36, my, cx+s*R*.4, my-R*.14)
        cr.curve_to(cx+s*R*.3, my+R*.12, cx+s*R*.1, my+R*.1, cx, my+R*.04); cr.close_path()
        fs(cr, mc, R*.04)
    # tuft of chin beard (goatee) - older monk vibe
    poly(cr, [(cx-R*.07, cy+R*.78), (cx+R*.07, cy+R*.78), (cx, cy+R*.95)], mc, R*.03)
    he(cr)
    if _lay == 'late':
        cr.save(); cr.translate(cx, 0); cr.scale(1.22, 1.0); cr.translate(-cx, 0); _arms(); cr.restore()
    return cy

# ------------------------------------------------------------------ LITTLE MONK
@posed
def little_monk(cr, cx, fy, R, e, body='down', bao=True):
    skin = H('#FFDDB5'); robe = H('#8F9C98'); brown = H('#8B5A2B')
    ly = fy-R*.5; ty = ly-R*.85; cy = ty-R*.78
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    # bundle on his back (blue cloth)
    ell(cr, cx+R*.42, ty+R*.1, R*.42, R*.45, .3); fs(cr, H('#3E6FB0'), R*.06)
    ell(cr, cx+R*.42, ty-R*.32, R*.09, R*.09); fs(cr, H('#E8453C'), R*.04)
    def _shoe(cr, f, s): straw_sandal(cr, f[0], f[1]+R*.04, R*.8, s, H('#C9A25A'))
    draw_legs(cr, cx, ly, fy, R, P, .25, R*.24, H('#E8D9B0'), _shoe, _nom)
    hold = {-1: (cx-R*.62, ty+R*.5)} if (bao and not P) else None
    hold = pose_hold(P, cx, ty+R*.15, R, R*.8, 1.0, hold)
    _arms = lambda: arms2(cr, cx, ty+R*.15, R, R*.8, skin, robe, body, hold)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*.8, R*.95, robe)
    # collar (cross-over) + rope belt + wooden fish (mo)
    cr.save(); rrect(cr, cx-R*.4, ty, R*.8, R*.95, R*.25); cr.clip()
    poly(cr, [(cx-R*.3, ty), (cx+R*.0, ty+R*.45), (cx+R*.3, ty)], H('#E8D9B0'), R*.04)
    cr.new_path(); cr.move_to(cx-R*.3, ty); cr.line_to(cx+R*.25, ty+R*.9); cr.set_source_rgb(*brown); cr.set_line_width(R*.08); cr.stroke()
    cr.restore()
    rrect(cr, cx-R*.4, ty+R*.72, R*.8, R*.1, R*.04); fs(cr, brown, R*.04)
    ell(cr, cx+R*.22, ty+R*.92, R*.17, R*.15); fs(cr, H('#D9822B'), R*.05)
    cr.new_path(); cr.move_to(cx+R*.12, ty+R*.94); cr.line_to(cx+R*.32, ty+R*.94); cr.set_source_rgb(*INK); cr.set_line_width(R*.04); cr.stroke()
    limb(cr, (cx+R*.22, ty+R*.78), (cx+R*.22, ty+R*.78+R*.0), R*.02)
    # wrist beads (left)
    for k in range(4):
        ell(cr, cx+R*.5+k*R*.0, ty+R*.65, 0.001, 0.001)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    head_shape(cr, cx, cy, R, skin, 1.0, .93)
    for s in (-1, 1):
        ell(cr, cx+s*R*.98, cy+R*.1, R*.1, R*.18); fs(cr, skin, R*.05)
    for dx in (-.2, .2):
        ell(cr, cx+dx*R, cy-R*.62, R*.03, R*.03); cr.set_source_rgb(.55, .3, .2); cr.fill()
    ell(cr, cx-R*.35, cy-R*.55, R*.15, R*.07, -.5); cr.set_source_rgba(1, 1, 1, .8); cr.fill()
    e = dict(e); e.setdefault('blush', True)
    face(cr, cx, cy, R, e, ex=.32, ey=.05, my=.5, eye_s=1.02, iris=H('#3B2A1E'), nose='dot')
    he(cr)
    if _lay == 'late': _arms()
    # small bead necklace
    for i in range(7):
        a = math.pi*(0.15+0.7*i/6)
        ell(cr, cx+math.cos(a)*R*.33, ty+R*.0+math.sin(a)*R*.3, R*.045, R*.045); fs(cr, brown, R*.02)
    if bao:
        bx, by = cx-R*.62, ty+R*.5
        cr.new_path(); cr.move_to(bx-R*.34, by+R*.1); cr.curve_to(bx-R*.38, by-R*.42, bx+R*.38, by-R*.42, bx+R*.34, by+R*.1)
        cr.curve_to(bx+R*.22, by+R*.3, bx-R*.22, by+R*.3, bx-R*.34, by+R*.1); fs(cr, H('#FFFFFF'), R*.05)
        for k in range(5):
            a = -math.pi/2+(k-2)*.28
            cr.new_path(); cr.move_to(bx, by-R*.2); cr.line_to(bx+math.sin(a+math.pi/2)*R*.0+(k-2)*R*.1, by-R*.06)
            cr.set_source_rgb(.7, .7, .7); cr.set_line_width(R*.025); cr.stroke()
        hand(cr, (bx, by+R*.2), R*.14, skin)
        steam(cr, bx, by-R*.3, R*.8)
    return cy

# ------------------------------------------------------------------ WUKONG
@posed
def wukong(cr, cx, fy, R, e, body='cross', staff=True):
    fur = H('#D9992A'); fur_l = H('#F7D58A'); skin_f = H('#F4C98B')
    red = H('#C8232C'); gold = H('#F5C842'); gold_d = H('#C98F1B')
    ly = fy-R*.8; ty = ly-R*1.0; cy = ty-R*.85
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    # tail
    stroke_curve(cr, [(cx-R*.4, ty+R*.9), (cx-R*1.3, ty+R*1.0), (cx-R*1.5, ty+R*.1), (cx-R*1.0, ty-R*.2)], R*.26, INK)
    stroke_curve(cr, [(cx-R*.4, ty+R*.9), (cx-R*1.3, ty+R*1.0), (cx-R*1.5, ty+R*.1), (cx-R*1.0, ty-R*.2)], R*.15, fur)
    # red cape
    poly(cr, [(cx-R*.5, ty+R*.05), (cx-R*1.05, ty+R*1.55), (cx-R*.2, ty+R*1.35), (cx+R*.5, ty+R*.05)], red, R*.06)
    def _greave(cr, pt, s):
        x, y, tx, ty_ = pt(.62); rrect(cr, x-R*.15, y-R*.07, R*.3, R*.14, R*.04); fs(cr, gold, R*.04)
    def _shoe(cr, f, s): cloud_boot(cr, f[0], f[1]+R*.05, R, s, red, H('#FFE9B0'))
    draw_legs(cr, cx, ly, fy, R, P, .3, R*.28, fur, _shoe, _nom, _greave)
    hold = None
    if staff:
        sx = cx+R*1.15
        pole(cr, sx, ty-R*1.95, fy, R*.16, red, [(ty-R*1.95, ty-R*1.6), (fy-R*.45, fy)], gold, R)
        cr.set_source_rgb(*INK); cr.select_font_face('Verdana', 0, 1); cr.set_font_size(R*.07)
        hold = {1: (cx+R*1.15/.86, ty+R*.55)} if not P else None
    cr.save(); cr.translate(cx, 0); cr.scale(.86, 1.0); cr.translate(-cx, 0)
    hold = pose_hold(P, cx, ty+R*.2, R, R*1.0, .86, hold)
    _arms = lambda: arms2(cr, cx, ty+R*.2, R, R*1.0, skin_f, fur, body, hold)
    if _lay == 'back': _arms()
    # gold armour (huang jin jia) + scales
    torso(cr, cx, ty, R, R*1.0, R*1.15, gold)
    cr.save(); rrect(cr, cx-R*.5, ty, R*1.0, R*1.15, R*.28); cr.clip()
    cr.set_source_rgb(*gold_d); cr.set_line_width(R*.025)
    for j in range(5):
        for i in range(6):
            cr.new_path(); cr.arc(cx-R*.5+i*R*.2+(R*.1 if j % 2 else 0), ty+R*.1+j*R*.2, R*.1, 0, math.pi); cr.stroke()
    cr.restore()
    ell(cr, cx, ty+R*.38, R*.17, R*.17); fs(cr, red, R*.05); ell(cr, cx, ty+R*.38, R*.08, R*.08); fs(cr, gold, R*.03)
    # shoulder pauldrons + bracers
    for s in (-1, 1):
        ell(cr, cx+s*R*.5, ty+R*.15, R*.27, R*.2); fs(cr, gold, R*.06)
        for k in (-1, 0, 1):
            poly(cr, [(cx+s*R*.5+k*R*.14-R*.04, ty+R*.0), (cx+s*R*.5+k*R*.14, ty-R*.13), (cx+s*R*.5+k*R*.14+R*.04, ty+R*.0)], gold_d, R*.025)
    # belt + tiger skirt + lion buckle
    poly(cr, [(cx-R*.5, ty+R*.85), (cx+R*.5, ty+R*.85), (cx+R*.58, ty+R*1.38), (cx+R*.3, ty+R*1.24), (cx, ty+R*1.4), (cx-R*.3, ty+R*1.24), (cx-R*.58, ty+R*1.38)], H('#F07A1F'), R*.05)
    for i in (-.36, -.12, .12, .36):
        poly(cr, [(cx+i*R-R*.04, ty+R*.9), (cx+i*R+R*.04, ty+R*.9), (cx+i*R+R*.01, ty+R*1.18)], INK, R*.01)
    rrect(cr, cx-R*.5, ty+R*.78, R*1.0, R*.12, R*.04); fs(cr, H('#7A3A12'), R*.05)
    ell(cr, cx, ty+R*.84, R*.12, R*.1); fs(cr, gold, R*.04)
    if _lay == 'front': _arms()
    cr.restore()
    hb(cr, cx, ty, R, e)
    # ears
    for s in (-1, 1):
        ell(cr, cx+s*R*1.02, cy+R*.0, R*.26, R*.3); fs(cr, fur, R*.06)
        ell(cr, cx+s*R*1.04, cy+R*.0, R*.13, R*.18); fs(cr, skin_f, R*.03, stroke=False)
        ell(cr, cx+s*R*1.04, cy+R*.2, R*.04, R*.04); fs(cr, gold, R*.02)   # earring
    # cheek fur tufts (sideburns)
    for s in (-1, 1):
        for k in range(3):
            poly(cr, [(cx+s*R*.9, cy+R*(.0+k*.17)), (cx+s*R*1.22, cy+R*(.1+k*.2)), (cx+s*R*.88, cy+R*(.2+k*.17))], fur, R*.04)
    head_shape(cr, cx, cy, R, fur, 1.0, .95)
    cr.save(); ell(cr, cx, cy, R*.96, R*.91); cr.clip()
    cr.new_path(); cr.move_to(cx, cy-R*.35)
    cr.curve_to(cx-R*.1, cy-R*.75, cx-R*.75, cy-R*.55, cx-R*.7, cy+R*.1)
    cr.curve_to(cx-R*.75, cy+R*.75, cx-R*.2, cy+R*1.0, cx, cy+R*.95)
    cr.curve_to(cx+R*.2, cy+R*1.0, cx+R*.75, cy+R*.75, cx+R*.7, cy+R*.1)
    cr.curve_to(cx+R*.75, cy-R*.55, cx+R*.1, cy-R*.75, cx, cy-R*.35); cr.close_path()
    cr.set_source_rgb(*fur_l); cr.fill(); cr.restore()
    # phuong si tu kim quan: two long pheasant feathers + gold crown band
    for s in (-1, 1):
        feather(cr, (cx+s*R*.5, cy-R*.85), (cx+s*R*1.75, cy-R*2.0), (cx+s*R*.8, cy-R*2.35), R*.15, H('#D2343B'), H('#6B1015'))
    stroke_curve(cr, [(cx-R*.95, cy-R*.5), (cx-R*.5, cy-R*.75), (cx+R*.5, cy-R*.75), (cx+R*.95, cy-R*.5)], R*.24, INK)
    stroke_curve(cr, [(cx-R*.95, cy-R*.5), (cx-R*.5, cy-R*.75), (cx+R*.5, cy-R*.75), (cx+R*.95, cy-R*.5)], R*.15, gold)
    poly(cr, [(cx-R*.35, cy-R*.82), (cx-R*.2, cy-R*1.28), (cx-R*.07, cy-R*.9), (cx, cy-R*1.4), (cx+R*.07, cy-R*.9), (cx+R*.2, cy-R*1.28), (cx+R*.35, cy-R*.82)], gold, R*.05)
    ell(cr, cx, cy-R*.76, R*.12, R*.12); fs(cr, red, R*.04)
    ell(cr, cx-R*.03, cy-R*.79, R*.035, R*.035); cr.set_source_rgba(1, 1, 1, .9); cr.fill()
    face(cr, cx, cy, R, e, ex=.29, ey=.0, my=.55, eye_col=H('#E0891A'), brow_col=H('#7A4A12'), brow_thick=2.2, brow_w=.2, iris=H('#E0891A'), nose=None)
    for s in (-1, 1):
        ell(cr, cx+s*R*.05, cy+R*.3, R*.022, R*.03); cr.set_source_rgb(*INK); cr.fill()
    he(cr)
    if _lay == 'late':
        cr.save(); cr.translate(cx, 0); cr.scale(.86, 1.0); cr.translate(-cx, 0); _arms(); cr.restore()
    return cy

# ------------------------------------------------------------------ SYSTEM
def system_orb(cr, cx, cy, R, e, t=0.0):
    cyan = H('#27D9F5'); dk = H('#0B2A4A'); gold = H('#F5C842')
    # holo projector rings below
    for k, a in ((1.5, .5), (1.2, .7), (.9, .9)):
        cr.save(); cr.translate(cx, cy+R*1.95); cr.scale(1, .28); cr.new_sub_path(); cr.arc(0, 0, R*k, 0, 2*math.pi); cr.restore()
        cr.set_source_rgba(*cyan, a*.7); cr.set_line_width(R*.06); cr.stroke()
    for k, a in ((1.7, .08), (1.45, .12), (1.25, .18)):
        rrect(cr, cx-R*k, cy-R*k*.8, R*k*2, R*k*1.6, R*.7); cr.set_source_rgba(*cyan, a); cr.fill()
    # floating gloves
    for s in (-1, 1):
        ell(cr, cx+s*R*1.45, cy+R*.5, R*.22, R*.22); fs(cr, (1, 1, 1), R*.06)
        ell(cr, cx+s*R*1.45, cy+R*.72, R*.17, R*.07); fs(cr, cyan, R*.04)
    # kim co (golden fillet) halo ring - nod to Journey to the West
    cr.save(); cr.translate(cx, cy-R*.85); cr.scale(1, .3); cr.new_sub_path(); cr.arc(0, 0, R*.75, 0, 2*math.pi); cr.restore()
    cr.set_source_rgb(*INK); cr.set_line_width(R*.17); cr.stroke_preserve(); cr.set_source_rgb(*gold); cr.set_line_width(R*.1); cr.stroke()
    # antenna
    limb(cr, (cx, cy-R*.82), (cx, cy-R*1.3), R*.07)
    ell(cr, cx, cy-R*1.36, R*.11, R*.11); fs(cr, H('#FF4B6E'), R*.05)
    rrect(cr, cx-R*1.0, cy-R*.8, R*2.0, R*1.6, R*.55); fs(cr, H('#DCE7F2'), R*.08)
    rrect(cr, cx-R*.82, cy-R*.62, R*1.64, R*1.2, R*.4); fs(cr, dk, R*.05)
    cr.save(); rrect(cr, cx-R*.82, cy-R*.62, R*1.64, R*1.2, R*.4); cr.clip()
    for i in range(10):
        cr.rectangle(cx-R, cy-R*.62+i*R*.13, R*2, R*.025); cr.set_source_rgba(*cyan, .13); cr.fill()
    # corner brackets + circuit cheeks
    cr.set_source_rgba(*cyan, .5); cr.set_line_width(R*.03)
    for sx in (-1, 1):
        cr.new_path(); cr.move_to(cx+sx*R*.7, cy+R*.4); cr.line_to(cx+sx*R*.55, cy+R*.4); cr.line_to(cx+sx*R*.5, cy+R*.5); cr.stroke()
        cr.new_path(); cr.move_to(cx+sx*R*.7, cy-R*.5); cr.line_to(cx+sx*R*.6, cy-R*.5); cr.stroke()
    cr.restore()
    k = e.get('eyes', 'open')
    for s in (-1, 1):
        x = cx+s*R*.36; y = cy-R*.12
        if k == 'flat':
            rrect(cr, x-R*.2, y-R*.02, R*.4, R*.08, R*.03); cr.set_source_rgb(*cyan); cr.fill()
        elif k == 'smile':
            stroke_curve(cr, [(x-R*.18, y+R*.06), (x-R*.1, y-R*.14), (x+R*.1, y-R*.14), (x+R*.18, y+R*.06)], R*.07, cyan)
        elif k == 'x':
            for a, b in (((-1, -1), (1, 1)), ((-1, 1), (1, -1))):
                limb(cr, (x+a[0]*R*.12, y+a[1]*R*.12), (x+b[0]*R*.12, y+b[1]*R*.12), R*.06, cyan)
        else:
            rrect(cr, x-R*.13, y-R*.2, R*.26, R*.38, R*.12); cr.set_source_rgb(*cyan); cr.fill()
    m = e.get('mouth', 'flat')
    if m == 'flat':
        rrect(cr, cx-R*.2, cy+R*.28, R*.4, R*.06, R*.03); cr.set_source_rgb(*cyan); cr.fill()
    elif m == 'talk':
        hh = R*(.05+.2*e.get('mop', .5)); rrect(cr, cx-R*.22, cy+R*.28, R*.44, hh, R*.03); cr.set_source_rgb(*cyan); cr.fill()
    elif m == 'smile':
        stroke_curve(cr, [(cx-R*.25, cy+R*.25), (cx-R*.12, cy+R*.4), (cx+R*.12, cy+R*.4), (cx+R*.25, cy+R*.25)], R*.06, cyan)
    elif m == 'wavy':
        stroke_curve(cr, [(cx-R*.25, cy+R*.3), (cx-R*.15, cy+R*.22), (cx-R*.05, cy+R*.38), (cx+R*.05, cy+R*.3), (cx+R*.15, cy+R*.22), (cx+R*.25, cy+R*.3)], R*.05, cyan)
    for s in (-1, 1):
        rrect(cr, cx+s*R*1.0-R*.1, cy-R*.2, R*.2, R*.4, R*.08); fs(cr, cyan, R*.05)
    # prayer-bead necklace + name badge
    for i in range(9):
        a = math.pi*(0.1+0.8*i/8)
        ell(cr, cx+math.cos(a)*R*.55, cy+R*.78+math.sin(a)*R*.3, R*.07, R*.07); fs(cr, H('#6B3F1D'), R*.03)
    rrect(cr, cx-R*.55, cy+R*1.1, R*1.1, R*.28, R*.06); fs(cr, dk, R*.04)
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(R*.125); cr.set_source_rgb(*cyan)
    cr.move_to(cx-R*.48, cy+R*1.3); cr.show_text('WESTWARD')

def hud_panel2(cr, x, y, w, h, title, lines, R=20, warn=False):
    cyan = H('#27D9F5')
    rrect(cr, x, y, w, h, R*.5); cr.set_source_rgba(.04, .16, .3, .9); cr.fill_preserve()
    cr.set_source_rgb(*(H('#FF4B6E') if warn else cyan)); cr.set_line_width(R*.12); cr.stroke()
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(R*1.1); cr.set_source_rgb(*(H('#FF4B6E') if warn else cyan))
    cr.move_to(x+R, y+R*1.8); cr.show_text(title)
    cr.set_font_size(R*.85); cr.set_source_rgb(.85, 1, 1)
    for i, l in enumerate(lines):
        cr.move_to(x+R, y+R*3.4+i*R*1.3); cr.show_text(l)


# ------------------------------------------------------------------ BAT GIOI (Tru Bat Gioi - Thien Bong Nguyen Soai thất thế)
@posed
def bajie(cr, cx, fy, R, e, body='down', rake=True, pouch=True):
    skin = H('#F2A5A0'); skin_d = H('#DD7F85'); skin_l = H('#F9C4BC')
    robe = H('#3F7482'); robe_d = H('#2B525E'); sash = H('#E8B93C'); pants = H('#7A6A58'); hoof = H('#4A372F'); steel = H('#CBD4DA')
    ly = fy-R*.8; ty = ly-R*1.0; cy = ty-R*.85
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    # curly pig tail
    stroke_curve(cr, [(cx-R*.55, ty+R*.95), (cx-R*1.0, ty+R*.9), (cx-R*1.05, ty+R*.45), (cx-R*.8, ty+R*.5)], R*.16, INK)
    stroke_curve(cr, [(cx-R*.55, ty+R*.95), (cx-R*1.0, ty+R*.9), (cx-R*1.05, ty+R*.45), (cx-R*.8, ty+R*.5)], R*.08, skin)
    def _shoe(cr, f, s):
        ell(cr, f[0]+s*R*.04, f[1]+R*.1, R*.27, R*.17); fs(cr, hoof, R*.06)
        cr.new_path(); cr.move_to(f[0]+s*R*.2, f[1]+R*.02); cr.line_to(f[0]+s*R*.2, f[1]+R*.2); cr.set_source_rgb(*INK); cr.set_line_width(R*.035); cr.stroke()
    draw_legs(cr, cx, ly, fy, R, P, .32, R*.36, pants, _shoe, _nom)
    hold = None
    if rake:
        sx = cx+R*1.32
        pole(cr, sx, ty-R*1.7, fy, R*.14, H('#7A4A22'), [(ty-R*1.45, ty-R*1.3)], H('#C9962E'), R)
        rrect(cr, sx-R*.42, ty-R*1.9, R*.84, R*.16, R*.05); fs(cr, steel, R*.045)
        for k in range(5):
            x0 = sx-R*.36+k*R*.18; poly(cr, [(x0-R*.05, ty-R*1.9), (x0, ty-R*2.35), (x0+R*.05, ty-R*1.9)], steel, R*.035)
        hold = {1: (sx-R*.02, ty+R*.55)} if not P else None
    hold = pose_hold(P, cx, ty+R*.2, R, R*1.72, 1.0, hold)
    _arms = lambda: arms2(cr, cx, ty+R*.2, R, R*1.72, skin, robe, body, hold, cuff=robe_d)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*1.72, R*1.25, robe)
    # sash first, then the big round belly hangs over it
    rrect(cr, cx-R*.9, ty+R*.98, R*1.8, R*.16, R*.05); fs(cr, sash, R*.05)
    for s in (-1, 1):
        poly(cr, [(cx+s*R*.3, ty+R*.05), (cx+s*R*.86, ty+R*.05), (cx+s*R*.86, ty+R*1.2), (cx+s*R*.6, ty+R*1.05)], robe_d, R*.045)
    ell(cr, cx, ty+R*.8, R*.72, R*.6); fs(cr, skin, R*.06)
    ell(cr, cx-R*.25, ty+R*.55, R*.24, R*.14, -.4); cr.set_source_rgba(1, 1, 1, .25); cr.fill()
    ell(cr, cx+R*.02, ty+R*.86, R*.05, R*.035); cr.set_source_rgb(*skin_d); cr.fill()
    for s in (-1, 1): poly(cr, [(cx+s*R*.92, ty+R*.98), (cx+s*R*.7, ty+R*1.3), (cx+s*R*.95, ty+R*1.2)], sash, R*.035)   # sash tails
    if pouch:
        ell(cr, cx+R*.8, ty+R*1.22, R*.16, R*.18); fs(cr, H('#8C5A2B'), R*.05)
        cr.select_font_face('Verdana', 0, 1); cr.set_font_size(R*.2); cr.set_source_rgb(1, .9, .4); cr.move_to(cx+R*.72, ty+R*1.29); cr.show_text('$')
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    # big floppy ears (behind head)
    for s in (-1, 1):
        cr.save(); cr.translate(cx+s*R*.95, cy-R*.3); cr.rotate(s*(.55+e.get('ear', 0)))
        ell(cr, 0, R*.18, R*.4, R*.62); fs(cr, skin, R*.06); ell(cr, 0, R*.22, R*.24, R*.42); fs(cr, skin_d, R*.03, stroke=False); cr.restore()
    head_shape(cr, cx, cy, R, skin, 1.12, .95)
    # bristle tuft + worn gold circlet
    for k in (-2, -1, 0, 1, 2):
        stroke_curve(cr, [(cx+k*R*.13, cy-R*.86), (cx+k*R*.16, cy-R*1.08), (cx+k*R*.22, cy-R*1.2)], R*.07, H('#3A2A22'))
    stroke_curve(cr, [(cx-R*.8, cy-R*.6), (cx-R*.4, cy-R*.82), (cx+R*.4, cy-R*.82), (cx+R*.8, cy-R*.6)], R*.16, INK)
    stroke_curve(cr, [(cx-R*.8, cy-R*.6), (cx-R*.4, cy-R*.82), (cx+R*.4, cy-R*.82), (cx+R*.8, cy-R*.6)], R*.09, sash)
    # snout
    ell(cr, cx, cy+R*.27, R*.42, R*.29); fs(cr, skin_l, R*.06)
    ell(cr, cx-R*.08, cy+R*.17, R*.14, R*.07, -.3); cr.set_source_rgba(1, 1, 1, .3); cr.fill()
    for s in (-1, 1): ell(cr, cx+s*R*.14, cy+R*.28, R*.07, R*.1); cr.set_source_rgb(*skin_d); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(R*.02); cr.stroke()
    face(cr, cx, cy, R, e, ex=.4, ey=-.14, my=.72, eye_col=INK, brow_col=H('#3A2A22'), brow_thick=2.0, brow_w=.2, eye_s=.92, nose=None)
    for s in (-1, 1): poly(cr, [(cx+s*R*.33, cy+R*.72), (cx+s*R*.38, cy+R*.58), (cx+s*R*.26, cy+R*.64)], H('#FFF8E8'), R*.025)
    he(cr)
    if _lay == 'late': _arms()
    return cy


# ------------------------------------------------------------------ VILLAGERS (extras, ep03+)
@posed
def villager(cr, cx, fy, R, e, body='down', shirt='#7BA05B', hat=True, granny=False, tool=None):
    skin = H('#F0C69C'); shirt_c = H(shirt); pants = H('#6B5A48'); hair = H('#E8E4DC') if granny else H('#2E2018')
    ly = fy-R*.55; ty = ly-R*.9; cy = ty-R*.8
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    def _shoe(cr, f, s): straw_sandal(cr, f[0], f[1]+R*.04, R*.8, s, H('#B98F4A'))
    draw_legs(cr, cx, ly, fy, R, P, .24, R*.24, pants, _shoe, _nom)
    hold = pose_hold(P, cx, ty+R*.15, R, R*.85, 1.0, None)
    _arms = lambda: arms2(cr, cx, ty+R*.15, R, R*.85, skin, shirt_c, body, hold)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*.9, R*1.0, shirt_c)
    rrect(cr, cx-R*.45, ty+R*.72, R*.9, R*.1, R*.04); fs(cr, H('#8B5A2B') if not granny else H('#C0504A'), R*.04)
    if granny:
        for k in range(4): ell(cr, cx-R*.3+k*R*.2, ty+R*.35, R*.05, R*.05); cr.set_source_rgb(1, .9, .6); cr.fill()
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    for s in (-1, 1): ell(cr, cx+s*R*.98, cy+R*.1, R*.1, R*.17); fs(cr, skin, R*.05)
    head_shape(cr, cx, cy, R, skin, 1.0, .93)
    if granny:
        ell(cr, cx, cy-R*.95, R*.3, R*.26); fs(cr, hair, R*.05)          # bun
        poly(cr, [(cx-R*.95, cy-R*.05), (cx-R*.7, cy-R*.75), (cx+R*.7, cy-R*.75), (cx+R*.95, cy-R*.05), (cx+R*.6, cy-R*.42), (cx-R*.6, cy-R*.42)], hair, R*.04)
    else:
        poly(cr, [(cx-R*.9, cy-R*.05), (cx-R*.7, cy-R*.7), (cx+R*.7, cy-R*.7), (cx+R*.9, cy-R*.05), (cx+R*.55, cy-R*.5), (cx-R*.55, cy-R*.5)], hair, R*.04)
    if hat:
        poly(cr, [(cx-R*1.25, cy-R*.5), (cx, cy-R*1.5), (cx+R*1.25, cy-R*.5)], H('#E6CB82'), R*.06)
        for k in range(-3, 4): cr.new_path(); cr.move_to(cx, cy-R*1.5); cr.line_to(cx+k*R*.38, cy-R*.5); cr.set_source_rgba(.5, .38, .15, .5); cr.set_line_width(R*.025); cr.stroke()
        stroke_curve(cr, [(cx-R*.55, cy-R*.5), (cx-R*.5, cy+R*.1)], R*.03, H('#8B5A2B')); stroke_curve(cr, [(cx+R*.55, cy-R*.5), (cx+R*.5, cy+R*.1)], R*.03, H('#8B5A2B'))
    face(cr, cx, cy, R, e, ex=.32, ey=.05, my=.5, brow_col=(H('#999999') if granny else H('#2E2018')), nose='dot')
    he(cr)
    if _lay == 'late': _arms()
    return cy


# ------------------------------------------------------------------ IMP (yeu quai nho, nhom "mong vuot den")
@posed
def imp(cr, cx, fy, R, e, body='down', boss=False, club=True):
    skin = H('#7B5AA0') if not boss else H('#5C3F86'); vest = H('#5A4030'); bone = H('#F3EAD0'); pants = H('#2F2A3A')
    ly = fy-R*.55; ty = ly-R*.9; cy = ty-R*.8
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    stroke_curve(cr, [(cx-R*.4, ty+R*.8), (cx-R*1.0, ty+R*.9), (cx-R*1.1, ty+R*.3)], R*.14, INK); stroke_curve(cr, [(cx-R*.4, ty+R*.8), (cx-R*1.0, ty+R*.9), (cx-R*1.1, ty+R*.3)], R*.07, skin)
    def _shoe(cr, f, s): ell(cr, f[0]+s*R*.03, f[1]+R*.08, R*.24, R*.13); fs(cr, H('#3A2A22'), R*.05)
    draw_legs(cr, cx, ly, fy, R, P, .24, R*.25, pants, _shoe, _nom)
    hold = None
    if club and not P:
        hold = {1: (cx+R*.8, ty+R*.5)}
        pole(cr, cx+R*.95, ty-R*.5, fy-R*.2, R*.15, H('#6A4425'), [], H('#999999'), R)
        ell(cr, cx+R*.95, ty-R*.55, R*.3, R*.28); fs(cr, H('#6A4425'), R*.05)
        for a in (-.6, 0, .6): poly(cr, [(cx+R*.95+math.sin(a)*R*.22-R*.04, ty-R*.55-math.cos(a)*R*.22), (cx+R*.95+math.sin(a)*R*.42, ty-R*.55-math.cos(a)*R*.42), (cx+R*.95+math.sin(a)*R*.22+R*.04, ty-R*.55-math.cos(a)*R*.22)], H('#C9D2D8'), R*.025)
    hold = pose_hold(P, cx, ty+R*.15, R, R*.85, 1.0, hold)
    _arms = lambda: arms2(cr, cx, ty+R*.15, R, R*.85, skin, vest, body, hold)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*.9, R*1.0, vest)
    for k in (-1, 0, 1): stroke_curve(cr, [(cx+k*R*.12-R*.04, ty+R*.25), (cx+k*R*.12+R*.05, ty+R*.6)], R*.07, H('#E9DFF2'))   # claw mark
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    for s in (-1, 1): poly(cr, [(cx+s*R*.85, cy-R*.15), (cx+s*R*1.35, cy-R*.5), (cx+s*R*.9, cy+R*.2)], skin, R*.05)
    for s in (-1, 1): poly(cr, [(cx+s*R*.45, cy-R*.75), (cx+s*R*.62, cy-R*1.3), (cx+s*R*.22, cy-R*.85)], bone, R*.045)
    head_shape(cr, cx, cy, R, skin, 1.02, .92)
    if boss: stroke_curve(cr, [(cx-R*.85, cy-R*.35), (cx-R*.4, cy-R*.62), (cx+R*.4, cy-R*.62), (cx+R*.85, cy-R*.35)], R*.16, H('#B02A2A')); stroke_curve(cr, [(cx+R*.35, cy-R*.55), (cx+R*.5, cy-R*.05)], R*.05, H('#2A1020'))
    face(cr, cx, cy, R, e, ex=.33, ey=.0, my=.52, eye_col=INK, iris=H('#E23B3B'), brow_col=H('#2A1020'), brow_thick=1.8, nose='dot')
    for s in (-1, 1): poly(cr, [(cx+s*R*.3, cy+R*.58), (cx+s*R*.36, cy+R*.42), (cx+s*R*.2, cy+R*.5)], bone, R*.02)
    he(cr)
    if _lay == 'late': _arms()
    return cy


# ------------------------------------------------------------------ SA TANG (ep04)
@posed
def satang(cr, cx, fy, R, e, body='down', staff=True):
    skin = H('#C99262'); skin_d = H('#A8734A'); robe = H('#2F4A66'); robe_d = H('#223750'); steel = H('#9AA6B0'); steel_d = H('#6C7884')
    wood = H('#5A3A22'); gold = H('#C9A34A'); pants = H('#26364A'); boot = H('#3A2A22')
    ly = fy-R*.8; ty = ly-R*1.0; cy = ty-R*.85
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    # dark scarf tail
    poly(cr, [(cx-R*.5, ty+R*.1), (cx-R*1.1, ty+R*1.0), (cx-R*.95, ty+R*1.45), (cx-R*.4, ty+R*.9)], robe_d, R*.05)
    def _shoe(cr, f, s):
        rrect(cr, f[0]-R*.27+s*R*.04, f[1]-R*.06, R*.54, R*.24, R*.09); fs(cr, boot, R*.055)
    def _greave(cr, pt, s):
        x, y, tx_, ty_ = pt(.6); rrect(cr, x-R*.19, y-R*.1, R*.38, R*.2, R*.05); fs(cr, steel, R*.045)
    draw_legs(cr, cx, ly, fy, R, P, .3, R*.34, pants, _shoe, _nom, _greave)
    hold = None
    if staff:
        sx = cx+R*1.22
        pole(cr, sx, ty-R*1.85, fy, R*.15, wood, [(ty-R*1.85, ty-R*1.65), (fy-R*.4, fy)], gold, R)
        # crescent moon head + spade blade
        cr.new_path(); cr.arc(sx, ty-R*2.0, R*.34, math.pi*.08, math.pi*.92); cr.set_source_rgb(*INK); cr.set_line_width(R*.17); cr.stroke_preserve(); cr.set_source_rgb(*steel); cr.set_line_width(R*.09); cr.stroke()
        poly(cr, [(sx-R*.14, ty-R*1.9), (sx, ty-R*2.55), (sx+R*.14, ty-R*1.9)], steel, R*.04)
        hold = {1: (sx-R*.02, ty+R*.6)} if not P else None
    hold = pose_hold(P, cx, ty+R*.2, R, R*1.38, 1.0, hold)
    _arms = lambda: arms2(cr, cx, ty+R*.2, R, R*1.38, skin, robe, body, hold, cuff=steel)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*1.38, R*1.25, robe)
    # open collar, belt, lower robe panels
    poly(cr, [(cx-R*.28, ty+R*.02), (cx, ty+R*.55), (cx+R*.28, ty+R*.02)], skin, R*.04)
    rrect(cr, cx-R*.7, ty+R*.9, R*1.4, R*.2, R*.05); fs(cr, wood, R*.05); rrect(cr, cx-R*.1, ty+R*.92, R*.2, R*.16, R*.03); fs(cr, gold, R*.035)
    # steel shoulder plates
    for s in (-1, 1):
        ell(cr, cx+s*R*.7, ty+R*.15, R*.36, R*.25); fs(cr, steel, R*.06)
        for k in (-1, 0, 1): stroke_curve(cr, [(cx+s*R*.7+k*R*.14, ty+R*.0), (cx+s*R*.7+k*R*.14, ty+R*.25)], R*.03, steel_d)
    # big wooden bead necklace
    for i in range(9):
        a = math.pi*(.12+.76*i/8); bx = cx+math.cos(a)*R*.62; by = ty-R*.04+math.sin(a)*R*.62
        ell(cr, bx, by, R*.11, R*.11); fs(cr, wood, R*.03)
    ell(cr, cx, ty+R*.62, R*.13, R*.13); fs(cr, wood, R*.03)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    for s in (-1, 1): ell(cr, cx+s*R*1.0, cy+R*.12, R*.1, R*.18); fs(cr, skin, R*.05)
    head_shape(cr, cx, cy, R, skin, 1.0, .95)
    # strong brow shadow + stubble jaw + goatee, dark topknot band
    cr.save(); ell(cr, cx, cy, R*.96, R*.91); cr.clip()
    cr.new_path(); cr.move_to(cx-R*.95, cy+R*.25); cr.curve_to(cx-R*.7, cy+R*1.0, cx+R*.7, cy+R*1.0, cx+R*.95, cy+R*.25)
    cr.curve_to(cx+R*.7, cy+R*.62, cx+R*.3, cy+R*.78, cx, cy+R*.74); cr.curve_to(cx-R*.3, cy+R*.78, cx-R*.7, cy+R*.62, cx-R*.95, cy+R*.25)
    cr.close_path(); cr.set_source_rgba(.17, .11, .09, .85); cr.fill(); cr.restore()
    poly(cr, [(cx-R*.2, cy+R*.78), (cx, cy+R*1.2), (cx+R*.2, cy+R*.78)], H('#2A1C16'), R*.04)
    stroke_curve(cr, [(cx-R*.9, cy-R*.5), (cx-R*.45, cy-R*.78), (cx+R*.45, cy-R*.78), (cx+R*.9, cy-R*.5)], R*.2, INK)
    stroke_curve(cr, [(cx-R*.9, cy-R*.5), (cx-R*.45, cy-R*.78), (cx+R*.45, cy-R*.78), (cx+R*.9, cy-R*.5)], R*.11, H('#7A1F1F'))
    ell(cr, cx, cy-R*.7, R*.1, R*.1); fs(cr, gold, R*.035)
    face(cr, cx, cy, R, e, ex=.33, ey=.02, my=.52, eye_col=INK, brow_col=H('#1E1410'), brow_thick=2.6, brow_w=.24, iris=H('#3A2418'), nose='dot')
    he(cr)
    if _lay == 'late': _arms()
    return cy


# ------------------------------------------------------------------ WATER IMP (thuy quai, ep04)
@posed
def naga(cr, cx, fy, R, e, body='down', boss=False, spear=True, guard=False):
    skin = H('#4E9AA0') if not boss else H('#2F6E78'); belly = H('#BFE3D8'); vest = H('#2C3A55') if not boss else H('#1E1E2A'); fin = H('#7FD0C8') if not boss else H('#4FA6A8'); pants = H('#2A4A5A')
    if guard: skin = H('#8FC1DE'); vest = H('#2D5FA8'); fin = H('#E3F3FA'); pants = H('#1F3F73')
    ly = fy-R*.55; ty = ly-R*.9; cy = ty-R*.8
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    poly(cr, [(cx-R*.4, ty+R*.7), (cx-R*1.25, ty+R*1.0), (cx-R*1.0, ty+R*.55), (cx-R*1.3, ty+R*.35)], fin, R*.05)   # fish tail
    def _shoe(cr, f, s):
        poly(cr, [(f[0]-R*.2, f[1]+R*.02), (f[0]+s*R*.3, f[1]+R*.1), (f[0]+s*R*.36, f[1]+R*.2), (f[0]-R*.16, f[1]+R*.2)], fin, R*.04)
    draw_legs(cr, cx, ly, fy, R, P, .24, R*.25, pants, _shoe, _nom)
    hold = None
    if spear and not P:
        hold = {1: (cx+R*.85, ty+R*.5)}
        pole(cr, cx+R*1.0, ty-R*1.2, fy-R*.2, R*.12, H('#6A4425'), [], H('#999999'), R)
        for k in (-1, 0, 1): poly(cr, [(cx+R*1.0+k*R*.2-R*.05, ty-R*1.2), (cx+R*1.0+k*R*.2, ty-R*1.75-(R*.15 if k == 0 else 0)), (cx+R*1.0+k*R*.2+R*.05, ty-R*1.2)], H('#C9D2D8'), R*.03)
        stroke_curve(cr, [(cx+R*.8, ty-R*1.2), (cx+R*1.2, ty-R*1.2)], R*.05, H('#C9D2D8'))
    hold = pose_hold(P, cx, ty+R*.15, R, R*.85, 1.0, hold)
    _arms = lambda: arms2(cr, cx, ty+R*.15, R, R*.85, skin, vest, body, hold)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*.9, R*1.0, vest)
    for j in range(3):
        for i in range(4): cr.new_path(); cr.arc(cx-R*.3+i*R*.2+(R*.1 if j % 2 else 0), ty+R*.3+j*R*.2, R*.1, 0, math.pi); cr.set_source_rgba(.5, .8, .85, .7); cr.set_line_width(R*.03); cr.stroke()
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    for s in (-1, 1):
        poly(cr, [(cx+s*R*.85, cy-R*.35), (cx+s*R*1.55, cy-R*.55), (cx+s*R*1.5, cy-R*.05), (cx+s*R*1.45, cy+R*.35), (cx+s*R*.88, cy+R*.15)], fin, R*.045)
        for k in (0, 1, 2): stroke_curve(cr, [(cx+s*R*.95, cy-R*.1+k*R*.1), (cx+s*R*1.4, cy-R*.3+k*R*.2)], R*.02, skin)
    head_shape(cr, cx, cy, R, skin, 1.02, .92)
    for k in (-1, 0, 1): poly(cr, [(cx+k*R*.28-R*.12, cy-R*.82), (cx+k*R*.28, cy-R*1.35+abs(k)*R*.18), (cx+k*R*.28+R*.12, cy-R*.82)], fin, R*.04)   # dorsal crest
    if boss: stroke_curve(cr, [(cx-R*.85, cy-R*.3), (cx-R*.4, cy-R*.58), (cx+R*.4, cy-R*.58), (cx+R*.85, cy-R*.3)], R*.15, H('#2A2A34'))
    if guard:
        cr.save(); ell(cr, cx, cy, R*1.0, R*.9); cr.clip(); rrect(cr, cx-R*1.1, cy-R*1.0, R*2.2, R*.78, R*.2); fs(cr, H('#3F7FD0'), R*.06); cr.restore()
        poly(cr, [(cx-R*.12, cy-R*.95), (cx, cy-R*1.55), (cx+R*.12, cy-R*.95)], H('#F5C842'), R*.04)
        stroke_curve(cr, [(cx-R*.85, cy-R*.3), (cx-R*.4, cy-R*.5), (cx+R*.4, cy-R*.5), (cx+R*.85, cy-R*.3)], R*.1, H('#F5C842'))
    for k in (-2, 2): ell(cr, cx+k*R*.25, cy-R*.5, R*.07, R*.07); cr.set_source_rgba(.85, 1, .95, .6); cr.fill()
    face(cr, cx, cy, R, e, ex=.33, ey=.0, my=.52, eye_col=INK, iris=H('#F2D13A'), brow_col=H('#16323A'), brow_thick=1.8, nose='dot')
    for s in (-1, 1): poly(cr, [(cx+s*R*.3, cy+R*.58), (cx+s*R*.36, cy+R*.42), (cx+s*R*.2, cy+R*.5)], H('#F3EAD0'), R*.02)
    he(cr)
    if _lay == 'late': _arms()
    return cy


# ------------------------------------------------------------------ BACH LONG MA (horse form, ep05)
@posed
def horse(cr, cx, fy, R, e, body='down', saddle=False, mark=True, flip=False):
    """white horse, chibi: front-facing long head, side-view body trailing to the left (flip=True mirrors)."""
    if flip: cr.save(); cr.translate(cx, 0); cr.scale(-1, 1); cr.translate(-cx, 0)
    coat = H('#F7F5F0'); coat_d = H('#D3D9E6'); mane = H('#BFE6F5'); mane_d = H('#7EC3E6'); hoof = H('#6F7585'); jade = H('#4FD6C8')
    pose = e.get('pose', 'stand'); ph = 1 if pose in ('walk_a', 'run_a') else (-1 if pose in ('walk_b', 'run_b') else 0)
    kneel = pose in ('kneel', 'sit', 'fall')
    by = fy-R*(1.5 if not kneel else .95); bx = cx-R*1.5
    top = by-R*.72
    cy = top-R*.95 if not kneel else top-R*1.05
    # tail
    stroke_curve(cr, [(bx-R*1.35, by-R*.3), (bx-R*2.2, by-R*.1), (bx-R*2.3, by+R*.7), (bx-R*1.9, by+R*1.3)], R*.4, INK)
    stroke_curve(cr, [(bx-R*1.35, by-R*.3), (bx-R*2.2, by-R*.1), (bx-R*2.3, by+R*.7), (bx-R*1.9, by+R*1.3)], R*.27, mane)
    def leg(x, y0, lift, col):
        lf = R*.22 if lift else 0
        rrect(cr, x-R*.15, y0, R*.3, fy-y0-lf-R*.1, R*.12); fs(cr, col, R*.05)
        rrect(cr, x-R*.19, fy-R*.22-lf, R*.38, R*.22, R*.07); fs(cr, hoof, R*.04)
    if not kneel:
        leg(bx-R*.95, by+R*.35, ph == 1, coat_d); leg(bx+R*.9, by+R*.35, ph == -1, coat_d)
    # neck (arched)
    poly(cr, [(bx+R*.6, by-R*.5), (cx-R*.5, cy+R*.55), (cx+R*.5, cy+R*.55), (bx+R*1.5, by+R*.35)], coat, R*.06)
    # body
    ell(cr, bx, by, R*1.55, R*.78); g = cairo.RadialGradient(bx-R*.3, by-R*.4, R*.2, bx, by, R*1.8); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, *coat_d); cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(R*.07); cr.stroke()
    ell(cr, bx-R*.4, by-R*.32, R*.6, R*.18, -.15); cr.set_source_rgba(1, 1, 1, .55); cr.fill()
    if saddle:
        rrect(cr, bx-R*.6, by-R*.92, R*1.2, R*.32, R*.1); fs(cr, H('#C8232C'), R*.05); rrect(cr, bx-R*.66, by-R*.65, R*1.32, R*.16, R*.05); fs(cr, H('#F5C842'), R*.04)
    if not kneel:
        leg(bx-R*.45, by+R*.4, ph == -1, coat); leg(bx+R*1.25, by+R*.4, ph == 1, coat)
    else:
        for xx in (-.5, .9): rrect(cr, bx+xx*R-R*.18, by+R*.3, R*.36, R*.45, R*.11); fs(cr, coat, R*.05)
    # mane flowing down the neck
    stroke_curve(cr, [(cx-R*.55, cy-R*.2), (cx-R*1.1, cy+R*.5), (cx-R*1.3, cy+R*1.1), (cx-R*1.05, cy+R*1.7)], R*.42, INK)
    stroke_curve(cr, [(cx-R*.55, cy-R*.2), (cx-R*1.1, cy+R*.5), (cx-R*1.3, cy+R*1.1), (cx-R*1.05, cy+R*1.7)], R*.3, mane)
    stroke_curve(cr, [(cx-R*.75, cy+R*.1), (cx-R*1.1, cy+R*.8)], R*.07, mane_d)
    # ears
    for sx_ in (-1, 1): poly(cr, [(cx+sx_*R*.33, cy-R*.85), (cx+sx_*R*.55, cy-R*1.65), (cx+sx_*R*.1, cy-R*.95)], coat, R*.05); poly(cr, [(cx+sx_*R*.32, cy-R*.98), (cx+sx_*R*.48, cy-R*1.42), (cx+sx_*R*.2, cy-R*1.02)], H('#F5C8CE'), 0)
    head_shape(cr, cx, cy, R, coat, .8, 1.08)
    stroke_curve(cr, [(cx-R*.25, cy-R*.95), (cx-R*.45, cy-R*.55), (cx-R*.3, cy-R*.25)], R*.22, INK); stroke_curve(cr, [(cx-R*.25, cy-R*.95), (cx-R*.45, cy-R*.55), (cx-R*.3, cy-R*.25)], R*.14, mane)
    if mark:
        for k in range(3): poly(cr, [(cx+R*.08, cy-R*.72+k*R*.1), (cx+R*.16, cy-R*.82+k*R*.1), (cx+R*.24, cy-R*.72+k*R*.1), (cx+R*.16, cy-R*.62+k*R*.1)], jade, R*.02)
    # long muzzle
    ell(cr, cx, cy+R*.72, R*.43, R*.42); fs(cr, H('#F1ECEE'), R*.05)
    for sx_ in (-1, 1): ell(cr, cx+sx_*R*.16, cy+R*.62, R*.05, R*.085, sx_*.4); cr.set_source_rgb(*H('#8A7E86')); cr.fill()
    face(cr, cx, cy, R, e, ex=.4, ey=-.08, my=.92, eye_col=INK, brow_col=H('#6A7080'), brow_thick=1.6, brow_w=.2, iris=H('#4F8FE0'), nose=None)
    if flip: cr.restore()
    return cy


# ------------------------------------------------------------------ TAI BACH KIM TINH / THIEN QUAN (ep05)
@posed
def tbkt(cr, cx, fy, R, e, body='down', elder=True, robe='#E8E4F5'):
    skin = H('#F0D2B0'); robe_c = H(robe); trim = H('#C9A34A'); pants = H('#C9C2DD')
    ly = fy-R*.55; ty = ly-R*.9; cy = ty-R*.8
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    def _shoe(cr, f, s): ell(cr, f[0]+s*R*.03, f[1]+R*.08, R*.25, R*.12); fs(cr, trim, R*.04)
    draw_legs(cr, cx, ly, fy, R, P, .24, R*.26, pants, _shoe, _nom)
    hold = pose_hold(P, cx, ty+R*.15, R, R*.95, 1.0, None)
    _arms = lambda: arms2(cr, cx, ty+R*.15, R, R*.95, skin, robe_c, body, hold, cuff=trim)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*1.0, R*1.1, robe_c)
    rrect(cr, cx-R*.5, ty+R*.78, R*1.0, R*.1, R*.04); fs(cr, trim, R*.04)
    poly(cr, [(cx-R*.2, ty), (cx, ty+R*.5), (cx+R*.2, ty)], trim, R*.03)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    for s in (-1, 1): ell(cr, cx+s*R*.98, cy+R*.1, R*.1, R*.17); fs(cr, skin, R*.05)
    head_shape(cr, cx, cy, R, skin, 1.0, .93)
    if elder:
        poly(cr, [(cx-R*.75, cy+R*.35), (cx-R*.55, cy+R*1.3), (cx, cy+R*1.75), (cx+R*.55, cy+R*1.3), (cx+R*.75, cy+R*.35), (cx+R*.3, cy+R*.62), (cx-R*.3, cy+R*.62)], H('#F4F4F6'), R*.045)
        stroke_curve(cr, [(cx-R*.82, cy-R*.2), (cx-R*.75, cy+R*.25)], R*.14, H('#F4F4F6')); stroke_curve(cr, [(cx+R*.82, cy-R*.2), (cx+R*.75, cy+R*.25)], R*.14, H('#F4F4F6'))
    # heavenly official hat
    rrect(cr, cx-R*.7, cy-R*1.05, R*1.4, R*.55, R*.18); fs(cr, H('#2B2F55') if not elder else H('#C9A34A'), R*.05)
    for s in (-1, 1): rrect(cr, cx+s*R*.7-R*.02, cy-R*.92, R*.55*s if s > 0 else -R*.55, R*.1, R*.04) if False else None
    for s in (-1, 1): poly(cr, [(cx+s*R*.7, cy-R*.86), (cx+s*R*1.45, cy-R*.9), (cx+s*R*1.45, cy-R*.78), (cx+s*R*.7, cy-R*.74)], H('#2B2F55') if not elder else H('#C9A34A'), R*.035)
    ell(cr, cx, cy-R*.8, R*.1, R*.1); fs(cr, H('#C8232C'), R*.03)
    face(cr, cx, cy, R, e, ex=.32, ey=.0, my=.5, brow_col=(H('#E8E8EE') if elder else H('#2E2018')), nose='dot')
    he(cr)
    if _lay == 'late': _arms()
    return cy


# ------------------------------------------------------------------ BACH LONG (white dragon form, ep05) - prop, not a rigged character
def dragon_white(cr, cx, cy, s=1.0, t=0.0, rise=1.0):
    """serpentine white dragon arching over (cx,cy). rise 0..1 grows the body out of the water."""
    coat = H('#FAFBFF'); coat_d = H('#C9D8F0'); belly = H('#BFE6F5'); jade = H('#4FD6C8'); gold = H('#F5C842')
    cr.save(); cr.translate(cx, cy); cr.scale(s, s)
    N = 72; pts = []
    for i in range(N+1):
        u = i/N; x = -380+u*760; y = -math.sin(u*math.pi*1.0)*320*rise + math.sin(u*9+t*4)*26*(1-u*.2) + (u*u)*40
        pts.append((x, y))
    # mane spikes along the back
    for i in range(3, N-2, 3):
        x, y = pts[i]; a = math.atan2(pts[i+1][1]-pts[i-1][1], pts[i+1][0]-pts[i-1][0])-math.pi/2; r = 60*(.4+i/N*.8)
        poly(cr, [(x-14, y), (x+math.cos(a)*r, y+math.sin(a)*r), (x+14, y)], H('#8FD0EE'), 3)
    rr = [12+34*(i/N)**.8 for i in range(N+1)]
    for i in range(N+1):
        x, y = pts[i]; ell(cr, x, y, rr[i]+5, rr[i]+5); cr.set_source_rgb(*INK); cr.fill()
    for i in range(N+1):
        x, y = pts[i]; r = rr[i]; ell(cr, x, y, r, r); g = cairo.RadialGradient(x-r*.3, y-r*.5, r*.1, x, y+r*.2, r*1.15); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(.7, *coat); g.add_color_stop_rgb(1, *coat_d); cr.set_source(g); cr.fill()
        if i % 5 == 0: cr.new_path(); cr.arc(x, y+r*.1, r*.8, .5, 2.6); cr.set_source_rgba(.55, .75, .95, .8); cr.set_line_width(4); cr.stroke()
    # tail fin
    x, y = pts[0]; poly(cr, [(x, y), (x-70, y-40), (x-50, y+10), (x-80, y+40)], H('#8FD0EE'), 4)
    # head at the far end
    hx, hy = pts[-1]; hx += 40; hy += 0
    for sx_ in (-1, 1):
        stroke_curve(cr, [(hx+sx_*30, hy-40), (hx+sx_*52, hy-80), (hx+sx_*66, hy-110), (hx+sx_*44, hy-150)], 14, INK); stroke_curve(cr, [(hx+sx_*30, hy-40), (hx+sx_*52, hy-80), (hx+sx_*66, hy-110), (hx+sx_*44, hy-150)], 7, gold)
        stroke_curve(cr, [(hx+sx_*50, hy+50), (hx+sx_*110, hy+30+math.sin(t*5)*18), (hx+sx_*160, hy+60), (hx+sx_*190, hy+100)], 6, (.95, .97, 1))
    ell(cr, hx, hy, 70, 62); g = cairo.RadialGradient(hx-20, hy-25, 8, hx, hy, 80); g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, *coat_d); cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
    ell(cr, hx+8, hy+34, 46, 30); fs(cr, H('#F1F6FF'), 5)
    for sx_ in (-1, 1): ell(cr, hx+8+sx_*14, hy+30, 5, 7); cr.set_source_rgb(*H('#7A8AA8')); cr.fill()
    for sx_ in (-1, 1):
        ell(cr, hx+sx_*30, hy-12, 14, 16); cr.set_source_rgb(1, 1, 1); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke(); ell(cr, hx+sx_*30, hy-10, 8, 10); cr.set_source_rgb(*H('#4F8FE0')); cr.fill()
        stroke_curve(cr, [(hx+sx_*14, hy-34), (hx+sx_*44, hy-40)], 6, (.45, .5, .6))
    for k in range(3): poly(cr, [(hx-8, hy-26+k*8), (hx, hy-36+k*8), (hx+8, hy-26+k*8)], jade, 1.5)
    stroke_curve(cr, [(hx-20, hy+46), (hx+4, hy+56), (hx+28, hy+46)], 4, INK)
    cr.restore()


# ------------------------------------------------------------------ HAC NHA (ep06) - black-armoured demon general
@posed
def hacnha(cr, cx, fy, R, e, body='down', blade=False):
    skin = H('#8E8AA8'); arm = H('#23222E'); arm_l = H('#3A3848'); silver = H('#B8BCCB'); red = H('#9E2A34'); pants = H('#1A1822'); horn = H('#E8DDC4')
    ly = fy-R*.8; ty = ly-R*1.0; cy = ty-R*.85
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    # short tattered cape
    poly(cr, [(cx-R*.6, ty+R*.05), (cx-R*1.25, ty+R*1.2), (cx-R*.9, ty+R*1.5), (cx-R*.5, ty+R*1.2), (cx-R*.2, ty+R*1.5), (cx+R*.2, ty+R*.9)], red, R*.05)
    def _shoe(cr, f, s):
        rrect(cr, f[0]-R*.28+s*R*.04, f[1]-R*.08, R*.56, R*.26, R*.09); fs(cr, arm, R*.055)
    def _greave(cr, pt, s):
        x, y, tx_, ty_ = pt(.6); rrect(cr, x-R*.2, y-R*.1, R*.4, R*.22, R*.05); fs(cr, arm_l, R*.045)
    draw_legs(cr, cx, ly, fy, R, P, .3, R*.36, pants, _shoe, _nom, _greave)
    hold = pose_hold(P, cx, ty+R*.2, R, R*1.4, 1.0, None)
    _arms = lambda: arms2(cr, cx, ty+R*.2, R, R*1.4, skin, arm, body, hold, cuff=silver)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*1.4, R*1.3, arm)
    # chest plate with crow emblem + belt
    poly(cr, [(cx-R*.5, ty+R*.08), (cx+R*.5, ty+R*.08), (cx+R*.4, ty+R*.8), (cx, ty+R*.95), (cx-R*.4, ty+R*.8)], arm_l, R*.05)
    poly(cr, [(cx-R*.16, ty+R*.28), (cx+R*.2, ty+R*.34), (cx+R*.06, ty+R*.46), (cx+R*.2, ty+R*.62), (cx-R*.14, ty+R*.52)], silver, R*.03)
    rrect(cr, cx-R*.72, ty+R*.95, R*1.44, R*.2, R*.05); fs(cr, red, R*.05)
    for s in (-1, 1):
        ell(cr, cx+s*R*.74, ty+R*.12, R*.4, R*.28); fs(cr, arm_l, R*.06)
        for k in (-1, 0, 1): poly(cr, [(cx+s*R*.74+k*R*.16-R*.05, ty-R*.08), (cx+s*R*.74+k*R*.16, ty-R*.34), (cx+s*R*.74+k*R*.16+R*.05, ty-R*.08)], silver, R*.025)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    for s in (-1, 1): poly(cr, [(cx+s*R*.9, cy+R*.0), (cx+s*R*1.22, cy-R*.12), (cx+s*R*.92, cy+R*.3)], skin, R*.04)
    head_shape(cr, cx, cy, R, skin, 1.0, .95)
    # curved short horns + black swept hair + scar
    for s in (-1, 1): poly(cr, [(cx+s*R*.52, cy-R*.78), (cx+s*R*.95, cy-R*1.1), (cx+s*R*1.12, cy-R*1.55), (cx+s*R*.76, cy-R*1.12), (cx+s*R*.3, cy-R*.86)], horn, R*.045)
    cr.save(); ell(cr, cx, cy, R*.96, R*.91); cr.clip()
    cr.new_path(); cr.move_to(cx-R*1.0, cy-R*.1); cr.curve_to(cx-R*.9, cy-R*1.0, cx+R*.9, cy-R*1.0, cx+R*1.0, cy-R*.1); cr.curve_to(cx+R*.7, cy-R*.5, cx+R*.2, cy-R*.35, cx-R*.1, cy-R*.62); cr.curve_to(cx-R*.5, cy-R*.35, cx-R*.8, cy-R*.5, cx-R*1.0, cy-R*.1)
    cr.close_path(); cr.set_source_rgb(*H('#16141E')); cr.fill(); cr.restore()
    stroke_curve(cr, [(cx+R*.38, cy-R*.3), (cx+R*.5, cy+R*.12)], R*.05, H('#5A2A3A'))
    face(cr, cx, cy, R, e, ex=.33, ey=.05, my=.52, eye_col=INK, brow_col=H('#16141E'), brow_thick=2.8, brow_w=.26, iris=H('#F2C230'), nose='dot')
    poly(cr, [(cx-R*.12, cy+R*.62), (cx-R*.05, cy+R*.48), (cx+R*.02, cy+R*.6)], horn, R*.02)
    he(cr)
    if _lay == 'late': _arms()
    return cy


@posed
def hacphong(cr, cx, fy, R, e, body='down', blade=False, glow=0.0):
    skin = H('#8574A8'); arm = H('#1B1224'); arm_l = H('#3E2A5A'); silver = H('#C8A8F0'); red = H('#4A1A78'); pants = H('#140E1C'); horn = H('#2A2034')
    ly = fy-R*.8; ty = ly-R*1.0; cy = ty-R*.85
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    # short tattered cape
    poly(cr, [(cx-R*.7, ty-R*.1), (cx-R*1.6, ty+R*1.0), (cx-R*1.45, ty+R*1.9), (cx-R*.9, ty+R*1.5), (cx-R*.5, ty+R*2.0), (cx-R*.1, ty+R*1.5), (cx+R*.4, ty+R*2.0), (cx+R*1.0, ty+R*1.5), (cx+R*1.6, ty+R*1.8), (cx+R*1.5, ty+R*.9), (cx+R*.7, ty-R*.1)], red, R*.05)
    def _shoe(cr, f, s):
        rrect(cr, f[0]-R*.28+s*R*.04, f[1]-R*.08, R*.56, R*.26, R*.09); fs(cr, arm, R*.055)
    def _greave(cr, pt, s):
        x, y, tx_, ty_ = pt(.6); rrect(cr, x-R*.2, y-R*.1, R*.4, R*.22, R*.05); fs(cr, arm_l, R*.045)
    draw_legs(cr, cx, ly, fy, R, P, .3, R*.36, pants, _shoe, _nom, _greave)
    hold = pose_hold(P, cx, ty+R*.2, R, R*1.4, 1.0, None)
    _arms = lambda: arms2(cr, cx, ty+R*.2, R, R*1.4, skin, arm, body, hold, cuff=silver)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*1.4, R*1.3, arm)
    # chest plate with crow emblem + belt
    poly(cr, [(cx-R*.5, ty+R*.08), (cx+R*.5, ty+R*.08), (cx+R*.4, ty+R*.8), (cx, ty+R*.95), (cx-R*.4, ty+R*.8)], arm_l, R*.05)
    poly(cr, [(cx, ty+R*.18), (cx+R*.2, ty+R*.5), (cx, ty+R*.9), (cx-R*.2, ty+R*.5)], H('#0A0612'), R*.04); poly(cr, [(cx, ty+R*.26), (cx+R*.08, ty+R*.5), (cx, ty+R*.7), (cx-R*.08, ty+R*.5)], H('#B070FF'), 0)
    rrect(cr, cx-R*.72, ty+R*.95, R*1.44, R*.2, R*.05); fs(cr, red, R*.05)
    for s in (-1, 1):
        ell(cr, cx+s*R*.74, ty+R*.12, R*.4, R*.28); fs(cr, arm_l, R*.06)
        for k in (-1, 0, 1): poly(cr, [(cx+s*R*.74+k*R*.16-R*.05, ty-R*.08), (cx+s*R*.74+k*R*.16, ty-R*.34), (cx+s*R*.74+k*R*.16+R*.05, ty-R*.08)], silver, R*.025)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    for s in (-1, 1): poly(cr, [(cx+s*R*.9, cy+R*.0), (cx+s*R*1.22, cy-R*.12), (cx+s*R*.92, cy+R*.3)], skin, R*.04)
    head_shape(cr, cx, cy, R, skin, 1.0, .95)
    # curved short horns + black swept hair + scar
    for s in (-1, 1): poly(cr, [(cx+s*R*.52, cy-R*.78), (cx+s*R*1.05, cy-R*1.2), (cx+s*R*1.1, cy-R*1.95), (cx+s*R*.7, cy-R*1.2), (cx+s*R*.3, cy-R*.86)], horn, R*.045)
    cr.save(); ell(cr, cx, cy, R*.96, R*.91); cr.clip()
    cr.new_path(); cr.move_to(cx-R*1.0, cy-R*.1); cr.curve_to(cx-R*.9, cy-R*1.0, cx+R*.9, cy-R*1.0, cx+R*1.0, cy-R*.1); cr.curve_to(cx+R*.7, cy-R*.5, cx+R*.2, cy-R*.35, cx-R*.1, cy-R*.62); cr.curve_to(cx-R*.5, cy-R*.35, cx-R*.8, cy-R*.5, cx-R*1.0, cy-R*.1)
    cr.close_path(); cr.set_source_rgb(*H('#E4DEF2')); cr.fill(); cr.restore()
    for s_ in (-1, 1): stroke_curve(cr, [(cx+s_*R*.9, cy-R*.1), (cx+s_*R*1.15, cy+R*.7), (cx+s_*R*1.0, cy+R*1.5)], R*.3, INK); stroke_curve(cr, [(cx+s_*R*.9, cy-R*.1), (cx+s_*R*1.15, cy+R*.7), (cx+s_*R*1.0, cy+R*1.5)], R*.2, H('#E4DEF2'))
    face(cr, cx, cy, R, e, ex=.33, ey=.05, my=.52, eye_col=INK, brow_col=H('#8A82A0'), brow_thick=2.8, brow_w=.26, iris=H('#C070FF'), nose='dot')
    poly(cr, [(cx-R*.12, cy+R*.62), (cx-R*.05, cy+R*.48), (cx+R*.02, cy+R*.6)], horn, R*.02)
    if glow > 0:
        g_ = cairo.RadialGradient(cx, ty+R*.5, R*.2, cx, ty+R*.5, R*2.2); g_.add_color_stop_rgba(0, .6, .3, 1, .45*glow); g_.add_color_stop_rgba(1, .6, .3, 1, 0); cr.set_source(g_); cr.arc(cx, ty+R*.5, R*2.2, 0, 6.3); cr.fill()
    he(cr)
    if _lay == 'late': _arms()
    return cy


# ------------------------------------------------------------------ BACH COT TINH (ep06) - elegant bone demon in white
@posed
def bachcot(cr, cx, fy, R, e, body='down', cup=False):
    skin = H('#F7E8E0'); dress = H('#F6F4FA'); dress_d = H('#D5D2E6'); sash = H('#7A9BD8'); hair = H('#14101C'); jade = H('#7FE8D0'); pants = H('#E5E2F0')
    ly = fy-R*.62; ty = ly-R*1.0; cy = ty-R*.82
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    # long hair behind
    poly(cr, [(cx-R*1.0, cy-R*.2), (cx-R*1.25, ty+R*1.1), (cx-R*.7, ty+R*1.6), (cx-R*.25, ty+R*.9), (cx+R*.25, ty+R*.9), (cx+R*.7, ty+R*1.6), (cx+R*1.25, ty+R*1.1), (cx+R*1.0, cy-R*.2)], hair, R*.05)
    # flowing skirt (hides legs)
    poly(cr, [(cx-R*.55, ly-R*.1), (cx-R*1.05, fy-R*.05), (cx-R*.3, fy+R*.1), (cx+R*.3, fy+R*.1), (cx+R*1.05, fy-R*.05), (cx+R*.55, ly-R*.1)], dress, R*.055)
    for k in (-2, -1, 0, 1, 2): stroke_curve(cr, [(cx+k*R*.2, ly+R*.1), (cx+k*R*.3, fy)], R*.03, dress_d)
    def _shoe(cr, f, s): ell(cr, f[0]+s*R*.04, f[1]+R*.08, R*.22, R*.11); fs(cr, sash, R*.04)
    if P and P.get('legs'): draw_legs(cr, cx, ly, fy, R, P, .22, R*.22, pants, _shoe, _nom)
    hold = pose_hold(P, cx, ty+R*.15, R, R*.95, 1.0, None)
    if cup and not P: hold = {1: (cx+R*.75, ty+R*.55)}
    _arms = lambda: arms2(cr, cx, ty+R*.15, R, R*.95, skin, dress, body, hold, cuff=dress_d)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*.95, R*1.05, dress)
    poly(cr, [(cx-R*.2, ty), (cx, ty+R*.42), (cx+R*.2, ty)], skin, R*.03)
    rrect(cr, cx-R*.5, ty+R*.72, R*1.0, R*.16, R*.05); fs(cr, sash, R*.04); ell(cr, cx, ty+R*.8, R*.1, R*.1); fs(cr, jade, R*.03)
    if cup and not P: ell(cr, cx+R*.78, ty+R*.55, R*.14, R*.1); fs(cr, H('#F3EAD0'), R*.035)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    head_shape(cr, cx, cy, R, skin, 1.0, .95)
    # hair cap + fringe + side locks
    cr.save(); ell(cr, cx, cy, R*.96, R*.91); cr.clip()
    cr.new_path(); cr.move_to(cx-R*1.0, cy+R*.1); cr.curve_to(cx-R*1.1, cy-R*1.6, cx+R*1.1, cy-R*1.6, cx+R*1.0, cy+R*.1)
    cr.curve_to(cx+R*.8, cy-R*.2, cx+R*.5, cy-R*.55, cx+R*.1, cy-R*.42); cr.curve_to(cx-R*.3, cy-R*.6, cx-R*.7, cy-R*.2, cx-R*1.0, cy+R*.1)
    cr.close_path(); cr.set_source_rgb(*hair); cr.fill(); cr.restore()
    for s in (-1, 1): stroke_curve(cr, [(cx+s*R*.9, cy-R*.2), (cx+s*R*1.0, cy+R*.5), (cx+s*R*.85, cy+R*1.0)], R*.2, INK); stroke_curve(cr, [(cx+s*R*.9, cy-R*.2), (cx+s*R*1.0, cy+R*.5), (cx+s*R*.85, cy+R*1.0)], R*.12, hair)
    # jade hairpin + bone comb
    ell(cr, cx, cy-R*1.02, R*.34, R*.26); fs(cr, hair, R*.05)
    stroke_curve(cr, [(cx-R*.5, cy-R*1.08), (cx+R*.5, cy-R*1.0)], R*.06, H('#EFE6CC')); ell(cr, cx+R*.5, cy-R*1.0, R*.1, R*.1); fs(cr, jade, R*.03)
    face(cr, cx, cy, R, e, ex=.3, ey=.04, my=.52, eye_col=INK, brow_col=H('#2A2030'), brow_thick=1.2, brow_w=.2, iris=H('#7A3AB0'), nose='dot')
    he(cr)
    if _lay == 'late': _arms()
    return cy


@posed
def cuuvi(cr, cx, fy, R, e, body='down', cup=False, tails=0.0):
    """Cuu Vi Mi (ep09): fox-spirit merchant, purple robe, gold trim, nine faint tails when tails>0"""
    skin = H('#F7E2D4'); dress = H('#7B3FA0'); dress_d = H('#5A2A7A'); sash = H('#E8B84A'); hair = H('#4A1830'); jade = H('#FFD060'); pants = H('#5A2A7A'); fur = H('#E88A3A')
    ly = fy-R*.62; ty = ly-R*1.0; cy = ty-R*.82
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    if tails > 0:
        for k in range(9):
            a_ = -2.75+k*.29; mx = cx+math.cos(a_)*R*1.5; my_ = ly-R*.2+math.sin(a_)*R*1.5
            ell(cr, mx, my_, R*1.1, R*.3, a_); fs(cr, fur if k % 2 == 0 else H('#F0A050'), R*.05)
            ell(cr, cx+math.cos(a_)*R*2.3, ly-R*.2+math.sin(a_)*R*2.3, R*.3, R*.2, a_); cr.set_source_rgb(1, .95, .85); cr.fill()
    # long hair behind
    poly(cr, [(cx-R*1.0, cy-R*.2), (cx-R*1.25, ty+R*1.1), (cx-R*.7, ty+R*1.6), (cx-R*.25, ty+R*.9), (cx+R*.25, ty+R*.9), (cx+R*.7, ty+R*1.6), (cx+R*1.25, ty+R*1.1), (cx+R*1.0, cy-R*.2)], hair, R*.05)
    # flowing skirt (hides legs)
    poly(cr, [(cx-R*.55, ly-R*.1), (cx-R*1.05, fy-R*.05), (cx-R*.3, fy+R*.1), (cx+R*.3, fy+R*.1), (cx+R*1.05, fy-R*.05), (cx+R*.55, ly-R*.1)], dress, R*.055)
    for k in (-2, -1, 0, 1, 2): stroke_curve(cr, [(cx+k*R*.2, ly+R*.1), (cx+k*R*.3, fy)], R*.03, dress_d)
    def _shoe(cr, f, s): ell(cr, f[0]+s*R*.04, f[1]+R*.08, R*.22, R*.11); fs(cr, sash, R*.04)
    if P and P.get('legs'): draw_legs(cr, cx, ly, fy, R, P, .22, R*.22, pants, _shoe, _nom)
    hold = pose_hold(P, cx, ty+R*.15, R, R*.95, 1.0, None)
    if cup and not P: hold = {1: (cx+R*.75, ty+R*.55)}
    _arms = lambda: arms2(cr, cx, ty+R*.15, R, R*.95, skin, dress, body, hold, cuff=dress_d)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*.95, R*1.05, dress)
    poly(cr, [(cx-R*.2, ty), (cx, ty+R*.42), (cx+R*.2, ty)], skin, R*.03)
    rrect(cr, cx-R*.5, ty+R*.72, R*1.0, R*.16, R*.05); fs(cr, sash, R*.04); ell(cr, cx, ty+R*.8, R*.1, R*.1); fs(cr, jade, R*.03)
    if cup and not P: ell(cr, cx+R*.78, ty+R*.55, R*.14, R*.1); fs(cr, H('#F3EAD0'), R*.035)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    head_shape(cr, cx, cy, R, skin, 1.0, .95)
    # hair cap + fringe + side locks
    cr.save(); ell(cr, cx, cy, R*.96, R*.91); cr.clip()
    cr.new_path(); cr.move_to(cx-R*1.0, cy+R*.1); cr.curve_to(cx-R*1.1, cy-R*1.6, cx+R*1.1, cy-R*1.6, cx+R*1.0, cy+R*.1)
    cr.curve_to(cx+R*.8, cy-R*.2, cx+R*.5, cy-R*.55, cx+R*.1, cy-R*.42); cr.curve_to(cx-R*.3, cy-R*.6, cx-R*.7, cy-R*.2, cx-R*1.0, cy+R*.1)
    cr.close_path(); cr.set_source_rgb(*hair); cr.fill(); cr.restore()
    for s in (-1, 1): stroke_curve(cr, [(cx+s*R*.9, cy-R*.2), (cx+s*R*1.0, cy+R*.5), (cx+s*R*.85, cy+R*1.0)], R*.2, INK); stroke_curve(cr, [(cx+s*R*.9, cy-R*.2), (cx+s*R*1.0, cy+R*.5), (cx+s*R*.85, cy+R*1.0)], R*.12, hair)
    # fox ears + gold hairpins
    for s_ in (-1, 1):
        poly(cr, [(cx+s_*R*.35, cy-R*.8), (cx+s_*R*.8, cy-R*1.55), (cx+s_*R*.95, cy-R*.65)], hair, R*.05); poly(cr, [(cx+s_*R*.5, cy-R*.85), (cx+s_*R*.78, cy-R*1.3), (cx+s_*R*.85, cy-R*.75)], fur, R*.02)
    ell(cr, cx, cy-R*1.02, R*.34, R*.26); fs(cr, hair, R*.05)
    stroke_curve(cr, [(cx-R*.5, cy-R*1.08), (cx+R*.5, cy-R*1.0)], R*.06, jade); ell(cr, cx+R*.5, cy-R*1.0, R*.1, R*.1); fs(cr, H('#D8332C'), R*.03)
    face(cr, cx, cy, R, e, ex=.3, ey=.04, my=.52, eye_col=INK, brow_col=H('#2A2030'), brow_thick=1.2, brow_w=.2, iris=H('#E8A030'), nose='dot')
    he(cr)
    if _lay == 'late': _arms()
    return cy




@posed
def ngochoang(cr, cx, fy, R, e, body='down', elder=True, robe='#F0B820'):
    """Ngoc Hoang (ep10): gold imperial robe, beaded crown board, long white beard"""
    skin = H('#F0D2B0'); robe_c = H(robe); trim = H('#C8232C'); pants = H('#8A6A22')
    ly = fy-R*.55; ty = ly-R*.9; cy = ty-R*.8
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    def _shoe(cr, f, s): ell(cr, f[0]+s*R*.03, f[1]+R*.08, R*.25, R*.12); fs(cr, trim, R*.04)
    draw_legs(cr, cx, ly, fy, R, P, .24, R*.26, pants, _shoe, _nom)
    hold = pose_hold(P, cx, ty+R*.15, R, R*.95, 1.0, None)
    _arms = lambda: arms2(cr, cx, ty+R*.15, R, R*.95, skin, robe_c, body, hold, cuff=trim)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*1.0, R*1.1, robe_c)
    rrect(cr, cx-R*.5, ty+R*.78, R*1.0, R*.1, R*.04); fs(cr, trim, R*.04)
    poly(cr, [(cx-R*.2, ty), (cx, ty+R*.5), (cx+R*.2, ty)], trim, R*.03)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    for s in (-1, 1): ell(cr, cx+s*R*.98, cy+R*.1, R*.1, R*.17); fs(cr, skin, R*.05)
    head_shape(cr, cx, cy, R, skin, 1.0, .93)
    ell(cr, cx, ty+R*.5, R*.2, R*.2); fs(cr, H('#C8232C'), R*.035); ell(cr, cx, ty+R*.5, R*.09, R*.09); cr.set_source_rgb(1, .9, .4); cr.fill()
    if elder:
        poly(cr, [(cx-R*.5, cy+R*.4), (cx-R*.34, cy+R*1.2), (cx-R*.1, cy+R*1.75), (cx, cy+R*1.95), (cx+R*.1, cy+R*1.75), (cx+R*.34, cy+R*1.2), (cx+R*.5, cy+R*.4), (cx+R*.2, cy+R*.6), (cx-R*.2, cy+R*.6)], H('#F4F4F6'), R*.045)
        for k in (-1, 0, 1): stroke_curve(cr, [(cx+k*R*.14, cy+R*.8), (cx+k*R*.1, cy+R*1.6)], R*.02, H('#D8D8E4'))
        stroke_curve(cr, [(cx-R*.3, cy+R*.5), (cx, cy+R*.45), (cx+R*.3, cy+R*.5)], R*.1, H('#F4F4F6'))
    # imperial crown board with bead strings
    rrect(cr, cx-R*.62, cy-R*1.0, R*1.24, R*.4, R*.1); fs(cr, H('#1A1A22'), R*.05)
    poly(cr, [(cx-R*.95, cy-R*1.12), (cx+R*.95, cy-R*1.12), (cx+R*.85, cy-R*.98), (cx-R*.85, cy-R*.98)], H('#E8B84A'), R*.04)
    for k in range(-4, 5):
        x_ = cx+k*R*.2; stroke_curve(cr, [(x_, cy-R*.98), (x_, cy-R*.55)], R*.025, H('#FFF6D0')); ell(cr, x_, cy-R*.52, R*.05, R*.05); cr.set_source_rgb(1, .95, .7); cr.fill()
    face(cr, cx, cy, R, e, ex=.32, ey=.0, my=.5, brow_col=H('#E8E8EE'), nose='dot')
    he(cr)
    if _lay == 'late': _arms()
    return cy


@posed
def thienvuong(cr, cx, fy, R, e, body='down', blade=False, rank='vuong'):
    """Ly Thien Vuong / Thien Binh (ep10): golden heavenly armour, helmet with plume (rank='binh' = plain soldier)"""
    skin = H('#EBC8A0'); arm = H('#B8892C') if rank == 'vuong' else H('#8AA0C0'); arm_l = H('#E8C860') if rank == 'vuong' else H('#C8D4E8'); silver = H('#F0E6B0'); red = H('#C8232C') if rank == 'vuong' else H('#3A5A9A'); pants = H('#6A4A1A') if rank == 'vuong' else H('#3A4A6A'); horn = H('#F0E6B0')
    ly = fy-R*.8; ty = ly-R*1.0; cy = ty-R*.85
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    # short tattered cape
    poly(cr, [(cx-R*.6, ty+R*.05), (cx-R*1.25, ty+R*1.2), (cx-R*.9, ty+R*1.5), (cx-R*.5, ty+R*1.2), (cx-R*.2, ty+R*1.5), (cx+R*.2, ty+R*.9)], red, R*.05)
    def _shoe(cr, f, s):
        rrect(cr, f[0]-R*.28+s*R*.04, f[1]-R*.08, R*.56, R*.26, R*.09); fs(cr, arm, R*.055)
    def _greave(cr, pt, s):
        x, y, tx_, ty_ = pt(.6); rrect(cr, x-R*.2, y-R*.1, R*.4, R*.22, R*.05); fs(cr, arm_l, R*.045)
    draw_legs(cr, cx, ly, fy, R, P, .3, R*.36, pants, _shoe, _nom, _greave)
    hold = pose_hold(P, cx, ty+R*.2, R, R*1.4, 1.0, None)
    _arms = lambda: arms2(cr, cx, ty+R*.2, R, R*1.4, skin, arm, body, hold, cuff=silver)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*1.4, R*1.3, arm)
    # chest plate with crow emblem + belt
    poly(cr, [(cx-R*.5, ty+R*.08), (cx+R*.5, ty+R*.08), (cx+R*.4, ty+R*.8), (cx, ty+R*.95), (cx-R*.4, ty+R*.8)], arm_l, R*.05)
    poly(cr, [(cx-R*.16, ty+R*.28), (cx+R*.2, ty+R*.34), (cx+R*.06, ty+R*.46), (cx+R*.2, ty+R*.62), (cx-R*.14, ty+R*.52)], silver, R*.03)
    rrect(cr, cx-R*.72, ty+R*.95, R*1.44, R*.2, R*.05); fs(cr, red, R*.05)
    for s in (-1, 1):
        ell(cr, cx+s*R*.74, ty+R*.12, R*.4, R*.28); fs(cr, arm_l, R*.06)
        for k in (-1, 0, 1): poly(cr, [(cx+s*R*.74+k*R*.16-R*.05, ty-R*.08), (cx+s*R*.74+k*R*.16, ty-R*.34), (cx+s*R*.74+k*R*.16+R*.05, ty-R*.08)], silver, R*.025)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    for s in (-1, 1): ell(cr, cx+s*R*.98, cy+R*.1, R*.1, R*.17); fs(cr, skin, R*.05)
    head_shape(cr, cx, cy, R, skin, 1.0, .95)
    # helmet + plume
    rrect(cr, cx-R*.9, cy-R*1.12, R*1.8, R*.62, R*.3); fs(cr, arm_l, R*.05)
    poly(cr, [(cx-R*.12, cy-R*1.1), (cx+R*.12, cy-R*1.1), (cx+R*.05, cy-R*1.7), (cx-R*.05, cy-R*1.7)], red, R*.03); ell(cr, cx, cy-R*1.72, R*.16, R*.16); fs(cr, red, R*.03)
    rrect(cr, cx-R*.95, cy-R*.62, R*1.9, R*.12, R*.04); fs(cr, arm, R*.04)
    if rank == 'vuong': poly(cr, [(cx-R*.55, cy+R*.5), (cx-R*.4, cy+R*1.1), (cx, cy+R*1.35), (cx+R*.4, cy+R*1.1), (cx+R*.55, cy+R*.5), (cx+R*.2, cy+R*.66), (cx-R*.2, cy+R*.66)], H('#2A2420'), R*.04)
    face(cr, cx, cy, R, e, ex=.33, ey=.05, my=.52, eye_col=INK, brow_col=H('#2A2420'), brow_thick=2.8, brow_w=.26, iris=H('#4A3020'), nose='dot')
    he(cr)
    if _lay == 'late': _arms()
    return cy


@posed
def nhilang(cr, cx, fy, R, e, body='down', blade=False, eye3=1.0):
    """Nhi Lang Than (ep14): silver-blue armour, long black ponytail, third eye on forehead"""
    skin = H('#EBC8A0'); arm = H('#7F96BE'); arm_l = H('#D5E2F6'); silver = H('#F4F8FF'); red = H('#2C58A8'); pants = H('#2E3E64'); horn = H('#F0E6B0'); hair = H('#1C1822'); rank = 'nhi'
    ly = fy-R*.8; ty = ly-R*1.0; cy = ty-R*.85
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    # short tattered cape
    poly(cr, [(cx-R*.6, ty+R*.05), (cx-R*1.25, ty+R*1.2), (cx-R*.9, ty+R*1.5), (cx-R*.5, ty+R*1.2), (cx-R*.2, ty+R*1.5), (cx+R*.2, ty+R*.9)], red, R*.05)
    def _shoe(cr, f, s):
        rrect(cr, f[0]-R*.28+s*R*.04, f[1]-R*.08, R*.56, R*.26, R*.09); fs(cr, arm, R*.055)
    def _greave(cr, pt, s):
        x, y, tx_, ty_ = pt(.6); rrect(cr, x-R*.2, y-R*.1, R*.4, R*.22, R*.05); fs(cr, arm_l, R*.045)
    draw_legs(cr, cx, ly, fy, R, P, .3, R*.36, pants, _shoe, _nom, _greave)
    hold = pose_hold(P, cx, ty+R*.2, R, R*1.4, 1.0, None)
    _arms = lambda: arms2(cr, cx, ty+R*.2, R, R*1.4, skin, arm, body, hold, cuff=silver)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*1.4, R*1.3, arm)
    # chest plate with crow emblem + belt
    poly(cr, [(cx-R*.5, ty+R*.08), (cx+R*.5, ty+R*.08), (cx+R*.4, ty+R*.8), (cx, ty+R*.95), (cx-R*.4, ty+R*.8)], arm_l, R*.05)
    poly(cr, [(cx-R*.16, ty+R*.28), (cx+R*.2, ty+R*.34), (cx+R*.06, ty+R*.46), (cx+R*.2, ty+R*.62), (cx-R*.14, ty+R*.52)], silver, R*.03)
    rrect(cr, cx-R*.72, ty+R*.95, R*1.44, R*.2, R*.05); fs(cr, red, R*.05)
    for s in (-1, 1):
        ell(cr, cx+s*R*.74, ty+R*.12, R*.4, R*.28); fs(cr, arm_l, R*.06)
        for k in (-1, 0, 1): poly(cr, [(cx+s*R*.74+k*R*.16-R*.05, ty-R*.08), (cx+s*R*.74+k*R*.16, ty-R*.34), (cx+s*R*.74+k*R*.16+R*.05, ty-R*.08)], silver, R*.025)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    for s in (-1, 1): ell(cr, cx+s*R*.98, cy+R*.1, R*.1, R*.17); fs(cr, skin, R*.05)
    head_shape(cr, cx, cy, R, skin, 1.0, .95)
    # long ponytail behind + hair cap + silver circlet + third eye
    stroke_curve(cr, [(cx+R*.3, cy-R*1.0), (cx+R*1.2, cy-R*1.5), (cx+R*1.7, cy-R*.5), (cx+R*1.3, cy+R*.8)], R*.46, INK)
    stroke_curve(cr, [(cx+R*.3, cy-R*1.0), (cx+R*1.2, cy-R*1.5), (cx+R*1.7, cy-R*.5), (cx+R*1.3, cy+R*.8)], R*.34, hair)
    cr.save(); ell(cr, cx, cy, R*.96, R*.91); cr.clip()
    cr.new_path(); cr.move_to(cx-R*1.0, cy+R*.15); cr.curve_to(cx-R*1.1, cy-R*1.6, cx+R*1.1, cy-R*1.6, cx+R*1.0, cy+R*.15)
    cr.curve_to(cx+R*.85, cy-R*.2, cx+R*.4, cy-R*.5, cx+R*.12, cy-R*.38); cr.curve_to(cx-R*.2, cy-R*.55, cx-R*.7, cy-R*.2, cx-R*1.0, cy+R*.15)
    cr.close_path(); cr.set_source_rgb(*hair); cr.fill(); cr.restore()
    for s_ in (-1, 1): stroke_curve(cr, [(cx+s_*R*.92, cy-R*.1), (cx+s_*R*1.0, cy+R*.5), (cx+s_*R*.88, cy+R*.95)], R*.2, INK); stroke_curve(cr, [(cx+s_*R*.92, cy-R*.1), (cx+s_*R*1.0, cy+R*.5), (cx+s_*R*.88, cy+R*.95)], R*.12, hair)
    rrect(cr, cx-R*.92, cy-R*.66, R*1.84, R*.12, R*.04); fs(cr, silver, R*.04)
    poly(cr, [(cx-R*.12, cy-R*.82), (cx, cy-R*.5), (cx+R*.12, cy-R*.82), (cx, cy-R*.98)], H('#C8232C'), R*.03)
    if eye3 > .05:
        ell(cr, cx, cy-R*.62, R*.1, R*.2*eye3); fs(cr, H('#FFE070'), R*.035); ell(cr, cx, cy-R*.62, R*.04, R*.1*eye3); cr.set_source_rgb(*INK); cr.fill()
    else:
        stroke_curve(cr, [(cx, cy-R*.82), (cx, cy-R*.44), (cx, cy-R*.36), (cx, cy-R*.3)], R*.04, INK)
    face(cr, cx, cy, R, e, ex=.33, ey=.05, my=.52, eye_col=INK, brow_col=H('#2A2420'), brow_thick=2.8, brow_w=.26, iris=H('#4A3020'), nose='dot')
    he(cr)
    if _lay == 'late': _arms()
    return cy


@posed
def quanam(cr, cx, fy, R, e, body='down', cup=False, lotus=True):
    """Quan Am (ep10): white veil + robe, soft halo, standing on a lotus"""
    skin = H('#F7E8E0'); dress = H('#F6F4FA'); dress_d = H('#D5D2E6'); sash = H('#F0D070'); hair = H('#1A1620'); jade = H('#7FE8D0'); pants = H('#E5E2F0')
    ly = fy-R*.62; ty = ly-R*1.0; cy = ty-R*.82
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    _g = cairo.RadialGradient(cx, cy, 0, cx, cy, R*3.2); _g.add_color_stop_rgba(0, 1, .97, .8, .55); _g.add_color_stop_rgba(1, 1, .97, .8, 0); cr.set_source(_g); cr.arc(cx, cy, R*3.2, 0, 6.3); cr.fill()
    if lotus:
        for k, a_ in enumerate((-1.2, -.7, 0, .7, 1.2)):
            ell(cr, cx+math.sin(a_)*R*.8, fy+R*.05, R*.42, R*.2, a_*-.5); fs(cr, H('#FFC8E0') if k % 2 else H('#FFE0EE'), R*.04)
        ell(cr, cx, fy+R*.12, R*.9, R*.18); fs(cr, H('#F8A8C8'), R*.04)
    # long hair behind
    poly(cr, [(cx-R*1.0, cy-R*.2), (cx-R*1.25, ty+R*1.1), (cx-R*.7, ty+R*1.6), (cx-R*.25, ty+R*.9), (cx+R*.25, ty+R*.9), (cx+R*.7, ty+R*1.6), (cx+R*1.25, ty+R*1.1), (cx+R*1.0, cy-R*.2)], hair, R*.05)
    # flowing skirt (hides legs)
    poly(cr, [(cx-R*.55, ly-R*.1), (cx-R*1.05, fy-R*.05), (cx-R*.3, fy+R*.1), (cx+R*.3, fy+R*.1), (cx+R*1.05, fy-R*.05), (cx+R*.55, ly-R*.1)], dress, R*.055)
    for k in (-2, -1, 0, 1, 2): stroke_curve(cr, [(cx+k*R*.2, ly+R*.1), (cx+k*R*.3, fy)], R*.03, dress_d)
    def _shoe(cr, f, s): ell(cr, f[0]+s*R*.04, f[1]+R*.08, R*.22, R*.11); fs(cr, sash, R*.04)
    if P and P.get('legs'): draw_legs(cr, cx, ly, fy, R, P, .22, R*.22, pants, _shoe, _nom)
    hold = pose_hold(P, cx, ty+R*.15, R, R*.95, 1.0, None)
    if cup and not P: hold = {1: (cx+R*.75, ty+R*.55)}
    _arms = lambda: arms2(cr, cx, ty+R*.15, R, R*.95, skin, dress, body, hold, cuff=dress_d)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*.95, R*1.05, dress)
    poly(cr, [(cx-R*.2, ty), (cx, ty+R*.42), (cx+R*.2, ty)], skin, R*.03)
    rrect(cr, cx-R*.5, ty+R*.72, R*1.0, R*.16, R*.05); fs(cr, sash, R*.04); ell(cr, cx, ty+R*.8, R*.1, R*.1); fs(cr, jade, R*.03)
    if cup and not P: ell(cr, cx+R*.78, ty+R*.55, R*.14, R*.1); fs(cr, H('#F3EAD0'), R*.035)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    head_shape(cr, cx, cy, R, skin, 1.0, .95)
    # hair cap + fringe + side locks
    cr.save(); ell(cr, cx, cy, R*.96, R*.91); cr.clip()
    cr.new_path(); cr.move_to(cx-R*1.0, cy+R*.1); cr.curve_to(cx-R*1.1, cy-R*1.6, cx+R*1.1, cy-R*1.6, cx+R*1.0, cy+R*.1)
    cr.curve_to(cx+R*.8, cy-R*.2, cx+R*.5, cy-R*.55, cx+R*.1, cy-R*.42); cr.curve_to(cx-R*.3, cy-R*.6, cx-R*.7, cy-R*.2, cx-R*1.0, cy+R*.1)
    cr.close_path(); cr.set_source_rgb(*hair); cr.fill(); cr.restore()
    for s in (-1, 1): stroke_curve(cr, [(cx+s*R*.9, cy-R*.2), (cx+s*R*1.0, cy+R*.5), (cx+s*R*.85, cy+R*1.0)], R*.2, INK); stroke_curve(cr, [(cx+s*R*.9, cy-R*.2), (cx+s*R*1.0, cy+R*.5), (cx+s*R*.85, cy+R*1.0)], R*.12, hair)
    # white veil (crescent framing the face + drapes over shoulders)
    cr.new_path(); cr.move_to(cx-R*1.02, cy+R*.9); cr.curve_to(cx-R*1.3, cy-R*1.7, cx+R*1.3, cy-R*1.7, cx+R*1.02, cy+R*.9)
    cr.curve_to(cx+R*.95, cy+R*.3, cx+R*.92, cy-R*.1, cx+R*.8, cy-R*.25); cr.curve_to(cx+R*.45, cy-R*.85, cx-R*.45, cy-R*.85, cx-R*.8, cy-R*.25)
    cr.curve_to(cx-R*.92, cy-R*.1, cx-R*.95, cy+R*.3, cx-R*1.02, cy+R*.9); cr.close_path(); fs(cr, H('#FFFFFF'), R*.045)
    ell(cr, cx, cy-R*.82, R*.16, R*.12); fs(cr, H('#F0D070'), R*.03)
    face(cr, cx, cy, R, e, ex=.3, ey=.04, my=.52, eye_col=INK, brow_col=H('#2A2030'), brow_thick=1.2, brow_w=.2, iris=H('#3A3040'), nose='dot')
    he(cr)
    if _lay == 'late': _arms()
    return cy


@posed
def honghai(cr, cx, fy, R, e, body='down', fire=0.0, tm=0.0):
    """Hong Hai Nhi (ep11): fire-spirit boy, red robe, black topknot; fire>0 adds flames around him"""
    robe = '#E0302A'
    skin = H('#F6D6B8'); robe_c = H(robe); trim = H('#F2B22E'); pants = H('#7A1A1A')
    ly = fy-R*.55; ty = ly-R*.9; cy = ty-R*.8
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    def _shoe(cr, f, s): ell(cr, f[0]+s*R*.03, f[1]+R*.08, R*.25, R*.12); fs(cr, trim, R*.04)
    draw_legs(cr, cx, ly, fy, R, P, .24, R*.26, pants, _shoe, _nom)
    hold = pose_hold(P, cx, ty+R*.15, R, R*.95, 1.0, None)
    _arms = lambda: arms2(cr, cx, ty+R*.15, R, R*.95, skin, robe_c, body, hold, cuff=trim)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*1.0, R*1.1, robe_c)
    rrect(cr, cx-R*.5, ty+R*.78, R*1.0, R*.1, R*.04); fs(cr, trim, R*.04)
    poly(cr, [(cx-R*.2, ty), (cx, ty+R*.5), (cx+R*.2, ty)], trim, R*.03)
    if _lay == 'front': _arms()
    if fire > 0:
        for k in range(9):
            a_ = k*.7+tm*6; fx = cx+math.cos(a_)*R*(1.0+.15*math.sin(tm*9+k)); fy_ = ty+R*.2+math.sin(a_)*R*1.3
            ell(cr, fx, fy_, R*.2*fire, R*.34*fire, a_*.2); cr.set_source_rgba(1, .45+.3*(k%2), .1, .75); cr.fill()
    hb(cr, cx, ty, R, e)
    for s in (-1, 1): ell(cr, cx+s*R*.98, cy+R*.1, R*.1, R*.17); fs(cr, skin, R*.05)
    head_shape(cr, cx, cy, R, skin, 1.0, .93)
    cr.save(); ell(cr, cx, cy, R*.96, R*.91); cr.clip()
    cr.new_path(); cr.move_to(cx-R*1.0, cy+R*.0); cr.curve_to(cx-R*1.0, cy-R*1.5, cx+R*1.0, cy-R*1.5, cx+R*1.0, cy+R*.0)
    cr.curve_to(cx+R*.7, cy-R*.3, cx+R*.3, cy-R*.55, cx, cy-R*.5); cr.curve_to(cx-R*.3, cy-R*.55, cx-R*.7, cy-R*.3, cx-R*1.0, cy+R*.0)
    cr.close_path(); cr.set_source_rgb(*H('#16121A')); cr.fill(); cr.restore()
    ell(cr, cx, cy-R*1.05, R*.28, R*.3); fs(cr, H('#16121A'), R*.05)
    rrect(cr, cx-R*.22, cy-R*.82, R*.44, R*.12, R*.04); fs(cr, trim, R*.035)
    stroke_curve(cr, [(cx-R*.95, cy-R*.1), (cx-R*.92, cy+R*.35)], R*.1, H('#16121A')); stroke_curve(cr, [(cx+R*.95, cy-R*.1), (cx+R*.92, cy+R*.35)], R*.1, H('#16121A'))
    face(cr, cx, cy, R, e, ex=.32, ey=.0, my=.5, brow_col=H('#16121A'), brow_thick=1.6, nose='dot')
    he(cr)
    if fire > .5:
        for k in (-1, 1): ell(cr, cx+k*R*1.25, ty+R*.9, R*.22, R*.34); cr.set_source_rgba(1, .6, .15, .85); cr.fill(); ell(cr, cx+k*R*1.25, ty+R*.95, R*.1, R*.18); cr.set_source_rgba(1, .95, .5, .95); cr.fill()
    if _lay == 'late': _arms()
    return cy


@posed
def nguu(cr, cx, fy, R, e, body='down', blade=False):
    """Nguu Ma Vuong (ep12): towering bull-headed lord, brown hide, big curved horns, nose ring, red cloak"""
    skin = H('#9A6A48'); arm = H('#3A2A22'); arm_l = H('#5A4034'); silver = H('#C8B890'); red = H('#8A1A24'); pants = H('#2A1E18'); horn = H('#F0E6C8')
    ly = fy-R*.8; ty = ly-R*1.0; cy = ty-R*.85
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    # short tattered cape
    poly(cr, [(cx-R*.6, ty+R*.05), (cx-R*1.25, ty+R*1.2), (cx-R*.9, ty+R*1.5), (cx-R*.5, ty+R*1.2), (cx-R*.2, ty+R*1.5), (cx+R*.2, ty+R*.9)], red, R*.05)
    def _shoe(cr, f, s):
        rrect(cr, f[0]-R*.28+s*R*.04, f[1]-R*.08, R*.56, R*.26, R*.09); fs(cr, arm, R*.055)
    def _greave(cr, pt, s):
        x, y, tx_, ty_ = pt(.6); rrect(cr, x-R*.2, y-R*.1, R*.4, R*.22, R*.05); fs(cr, arm_l, R*.045)
    draw_legs(cr, cx, ly, fy, R, P, .3, R*.36, pants, _shoe, _nom, _greave)
    hold = pose_hold(P, cx, ty+R*.2, R, R*1.4, 1.0, None)
    _arms = lambda: arms2(cr, cx, ty+R*.2, R, R*1.4, skin, arm, body, hold, cuff=silver)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*1.4, R*1.3, arm)
    # chest plate with crow emblem + belt
    poly(cr, [(cx-R*.5, ty+R*.08), (cx+R*.5, ty+R*.08), (cx+R*.4, ty+R*.8), (cx, ty+R*.95), (cx-R*.4, ty+R*.8)], arm_l, R*.05)
    poly(cr, [(cx-R*.16, ty+R*.28), (cx+R*.2, ty+R*.34), (cx+R*.06, ty+R*.46), (cx+R*.2, ty+R*.62), (cx-R*.14, ty+R*.52)], silver, R*.03)
    rrect(cr, cx-R*.72, ty+R*.95, R*1.44, R*.2, R*.05); fs(cr, red, R*.05)
    for s in (-1, 1):
        ell(cr, cx+s*R*.78, ty+R*.12, R*.44, R*.3); fs(cr, arm_l, R*.06)
        for k in (-1, 0, 1): poly(cr, [(cx+s*R*.74+k*R*.16-R*.05, ty-R*.08), (cx+s*R*.74+k*R*.16, ty-R*.34), (cx+s*R*.74+k*R*.16+R*.05, ty-R*.08)], silver, R*.025)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    for s in (-1, 1): ell(cr, cx+s*R*1.0, cy-R*.1, R*.22, R*.12, s*.5); fs(cr, skin, R*.05)
    head_shape(cr, cx, cy, R, skin, 1.0, .95)
    # curved short horns + black swept hair + scar
    for s in (-1, 1): poly(cr, [(cx+s*R*.5, cy-R*.55), (cx+s*R*.95, cy-R*.7), (cx+s*R*1.2, cy-R*1.0), (cx+s*R*1.25, cy-R*1.5), (cx+s*R*1.02, cy-R*1.1), (cx+s*R*.7, cy-R*1.05), (cx+s*R*.4, cy-R*.95)], horn, R*.05)
    cr.save(); ell(cr, cx, cy, R*.96, R*.91); cr.clip()
    cr.new_path(); cr.move_to(cx-R*1.0, cy-R*.1); cr.curve_to(cx-R*.9, cy-R*1.0, cx+R*.9, cy-R*1.0, cx+R*1.0, cy-R*.1); cr.curve_to(cx+R*.7, cy-R*.5, cx+R*.2, cy-R*.35, cx-R*.1, cy-R*.62); cr.curve_to(cx-R*.5, cy-R*.35, cx-R*.8, cy-R*.5, cx-R*1.0, cy-R*.1)
    cr.close_path(); cr.set_source_rgb(*H('#2A1A12')); cr.fill(); cr.restore()
    stroke_curve(cr, [(cx+R*.38, cy-R*.3), (cx+R*.5, cy+R*.12)], R*.05, H('#5A2A3A'))
    ell(cr, cx, cy+R*.5, R*.62, R*.42); fs(cr, H('#B88A62'), R*.045)
    for s_ in (-1, 1): ell(cr, cx+s_*R*.2, cy+R*.42, R*.07, R*.09); cr.set_source_rgb(*INK); cr.fill()
    cr.new_path(); cr.arc(cx, cy+R*.5, R*.12, 0.3, 2.84); cr.set_source_rgb(*H('#E8C860')); cr.set_line_width(R*.05); cr.stroke()
    face(cr, cx, cy, R, e, ex=.33, ey=.05, my=.74, eye_col=INK, brow_col=H('#2A1A12'), brow_thick=2.8, brow_w=.26, iris=H('#E8A030'), nose='dot')
    he(cr)
    if _lay == 'late': _arms()
    return cy


# ------------------------------------------------------------------ DRONE D001 (ep06) - prop
def drone(cr, cx, cy, s=1.0, t=0.0, dmg=0.0, tilt=0.0):
    cr.save(); cr.translate(cx, cy); cr.rotate(tilt); cr.scale(s, s)
    bam = H('#C9A25A'); bam_d = H('#8A6A32'); cop = H('#D18A4A')
    # arms (bamboo X)
    for sx in (-1, 1):
        stroke_curve(cr, [(0, 0), (sx*40, -14), (sx*80, -26), (sx*120, -34)], 14, INK); stroke_curve(cr, [(0, 0), (sx*40, -14), (sx*80, -26), (sx*120, -34)], 8, bam)
        stroke_curve(cr, [(0, 0), (sx*40, 14), (sx*80, 26), (sx*120, 34)], 14, INK); stroke_curve(cr, [(0, 0), (sx*40, 14), (sx*80, 26), (sx*120, 34)], 8, bam)
        for k in (.35, .7): ell(cr, sx*120*k, -34*k, 3, 5); cr.set_source_rgb(*bam_d); cr.fill()
    # rotors
    for i, (rx, ry) in enumerate(((-120, -34), (120, -34), (-120, 34), (120, 34))):
        broken = dmg > .5 and i == 2
        ell(cr, rx, ry, 10, 10); fs(cr, H('#5A5A66'), 3)
        a = t*40+i*1.3
        if broken:
            stroke_curve(cr, [(rx, ry), (rx-34, ry+4)], 8, INK); stroke_curve(cr, [(rx, ry), (rx-34, ry+4)], 4, H('#E8E0CC'))
        else:
            ell(cr, rx, ry, 56, 9, 0); cr.set_source_rgba(.9, .95, 1, .32); cr.fill()
            for k in (0, 1): stroke_curve(cr, [(rx-math.cos(a+k*3.14)*52, ry-math.sin(a+k*3.14)*8), (rx, ry), (rx+math.cos(a+k*3.14)*52, ry+math.sin(a+k*3.14)*8)], 6, H('#E8E0CC'))
    # body + crystal + camera
    rrect(cr, -36, -22, 72, 44, 14); fs(cr, bam, 5)
    for x in (-18, 0, 18): stroke_curve(cr, [(x, -18), (x, 18)], 2.5, bam_d)
    for sx in (-1, 1): stroke_curve(cr, [(sx*34, -10), (sx*52, -6), (sx*50, 8)], 4, cop)
    gl = .55+.45*math.sin(t*9)*(0 if dmg > .5 else 1)
    _g = cairo.RadialGradient(0, 0, 0, 0, 0, 60); _g.add_color_stop_rgba(0, .5, 1, .9, .7*gl+.15); _g.add_color_stop_rgba(1, .5, 1, .9, 0); cr.set_source(_g); cr.arc(0, 0, 60, 0, 6.3); cr.fill()
    poly(cr, [(0, -16), (12, 0), (0, 16), (-12, 0)], H('#6FF0DA'), 3)
    ell(cr, 0, 26, 14, 11); fs(cr, H('#2A2A34'), 3); ell(cr, 0, 27, 6, 6); cr.set_source_rgb(*H('#7FB4F0')); cr.fill()
    if dmg > .5:
        for k in range(4):
            a = t*13+k*1.7; x = -120+math.cos(a)*20; y = 34+math.sin(a)*14
            poly(cr, [(x, y-8), (x+4, y), (x, y+8), (x-4, y)], H('#FFE066'), 1)
        stroke_curve(cr, [(30, -18), (40, -4), (28, 6)], 3, INK)
    cr.restore()


# ------------------------------------------------------------------ SKELETON soldier (ep07) - Bach Cot Tinh's bone puppets
@posed
def skeleton(cr, cx, fy, R, e, body='down'):
    bone = H('#F1EAD6'); bone_d = H('#C9BFA4'); glow = H('#7FE8D0')
    ly = fy-R*.6; ty = ly-R*.9; cy = ty-R*.8
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    def _shoe(cr, f, s): ell(cr, f[0]+s*R*.04, f[1]+R*.08, R*.22, R*.11); fs(cr, bone, R*.04)
    draw_legs(cr, cx, ly, fy, R, P, .16, R*.2, bone_d, _shoe, _nom)
    hold = pose_hold(P, cx, ty+R*.15, R, R*.8, 1.0, None)
    _arms = lambda: arms2(cr, cx, ty+R*.15, R, R*.8, bone, bone_d, body, hold)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*.8, R*.9, H('#3A4458'))
    for k in range(4): stroke_curve(cr, [(cx-R*.4, ty+R*.1+k*R*.17), (cx, ty+R*.22+k*R*.17), (cx+R*.4, ty+R*.1+k*R*.17)], R*.07, bone)
    stroke_curve(cr, [(cx, ty-R*.05), (cx, ty+R*.75)], R*.06, bone)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    head_shape(cr, cx, cy, R, bone, 1.0, .95)
    open_ = e.get('mouth') in ('vO', 'vA', 'grin')
    rrect(cr, cx-R*.4, cy+R*.46, R*.8, R*(.3 if not open_ else .42), R*.1); fs(cr, bone, R*.05)
    for k in (-2, -1, 0, 1, 2): stroke_curve(cr, [(cx+k*R*.15, cy+R*.46), (cx+k*R*.15, cy+R*(.76 if not open_ else .88))], R*.03, INK)
    for s_ in (-1, 1):
        ell(cr, cx+s_*R*.33, cy-R*.02, R*.24, R*.27); cr.set_source_rgb(*INK); cr.fill()
        ell(cr, cx+s_*R*.33, cy-R*.02, R*.1, R*.1); cr.set_source_rgb(*(glow if e.get('eyes') != 'angry' else H('#FF6A5A'))); cr.fill()
        if e.get('eyes') == 'angry': poly(cr, [(cx+s_*R*.05, cy-R*.34), (cx+s_*R*.62, cy-R*.34+s_*R*.0), (cx+s_*R*.62, cy-R*.14)], bone, 0) if False else None
    poly(cr, [(cx-R*.07, cy+R*.3), (cx, cy+R*.18), (cx+R*.07, cy+R*.3)], INK, 0)
    he(cr)
    if _lay == 'late': _arms()
    return cy


def ghost_tang(cr, cx, fy, R, e, *a, **k):
    """Bach Cot Tinh's fake Duong Tang: a translucent pale-green copy (tang) with a ghostly aura"""
    g = cairo.RadialGradient(cx, fy-R*2, R*.3, cx, fy-R*2, R*2.8); g.add_color_stop_rgba(0, .6, 1, .85, .5); g.add_color_stop_rgba(1, .6, 1, .85, 0)
    cr.set_source(g); cr.arc(cx, fy-R*2, R*2.8, 0, 6.3); cr.fill()
    cr.push_group(); r = tang(cr, cx, fy, R, e, *a, **k); cr.pop_group_to_source(); cr.paint_with_alpha(.78)
    return r


# ------------------------------------------------------------------ ROBOT R001 (ep08)
@posed
def robot(cr, cx, fy, R, e, body='down', core='blue'):
    """R001: 1.4m boxy-headed utility robot, glowing blue eyes, crystal core on the chest (core='red' = overload)"""
    steel = H('#B7C0CC'); steel_d = H('#7F8A99'); orange = H('#E2833A'); dark = H('#2A3140')
    ccol = {'blue': (.4, .85, 1.0), 'red': (1.0, .2, .15), 'off': (.25, .3, .35)}[core]
    ly = fy-R*.55; ty = ly-R*.95; cy = ty-R*.8
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    stroke_curve(cr, [(cx+R*.5, ty-R*.1), (cx+R*.9, ty-R*.7), (cx+R*.7, ty-R*1.0), (cx+R*.5, ty-R*1.2)], R*.05, steel_d)
    def _shoe(cr, f, s): rrect(cr, f[0]-R*.3+s*R*.04, f[1]-R*.04, R*.6, R*.24, R*.07); fs(cr, steel_d, R*.05)
    def _knee(cr, pt, s):
        x, y, tx_, ty_ = pt(.5); ell(cr, x, y, R*.17, R*.17); fs(cr, orange, R*.04)
    draw_legs(cr, cx, ly, fy, R, P, .28, R*.28, steel, _shoe, _nom, _knee)
    hold = pose_hold(P, cx, ty+R*.2, R, R*.95, 1.0, None)
    _arms = lambda: arms2(cr, cx, ty+R*.2, R, R*.95, steel_d, steel, body, hold, cuff=orange)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*1.05, R*1.15, steel)
    rrect(cr, cx-R*.46, ty+R*.1, R*.92, R*.62, R*.1); fs(cr, dark, R*.05)
    _g = cairo.RadialGradient(cx, ty+R*.38, 0, cx, ty+R*.38, R*.55); _g.add_color_stop_rgba(0, *ccol, .85); _g.add_color_stop_rgba(1, *ccol, 0); cr.set_source(_g); cr.arc(cx, ty+R*.38, R*.55, 0, 6.3); cr.fill()
    poly(cr, [(cx, ty+R*.2), (cx+R*.15, ty+R*.38), (cx, ty+R*.56), (cx-R*.15, ty+R*.38)], tuple(min(1, c*.9+.1) for c in ccol), R*.035)
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(R*.15); cr.set_source_rgb(*orange); cr.move_to(cx-R*.23, ty+R*.8); cr.show_text('R001')
    rrect(cr, cx-R*.5, ty+R*.9, R*1.0, R*.06, R*.03); cr.set_source_rgb(*orange); cr.fill()
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    # boxy rounded head, antenna, ear bolts
    for s in (-1, 1): ell(cr, cx+s*R*1.02, cy+R*.1, R*.12, R*.2); fs(cr, steel_d, R*.045)
    stroke_curve(cr, [(cx, cy-R*.85), (cx+R*.05, cy-R*1.1), (cx-R*.03, cy-R*1.25), (cx, cy-R*1.35)], R*.05, steel_d); ell(cr, cx, cy-R*1.38, R*.1, R*.1); fs(cr, orange, R*.035)
    rrect(cr, cx-R*.95, cy-R*.82, R*1.9, R*1.64, R*.34); fs(cr, steel, R*.065)
    rrect(cr, cx-R*.76, cy-R*.48, R*1.52, R*.78, R*.2); fs(cr, dark, R*.05)
    eyes = e.get('eyes', 'open'); mouth = e.get('mouth', 'smile')
    ecol = (1.0, .3, .25) if (eyes == 'angry' or core == 'red') else (.45, .9, 1.0)
    for s in (-1, 1):
        ex = cx+s*R*.38; ey = cy-R*.1
        _g = cairo.RadialGradient(ex, ey, 0, ex, ey, R*.4); _g.add_color_stop_rgba(0, *ecol, .55); _g.add_color_stop_rgba(1, *ecol, 0); cr.set_source(_g); cr.arc(ex, ey, R*.4, 0, 6.3); cr.fill()
        if eyes in ('happy', 'closed'):
            stroke_curve(cr, [(ex-R*.2, ey+R*.04), (ex-R*.1, ey-R*.12), (ex+R*.1, ey-R*.12), (ex+R*.2, ey+R*.04)], R*.07, ecol)
        elif eyes == 'x':
            stroke_curve(cr, [(ex-R*.15, ey-R*.15), (ex-R*.05, ey-R*.05), (ex+R*.05, ey+R*.05), (ex+R*.15, ey+R*.15)], R*.06, ecol); stroke_curve(cr, [(ex+R*.15, ey-R*.15), (ex+R*.05, ey-R*.05), (ex-R*.05, ey+R*.05), (ex-R*.15, ey+R*.15)], R*.06, ecol)
        elif eyes == 'dots':
            ell(cr, ex, ey, R*.07, R*.07); cr.set_source_rgb(*ecol); cr.fill()
        else:
            h_ = R*(.2 if eyes != 'shock' else .26); w_ = R*(.17 if eyes != 'shock' else .22)
            ell(cr, ex, ey, w_, h_); cr.set_source_rgb(*ecol); cr.fill()
            if eyes == 'angry': poly(cr, [(ex-s*R*.3, ey-R*.3), (ex+s*R*.28, ey-R*.05), (ex-s*R*.3, ey-R*.05)], dark, 0) if False else poly(cr, [(ex-R*.3, ey-R*.3+(R*.18 if s < 0 else 0)), (ex+R*.3, ey-R*.3+(0 if s < 0 else R*.18)), (ex+R*.3, ey-R*.1), (ex-R*.3, ey-R*.1)], dark, 0)
    my = cy+R*.18
    if mouth in ('smile', 'grin'): stroke_curve(cr, [(cx-R*.3, my), (cx-R*.15, my+R*.1), (cx+R*.15, my+R*.1), (cx+R*.3, my)], R*.05, ecol)
    elif mouth in ('vO',): ell(cr, cx, my+R*.03, R*.09, R*.11); cr.set_source_rgb(*ecol); cr.fill()
    elif mouth in ('vA',): rrect(cr, cx-R*.3, my-R*.02, R*.6, R*.1, R*.03); cr.set_source_rgb(*ecol); cr.fill()
    else: stroke_curve(cr, [(cx-R*.25, my+R*.03), (cx-R*.08, my+R*.03), (cx+R*.08, my+R*.03), (cx+R*.25, my+R*.03)], R*.05, ecol)
    he(cr)
    if _lay == 'late': _arms()
    return cy


# ------------------------------------------------------------------ HAO THIEN KHUYEN (ep14)
@posed
def haotk(cr, cx, fy, R, e, body='down', flip=False, collar=True):
    """Hao Thien Khuyen: big dark-grey celestial dog, front-facing head, body trailing left (flip mirrors)."""
    if flip: cr.save(); cr.translate(cx, 0); cr.scale(-1, 1); cr.translate(-cx, 0)
    fur = H('#585E6C'); fur_d = H('#3A3E4A'); light = H('#D8D4D0'); gold = H('#F2C84A'); ear_in = H('#E8A8A8')
    pose = e.get('pose', 'stand'); ph = 1 if pose in ('walk_a', 'run_a') else (-1 if pose in ('walk_b', 'run_b') else 0)
    kneel = pose in ('kneel', 'sit', 'fall')
    by = fy-R*(1.15 if not kneel else .8); bx = cx-R*1.25
    cy = by-R*1.05 if not kneel else by-R*1.2
    # tail
    stroke_curve(cr, [(bx-R*1.1, by-R*.2), (bx-R*1.6, by-R*.7), (bx-R*1.5, by-R*1.3), (bx-R*1.2, by-R*1.6)], R*.36, INK)
    stroke_curve(cr, [(bx-R*1.1, by-R*.2), (bx-R*1.6, by-R*.7), (bx-R*1.5, by-R*1.3), (bx-R*1.2, by-R*1.6)], R*.24, fur)
    def leg(x, y0, lift, col):
        lf = R*.2 if lift else 0
        rrect(cr, x-R*.16, y0, R*.32, fy-y0-lf-R*.05, R*.12); fs(cr, col, R*.05)
        ell(cr, x, fy-lf-R*.03, R*.22, R*.12); fs(cr, light, R*.04)
    if not kneel:
        leg(bx-R*.7, by+R*.2, ph == 1, fur_d); leg(bx+R*.7, by+R*.2, ph == -1, fur_d)
    ell(cr, bx, by, R*1.35, R*.8); fs(cr, fur, R*.07)
    ell(cr, bx+R*.1, by+R*.35, R*.9, R*.35); cr.set_source_rgba(.85, .83, .8, .5); cr.fill()
    if not kneel:
        leg(bx-R*.25, by+R*.25, ph == -1, fur); leg(bx+R*1.05, by+R*.25, ph == 1, fur)
    else:
        for xx in (-.3, .95): rrect(cr, bx+xx*R-R*.17, by+R*.3, R*.34, R*.4, R*.11); fs(cr, fur, R*.05)
    # ears (pointed, upright)
    for s_ in (-1, 1):
        poly(cr, [(cx+s_*R*.32, cy-R*.7), (cx+s_*R*.78, cy-R*1.55), (cx+s_*R*.95, cy-R*.5)], fur_d, R*.05)
        poly(cr, [(cx+s_*R*.45, cy-R*.78), (cx+s_*R*.72, cy-R*1.25), (cx+s_*R*.8, cy-R*.62)], ear_in, 0)
    head_shape(cr, cx, cy, R, fur, 1.05, .95)
    # light patches around eyes + muzzle
    for s_ in (-1, 1): ell(cr, cx+s_*R*.38, cy-R*.2, R*.28, R*.22); cr.set_source_rgb(*light); cr.fill()
    ell(cr, cx, cy+R*.48, R*.5, R*.38); fs(cr, light, R*.05)
    ell(cr, cx, cy+R*.3, R*.17, R*.12); fs(cr, INK, R*.03)
    if e.get('mouth') in ('vA', 'vO', 'grin'):
        ell(cr, cx, cy+R*.62, R*.22, R*.18); fs(cr, H('#8A2030'), R*.03); ell(cr, cx, cy+R*.72, R*.12, R*.09); fs(cr, H('#F08090'), 0)
    else:
        stroke_curve(cr, [(cx-R*.22, cy+R*.52), (cx-R*.1, cy+R*.62), (cx, cy+R*.5), (cx+R*.1, cy+R*.62), (cx+R*.22, cy+R*.52)], R*.035, INK)
    face(cr, cx, cy, R, e, ex=.38, ey=-.2, my=9, eye_col=INK, brow_col=fur_d, brow_thick=1.8, brow_w=.2, iris=H('#E8A020'), nose=None)
    if collar:
        rrect(cr, cx-R*.62, cy+R*.82, R*1.24, R*.18, R*.07); fs(cr, H('#C8232C'), R*.04); ell(cr, cx, cy+R*1.08, R*.13, R*.13); fs(cr, gold, R*.035)
    if flip: cr.restore()
    return cy


# ------------------------------------------------------------------ TRAN KHA (ep17, nguoi xuyen khong thu hai)
@posed
def trankha(cr, cx, fy, R, e, body='down', device=False, goggles=True):
    """Tran Kha: gay, toc roi, rau lun phun, ao vai cu nhieu tui, linh kien kim loai, mat moi met."""
    skin = H('#E8C29A'); robe = H('#7A6B52'); robe_d = H('#5C4F3C'); pants = H('#4A4236'); hair = H('#2A2018'); metal = H('#9AA6B2')
    ly = fy-R*.55; ty = ly-R*.95; cy = ty-R*.8
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R; ly += _dr; ty += _dr; cy += _dr
    def _shoe(cr, f, s): straw_sandal(cr, f[0], f[1]+R*.04, R*.8, s, H('#8A6B3A'))
    draw_legs(cr, cx, ly, fy, R, P, .2, R*.22, pants, _shoe, _nom)
    hold = pose_hold(P, cx, ty+R*.15, R, R*.85, 1.0, None)
    _arms = lambda: arms2(cr, cx, ty+R*.15, R, R*.85, skin, robe, body, hold)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*.82, R*.95, robe)
    # belt + pockets + gadgets
    rrect(cr, cx-R*.42, ty+R*.68, R*.84, R*.1, R*.04); fs(cr, H('#3A2A18'), R*.04)
    for sx in (-1, 1):
        rrect(cr, cx+sx*R*.22-R*.12, ty+R*.3, R*.24, R*.22, R*.04); fs(cr, robe_d, R*.035)
    ell(cr, cx+R*.3, ty+R*.73, R*.08, R*.08); fs(cr, metal, R*.03)
    cr.new_path(); cr.move_to(cx-R*.28, ty+R*.5); cr.line_to(cx-R*.28, ty+R*.38); cr.set_source_rgb(*metal); cr.set_line_width(R*.03); cr.stroke()
    ell(cr, cx-R*.2, ty+R*.38, R*.06, R*.06); cr.set_source_rgb(.4, .9, 1); cr.fill()
    # patch
    rrect(cr, cx+R*.05, ty+R*.5, R*.2, R*.16, R*.02); fs(cr, H('#A0865A'), R*.03)
    if _lay == 'front': _arms()
    hb(cr, cx, ty, R, e)
    for s in (-1, 1): ell(cr, cx+s*R*.96, cy+R*.1, R*.1, R*.16); fs(cr, skin, R*.05)
    head_shape(cr, cx, cy, R, skin, .95, .98)
    # messy hair
    poly(cr, [(cx-R*.9, cy-R*.02), (cx-R*1.0, cy-R*.55), (cx-R*.6, cy-R*.95), (cx-R*.3, cy-R*.72), (cx-R*.1, cy-R*1.05), (cx+R*.2, cy-R*.78), (cx+R*.5, cy-R*1.0), (cx+R*.7, cy-R*.7), (cx+R*1.0, cy-R*.5), (cx+R*.88, cy-R*.02), (cx+R*.55, cy-R*.45), (cx+R*.1, cy-R*.55), (cx-R*.4, cy-R*.48)], hair, R*.045)
    # goggles on forehead
    if goggles:
        rrect(cr, cx-R*.7, cy-R*.62, R*1.4, R*.09, R*.04); fs(cr, H('#3A3A44'), R*.03)
        for s in (-1, 1):
            ell(cr, cx+s*R*.3, cy-R*.62, R*.2, R*.14); fs(cr, H('#4A6A80'), R*.04)
    face(cr, cx, cy, R, e, ex=.33, ey=.05, my=.5, brow_col=hair, nose='dot')
    # tired bags + stubble
    for s in (-1, 1): stroke_curve(cr, [(cx+s*R*.2, cy+R*.24), (cx+s*R*.33, cy+R*.29), (cx+s*R*.46, cy+R*.24), (cx+s*R*.5, cy+R*.2)], R*.022, H('#A07A68'))
    rnd = random.Random(5)
    for k in range(30):
        a = rnd.uniform(.2, .8)*math.pi; rr = rnd.uniform(.68, .88)
        ell(cr, cx+math.cos(a)*R*rr*.8, cy+R*.3+math.sin(a)*R*rr*.7, R*.018, R*.018); cr.set_source_rgba(.17, .12, .09, .8); cr.fill()
    he(cr)
    if _lay == 'late': _arms()
    return cy


def circuit_gadget(cr, x, y, s=1.0, glow=0.0):
    """Self-made circuit board (Tran Kha)."""
    rrect(cr, x-34*s, y-24*s, 68*s, 48*s, 5*s); fs(cr, H('#2F6B4A'), 3*s)
    for k in range(4): cr.new_path(); cr.move_to(x-26*s, y-14*s+k*9*s); cr.line_to(x+10*s, y-14*s+k*9*s); cr.line_to(x+20*s, y-6*s+k*6*s); cr.set_source_rgb(.9, .8, .4); cr.set_line_width(2*s); cr.stroke()
    ell(cr, x+16*s, y+10*s, 7*s, 7*s); fs(cr, H('#7AE6FF'), 2*s)
    ell(cr, x-18*s, y+12*s, 5*s, 5*s); fs(cr, H('#D8483A'), 2*s)
    if glow: rgrad(cr, x, y, 60*s, (.4, .9, 1), .45*glow, 0)
