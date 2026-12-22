"""Tay Du Ky 4.0 - detailed costumes & identity props (builds on chibi.py)."""
import math, cairo
from chibi import *
from rig import *

# ------------------------------------------------------------------ pose helpers
def posed(fn):
    def w(cr, cx, fy, R, e, *a, **k):
        cr.save()
        _t = e.get('tilt', (pose_of(e) or {}).get('tilt', 0)); cr.translate(cx, fy-(R*.9 if abs(_t) > 1.2 else 0)); cr.rotate(_t); cr.scale(e.get('sx', 1), e.get('sy', 1)); cr.translate(-cx, -fy)
        r = fn(cr, cx, fy, R, e, *a, **k)
        cr.restore(); return r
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
