"""What If - painted backgrounds (1920x1080 layered: far / mid / ground / props). Characters' feet at y=930.
Composition rule: rich detail at the edges and above head height; the acting zone (x 560..1360, y 420..930) stays calm and low-contrast.
Usage: python series/what_if/backgrounds/scenes.py [name ...]"""
import os, sys, math, random, pathlib
os.environ['TDK_SERIES'] = 'what_if'
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]/'engine'))
import paths
import cairo
from chibi import H, sh, ell, rrect, poly, fs, INK
from bg import Layers, vgrad, rgrad, shape, cloud2, hills, shadow, wood, leaf, layer, paste, apoly, bokeh, W, HH

TAU = math.tau


# ------------------------------------------------------------------ toolkit
def C(c): return H(c) if isinstance(c, str) else c


def box(cr, x, y, w, h, col, r=10, lw=3, hi=.12, lo=.16):
    """rounded box with top-light gradient, soft darker outline and a thin highlight edge"""
    col = C(col); g = cairo.LinearGradient(x, y, x, y+h)
    g.add_color_stop_rgb(0, *sh(col, 1+hi)); g.add_color_stop_rgb(1, *sh(col, 1-lo))
    rrect(cr, x, y, w, h, r); cr.set_source(g); cr.fill_preserve()
    if lw: cr.set_source_rgb(*sh(col, .48)); cr.set_line_width(lw); cr.stroke()
    else: cr.new_path()
    if h > 14 and w > 24 and hi:
        cr.new_path(); cr.move_to(x+r, y+2.5); cr.line_to(x+w-r, y+2.5); cr.set_source_rgba(1, 1, 1, .28); cr.set_line_width(2); cr.stroke()


def line(cr, a, b, col, lw=4, a_=1.0):
    cr.new_path(); cr.move_to(*a); cr.line_to(*b); cr.set_source_rgba(*C(col), a_); cr.set_line_width(lw); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()


def curve(cr, p0, p1, p2, p3, col, lw, a_=1.0):
    cr.new_path(); cr.move_to(*p0); cr.curve_to(*p1, *p2, *p3); cr.set_source_rgba(*C(col), a_); cr.set_line_width(lw); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()


def disc(cr, x, y, rx, ry, col, a=1.0):
    ell(cr, x, y, rx, ry); cr.set_source_rgba(*C(col), a); cr.fill()


def text(cr, x, y, s, size, col, font='Segoe UI'):
    cr.select_font_face(font, 0, 1); cr.set_font_size(size); cr.set_source_rgb(*C(col)); cr.move_to(x-cr.text_extents(s).width/2, y); cr.show_text(s); cr.new_path()


def lg(cr, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for t, c, a in stops: g.add_color_stop_rgba(t, *C(c), a)
    return g


def beam(cr, pts, col, a0, a1=0.0):
    """soft light shaft"""
    cr.new_path(); cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.close_path(); cr.set_source(lg(cr, pts[0][0], pts[0][1], pts[2][0], pts[2][1], [(0, col, a0), (1, col, a1)])); cr.fill()


def foliage(cr, cx, cy, rx, ry, seed, dark='#2F6B35', mid='#4E9A45', light='#9CD46A', n=420, size=(16, 30), clumps=22):
    """tree crown: soft clumps first, then individual leaves lit from the upper right"""
    rnd = random.Random(seed)
    for i in range(clumps):
        a, d = rnd.uniform(0, TAU), rnd.random()**.55
        x, y = cx+math.cos(a)*rx*.82*d, cy+math.sin(a)*ry*.82*d; r = rnd.uniform(.2, .34)*min(rx, ry)+18
        disc(cr, x, y+8, r*1.04, r*.86, dark); disc(cr, x+r*.1, y-r*.08, r*.9, r*.74, sh(C(mid), .9))
    for i in range(n):
        a, d = rnd.uniform(0, TAU), rnd.random()**.5
        x, y = cx+math.cos(a)*rx*d, cy+math.sin(a)*ry*d
        lit = (x-cx)/rx*.55-(y-cy)/ry*.85+rnd.uniform(-.45, .45)
        col = C(light) if lit > .5 else C(mid) if lit > -.15 else C(dark)
        leaf(cr, x, y, rnd.uniform(*size), rnd.uniform(0, TAU), col, False)


def pot_plant(cr, x, y, s, seed, pot='#C9704A', kind='leaf', flower='#F27BA5'):
    """y = bottom of the pot"""
    rnd = random.Random(seed)
    for i in range(14):
        ang = -math.pi/2+rnd.uniform(-1.25, 1.25)
        leaf(cr, x+rnd.uniform(-12, 12)*s, y-52*s, rnd.uniform(34, 70)*s, ang, C(rnd.choice(('#4E9A45', '#63B04E', '#82C45C'))))
    if kind == 'flower':
        for i in range(6):
            fx, fy = x+rnd.uniform(-40, 40)*s, y-rnd.uniform(70, 110)*s
            for k in range(5): disc(cr, fx+math.cos(k*TAU/5)*8*s, fy+math.sin(k*TAU/5)*8*s, 7*s, 7*s, flower)
            disc(cr, fx, fy, 5*s, 5*s, '#FFE27A')
    shape(cr, [(x-34*s, y-54*s), (x+34*s, y-54*s), (x+25*s, y), (x-25*s, y)], C(pot), 3)
    box(cr, x-39*s, y-62*s, 78*s, 14*s, sh(C(pot), 1.1), 4, 2.5)
    apoly(cr, [(x+8*s, y-48*s), (x+34*s, y-54*s), (x+25*s, y), (x+6*s, y)], (0, 0, 0, .14))


def books(cr, x, y, n, seed, hmin=58, hmax=96, lean=True):
    """books standing on a shelf whose top is y"""
    rnd = random.Random(seed)
    for i in range(n):
        w = rnd.uniform(18, 32); h = rnd.uniform(hmin, hmax); col = rnd.choice(('#C85A54', '#4F7DB8', '#6A9E6A', '#D9A23E', '#8765A8', '#D98AA0', '#E9E1D0', '#3F5A70'))
        cr.save(); cr.translate(x, y)
        if lean and i == n-1: cr.rotate(.18)
        box(cr, 0, -h, w, h, col, 3, 2)
        line(cr, (5, -h+14), (w-5, -h+14), '#FFF3D0', 3, .8); line(cr, (5, -h+22), (w-5, -h+22), '#FFF3D0', 1.5, .7); line(cr, (5, -16), (w-5, -16), '#FFF3D0', 3, .8)
        cr.restore(); x += w+3
    return x


def plank_floor(cr, y0, base, seed, vp=(960, 430), n=17):
    """wooden planks in perspective with grain, seams and a soft sheen"""
    rnd = random.Random(seed); base = C(base)
    vgrad(cr, 0, y0, W, HH-y0, [(0, sh(base, .82)), (1, sh(base, 1.06))])
    k = (HH-vp[1])/(y0-vp[1])
    xs = [vp[0]+(i-n/2)*150 for i in range(n+1)]
    for i in range(n):
        a, b = xs[i], xs[i+1]
        quad = [(a, y0), (b, y0), (vp[0]+(b-vp[0])*k, HH), (vp[0]+(a-vp[0])*k, HH)]
        apoly(cr, quad, (*sh(base, rnd.uniform(.86, 1.14)), .55))
        line(cr, quad[0], quad[3], sh(base, .6), 2.5, .8)
        for _ in range(5):                                  # grain
            u = rnd.random(); t0 = rnd.uniform(0, .7); t1 = t0+rnd.uniform(.12, .3)
            p = lambda t, u=u: (lerp(lerp(quad[0][0], quad[1][0], u), lerp(quad[3][0], quad[2][0], u), t), lerp(y0, HH, t))
            line(cr, p(t0), p(t1), sh(base, rnd.choice((.68, 1.3))), 1.6, .35)
        t = rnd.uniform(.2, .8)                             # butt joint
        line(cr, (lerp(quad[0][0], quad[3][0], t), lerp(y0, HH, t)), (lerp(quad[1][0], quad[2][0], t), lerp(y0, HH, t)), sh(base, .6), 2, .7)


def lerp(a, b, u): return a+(b-a)*u


def curtain(cr, x0, x1, y0, y1, col, tie_y, side):
    col = C(col); w = x1-x0
    tx = x0+w*(.3 if side < 0 else .7)
    pts = [(x0, y0), (x1, y0), (tx+w*.17, tie_y), (x1+side*8, y1), (x0+side*8, y1), (tx-w*.17, tie_y)]
    shape(cr, pts, col, 3, smooth=False)
    for i in range(1, 5):
        u = i/5; top = (x0+w*u, y0+4); mid = (tx-w*.17+w*.34*u, tie_y); bot = (x0+w*u+side*8, y1-6)
        curve(cr, top, (top[0], y0+150), (mid[0], tie_y-110), mid, sh(col, .72 if i % 2 else 1.22), 7, .75)
        curve(cr, mid, (mid[0], tie_y+80), (bot[0], y1-140), bot, sh(col, .72 if i % 2 else 1.22), 7, .75)
    box(cr, tx-w*.2, tie_y-12, w*.4, 24, '#F2C86B', 10, 2.5)


def fairy_lights(cr, pts, seed, glow=.5):
    rnd = random.Random(seed)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        curve(cr, (x0, y0), (lerp(x0, x1, .3), y0+55), (lerp(x0, x1, .7), y1+55), (x1, y1), '#4A3A40', 2.5)
        for i in range(1, 8):
            u = i/8; bx = (1-u)**3*x0+3*(1-u)**2*u*lerp(x0, x1, .3)+3*(1-u)*u*u*lerp(x0, x1, .7)+u**3*x1
            by = (1-u)**3*y0+3*(1-u)**2*u*(y0+55)+3*(1-u)*u*u*(y1+55)+u**3*y1
            c = rnd.choice(('#FFD66B', '#FF9DBB', '#A7E6FF', '#FFF1B0'))
            rgrad(cr, bx, by+10, 30, C(c), glow, 0); disc(cr, bx, by+10, 6, 9, c); disc(cr, bx-2, by+7, 2, 3, '#FFFFFF')


def petals(cr, n, seed, box_, cols, size=(9, 17)):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(box_[0], box_[2]), rnd.uniform(box_[1], box_[3]); d = .45+.55*(y-box_[1])/max(1, box_[3]-box_[1])
        leaf(cr, x, y, rnd.uniform(*size)*d, rnd.uniform(0, TAU), C(rnd.choice(cols)), False)


def photo(cr, x, y, w, h, ang, kind, seed):
    rnd = random.Random(seed)
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    apoly(cr, [(4, 6), (w+4, 6), (w+4, h+6), (4, h+6)], (0, 0, 0, .18))
    box(cr, 0, 0, w, h, '#FFFDF7', 3, 1.5)
    vgrad(cr, 6, 6, w-12, h-24, [(0, C(rnd.choice(('#9ED3F5', '#F7C59F', '#C7B6F0')))), (1, C('#FFF0DC'))])
    if kind == 0: disc(cr, w*.5, h*.42, w*.16, w*.16, '#F4C9A8'); disc(cr, w*.5, h*.36, w*.19, w*.14, '#4A2E2A'); disc(cr, w*.5, h*.66, w*.22, h*.12, '#6B9BD8')
    else: apoly(cr, [(6, h-18), (w*.4, h*.35), (w*.7, h-18)], (*C('#6FA06A'), 1)); disc(cr, w*.72, h*.25, w*.09, w*.09, '#FFD66B')
    disc(cr, w*.5, 0, 7, 7, '#E5484D')
    cr.restore()


# ================================================================== DORM ROOM
def dorm(name, night=False):
    L = Layers()
    wall = C('#3C3A66' if night else '#F3D9C6'); wall2 = C('#2C2A50' if night else '#E6BFAE')
    # ---------- far: wall
    cr = L.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, sh(wall, .94)), (.65, wall), (1, sh(wall, .9))])
    rnd = random.Random(3)
    for x in range(40, W, 96):                              # striped wallpaper with tiny motifs
        cr.rectangle(x, 0, 34, 640); cr.set_source_rgba(1, 1, 1, .05 if night else .16); cr.fill()
        for y in range(46 + (x//96 % 2)*46, 620, 92):
            for k in range(4): disc(cr, x+65+math.cos(k*TAU/4)*6, y+math.sin(k*TAU/4)*6, 4.5, 4.5, sh(wall2, 1.05), .45)
    vgrad(cr, 0, 640, W, 120, [(0, wall2), (1, sh(wall2, .86))])     # wainscot
    for x in range(30, W, 160): box(cr, x, 664, 128, 74, sh(wall2, 1.04), 6, 2, .06, .08)
    box(cr, -10, 632, W+20, 18, sh(wall2, 1.18), 4, 2)
    rgrad(cr, 960, 80, 900, C('#FFE9C9' if not night else '#8C86D8'), .28 if not night else .14, 0)
    # ---------- mid: window, decor
    cr = L.begin('mid')
    wx, wy, ww, wh = 700, 108, 520, 430
    box(cr, wx-26, wy-22, ww+52, wh+50, '#8A6450' if not night else '#5A4260', 14, 4)
    view, vcr = layer()
    vgrad(vcr, wx, wy, ww, wh, [(0, C('#0B1233' if night else '#6FB8F0')), (.7, C('#2B2F6E' if night else '#BFE4FA')), (1, C('#4A3F7A' if night else '#FFE8CF'))])
    rnd = random.Random(8)
    if night:
        for _ in range(90): disc(vcr, rnd.uniform(wx, wx+ww), rnd.uniform(wy, wy+250), 1.8, 1.8, '#FFF6D8', rnd.uniform(.3, 1))
        rgrad(vcr, 1105, 200, 150, C('#FFF3C4'), .45, 0); disc(vcr, 1105, 200, 42, 42, '#FFF3C4'); disc(vcr, 1090, 190, 10, 9, '#E8D9A0'); disc(vcr, 1118, 214, 7, 6, '#E8D9A0')
    else:
        cloud2(vcr, 790, 220, .62, C('#FFFFFF'), C('#D3E8F8')); cloud2(vcr, 1030, 170, .4, C('#FFFFFF'), C('#D3E8F8'))
    x = wx
    while x < wx+ww:                                        # skyline
        bw, bh = rnd.uniform(44, 86), rnd.uniform(90, 200)
        box(vcr, x, wy+wh-bh, bw, bh, '#1D1C45' if night else rnd.choice(('#A9C4DD', '#C3B6D6', '#E3C3BC')), 4, 0)
        for yy in range(int(wy+wh-bh+14), wy+wh-20, 24):
            for xx in range(int(x+9), int(x+bw-12), 18):
                if night and rnd.random() < .4: box(vcr, xx, yy, 8, 11, '#FFD97A', 1, 0, 0, 0)
                elif not night: box(vcr, xx, yy, 8, 11, '#EAF6FF', 1, 0, 0, 0)
        x += bw+5
    foliage(vcr, 1190, 500, 120, 110, 21, '#1E3A3A' if night else '#3F7F3C', '#2C5450' if night else '#63AA4C', '#3F7266' if night else '#A8DA72', 150, (14, 24), 9)
    cr.save(); cr.rectangle(wx, wy, ww, wh); cr.clip(); paste(cr, view, 1.6); cr.restore()
    for dx in (ww/2,): box(cr, wx+dx-7, wy, 14, wh, '#F4EBDD' if not night else '#8A7A9C', 3, 2)
    box(cr, wx, wy+wh*.46, ww, 14, '#F4EBDD' if not night else '#8A7A9C', 3, 2)
    for a, b in (((wx+30, wy+180), (wx+130, wy+30)), ((wx+292, wy+170), (wx+372, wy+40))): line(cr, a, b, '#FFFFFF', 16, .16)
    box(cr, wx-40, wy+wh+8, ww+80, 24, '#C99A72' if not night else '#6E5476', 6, 3)          # sill
    pot_plant(cr, wx+60, wy+wh+8, .62, 4, '#7FB7C9'); pot_plant(cr, wx+ww-70, wy+wh+8, .7, 6, '#F0A35E', 'flower')
    disc(cr, 1030, wy+wh-18, 26, 26, '#FFF6EC'); disc(cr, 1030, wy+wh+2, 32, 16, '#FFF6EC')       # lucky cat
    for s in (-1, 1): apoly(cr, [(1030+s*24, wy+wh-34), (1030+s*14, wy+wh-56), (1030+s*4, wy+wh-42)], (*C('#FFF6EC'), 1)); disc(cr, 1030+s*9, wy+wh-20, 3, 4, '#3A2A30')
    box(cr, wx-90, 70, ww+180, 22, '#6E4C3C', 10, 3)
    cc = '#D9668A' if not night else '#6E4A7E'
    curtain(cr, wx-86, wx+44, 90, 636, cc, 420, -1); curtain(cr, wx+ww-44, wx+ww+86, 90, 636, cc, 420, 1)
    fairy_lights(cr, [(0, 26), (330, 40), (610, 30)], 5, .65 if night else .25); fairy_lights(cr, [(1310, 30), (1600, 44), (1920, 22)], 9, .65 if night else .25)
    # posters (left)
    for x, y, w, h, bg_, kind in ((96, 150, 168, 232, '#2E3A66', 0), (300, 196, 156, 208, '#F7C86B', 1)):
        apoly(cr, [(x+8, y+10), (x+w+8, y+10), (x+w+8, y+h+10), (x+8, y+h+10)], (0, 0, 0, .18))
        box(cr, x, y, w, h, '#FFF8EC', 4, 2.5); vgrad(cr, x+10, y+10, w-20, h-20, [(0, C(bg_)), (1, sh(C(bg_), 1.25))])
        if kind == 0:                                        # space poster
            disc(cr, x+w*.5, y+h*.4, 40, 40, '#F2886B'); cr.save(); cr.translate(x+w*.5, y+h*.4); cr.rotate(-.35); cr.scale(1, .32); cr.arc(0, 0, 66, 0, TAU); cr.restore(); cr.set_source_rgb(*C('#FFE7A8')); cr.set_line_width(5); cr.stroke()
            for _ in range(18): disc(cr, x+18+rnd.random()*(w-36), y+18+rnd.random()*(h-70), 2, 2, '#FFFFFF')
            text(cr, x+w/2, y+h-30, 'GAME ON', 27, '#FFE7A8')
        else:                                                # sunset poster
            disc(cr, x+w*.5, y+h*.42, 44, 44, '#F2685C'); apoly(cr, [(x+10, y+h*.7), (x+w*.4, y+h*.42), (x+w*.72, y+h*.7)], (*C('#7A5A96'), 1)); apoly(cr, [(x+w*.42, y+h*.7), (x+w*.7, y+h*.5), (x+w-10, y+h*.7)], (*C('#5E4680'), 1))
            text(cr, x+w/2, y+h-30, 'CỐ LÊN!', 27, '#4A2A55')
        line(cr, (x+w*.5-26, y-2), (x+w*.5+26, y+4), '#FFF2B8', 16, .8)
    # corkboard with photos
    box(cr, 110, 430, 330, 176, '#8E6446', 8, 3); box(cr, 122, 442, 306, 152, '#D2A570', 4, 0)
    for i, (x, y, a) in enumerate(((140, 456, -.09), (240, 462, .07), (338, 452, -.04))): photo(cr, x, y, 76, 92, a, i % 2, 30+i)
    box(cr, 350, 552, 62, 34, '#FFF1A8', 2, 1.5); line(cr, (358, 564), (400, 564), '#8A6A40', 2); line(cr, (358, 574), (390, 574), '#8A6A40', 2)
    # clock + shelves (right)
    disc(cr, 1418, 196, 70, 70, '#000000', .16); disc(cr, 1412, 188, 68, 68, '#6E4C3C'); disc(cr, 1412, 188, 57, 57, '#FFFDF6')
    for k in range(12): a = k*TAU/12; line(cr, (1412+math.cos(a)*44, 188+math.sin(a)*44), (1412+math.cos(a)*51, 188+math.sin(a)*51), '#4A3440', 3)
    line(cr, (1412, 188), (1412, 150), '#2A2030', 6); line(cr, (1412, 188), (1442, 204), '#2A2030', 5); disc(cr, 1412, 188, 6, 6, '#E5484D')
    for sy in (330, 500):
        apoly(cr, [(1512, sy+20), (1888, sy+20), (1876, sy+40), (1524, sy+40)], (0, 0, 0, .14))
        box(cr, 1500, sy, 390, 22, '#A8764F', 4, 3)
    books(cr, 1520, 330, 6, 41); pot_plant(cr, 1800, 330, .72, 12, '#E9E1D0')
    rnd = random.Random(2)
    for i in range(22):                                       # trailing vine
        t = i/22; x = 1832+math.sin(t*9)*18+rnd.uniform(-8, 8); y = 300+t*250
        leaf(cr, x, y, rnd.uniform(18, 30), rnd.uniform(.3, 2.8), C('#5DA64C'), False)
    pot_plant(cr, 1545, 500, .55, 15, '#F2A0B5'); x = books(cr, 1600, 500, 4, 44, 60, 84)
    disc(cr, x+46, 470, 30, 30, '#F2D0A8'); disc(cr, x+46, 452, 34, 24, '#4A2E2A'); box(cr, x+24, 488, 44, 12, '#4F7DB8', 4, 2)   # figurine
    box(cr, x+96, 446, 62, 54, '#FFFDF7', 4, 2); disc(cr, x+127, 470, 14, 14, '#F27BA5')
    # ---------- ground
    cr = L.begin('ground')
    plank_floor(cr, 752, '#5A3E62' if night else '#C08C62', 5)
    box(cr, -10, 736, W+20, 26, '#4A3560' if night else '#E9D3BC', 2, 3)
    if not night: beam(cr, [(760, 756), (1150, 756), (1420, 1080), (700, 1080)], '#FFF0C0', .26, .04)
    else: beam(cr, [(800, 756), (1120, 756), (1300, 1080), (720, 1080)], '#A9BCFF', .2, .02)
    disc(cr, 960, 968, 640, 96, '#000000', .12)
    disc(cr, 960, 960, 630, 92, '#7A4E7E' if night else '#E9A8B6'); disc(cr, 960, 960, 560, 80, '#94649A' if night else '#F6D5CF'); disc(cr, 960, 960, 430, 60, '#86588C' if night else '#F2C3C6')
    for k in range(64):
        a = k*TAU/64; line(cr, (960+math.cos(a)*628, 960+math.sin(a)*91), (960+math.cos(a)*654, 960+math.sin(a)*99), '#FFF0E2', 4, .5 if night else .85)
    for k in range(24):
        a = k*TAU/24; disc(cr, 960+math.cos(a)*495, 960+math.sin(a)*70, 9, 5, '#FFFFFF', .5)
    # ---------- props
    cr = L.begin('props')
    # bed
    shadow(cr, 250, 905, 340, 34, .4)
    box(cr, -40, 520, 96, 380, '#8C5E44', 22, 4); box(cr, -18, 548, 52, 300, '#A8764F', 14, 2)
    box(cr, 10, 806, 520, 84, '#8C5E44', 10, 4)
    box(cr, 20, 730, 505, 92, '#FFF7EE', 30, 3)
    for x, y, w, h, c in ((40, 668, 170, 86, '#FFFFFF'), (96, 690, 150, 74, '#F7C6D2')):
        box(cr, x, y, w, h, c, 36, 3, .05, .12); curve(cr, (x+22, y+h*.55), (x+w*.4, y+h*.75), (x+w*.7, y+h*.35), (x+w-24, y+h*.5), sh(C(c), .82), 3)
    duvet = '#4A5E98' if night else '#7EA0DE'
    shape(cr, [(196, 742), (330, 722), (470, 740), (536, 756), (548, 870), (470, 896), (330, 884), (230, 894)], C(duvet), 4, smooth=True)
    for k in range(5): curve(cr, (230+k*62, 740), (250+k*62, 790), (222+k*62, 836), (252+k*62, 884), sh(C(duvet), .8), 5, .7)
    for x, y in ((262, 772), (344, 824), (420, 772), (486, 826), (300, 858), (392, 870)):
        for k in range(5): disc(cr, x+math.cos(k*TAU/5)*9, y+math.sin(k*TAU/5)*9, 8, 8, '#FFFFFF', .55)
        disc(cr, x, y, 6, 6, '#FFD66B')
    disc(cr, 196, 668, 34, 32, '#C99060'); disc(cr, 196, 708, 30, 28, '#C99060')            # plush bear
    for s in (-1, 1): disc(cr, 196+s*26, 642, 13, 13, '#B57C4E'); disc(cr, 196+s*11, 664, 4, 5, '#2A1A1A')
    disc(cr, 196, 678, 14, 10, '#F4DCC0'); disc(cr, 196, 673, 5, 4, '#2A1A1A')
    # desk + chair
    shadow(cr, 1690, 908, 300, 30, .4)
    box(cr, 1540, 716, 28, 188, '#7A5238', 4, 3); box(cr, 1862, 716, 28, 188, '#7A5238', 4, 3); box(cr, 1740, 724, 126, 120, '#96684A', 6, 3)
    for y in (752, 806): line(cr, (1780, y), (1826, y), '#F2C86B', 7)
    box(cr, 1508, 692, 420, 34, '#B9825A', 8, 4)
    box(cr, 1590, 516, 236, 150, '#2F3340', 10, 4)
    vgrad(cr, 1602, 528, 212, 122, [(0, C('#2A2F6E' if night else '#69C6E8')), (1, C('#8A55A8' if night else '#B9E9C8'))])
    disc(cr, 1760, 562, 16, 16, '#FFF2A8'); apoly(cr, [(1602, 650), (1670, 590), (1736, 650)], (*C('#3F8A66'), 1)); apoly(cr, [(1690, 650), (1762, 604), (1814, 650)], (*C('#2F6E58'), 1))
    box(cr, 1650, 560, 28, 28, '#F2685C', 6, 2); line(cr, (1612, 540), (1668, 540), '#FFFFFF', 6, .7)
    box(cr, 1692, 664, 34, 28, '#2F3340', 3, 2); box(cr, 1656, 684, 108, 12, '#2F3340', 4, 2)
    box(cr, 1596, 676, 200, 18, '#E9E6F0', 5, 2)
    for i in range(13): box(cr, 1604+i*14, 679, 10, 7, '#BDB8CC', 2, 0)
    box(cr, 1832, 646, 40, 48, '#E86A6A', 8, 3); curve(cr, (1872, 656), (1894, 656), (1894, 684), (1872, 682), '#C94A4A', 6)
    for dx in (1842, 1858): curve(cr, (dx, 638), (dx-12, 622), (dx+12, 610), (dx, 592), '#FFFFFF', 4, .55)
    line(cr, (1550, 692), (1536, 610), '#4A4A5A', 9); line(cr, (1536, 610), (1568, 566), '#4A4A5A', 9)          # desk lamp
    shape(cr, [(1552, 548), (1592, 566), (1574, 604), (1540, 574)], C('#F2C04E'), 4)
    if night:
        rgrad(cr, 1570, 600, 260, C('#FFD58A'), .5, 0); rgrad(cr, 1708, 590, 300, C('#8FB4FF'), .22, 0)
        beam(cr, [(1546, 584), (1584, 598), (1680, 692), (1500, 692)], '#FFE2A0', .35, .02)
    else:
        beam(cr, [(724, 130), (900, 130), (620, 1000), (300, 1000)], '#FFF3C8', .14)
        beam(cr, [(1000, 130), (1120, 130), (960, 900), (760, 900)], '#FFF3C8', .09)
        bokeh(cr, 26, 3, (560, 180, 1360, 820), (3, 8), [(1, .96, .8)], .22)
    L.finish(name, vig=.42 if not night else .55, bloom=.08, thr=.82, sat=.98 if not night else 1.02, exposure=.93 if not night else 1.02)


# ================================================================== CAMPUS YARD
def yard():
    L = Layers()
    cr = L.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, C('#4E9BE0')), (.45, C('#9FD0F4')), (.7, C('#F4E6D2')), (1, C('#F7E3C0'))])
    rgrad(cr, 1560, 90, 520, C('#FFF4C8'), .75, 0)
    for x, y, s in ((140, 180, 1.05), (640, 96, .6), (1180, 190, .85), (1660, 250, 1.0), (380, 300, .5)):
        cloud2(cr, x, y, s, C('#FFFFFF'), C('#CFE2F6'))
    hz, hcr = layer()
    hills(hcr, 560, 44, C('#9DBBD0'), 3, 190); hills(hcr, 620, 30, C('#88AFA8'), 8, 150)
    rnd = random.Random(5); x = -20
    while x < W:
        bw, bh = rnd.uniform(60, 120), rnd.uniform(60, 190)
        box(hcr, x, 660-bh, bw, bh+40, rnd.choice(('#B7C6D8', '#CBBFD2', '#D9C6BE')), 3, 0)
        for yy in range(int(660-bh+14), 650, 26):
            for xx in range(int(x+10), int(x+bw-14), 22): box(hcr, xx, yy, 9, 12, '#E9F2FA', 1, 0, 0, 0)
        x += bw+rnd.uniform(20, 70)
    paste(cr, hz, 3.0)
    # ---------- mid: campus building
    cr = L.begin('mid')
    bx, by = 860, 318
    apoly(cr, [(bx-10, by+432), (bx+1070, by+432), (bx+1070, by+462), (bx-10, by+462)], (0, 0, 0, .15))
    box(cr, bx, by, 1060, 440, '#F2DCBB', 4, 3, .05, .1)
    shape(cr, [(bx-40, by+4), (bx+20, by-70), (bx+1070, by-70), (bx+1100, by+4)], C('#B9553F'), 4)
    for i in range(46): curve(cr, (bx+26+i*23, by-66), (bx+22+i*23, by-40), (bx+14+i*23, by-20), (bx+8+i*23, by-2), '#8E3B2E', 4, .75)
    box(cr, bx-40, by-4, 1140, 22, '#E9C9A0', 4, 3)
    for r in range(3):
        for c in range(9):
            if c in (4,) and r > 0: continue
            x, y = bx+46+c*112, by+44+r*122
            box(cr, x-8, y-10, 84, 102, '#FFF4E0', 36 if r == 0 else 6, 3)
            vgrad(cr, x, y, 68, 84, [(0, C('#6FA9D8')), (1, C('#BFE0F2'))])
            apoly(cr, [(x, y), (x+42, y), (x, y+58)], (1, 1, 1, .28))
            line(cr, (x+34, y), (x+34, y+84), '#FFF4E0', 5); line(cr, (x, y+40), (x+68, y+40), '#FFF4E0', 5)
            box(cr, x-12, y+90, 92, 13, '#D9B68C', 3, 2)
            if (r*9+c) % 4 == 1:
                box(cr, x+4, y+74, 60, 18, '#A8764F', 3, 2)
                for k in range(8): leaf(cr, x+10+k*7, y+76, 20, -math.pi/2+(k % 3-1)*.6, C('#5DA64C'), False); disc(cr, x+10+k*7, y+64-(k % 2)*5, 5, 5, '#F27BA5')
    # entrance
    ex = bx+46+4*112-20
    box(cr, ex-26, by+168, 160, 272, '#E9C9A0', 74, 4)
    vgrad(cr, ex, by+236, 108, 204, [(0, C('#3F5A6E')), (1, C('#7FA0AE'))])
    cr.new_path(); cr.arc(ex+54, by+238, 54, math.pi, TAU); cr.set_source_rgb(*C('#7FB0CC')); cr.fill()
    line(cr, (ex+54, by+186), (ex+54, by+438), '#E9C9A0', 7); line(cr, (ex, by+240), (ex+108, by+240), '#E9C9A0', 7)
    for x in (ex-44, ex+134): box(cr, x, by+190, 26, 250, '#FFF4E0', 6, 3); box(cr, x-8, by+180, 42, 20, '#FFF4E0', 3, 2)
    box(cr, ex-52, by+438, 212, 14, '#CDB28E', 3, 2); box(cr, ex-70, by+450, 248, 14, '#B99E7C', 3, 2)
    box(cr, ex-58, by+112, 224, 50, '#8E2F33', 8, 3); text(cr, ex+54, by+147, 'ĐẠI HỌC', 32, '#FFE9B0')
    line(cr, (ex+54, by-70), (ex+54, by-170), '#8C8C96', 7)
    shape(cr, [(ex+58, by-170), (ex+128, by-158), (ex+108, by-132), (ex+58, by-138)], C('#E5484D'), 3)
    # hedges, trees behind
    foliage(cr, 700, 620, 150, 140, 31, n=260, size=(15, 27), clumps=14); box(cr, 686, 690, 28, 76, '#7A5238', 6, 3)
    foliage(cr, 1890, 560, 160, 190, 33, n=300, size=(15, 28), clumps=16); box(cr, 1862, 690, 32, 80, '#7A5238', 6, 3)
    rnd = random.Random(12)
    for x in range(560, 1960, 58):
        if ex-90 < x < ex+190: continue
        foliage(cr, x, 758, 46, 30, x, n=38, size=(11, 19), clumps=4)
        for _ in range(5): disc(cr, x+rnd.uniform(-34, 34), 758+rnd.uniform(-22, 12), 5, 5, rnd.choice(('#F27BA5', '#FFD66B', '#FFFFFF')))
    # ---------- ground
    cr = L.begin('ground')
    vgrad(cr, 0, 764, W, HH-764, [(0, C('#8FBC62')), (.5, C('#7DB054')), (1, C('#5C9240'))])
    rnd = random.Random(7)
    for _ in range(46):
        disc(cr, rnd.uniform(0, W), rnd.uniform(780, 1070), rnd.uniform(50, 130), rnd.uniform(8, 22), rnd.choice(('#A6CE72', '#5F9844')), .35)
    path = [(930, 764), (1180, 764), (1760, 1085), (240, 1085)]
    shape(cr, path, C('#E4CDA6'), 3)
    rnd = random.Random(19); y = 768; row = 0
    while y < 1080:                                          # paving stones in perspective
        h = 14+(y-764)*.14; u = (y-764)/321; xl, xr = lerp(930, 240, u), lerp(1180, 1760, u); n = 5
        u2 = min(1, (y+h-764)/321); xl2, xr2 = lerp(930, 240, u2), lerp(1180, 1760, u2)
        for i in range(-1, n):
            a, b = (i+(row % 2)*.5)/n, (i+1+(row % 2)*.5)/n; a, b = max(0, a), min(1, b)
            if b <= a: continue
            shape(cr, [(lerp(xl, xr, a)+3, y+2), (lerp(xl, xr, b)-3, y+2), (lerp(xl2, xr2, b)-3, y+h-2), (lerp(xl2, xr2, a)+3, y+h-2)],
                  sh(C('#E9D5B0'), rnd.uniform(.88, 1.08)), 1.5, ol=C('#BFA37C'))
        y += h; row += 1
    for _ in range(520):
        x, y = rnd.uniform(0, W), rnd.uniform(772, 1078); u = (y-764)/321
        if lerp(930, 240, u)-12 < x < lerp(1180, 1760, u)+12: continue
        hh_ = 8+(y-764)*.05; c = rnd.choice(('#4F8636', '#A9D477', '#66A046'))
        for d in (-.5, 0, .5): line(cr, (x, y), (x+d*hh_, y-hh_), c, 2.5)
        if rnd.random() < .09:
            for k in range(5): disc(cr, x+math.cos(k*TAU/5)*5, y-hh_+math.sin(k*TAU/5)*4, 4.5, 4, '#FFFFFF')
            disc(cr, x, y-hh_, 3, 3, '#FFD23F')
    disc(cr, 320, 930, 430, 80, '#24401E', .32)              # tree shade
    for _ in range(60): disc(cr, rnd.uniform(60, 640), rnd.uniform(860, 1010), rnd.uniform(10, 30), rnd.uniform(4, 9), '#FFF3B8', .28)
    petals(cr, 190, 23, (0, 830, 900, 1075), ('#F2543D', '#F77F4A', '#E8392F'))
    # ---------- props: big royal poinciana, bench, lamp, bicycle
    cr = L.begin('props')
    shadow(cr, 300, 915, 250, 34, .42)
    trunk = C('#8A5C3C')
    shape(cr, [(196, 925), (262, 880), (276, 700), (250, 540), (190, 430), (246, 420), (300, 500), (318, 396), (366, 396), (350, 520), (420, 436), (470, 436), (368, 580), (346, 720), (362, 876), (430, 926), (348, 912), (300, 934), (258, 910)], trunk, 5, smooth=False)
    rnd = random.Random(4)
    for _ in range(46):
        x, y = rnd.uniform(270, 340), rnd.uniform(520, 890); curve(cr, (x, y), (x-6, y+20), (x+7, y+34), (x+1, y+rnd.uniform(36, 66)), rnd.choice(('#6B442A', '#A8774F')), 3.5, .75)
    disc(cr, 310, 700, 17, 27, '#5C3A24'); disc(cr, 310, 700, 9, 17, '#3E2618')
    foliage(cr, 250, 200, 400, 215, 11, n=900, size=(18, 34), clumps=34)
    foliage(cr, 560, 130, 170, 100, 13, n=200, size=(16, 28), clumps=10)
    rnd = random.Random(14)
    for _ in range(64):                                      # flame flowers
        x, y = rnd.gauss(260, 190), rnd.gauss(170, 100)
        if not (-60 < x < 690 and 0 < y < 390): continue
        for k in range(rnd.randint(5, 9)):
            leaf(cr, x+rnd.uniform(-20, 20), y+rnd.uniform(-14, 14), rnd.uniform(12, 21), rnd.uniform(0, TAU), C(rnd.choice(('#F2543D', '#FF7A45', '#E0302A', '#FF9A55'))), False)
        disc(cr, x, y, 4, 4, '#FFE27A')
    # bench
    shadow(cr, 1668, 915, 210, 22, .4)
    for x in (1540, 1790):
        curve(cr, (x, 910), (x-4, 860), (x+10, 830), (x, 800), '#3A3440', 13); line(cr, (x, 800), (x-6, 690), '#3A3440', 13); line(cr, (x, 826), (x+34, 910), '#3A3440', 11)
    for y in (696, 732, 768): box(cr, 1512, y, 310, 26, '#B9804E', 7, 3); line(cr, (1526, y+12), (1808, y+12), '#8E5C36', 2, .6)
    box(cr, 1500, 808, 334, 32, '#C48B58', 8, 3)
    box(cr, 1724, 778, 66, 34, '#4F7DB8', 4, 3); box(cr, 1718, 766, 70, 16, '#C85A54', 4, 3)     # books left on the bench
    # lamp post
    shadow(cr, 1880, 920, 60, 12, .4)
    line(cr, (1880, 918), (1880, 392), '#33404A', 16); box(cr, 1858, 890, 44, 30, '#33404A', 6, 3)
    shape(cr, [(1850, 392), (1910, 392), (1898, 326), (1862, 326)], C('#FFF0BE'), 4); box(cr, 1844, 306, 72, 22, '#33404A', 8, 3)
    # petals in the air + light
    petals(cr, 34, 29, (20, 420, 640, 860), ('#F2543D', '#FF9A55'), (14, 24))
    beam(cr, [(1500, -40), (1760, -40), (900, 1080), (520, 1080)], '#FFF3C0', .12)
    beam(cr, [(1850, 40), (1960, 120), (1420, 1080), (1180, 1080)], '#FFF3C0', .09)
    bokeh(cr, 34, 6, (60, 200, 1860, 800), (3, 9), [(1, .97, .82)], .25)
    L.finish('yard', vig=.34, bloom=.08, thr=.84, sat=.98, exposure=.92)


# ================================================================== CAFE
def cafe():
    L = Layers()
    cr = L.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, C('#6E4436')), (1, C('#8E5A44'))])
    rnd = random.Random(9)
    for row, y in enumerate(range(0, 660, 46)):
        for x in range(-90+(row % 2)*60, W, 122):
            box(cr, x, y, 116, 40, sh(C('#A2644A'), rnd.uniform(.8, 1.16)), 5, 1.5, .06, .1)
            for _ in range(3): disc(cr, x+rnd.uniform(8, 108), y+rnd.uniform(6, 34), 2, 1.5, '#5E3426', .5)
    vgrad(cr, 0, 640, W, 130, [(0, C('#5E3C2C')), (1, C('#4A2E22'))])
    for x in range(0, W, 74): box(cr, x+3, 652, 68, 110, '#6B4432', 4, 2, .08, .1)
    box(cr, -10, 628, W+20, 24, '#8E5E40', 4, 3)
    for x in (320, 980, 1660): rgrad(cr, x, 180, 420, C('#FFD9A0'), .3, 0)
    # ---------- mid
    cr = L.begin('mid')
    box(cr, 70, 130, 620, 492, '#3E2A22', 16, 5)
    view, vcr = layer()
    vgrad(vcr, 94, 154, 572, 444, [(0, C('#8FCBF2')), (1, C('#FCEBD2'))])
    for x, w, h, c in ((94, 150, 270, '#E9A58C'), (250, 140, 330, '#A9C9D8'), (398, 120, 240, '#F0CF8E'), (526, 140, 300, '#C3AEDB')):
        box(vcr, x, 598-h, w, h, c, 6, 0)
        for yy in range(int(598-h+24), 500, 58):
            for xx in range(int(x+18), int(x+w-34), 44): box(vcr, xx, yy, 26, 36, '#EFF8FF', 3, 0)
        box(vcr, x+8, 520, w-16, 24, '#C85A54', 4, 0)
    foliage(vcr, 200, 440, 90, 80, 51, n=140, size=(14, 24), clumps=8); box(vcr, 192, 500, 16, 100, '#7A5238', 3, 0)
    foliage(vcr, 610, 470, 76, 66, 52, n=110, size=(14, 22), clumps=7); box(vcr, 603, 520, 14, 80, '#7A5238', 3, 0)
    cr.save(); cr.rectangle(94, 154, 572, 444); cr.clip(); paste(cr, view, 3.2); cr.restore()
    for x in (285, 475): box(cr, x-6, 154, 12, 444, '#3E2A22', 3, 2)
    box(cr, 94, 258, 572, 12, '#3E2A22', 3, 2)
    for a, b in (((120, 420), (250, 180)), ((500, 560), (640, 300))): line(cr, a, b, '#FFFFFF', 26, .12)
    box(cr, 214, 206, 332, 46, '#3E2A22', 12, 0); text(cr, 380, 240, '~ Góc Nhỏ Café ~', 36, '#FFF0C8')
    shape(cr, [(60, 130), (700, 130), (724, 176), (36, 176)], C('#C85A54'), 4)
    for i in range(16): disc(cr, 58+i*43, 176, 21, 18, '#C85A54' if i % 2 == 0 else '#FFF1DC')
    box(cr, 60, 612, 640, 30, '#8E5E40', 6, 4)
    pot_plant(cr, 140, 612, .7, 53, '#E9E1D0'); pot_plant(cr, 620, 612, .8, 54, '#7FB7C9', 'flower')
    # chalkboard menu
    box(cr, 792, 150, 440, 330, '#8E5E40', 14, 5); box(cr, 810, 168, 404, 294, '#27352F', 6, 2, .03, .05)
    text(cr, 1012, 220, 'THỰC ĐƠN', 40, '#FFF2C9', 'Segoe UI')
    line(cr, (888, 236), (1136, 236), '#FFF2C9', 2.5, .7)
    for i, (a, b) in enumerate((('Trà đào', '30k'), ('Trà sữa', '35k'), ('Cà phê', '25k'), ('Bánh flan', '15k'))):
        y = 282+i*44
        cr.select_font_face('Segoe UI', 0, 0); cr.set_font_size(27); cr.set_source_rgb(*C('#E9F4EC')); cr.move_to(842, y); cr.show_text(a); cr.move_to(1130, y); cr.show_text(b); cr.new_path()
        for k in range(7): disc(cr, 990+k*18, y-5, 2, 2, '#E9F4EC', .6)
    box(cr, 1150, 176, 46, 40, '#FFF2C9', 8, 0); curve(cr, (1196, 184), (1214, 186), (1212, 204), (1194, 204), '#FFF2C9', 4)
    for dx in (1162, 1180): curve(cr, (dx, 170), (dx-8, 160), (dx+8, 154), (dx, 144), '#FFF2C9', 2.5, .8)
    # shelves + counter
    for sy in (232, 332):
        box(cr, 1390, sy, 500, 16, '#8E5E40', 4, 3)
        rnd = random.Random(sy)
        x = 1408
        while x < 1840:
            k = rnd.randint(0, 2)
            if k == 0:
                c = rnd.choice(('#F2C36B', '#E9837B', '#9FD6A8', '#C4A3E6'))
                box(cr, x, sy-56, 40, 56, '#EAF3F4', 9, 2); box(cr, x+4, sy-34, 32, 30, c, 6, 0); box(cr, x+4, sy-66, 32, 14, '#A8764F', 4, 2); x += 54
            elif k == 1:
                box(cr, x, sy-34, 38, 34, rnd.choice(('#FFF6EC', '#F2A0B5', '#8FC7D8')), 8, 2); curve(cr, (x+38, sy-28), (x+52, sy-28), (x+52, sy-10), (x+38, sy-10), '#C9B8A8', 4); x += 62
            else: pot_plant(cr, x+30, sy, .5, x); x += 70
    box(cr, 1400, 470, 540, 300, '#6E4632', 12, 4)
    for x in range(1424, 1900, 96): box(cr, x, 610, 76, 140, '#7E5238', 8, 2)
    box(cr, 1380, 446, 580, 40, '#D9A46C', 10, 4)
    box(cr, 1420, 496, 270, 104, '#F4F9FA', 14, 3, .04, .06)        # pastry case
    line(cr, (1430, 552), (1680, 552), '#B9C7CC', 5)
    for i in range(5):
        x = 1436+i*50
        shape(cr, [(x, 546), (x+38, 546), (x+32, 522), (x+6, 522)], C(('#F7C8D0', '#FFE0A0', '#C89A7A', '#D8F0C8', '#F7C8D0')[i]), 2); disc(cr, x+19, 518, 7, 7, '#E5484D')
        shape(cr, [(x+2, 594), (x+36, 594), (x+30, 576), (x+8, 576)], C('#F2C04E'), 2); disc(cr, x+19, 576, 12, 5, '#8E4A20')
    apoly(cr, [(1430, 500), (1520, 500), (1450, 596), (1430, 596)], (1, 1, 1, .4))
    box(cr, 1726, 366, 150, 80, '#C9CDD6', 12, 4); box(cr, 1742, 380, 118, 24, '#4A4E5C', 5, 0)     # espresso machine
    for x in (1762, 1826): box(cr, x, 418, 16, 18, '#4A4E5C', 3, 0); box(cr, x-6, 430, 28, 18, '#FFF6EC', 5, 2)
    disc(cr, 1754, 392, 5, 5, '#E5484D'); curve(cr, (1800, 358), (1784, 336), (1816, 322), (1800, 296), '#FFFFFF', 7, .35)
    # pendant lamps + hanging plants + frames
    for x in (760, 1310):
        line(cr, (x, 0), (x, 84), '#2E1F1A', 4)
        shape(cr, [(x-56, 138), (x+56, 138), (x+30, 84), (x-30, 84)], C('#E8B63A'), 4, smooth=False)
        disc(cr, x, 140, 22, 13, '#FFF6CC'); rgrad(cr, x, 150, 230, C('#FFE6A8'), .42, 0)
        beam(cr, [(x-40, 142), (x+40, 142), (x+190, 640), (x-190, 640)], '#FFE6A8', .13)
    rnd = random.Random(61)
    for x in (30, 1350, 1896):
        line(cr, (x, 0), (x, 70), '#2E1F1A', 3); box(cr, x-30, 70, 60, 40, '#C9704A', 10, 3)
        for k in range(5):
            dx = (k-2)*14
            for j in range(rnd.randint(5, 10)): leaf(cr, x+dx+math.sin(j)*9, 108+j*19, rnd.uniform(18, 28), rnd.uniform(.4, 2.7), C(rnd.choice(('#5DA64C', '#7FBE5A'))), False)
    for x, y, w, h, i in ((716, 508, 64, 82, 0), (1252, 190, 84, 104, 1), (1262, 330, 68, 80, 0)): photo(cr, x, y, w, h, 0, i, 70+i)
    # ---------- ground
    cr = L.begin('ground')
    plank_floor(cr, 768, '#8E5E40', 14)
    box(cr, -10, 752, W+20, 24, '#3E2A22', 2, 3)
    for x in (760, 1310): disc(cr, x, 930, 330, 74, '#FFD9A0', .12)
    beam(cr, [(180, 772), (640, 772), (900, 1080), (240, 1080)], '#FFF0C8', .17, .02)
    # ---------- props
    cr = L.begin('props')
    for x, seed in ((200, 1), (1724, 2)):
        side = -1 if x < 960 else 1
        cx = x+side*150                                        # chair back
        for dx in (-44, 44): line(cr, (cx+dx, 912), (cx+dx*.9, 640), '#5A3A2A', 13)
        for y in (660, 704): box(cr, cx-54, y, 108, 22, '#8E5E40', 9, 3)
        box(cr, cx-62, 800, 124, 22, '#C85A54', 9, 3)
        shadow(cr, x, 918, 200, 26, .45)
        box(cr, x-14, 764, 28, 146, '#4A2E22', 6, 3); disc(cr, x, 908, 88, 16, '#4A2E22')
        disc(cr, x, 764, 166, 34, '#8E5E40'); disc(cr, x, 754, 164, 32, '#D9A46C'); disc(cr, x, 752, 134, 24, '#E5B47C')
        for k in (-1, 0, 1): curve(cr, (x-120, 752+k*9), (x-40, 746+k*11), (x+40, 762+k*9), (x+122, 750+k*8), '#B9844E', 2, .55)
        disc(cr, x-30, 752, 42, 10, '#FFFDF6'); box(cr, x-54, 668, 48, 80, '#F7F4EE', 9, 3, .04, .06)
        box(cr, x-50, 694, 40, 50, '#F7A85C' if seed == 1 else '#D9B08C', 6, 0); line(cr, (x-28, 700), (x-6, 634), '#E5484D', 7)
        disc(cr, x-42, 700, 9, 9, '#FFE27A')
        disc(cr, x+62, 754, 50, 12, '#FFFDF6'); shape(cr, [(x+36, 750), (x+88, 750), (x+78, 718), (x+46, 718)], C('#F2C04E'), 2.5); disc(cr, x+62, 719, 16, 6, '#8E4A20')
    pot_plant(cr, 30, 1080, 1.7, 81, '#8E5E40'); pot_plant(cr, 1900, 1080, 1.9, 82, '#3E5A66')
    bokeh(cr, 30, 8, (60, 60, 1860, 560), (4, 12), [(1, .88, .6)], .2)
    L.finish('cafe', vig=.46, bloom=.14, thr=.78, sat=1.0, exposure=.97)


# ================================================================== CAMPUS NURSERY GARDEN (golden hour)
def garden():
    L = Layers()
    cr = L.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, C('#8E7BC0')), (.25, C('#EE9C86')), (.5, C('#FBCB8C')), (.75, C('#FFEBC4')), (1, C('#FFF2D6'))])
    rgrad(cr, 1470, 300, 640, C('#FFE29A'), .8, 0)
    for k in range(14):
        a = math.pi*(.02+k/14)
        beam(cr, [(1470, 300), (1470+math.cos(a-.035)*1500, 300+math.sin(a-.035)*1500), (1470+math.cos(a+.035)*1500, 300+math.sin(a+.035)*1500)], '#FFF0BE', .16, 0)
    disc(cr, 1470, 300, 86, 86, '#FFF4CC')
    for x, y, s in ((200, 150, .9), (820, 250, .55), (1680, 130, .7)): cloud2(cr, x, y, s, C('#FFE2C4'), C('#EFA99A'))
    hz, hcr = layer()
    hills(hcr, 560, 56, C('#B58E9A'), 4, 210); hills(hcr, 620, 40, C('#A9A874'), 5, 170); hills(hcr, 690, 30, C('#8DA466'), 9, 130)
    rnd = random.Random(8)
    for _ in range(46):
        x = rnd.uniform(0, W); y = rnd.uniform(640, 720); h = rnd.uniform(34, 80); disc(hcr, x, y-h*.5, h*.34, h*.55, rnd.choice(('#6F8A52', '#7E9A5C')))
    paste(cr, hz, 2.4)
    # ---------- mid: greenhouse + shelves, fence
    cr = L.begin('mid')
    for x in range(960, 1960, 62):
        box(cr, x, 640, 24, 126, '#F4E6D0', 6, 2.5); apoly(cr, [(x, 642), (x+12, 624), (x+24, 642)], (*C('#F4E6D0'), 1))
    for y in (668, 726): box(cr, 950, y, 1000, 13, '#E9D5B8', 4, 2)
    apoly(cr, [(70, 320), (500, 122), (930, 320), (930, 766), (70, 766)], (.82, .95, 1, .24))
    for a, b in (((150, 700), (330, 380)), ((520, 620), (700, 300)), ((760, 720), (880, 500))): line(cr, a, b, '#FFFFFF', 30, .14)
    frame = '#F2EEE2'
    for x in (70, 242, 414, 586, 758, 930):
        top = 320-(198*(1-abs(x-500)/430)); line(cr, (x, top), (x, 764), sh(C(frame), .78), 17); line(cr, (x-2, top), (x-2, 764), frame, 11)
    for a, b in (((70, 320), (500, 122)), ((500, 122), (930, 320)), ((70, 320), (930, 320)), ((70, 500), (930, 500)), ((242, 241), (242, 320))): line(cr, a, b, sh(C(frame), .78), 18); line(cr, a, b, frame, 11)
    disc(cr, 500, 236, 58, 58, '#8DB45E'); disc(cr, 500, 236, 46, 46, '#FFF6DC'); text(cr, 500, 252, '🌱', 46, '#4E8A3A', 'Segoe UI Emoji')
    rnd = random.Random(2)
    for sy, n in ((500, 9), (676, 8)):
        box(cr, 96, sy, 810, 18, '#A8764F', 4, 3)
        for i in range(n):
            x = 140+i*(742/(n-1))
            pot_plant(cr, x, sy, rnd.uniform(.55, .76), sy+i, rnd.choice(('#C9704A', '#7FB7C9', '#E9E1D0', '#F2A0B5', '#E8B63A')), 'flower' if rnd.random() < .45 else 'leaf', rnd.choice(('#F27BA5', '#FFFFFF', '#C79BE8', '#FF8A5C')))
    for x in (100, 330, 640, 870):                            # hanging vines
        for j in range(rnd.randint(7, 12)): leaf(cr, x+math.sin(j*1.3)*13, 322+j*17, rnd.uniform(18, 30), rnd.uniform(.4, 2.7), C(rnd.choice(('#5DA64C', '#7FBE5A', '#9CCB62'))), False)
    foliage(cr, 1860, 480, 180, 230, 91, '#4A6B30', '#739A42', '#D8D66A', 360, (16, 30), 18); box(cr, 1836, 660, 40, 110, '#7A5238', 8, 3)
    foliage(cr, 1090, 604, 90, 80, 92, '#4A6B30', '#739A42', '#D8D66A', 130, (14, 24), 8); box(cr, 1080, 660, 20, 104, '#7A5238', 5, 3)
    # ---------- ground
    cr = L.begin('ground')
    vgrad(cr, 0, 762, W, HH-762, [(0, C('#B5885A')), (1, C('#8A5E3A'))])
    rnd = random.Random(33)
    for _ in range(1300):
        x, y = rnd.uniform(0, W), rnd.uniform(766, 1078); disc(cr, x, y, rnd.uniform(1.5, 5), rnd.uniform(1, 3), rnd.choice(('#D8B084', '#6E4A2E', '#C79A6A', '#9A6E46')), .65)
    for i in range(12):                                       # stepping boards
        x = 120+i*150+rnd.uniform(-10, 10); disc(cr, x, 1046, 58, 17, '#6E4A2E', .35); disc(cr, x, 1040, 56, 15, '#D9C3A0')
    for i in range(4):                                        # raised beds on the right
        y = 782+i*62; x0 = 1390-i*14; x1 = 1960
        shape(cr, [(x0, y), (x1, y), (x1, y+36), (x0-12, y+36)], C('#5E3C26'), 3)
        box(cr, x0-16, y+32, x1-x0+20, 15, '#A8764F', 4, 2.5)
        for k in range(8):
            x = x0+44+k*68
            if x > W: break
            for d in (-.9, -.3, .3, .9): leaf(cr, x, y+18, 26+i*6, -math.pi/2+d, C(rnd.choice(('#5FAE45', '#7FC455', '#4E9A3C'))))
            if i % 2 == 0 and k % 2 == 0:
                for d in (-12, 6, 16): disc(cr, x+d, y+8+abs(d)*.4, 8, 8, '#E5483D'); disc(cr, x+d-2, y+5+abs(d)*.4, 2.5, 2.5, '#FFC7B8')
    for x, y in ((90, 800), (320, 786), (1240, 788), (1320, 870)):
        for d in (-.8, -.3, .2, .7): leaf(cr, x, y, 30, -math.pi/2+d, C('#7FAE48'), False)
    disc(cr, 960, 940, 520, 90, '#FFD08A', .18)
    # ---------- props
    cr = L.begin('props')
    shadow(cr, 190, 955, 220, 26, .4)
    pot_plant(cr, 130, 950, 2.0, 101); pot_plant(cr, 300, 975, 1.25, 102, '#7FB7C9', 'flower', '#FF8A5C'); pot_plant(cr, 40, 1060, 1.5, 103, '#E8B63A', 'flower', '#FFFFFF')
    shadow(cr, 1780, 965, 160, 22, .4)
    shape(cr, [(1700, 866), (1832, 866), (1816, 958), (1716, 958)], C('#7FB7C9'), 4)
    curve(cr, (1710, 866), (1716, 808), (1816, 808), (1822, 866), '#5E93A6', 13); line(cr, (1830, 886), (1896, 842), '#7FB7C9', 19); disc(cr, 1898, 840, 17, 17, '#5E93A6')
    line(cr, (1722, 884), (1724, 938), '#FFFFFF', 10, .45)
    box(cr, 1580, 896, 92, 74, '#D9C3A0', 18, 3); text(cr, 1626, 942, 'ĐẤT', 27, '#6E4A2E')
    disc(cr, 1868, 972, 34, 17, '#E5705C'); line(cr, (1846, 966), (1826, 946), '#E5705C', 13)
    # trellis corner
    for x in (8, 66, 124): line(cr, (x, 330), (x, 790), '#A8764F', 10)
    for y in (380, 480, 580, 680): line(cr, (0, y), (150, y), '#A8764F', 8)
    rnd = random.Random(44)
    for i in range(70):
        y = rnd.uniform(340, 780); x = 66+math.sin(y*.035)*52+rnd.uniform(-30, 30); leaf(cr, x, y, rnd.uniform(24, 44), rnd.uniform(0, TAU), C(rnd.choice(('#4E8A34', '#6FA844', '#9CC254'))))
    for x, y in ((40, 450), (112, 540), (58, 640), (96, 705)): disc(cr, x, y, 15, 15, '#E5483D'); disc(cr, x-4, y-5, 4, 4, '#FFC7B8')
    for bx, by, c in ((1030, 300, '#FFB4C8'), (1360, 520, '#FFF2A8'), (640, 190, '#FFFFFF')):
        for s in (-1, 1): disc(cr, bx+s*13, by-5, 13, 11, c, .95); disc(cr, bx+s*10, by+9, 8, 7, c, .9)
        line(cr, (bx, by-11), (bx, by+13), '#5A3A40', 4)
    beam(cr, [(1430, 260), (1540, 340), (760, 1080), (340, 1080)], '#FFE8A8', .2)
    beam(cr, [(1480, 320), (1570, 380), (1340, 1080), (1020, 1080)], '#FFE8A8', .13)
    bokeh(cr, 60, 12, (40, 160, 1880, 940), (3, 11), [(1, .93, .66), (1, .82, .6)], .26)
    L.finish('garden', vig=.4, bloom=.14, thr=.8, sat=1.0, exposure=.91)


ALL = dict(dorm=lambda: dorm('dorm'), dorm_night=lambda: dorm('dorm_night', True), yard=yard, cafe=cafe, garden=garden)
if __name__ == '__main__':
    for n in (sys.argv[1:] or ALL):
        ALL[n](); print('ok', n)
