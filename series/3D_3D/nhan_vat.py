"""Nhân vật 2D riêng của series: đầu to phúng má, mắt có tròng và mí, viền đậm, tay chân que có khớp, bàn tay có ngón cái.

Toạ độ: gốc ở giữa hai bàn chân, y hướng xuống, người cao ~100. draw(cr, tên, t, pose=, expr=, mouth=, turn=)
turn: -1 nhìn trái .. 1 nhìn phải."""
import math, cairo

INK = '#2a1712'
SKIN, SKIN_SH = '#ffeedd', '#f1bfa4'
ARM = 10.4                                     # nửa cánh tay
DAI_TAY = {'bam': (18.6, 12.4), 'dep': (10.4, 15.5), 'tuot': (13.0, 12.4), 'chi_len': (10.4, 15.5), 'vay_xuong': (14.5, 15.5), 'nhay': (15.0, 15.0), 'lau': (12.0, 12.0)}   # dáng cần với xa: (tay trái, tay phải)
GRAV = 0.0                                     # người bị xoay bao nhiêu (để giọt nước vẫn rơi xuống đất)

CAST = {   # áo, quần, giày, tóc, kiểu, dáng (rộng đầu, cao người)
    'be':    dict(shirt='#ff8a1f', pants='#24589c', shoe='#e8342c', hair='#5a3018', hairlite='#8d5228', style='crop', w=1.0, tall=.95),
    'me':    dict(shirt='#17a589', pants='#7a4a9e', shoe='#d6493c', hair='#3c2117', hairlite='#6e4029', style='bun', w=1.0, tall=1.08),
    'khang': dict(shirt='#f4f7fb', pants='#1f2f55', shoe='#2b2b33', hair='#17161f', hairlite='#454a66', style='part', w=.96, tall=1.02),
    'na':    dict(shirt='#ffd02a', pants='#e2557f', shoe='#7a3fae', hair='#7a3414', hairlite='#b35a26', style='tails', w=.98, tall=.93),
    'co':    dict(shirt='#d8426a', pants='#44356e', shoe='#3a2a2a', hair='#22151a', hairlite='#59343f', style='long', w=1.0, tall=1.12),
    'bo':    dict(shirt='#4a7bd0', pants='#5a4632', shoe='#3a2a20', hair='#201815', hairlite='#4a3a34', style='crop', w=1.04, tall=1.13, ria=True),
    'thay':  dict(shirt='#2f9e63', pants='#2c2c38', shoe='#e8e4da', hair='#4a3a2c', hairlite='#756050', style='crop', w=1.05, tall=1.12),
    'mc':    dict(shirt='#7a3fb8', pants='#221a3a', shoe='#1c1622', hair='#8a4a14', hairlite='#c47a2c', style='crop', w=.98, tall=1.06),
    'ban':   dict(shirt='#e8a02c', pants='#6b4a3a', shoe='#7a3a2a', hair='#35241c', hairlite='#6a4a3a', style='bun', w=1.04, tall=1.05),
}


def rgb(h): return tuple(int(h[i:i+2], 16)/255 for i in (1, 3, 5))
def col(cr, h, a=1.0): cr.set_source_rgba(*rgb(h), a)
def mixc(a, b, k): return tuple(x+(y-x)*k for x, y in zip(rgb(a), rgb(b)))


def ell(cr, x, y, rx, ry, a0=0.0, a1=2*math.pi):
    cr.save(); cr.translate(x, y); cr.scale(rx, ry); cr.new_sub_path(); cr.arc(0, 0, 1, a0, a1); cr.restore()


def path(cr, start, *curves, close=True):
    """curves: (x1,y1,x2,y2,x,y) là Bezier, (x,y) là đoạn thẳng"""
    cr.new_path(); cr.move_to(*start)
    for c in curves:
        if len(c) == 6: cr.curve_to(*c)
        else: cr.line_to(*c)
    if close: cr.close_path()


def paint(cr, fill, lw=1.9, hi=.22, lo=.22):
    """tô khối: sáng trên-trái, tối dưới-phải, rồi viền đậm"""
    x0, y0, x1, y1 = cr.path_extents()
    g = cairo.LinearGradient(x0, y0, x0+(x1-x0)*.7, y1)
    g.add_color_stop_rgb(0, *mixc(fill, '#fff3d0', hi)); g.add_color_stop_rgb(.45, *rgb(fill)); g.add_color_stop_rgb(1, *mixc(fill, '#3a0b3c', lo))
    cr.set_source(g); cr.fill_preserve(); col(cr, INK); cr.set_line_width(lw); cr.stroke()


def line(cr, pts, w, c=INK, curve=False):
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); col(cr, c); cr.set_line_width(w); cr.new_path(); cr.move_to(*pts[0])
    if curve and len(pts) == 3:
        (ax, ay), (bx, by), (cx, cy) = pts
        cr.curve_to(ax+(bx-ax)*.67, ay+(by-ay)*.67, cx+(bx-cx)*.67, cy+(by-cy)*.67, cx, cy)
    else:
        for p in pts[1:]: cr.line_to(*p)
    cr.stroke()


def knee(a, b, l1, l2, side):
    """khuỷu/gối: điểm gập giữa vai a và bàn tay b; trả (khuỷu, bàn tay đã kéo về trong tầm)"""
    dx, dy = b[0]-a[0], b[1]-a[1]; d = max(.01, math.hypot(dx, dy))
    if d > l1+l2: b = (a[0]+dx/d*(l1+l2), a[1]+dy/d*(l1+l2)); d = l1+l2
    p = (l1*l1-l2*l2+d*d)/(2*d); h = math.sqrt(max(0.0, l1*l1-p*p))
    ux, uy = dx/d, dy/d
    return (a[0]+ux*p-uy*h*side, a[1]+uy*p+ux*h*side), b


# ---------------------------------------------------------------- tay chân
def hand(cr, p, ang, kind='open'):
    cr.save(); cr.translate(*p); cr.rotate(ang)
    if kind == 'point':
        path(cr, (0, -2), (10.5, -2), (12, -1.6, 12, 1.2, 10.5, 1.4), (3, 1.8)); paint(cr, SKIN, 1.4, .1, .15)
        ell(cr, 1.0, 0, 4.0, 3.8); paint(cr, SKIN, 1.5, .1, .18)
    elif kind == 'open':                                        # bàn tay xoè: một khối liền, ngón cái tách, hai khe ngón
        path(cr, (-2, -3.6), (3, -5, 9, -4.6, 9.4, -1.4), (10, 1.6, 8.6, 4.4, 4, 4.4), (1, 4.4, -2, 3.6, -2.6, 2)); paint(cr, SKIN, 1.5, .1, .16)
        line(cr, [(6.2, -1.6), (9.2, -1.4)], .9); line(cr, [(6.2, 1.5), (9.0, 1.7)], .9)
        path(cr, (0, -3.4), (1.5, -7.8, 4.8, -7.6, 4.4, -5), (3.8, -3.6, 2.6, -3.4, 1.6, -3.2)); paint(cr, SKIN, 1.4, .1, .12)
    else:                                                       # nắm
        ell(cr, 1.6, 0, 4.2, 3.9); paint(cr, SKIN, 1.6, .1, .18)
        line(cr, [(1.0, -1.8), (3.4, -.4), (2.6, 1.4)], 1.0, INK, curve=True)
    cr.restore()


def sleeve_shape(cr, a, b, w0, w1, fill):
    """tay áo côn, chỉ viền hai cạnh và cổ tay áo để liền vào vai"""
    ang = math.atan2(b[1]-a[1], b[0]-a[0]); nx, ny = -math.sin(ang), math.cos(ang)
    p1 = (a[0]+nx*w0, a[1]+ny*w0); p2 = (b[0]+nx*w1, b[1]+ny*w1); p3 = (b[0]-nx*w1, b[1]-ny*w1); p4 = (a[0]-nx*w0, a[1]-ny*w0)
    cr.new_path(); cr.move_to(*p1); cr.line_to(*p2); cr.line_to(*p3); cr.line_to(*p4); cr.arc(a[0], a[1], w0, ang-math.pi/2-math.pi, ang-math.pi/2); cr.close_path()
    g = cairo.LinearGradient(p4[0], p4[1], p1[0], p1[1]); g.add_color_stop_rgb(0, *mixc(fill, '#fff3d0', .14)); g.add_color_stop_rgb(.5, *rgb(fill)); g.add_color_stop_rgb(1, *mixc(fill, '#3a0b3c', .2))
    cr.set_source(g); cr.fill()
    line(cr, [p1, p2], 1.8); line(cr, [p4, p3], 1.8); line(cr, [p2, p3], 1.8)


def arm(cr, sh, target, side, sleeve, kind='open', half=ARM):
    el, h = knee(sh, target, half, half, side)
    line(cr, [sh, el, h], 3.6, curve=False)
    mid = (sh[0]+(el[0]-sh[0])*.66, sh[1]+(el[1]-sh[1])*.66)          # tay áo ngắn
    sleeve_shape(cr, sh, mid, 4.3, 3.0, sleeve)
    hand(cr, h, math.atan2(h[1]-el[1], h[0]-el[0]), kind)
    return h


def leg(cr, hip, foot, side, pants, shoe, face=0):
    kn, f = knee(hip, foot, 12.0, 12.0, side)
    line(cr, [hip, kn, f], 4.2)
    mid = (hip[0]+(kn[0]-hip[0])*.7, hip[1]+(kn[1]-hip[1])*.7)
    line(cr, [hip, mid], 8.4); line(cr, [hip, mid], 5.4, pants)
    d = face or (1 if f[0] >= 0 else -1)
    path(cr, (f[0]-d*3.6, f[1]-3), (f[0]+d*1, f[1]-5.4, f[0]+d*8.6, f[1]-4, f[0]+d*8.8, f[1]+.6), (f[0]+d*8.8, f[1]+2.6, f[0]-d*3.8, f[1]+2.6, f[0]-d*3.8, f[1]+.8)); paint(cr, shoe, 1.6)
    line(cr, [(f[0]-d*3.2, f[1]+1.4), (f[0]+d*8, f[1]+1.4)], 1.1, '#fff4e4')


# ---------------------------------------------------------------- thân
def torso(cr, who, c, turn=0.0):
    s = c['shirt']
    path(cr, (-6, -45), (-12, -44, -13, -36, -12.5, -22), (-6, -18.5, 6, -18.5, 12.5, -22), (13, -36, 12, -44, 6, -45), (3, -42, -3, -42, -6, -45))
    paint(cr, s, 2.0)
    path(cr, (-12.6, -26), (-6, -23, 6, -23, 12.6, -26), (12.5, -22), (6, -18.5, -6, -18.5, -12.5, -22)); paint(cr, c['pants'], 1.4)
    cr.save(); cr.translate(turn*3.6, 0); cr.scale(1-.18*abs(turn), 1)        # ngực quay theo người
    if who == 'be':
        ell(cr, 0, -33, 5.4, 5.4); paint(cr, '#fff3dc', 1.0)
        path(cr, (1, -37.4), (-2.8, -32), (-.2, -32), (-1.4, -28.4), (3, -34), (.4, -34)); col(cr, '#ffb400'); cr.fill()
    elif who == 'me':                                                   # tạp dề có túi
        path(cr, (-6.5, -39), (6.5, -39), (8, -31), (11.5, -29), (12, -19), (4, -16, -4, -16, -12, -19), (-11.5, -29), (-8, -31)); paint(cr, '#fff1d6', 1.4, .1, .12)
        line(cr, [(-6, -39), (-5, -44)], 1.6, '#e8554a'); line(cr, [(6, -39), (5, -44)], 1.6, '#e8554a')
        path(cr, (-6.5, -28), (6.5, -28), (6, -22), (3, -19.5, -3, -19.5, -6, -22)); paint(cr, '#ff8f86', 1.2)
    elif who == 'khang':                                                # sơ mi, cà vạt, băng lớp trưởng
        path(cr, (-6, -45), (0, -39), (-5, -37)); paint(cr, '#ffffff', 1.1); path(cr, (6, -45), (0, -39), (5, -37)); paint(cr, '#ffffff', 1.1)
        path(cr, (-1.8, -39), (1.8, -39), (3.2, -29), (0, -25), (-3.2, -29)); paint(cr, '#e0342c', 1.1)
    elif who == 'na':
        for x in (-6, 0, 6):
            for y in (-37, -30): ell(cr, x+(3 if y == -30 else 0), y, 1.5, 1.5); col(cr, '#ff7a3d'); cr.fill()
    else:
        line(cr, [(0, -40), (0, -27)], 1.0)
        for y in (-37, -33, -29): ell(cr, 0, y, 1.1, 1.1); col(cr, '#fff3dc'); cr.fill()
    cr.restore()


# ---------------------------------------------------------------- đầu
def head_path(cr):
    path(cr, (0, -26), (16, -26, 27, -16, 26.5, -2), (26, 6, 30, 9, 26, 16), (20, 24.5, 9, 25, 0, 25),
         (-9, 25, -20, 24.5, -26, 16), (-30, 9, -26, 6, -26.5, -2), (-27, -16, -16, -26, 0, -26))


def hair_back(cr, c, turn):
    s, h = c['style'], c['hair']
    if s == 'bun':
        ell(cr, -turn*5, -32, 14, 12); paint(cr, h, 2.0)
        path(cr, (0, -28), (-24, -28, -34, -8, -30, 16), (-24, 24, -18, 18, -18, 8), (18, 8), (18, 18, 24, 24, 30, 16), (34, -8, 24, -28, 0, -28)); paint(cr, h, 2.0)
    elif s == 'long':
        path(cr, (0, -30), (-30, -30, -36, -4, -33, 14), (-31, 30, -40, 34, -30, 42), (-20, 44, -12, 34, -14, 20), (14, 20), (12, 34, 20, 44, 30, 42), (40, 34, 31, 30, 33, 14), (36, -4, 30, -30, 0, -30)); paint(cr, h, 2.0)
    elif s == 'tails':
        for sg in (-1, 1):
            path(cr, (sg*20, -14), (sg*40, -22, sg*46, 2, sg*36, 18), (sg*34, 10, sg*30, 14, sg*28, 8), (sg*24, 4, sg*22, -4, sg*20, -14)); paint(cr, h, 2.0)


def hair_front(cr, c, turn):
    s, h, lite = c['style'], c['hair'], c['hairlite']
    if s == 'crop':
        path(cr, (-27, -2), (-31, -20, -18, -33, -2, -31), (0, -37, 8, -40, 14, -37), (11, -35, 10, -33, 11, -31), (24, -28, 30, -16, 27, -1),
             (22, -6, 22, -10, 20, -13), (17, -9, 14, -9, 10, -10), (12, -13, 12, -15, 11, -17), (2, -9, -10, -8, -17, -11), (-19, -8, -22, -5, -27, -2))
        paint(cr, h, 2.0); line(cr, [(-18, -23), (-8, -29), (4, -27)], 2.2, lite, curve=True)
    elif s == 'part':
        path(cr, (-27, 0), (-31, -22, -14, -32, 2, -31), (20, -32, 32, -18, 27, 0), (23, -6, 22, -11, 18, -14), (6, -11, -2, -15, -7, -21), (-10, -15, -17, -11, -22, -10), (-24, -7, -25, -3, -27, 0))
        paint(cr, h, 2.0); line(cr, [(-4, -26), (8, -27), (19, -20)], 2.4, lite, curve=True)
    elif s == 'bun':
        path(cr, (-27, 3), (-30, -22, -14, -31, 0, -30), (16, -31, 31, -22, 27, 3), (24, -4, 20, -10, 14, -14), (6, -17, -2, -17, -5, -22), (-8, -13, -18, -10, -22, -6), (-24, -3, -25, 0, -27, 3))
        paint(cr, h, 2.0); line(cr, [(-20, -19), (-13, -25), (-5, -26)], 2.2, lite, curve=True)
        ell(cr, 17, -23, 4.2, 3.4); paint(cr, '#ffd02a', 1.2)
    elif s == 'long':
        path(cr, (-27, 8), (-31, -20, -16, -31, 0, -30), (18, -31, 31, -20, 27, 8), (22, -2, 22, -12, 12, -17), (0, -12, -16, -14, -20, -4), (-22, 0, -24, 4, -27, 8))
        paint(cr, h, 2.0); line(cr, [(-18, -21), (-6, -27), (8, -25)], 2.2, lite, curve=True)
    elif s == 'tails':
        path(cr, (-27, 2), (-30, -22, -16, -31, 0, -30), (16, -31, 30, -22, 27, 2), (23, -6, 22, -9, 19, -11), (15, -8, 12, -9, 9, -13), (6, -9, 2, -9, -1, -13), (-4, -9, -9, -9, -12, -13), (-16, -9, -22, -8, -27, 2))
        paint(cr, h, 2.0); line(cr, [(-17, -22), (-7, -26), (5, -25)], 2.2, lite, curve=True)
        for sg in (-1, 1): ell(cr, sg*24, -15, 3.6, 4.2); paint(cr, '#2fc4d6', 1.2)


#            mí trên, chúc mày trong (+ = giận), nâng mày, miệng nghỉ, má hồng
EXPR = {
    'vui':     (0.0,  0.0, 1.0, 'cuoi', .55),
    'cuoito':  (-1,  -1.0, 2.5, 'cuoito', .7),       # mắt nhắm cong
    'thuong':  (.12, -1.0, 0.0, 'mim', .35),
    'ranh':    (.45,  1.0, 0.0, 'nhech', .25),       # ranh mãnh
    'soc':     (-.0, -2.0, 6.0, 'o', .15),
    'so':      (0.0, -4.0, 3.0, 'meo', .1),
    'buon':    (.3,  -4.5, 0.0, 'xuong', .2),
    'gian':    (.25,  5.0, -1.5, 'rang', .45),
    'nghi':    (.35, -1.0, 0.0, 'lech', .2),
    'khoc':    (-1,  -4.5, 1.0, 'khoc', .5),
    'cuoikhoc': (-1, -1.0, 2.5, 'cuoito', .8),      # cười chảy nước mắt
}


def eye(cr, x, y, lid, look, blink, big):
    if lid < 0:                                                   # nhắm cong vui
        cr.new_path(); cr.arc(x, y+3, 5.6, math.pi*1.12, math.pi*1.88); col(cr, INK); cr.set_line_width(2.7); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke(); return
    if blink: line(cr, [(x-5.4, y), (x, y+1.6), (x+5.4, y)], 2.6, curve=True); return
    rx, ry = (6.9, 8.2) if big else (5.8, 7.0)
    ell(cr, x, y, rx, ry); col(cr, '#ffffff'); cr.fill()
    cr.save(); ell(cr, x, y, rx, ry); cr.clip()
    ir = 2.4 if big else 4.3
    ix, iy = x+look[0]*2.2, y+.6+look[1]*2.0
    ell(cr, ix, iy, ir, ir*1.08); col(cr, '#4a2414'); cr.fill()
    ell(cr, ix, iy, ir*.55, ir*.6); col(cr, '#160a06'); cr.fill()
    ell(cr, ix+ir*.38, iy-ir*.42, ir*.33, ir*.33); col(cr, '#ffffff'); cr.fill(); ell(cr, ix-ir*.35, iy+ir*.45, ir*.16, ir*.16); cr.fill()
    if lid > 0:
        yl = y-ry+2*ry*lid; cr.rectangle(x-rx-2, y-ry-3, 2*rx+4, yl-(y-ry-3)); col(cr, SKIN); cr.fill(); line(cr, [(x-rx, yl), (x+rx, yl)], 2.2)
    cr.restore()
    ell(cr, x, y, rx, ry); col(cr, INK); cr.set_line_width(1.7); cr.stroke()
    cr.new_path(); cr.save(); cr.translate(x, y); cr.scale(rx, ry); cr.arc(0, 0, 1, math.pi*1.1, math.pi*1.9); cr.restore(); col(cr, INK); cr.set_line_width(2.5); cr.stroke() if lid <= 0 else cr.new_path()


def mouth_shape(cr, kind, x, y, t):
    dark, tongue = '#6a1620', '#ff7480'
    def inside():
        col(cr, dark); cr.fill_preserve(); col(cr, INK); cr.set_line_width(1.8); cr.stroke()
    if kind == 'cuoi': line(cr, [(x-6, y-1.5), (x, y+4.2), (x+6, y-1.5)], 2.2, curve=True)
    elif kind == 'mim': line(cr, [(x-4.5, y), (x, y+2.2), (x+4.5, y)], 2.1, curve=True)
    elif kind == 'nhech': line(cr, [(x-5, y+1.5), (x+2, y+3), (x+7, y-2.5)], 2.2, curve=True)
    elif kind in ('cuoito', 'noi3'):
        w, d = (9.5, 11) if kind == 'cuoito' else (6.4, 7.4)
        path(cr, (x-w, y-3), (x-w*.3, y-1.5, x+w*.3, y-1.5, x+w, y-3), (x+w*.8, y+d, x-w*.8, y+d, x-w, y-3)); inside()
        cr.save(); path(cr, (x-w, y-3), (x-w*.3, y-1.5, x+w*.3, y-1.5, x+w, y-3), (x+w*.8, y+d, x-w*.8, y+d, x-w, y-3)); cr.clip()
        ell(cr, x, y+d*.72, w*.55, d*.32); col(cr, tongue); cr.fill(); cr.rectangle(x-w, y-4, 2*w, 3.4); col(cr, '#ffffff'); cr.fill(); cr.restore()
    elif kind == 'noi2': ell(cr, x, y+1, 4.6, 3.6); inside(); ell(cr, x, y+3, 2.4, 1.3); col(cr, tongue); cr.fill()
    elif kind == 'noi1': ell(cr, x, y, 4.4, 1.9); inside()
    elif kind == 'o': ell(cr, x, y+2.5, 5.0, 7.0); inside(); ell(cr, x, y+6, 3.0, 2.2); col(cr, tongue); cr.fill()
    elif kind == 'meo':
        line(cr, [(x-7, y+2), (x-3.5, y-.5), (x, y+2.4), (x+3.5, y-.5), (x+7, y+2)], 2.1)
    elif kind == 'xuong': line(cr, [(x-5.5, y+3), (x, y-2), (x+5.5, y+3)], 2.2, curve=True)
    elif kind == 'lech': line(cr, [(x-4, y+1), (x+6, y-1)], 2.2)
    elif kind == 'rang':
        path(cr, (x-8, y-2.5), (x+8, y-2.5), (x+7, y+4.5), (x-7, y+4.5)); col(cr, '#ffffff'); cr.fill_preserve(); col(cr, INK); cr.set_line_width(1.8); cr.stroke()
        line(cr, [(x-7.4, y+1), (x+7.4, y+1)], 1.1); [line(cr, [(x+d, y-2.5), (x+d, y+4.5)], 1.0) for d in (-3.4, 0, 3.4)]
    elif kind == 'khoc':
        w = 7+math.sin(t*19)*.8; path(cr, (x-w, y+5), (x-w*.6, y-4, x+w*.6, y-4, x+w, y+5), (x+w*.3, y+2.5, x-w*.3, y+2.5, x-w, y+5)); inside()


def tear(cr, x, y, r):
    cr.save(); cr.translate(x, y); cr.rotate(-GRAV); x = y = 0
    path(cr, (x, y-r*1.6), (x+r*.6, y-r*.6, x+r, y, x+r, y+r*.3), (x+r, y+r*1.6, x-r, y+r*1.6, x-r, y+r*.3), (x-r, y, x-r*.6, y-r*.6, x, y-r*1.6))
    col(cr, '#9fe0ff'); cr.fill_preserve(); col(cr, INK); cr.set_line_width(1.1); cr.stroke(); cr.restore()


def head(cr, c, t, expr, mouth, turn, look, phase):
    if isinstance(expr, str): expr = (expr, expr, 1.0)
    A, B, k = EXPR[expr[0]], EXPR[expr[1]], expr[2]; expr = expr[1] if k >= .5 else expr[0]
    lid = (B if k >= .5 else A)[0]
    if A[0] >= 0 and B[0] >= 0: lid = A[0]+(B[0]-A[0])*k
    brow, up, blush = (A[i]+(B[i]-A[i])*k for i in (1, 2, 4)); rest = (B if k >= .5 else A)[3]
    hair_back(cr, c, turn)
    for sg in (-1, 1):                                                 # tai: phía quay tới thì khuất dần
        far = max(0.0, sg*turn); ex = sg*(27-far*5)-turn*2
        ell(cr, ex, 4, 5.2*(1-far*.7), 6.4*(1-far*.25)); paint(cr, SKIN, 1.8, .1, .2); ell(cr, ex, 4.4, 2.0*(1-far*.7), 3.0*(1-far*.25)); col(cr, SKIN_SH); cr.fill()
    head_path(cr)
    g = cairo.RadialGradient(-10, -12, 3, -2, 0, 40)
    for at, k in ((0, '#fffaf2'), (.55, SKIN), (1.0, SKIN_SH)): g.add_color_stop_rgb(at, *rgb(k))
    cr.set_source(g); cr.fill()
    cr.save(); head_path(cr); cr.clip()                                # bóng mái tóc hắt xuống trán
    ell(cr, 0, -23, 34, 13); col(cr, '#b0604a', .22); cr.fill(); cr.restore()
    head_path(cr); col(cr, INK); cr.set_line_width(2.5); cr.stroke()
    fx = turn*9.5
    for sg in (-1, 1):
        ell(cr, fx+sg*17, 11.5, 5.2, 3.2); col(cr, '#ff6f6a', blush*.6); cr.fill()
    blink = (t*.85+phase*3.7) % 3.3 < .11
    for sg in (-1, 1):
        far = max(0.0, sg*turn); x = fx+sg*10.2*(1-far*.18); big = expr == 'soc'
        cr.save(); cr.translate(x, 0); cr.scale(1-far*.22, 1); eye(cr, 0, 0, lid, look, blink, big); cr.restore()
        by = -10.6-up-(3.4 if expr == 'nghi' and sg > 0 else 0)
        line(cr, [(x-sg*5.6, by+brow*.55), (x, by-1.6), (x+sg*5.8, by-brow*.55)], 3.2, c['hair'], curve=True)
    line(cr, [(fx-1.4+turn*2, 7.6), (fx+turn*3.4, 9.6), (fx+1.6+turn*1.6, 9.8)], 1.6, '#c9806a', curve=True)
    mouth_shape(cr, mouth or rest, fx*.9, 16, t)
    if c.get('ria'):                                                   # bộ ria của bố
        path(cr, (fx-9, 12.6), (fx-5, 8.6, fx-1, 9, fx, 11.4), (fx+1, 9, fx+5, 8.6, fx+9, 12.6), (fx+4, 13.6, fx+1, 12.6, fx, 12.4), (fx-1, 12.6, fx-4, 13.6, fx-9, 12.6)); paint(cr, c['hair'], 1.2)
    cr.save(); cr.translate(turn*3.4, 0); hair_front(cr, c, turn); cr.restore()
    if c['style'] == 'part':                                           # kính
        for sg in (-1, 1):
            x = fx+sg*10.6; path(cr, (x-8.4, -7), (x+8.4, -7), (x+7.6, 7.4), (x-7.6, 7.4)); col(cr, '#bfe8ff', .22); cr.fill_preserve(); col(cr, '#20222c'); cr.set_line_width(2.2); cr.stroke()
            line(cr, [(x-5, -4), (x-2, -5)], 1.6, '#ffffff')
        line(cr, [(fx-2.4, -3), (fx+2.4, -3)], 2.0)
    if expr in ('so', 'soc'):
        dy = (t*9) % 6; tear(cr, 30, -8+dy, 3.4)
    if expr == 'khoc':
        for sg in (-1, 1):
            for k in range(2):
                u = (t*1.6+k*.5+(sg > 0)*.25) % 1; tear(cr, fx+sg*(14+u*9)+math.sin(GRAV)*u*24, 7+math.cos(GRAV)*u*24, 2.8*(1-u*.4))
    if expr == 'cuoikhoc':                                             # hai dòng nước mắt từ đuôi mắt, giọt nhỏ văng ra
        for sg in (-1, 1):
            x0 = fx+sg*16
            line(cr, [(x0, 3), (x0+sg*7, 6), (x0+sg*9, 15)], 4.6, INK, curve=True); line(cr, [(x0, 3), (x0+sg*7, 6), (x0+sg*9, 15)], 2.8, '#9fe0ff', curve=True)
            for k in range(2):
                u = (t*2.3+k*.5) % 1; tear(cr, x0+sg*(8+u*17), 4-math.sin(u*math.pi)*10+u*u*14, 2.5*(1-u*.4))


# ---------------------------------------------------------------- dáng
def quat(t):
    """nhịp quật dép: 0 = đang giơ cao, 1 = vừa quật xuống"""
    u = (t*1.9) % 1
    return (u/.14) if u < .14 else max(0.0, 1-(u-.14)/.6)


def pose_points(pose, t, ph):
    """(tay trái, tay phải, kiểu tay trái, phải, chân trái, chân phải, nghiêng thân, nhún)"""
    b = math.sin(t*2.6+ph*6)
    L, R, kl, kr = (-15, -23), (15, -23), 'fist', 'fist'
    fl, fr, lean, bob = (-7, -2.5), (7, -2.5), 0.0, b*.5
    if pose == 'dung':                                         # đứng dồn một chân: chân kia lỏng, một tay chống hông
        L, R = (-18, -23+b*.6), (11.5, -26-b*.3); fl, fr = (-10, -2.5), (6, -2.5); lean = .035; bob = b*.6
    elif pose == 'gap':                                        # đưa đũa gắp sang bên phải (người lật thì sang trái)
        R, kr = (25, -50+math.sin(t*3)*1.2), 'fist'; L, kl = (-11, -27), 'fist'; lean = .08
    elif pose == 'chi': R, kr = (31, -46+math.sin(t*7)*1.2), 'point'; L, kl = (-11, -26), 'fist'; lean = .07
    elif pose == 'khoanh': L, R, kl, kr = (8, -33), (-8, -31), 'fist', 'fist'; lean = -.06
    elif pose == 'chongnanh': L, R, kl, kr = (-10.5, -25), (10.5, -25), 'fist', 'fist'
    elif pose == 'cam': R, kr = (9, -43+math.sin(t*2)*.6), 'fist'; L, kl = (4, -31), 'fist'; lean = -.03          # chống cằm
    elif pose == 'hoang': L, R, kl, kr = (-24, -52+math.sin(t*17)*1.2), (24, -52-math.sin(t*17)*1.2), 'open', 'open'; lean = -.08
    elif pose == 'mung':
        u = abs(math.sin(t*7)); L, R, kl, kr = (-22, -55-u*5), (22, -55-u*5), 'open', 'open'; bob = -u*5; fl, fr = (-10, -2.5-u*3), (10, -2.5-u*3)
    elif pose == 'vay': R, kr = (23+math.sin(t*9)*3, -54), 'open'; lean = .03
    elif pose == 'om': L, R = (2, -28), (-4, -30)
    elif pose == 'ngoi':                                       # ngồi: hạ người, gối gập
        bob = 10+b*.3; fl, fr = (-10, -2.5), (11, -2.5); L, R = (-9, -20), (9, -20)
    elif pose in ('di', 'chay'):                               # chân đá so le, tay vung ngược chân
        run = pose == 'chay'; v = t*(11 if run else 7)+ph*6; a = 12 if run else 8
        fl = (-3+a*math.sin(v), -2.5-max(0.0, math.cos(v))*(9 if run else 5)); fr = (3+a*math.sin(v+math.pi), -2.5-max(0.0, math.cos(v+math.pi))*(9 if run else 5))
        sw = math.sin(v+math.pi); up = 10 if run else 0
        L, R = (-14+sw*(15 if run else 9), -24-up-abs(sw)*(8 if run else 3)), (14-sw*(15 if run else 9), -24-up-abs(sw)*(8 if run else 3))
        lean = .2 if run else .07; bob = -abs(math.cos(v))*(4 if run else 2.2)
    elif pose == 'ngon': R, kr = (21, -50+math.sin(t*8)*1.5), 'point'; L, kl = (-12, -26), 'fist'; lean = -.04
    elif pose == 'om_bung': L, R = (1, -27+math.sin(t*19)), (8, -31-math.sin(t*19)); lean = -.13; bob = abs(math.sin(t*9.5))*2.0-1
    elif pose == 'chi_len': R, kr = (31, -62+math.sin(t*14)*1.5), 'point'; L = (0, -28); lean = -.12; bob = abs(math.sin(t*9))*1.6-.8
    elif pose == 'vay_xuong': L, R, kl, kr = (-27, -50+math.sin(t*13)*7), (31, -54), 'open', 'fist'; lean = .03
    elif pose == 'nhay': L, R, kl, kr = (-15, -67), (30, -60), 'open', 'fist'; fl, fr = (-10, -13), (10, -11); bob = -13
    elif pose == 'lau': L = (-9+math.sin(t*13)*1.5, -60); R, kr = (26, -44), 'fist'; lean = -.07
    elif pose == 'tuot': L, R, kl, kr = (-22+math.sin(t*17)*5, -52+math.cos(t*13)*8), (28, -49), 'open', 'fist'; fl, fr = (-9+math.sin(t*15)*7, -5), (9+math.cos(t*15)*7, -5)
    elif pose == 'bam': L, R, kl, kr = (27, -34+math.sin(t*19)*.5), (28, -49), 'fist', 'fist'; fl, fr = (-15+math.sin(t*8)*5, -1), (14+math.sin(t*8+2)*5, -8); bob = 0.0     # hai tay bám một cột
    elif pose == 'dep':                                        # giơ cao, lấy đà chậm rồi quật nhanh
        q = quat(t); R, kr = (25+q*13, -68+q*24), 'fist'; L, kl = (-11, -26), 'fist'; lean = .03+q*.12; bob = -(1-q)*2.5
    elif pose == 'quay': L, R, kl, kr = (13, -35), (26, -45+math.sin(t*4)*.7), 'fist', 'fist'; lean = -.04       # giơ điện thoại quay
    elif pose == 'giau': L, R, kl, kr = (-3, -22), (3, -22), 'fist', 'fist'; lean = -.05          # giấu tay sau lưng
    return L, R, kl, kr, fl, fr, lean, bob


def tron(a, b, k, t, ph):
    """trộn hai dáng (k có thể quá 1 để trả đà) -> (số liệu dáng, độ dài tay)"""
    A, B = pose_points(a, t, ph), pose_points(b, t, ph)
    m = lambda x, y: x+(y-x)*k
    pt = lambda i: (m(A[i][0], B[i][0]), m(A[i][1], B[i][1]))
    da, db = DAI_TAY.get(a, (ARM, ARM)), DAI_TAY.get(b, (ARM, ARM)); j = min(1.0, max(0.0, k))
    L, R = pt(0), pt(1)
    return ((L, R, B[2] if k > .5 else A[2], B[3] if k > .5 else A[3], pt(4), pt(5), m(A[6], B[6]), m(A[7], B[7])),
            (da[0]+(db[0]-da[0])*j, da[1]+(db[1]-da[1])*j))


def troi_dang(kieu, v, L, R, kl, kr, giu_trai, giu_phai):
    """người rời đất: chân đạp, tay quạt theo kiểu trôi ('bay' lơ lửng, 'vot' vọt lên, 'xoay', 'roi'); tay đang cầm đồ thì giữ"""
    s, c = math.sin(v), math.cos(v)
    if kieu == 'bay':
        fl, fr = (-8+6*s, -8-7*max(0.0, c)), (8-6*s, -8-7*max(0.0, -c))
        A, B = (-25+3*c, -37+11*s), (25-3*c, -37-11*s)
    elif kieu == 'xoay':
        fl, fr = (-15+2*s, -7-3*c), (15-2*s, -7+3*c)
        A, B = (-30, -47+4*s), (30, -47-4*s)
    else:                                                        # vọt lên hoặc rơi: quơ tay trên đầu
        v2 = v*1.7
        fl, fr = (-8+5*math.sin(v2), -6-8*max(0.0, math.cos(v2))), (8-5*math.sin(v2), -6-8*max(0.0, -math.cos(v2)))
        A, B = (-22+7*math.sin(v2), -55+9*math.cos(v2)), (22-7*math.sin(v2+1.3), -55-9*math.cos(v2+1.3))
    if not giu_trai: L, kl = A, 'open'
    if not giu_phai: R, kr = B, 'open'
    return L, R, kl, kr, fl, fr


def draw(cr, who, t, pose='dung', expr='vui', mouth=None, turn=0.0, look=None, phase=0.0, sau=None, truoc=None, grav=0.0, co=0.0, nod=0.0, tam=(0.0, 0.0), song=False, troi=None):
    """sau/truoc(cr, tay_trai, tay_phai): vẽ đạo cụ sau/trước bàn tay"""
    global GRAV
    GRAV = grav
    c = CAST[who]
    if isinstance(pose, str): pose = (pose, pose, 1.0)
    (L, R, kl, kr, fl, fr, lean, bob), (a1, a2) = tron(pose[0], pose[1], pose[2], t, phase)
    pose = pose[1]
    if song and pose not in ('bam', 'di', 'chay', 'gap'):                  # tay không bao giờ chết cứng
        k = 1.0 if pose in ('dung', 'chongnanh', 'vay', 'mung', 'ngon', 'chi', 'chi_len', 'hoang') else .8
        L = (L[0]+k*3.6*math.sin(t*4.6+phase*6), L[1]+k*4.2*math.sin(t*3.1+phase*9))
        R = (R[0]+k*3.6*math.sin(t*4.1+phase*3+2), R[1]+k*4.2*math.sin(t*3.7+phase*5+1))
        lean += .035*math.sin(t*2.3+phase*7)
    if troi and pose != 'bam':
        tha = pose in ('dung', 'mung', 'hoang', 'vay', 'chongnanh', 'chay', 'vay_xuong', 'nhay')     # dáng không mang ý riêng ở tay thì quạt cả hai tay
        L, R, kl, kr, fl, fr = troi_dang(troi, t*7.5+phase*6, L, R, kl, kr, not tha, bool(truoc) or not tha)
        if tha: a1 = a2 = 13.0
    look = look if look is not None else (turn, math.sin(t*.7+phase*5)*.2)
    di = pose in ('di', 'chay'); huong = (1 if turn >= 0 else -1) if (di or abs(turn) > .3) else 0
    if di: lean *= huong
    cr.save(); cr.scale(1.0, c['tall']); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    if co: cr.translate(*tam); cr.scale(1-co*.65, 1+co); cr.translate(-tam[0], -tam[1])      # co giãn giữ nguyên thể tích
    hip = 5.5-2.0*abs(turn)
    gap_l, gap_r = (-1, -1) if di and huong > 0 else (1, 1) if di else (1, -1)
    leg(cr, (-hip, -26+bob), fl, gap_l, c['pants'], c['shoe'], huong); leg(cr, (hip, -26+bob), fr, gap_r, c['pants'], c['shoe'], huong)
    cr.translate(0, bob-4)
    cr.translate(0, -22); cr.rotate(lean); cr.translate(0, 22)
    hl = knee((-9.5, -40), L, a1, a1, 1)[1]; hr = knee((9.5, -40), R, a2, a2, -1)[1]
    sx = 9.5*(1-.3*abs(turn)); shl, shr = (-sx+turn*2.5, -39.5), (sx+turn*2.5, -39.5)
    far_l = turn < -.3                                          # quay sang trái thì tay trái ở phía xa
    far_r = turn > .3
    nguoc_tay = abs(grav) > 2.0                                 # treo ngược: tay nằm sau đầu để không gạch ngang mặt
    if nguoc_tay: far_l = far_r = False; arm(cr, shl, L, 1, c['shirt'], kl, a1); arm(cr, shr, R, -1, c['shirt'], kr, a2)
    if far_l: arm(cr, shl, L, 1, c['shirt'], kl, a1)
    if far_r and not sau: arm(cr, shr, R, -1, c['shirt'], kr, a2)
    cr.save(); cr.translate(turn*1.6, 0); cr.scale(1-.16*abs(turn), 1); torso(cr, who, c, turn); cr.restore()
    cr.save(); cr.translate(turn*2.2, -44); cr.rotate((-.85 if abs(grav) > 2.0 else 0.0)+math.sin(t*1.9+phase*4)*.035+turn*.05+nod+{'buon': .09, 'ranh': -.09, 'nghi': .12, 'so': -.04}.get(expr if isinstance(expr, str) else expr[1], 0.0))
    nguoc = abs(grav) > 2.0
    nho = .8 if nguoc else .92
    cr.scale(c['w']*nho, nho/c['tall']); cr.translate(0, -23.5)
    head(cr, c, t, expr, mouth, turn, look, phase)
    if nguoc:
        cr.save(); head_path(cr); cr.clip(); ell(cr, 0, -14, 30, 18); col(cr, '#ff4a4a', .17); cr.fill(); cr.restore()
    cr.restore()
    if sau: sau(cr, hl, hr)
    if not far_l and not nguoc_tay: arm(cr, shl, L, 1, c['shirt'], kl, a1)
    if not (far_r and not sau) and not nguoc_tay: arm(cr, shr, R, -1, c['shirt'], kr, a2)
    if nguoc_tay: hand(cr, hl, -.3, kl); hand(cr, hr, -.3, kr)
    if truoc: truoc(cr, hl, hr)
    cr.restore()


def meo(cr, t, expr='vui', phase=0.0):
    """con mèo nhà hàng xóm: gốc giữa hai chân trước, cao ~60"""
    vang, soc = '#f2a03d', '#c9741c'
    cr.save(); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    w = math.sin(t*3+phase)*9
    line(cr, [(16, -10), (36, -14), (34+w, -38)], 9.5, INK, curve=True); line(cr, [(16, -10), (36, -14), (34+w, -38)], 6, vang, curve=True)
    ell(cr, 2, -16, 21, 17); paint(cr, vang, 2.0)
    ell(cr, 0, -12, 11, 11); paint(cr, '#fff1d6', 1.0)
    for x in (-9, 8): ell(cr, x, -2, 6.5, 4); paint(cr, '#fff1d6', 1.6)
    cr.save(); cr.translate(-2, -41); cr.rotate(math.sin(t*1.7+phase)*.08)
    for sg in (-1, 1): path(cr, (sg*7, -13), (sg*19, -24), (sg*18, -3)); paint(cr, vang, 1.8); path(cr, (sg*10.5, -13), (sg*16.5, -19), (sg*16, -8)); col(cr, '#ff9a9a'); cr.fill()
    ell(cr, 0, 0, 20, 16.5); paint(cr, vang, 2.0)
    for x in (-5, 0, 5): line(cr, [(x, -16), (x*.8, -9)], 2.4, soc)
    for sg in (-1, 1):
        x = sg*8
        if expr == 'ngu': line(cr, [(x-3.5, -1), (x, 1.5), (x+3.5, -1)], 1.8, curve=True)
        else:
            ell(cr, x, -1, 3.6, 4.6 if expr == 'soc' else 3.8); col(cr, INK); cr.fill(); ell(cr, x+1.2, -2.6, 1.2, 1.2); col(cr, '#ffffff'); cr.fill()
        for dy in (3, 6.5): line(cr, [(sg*11, dy), (sg*24, dy-1+sg*0)], .8)
    path(cr, (-2, 4), (2, 4), (0, 6.5)); col(cr, '#d9655f'); cr.fill()
    line(cr, [(-4.5, 9.5), (0, 7), (4.5, 9.5)], 1.4, curve=True)
    cr.restore(); cr.restore()
