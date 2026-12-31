"""Lớp học Việt Nam: blender -b -P nen_lop.py -- <thư mục ra> <bo/lop.json> [góc,...]
Mốc dàn cảnh: tường bảng y=4.5, tường trái x=-6.6, trần z=5.8, bàn học cao 1.0, nhân vật đứng quanh y=0.
File json có khoá "goc" thì chỉ lấy phần đó làm danh sách góc máy."""
import sys, math, json, pathlib, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import do_nen as D
import bpy
from mathutils import Vector

box, lathe, ball, tube, leaf, mesh, rnd = D.box, D.lathe, D.ball, D.tube, D.leaf, D.mesh, D.rnd
Y, XL, XR, ZT = 4.5, -6.6, 8.2, 5.8
WHITE, DARK, GOLD, WOOD, WOOD2 = '#fffaf0', '#2b2f3c', '#f2b530', '#d18434', '#8c4f1f'
FONT = bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')
CHALK = bpy.data.fonts.load('C:/Windows/Fonts/calibrii.ttf')


def shine(col): return dict(col=col, rough=.18, coat=.4)


def text(s, x, y, z, size, col, emit=.3, font=None, extrude=.008):
    cu = bpy.data.curves.new('f', 'FONT'); cu.body = s; cu.font = font or FONT; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = extrude
    cu.materials.append(D.mat(col, emit=emit, rough=.8))
    o = bpy.data.objects.new('f', cu); D.SC.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (math.pi/2, 0, 0); return o


def shell():
    for j in range(-28, 14):                                   # gạch hoa lát nền
        for i in range(-12, 15):
            x, y = i*.62, j*.62
            if x < XL-.1 or x > XR or y > Y-.6: continue
            box(x, x+.61, y, y+.61, -.12, 0, '#e8b476' if (i+j) % 2 else '#d69a5c', r=.01, rough=.22, noise=.14, scale=5.0)
    box(XL, XR, Y-.6, Y, -.12, 0, '#c98d52', r=0, rough=.3)
    # tường bảng, chừa cửa sổ bên trái
    for x0, x1, z0, z1 in ((XL, -6.2, 0, ZT), (-4.15, XR, 0, ZT), (-6.2, -4.15, 0, 1.35), (-6.2, -4.15, 4.15, ZT)):
        box(x0, x1, Y, Y+.3, z0, z1, '#ffd878', r=0, rough=.85, noise=.05, scale=1.2)
    for x0, x1, z0, z1 in ((XL, -6.2, 0, 1.2), (-4.15, XR, 0, 1.2), (-6.2, -4.15, 0, 1.2)):          # chân tường sơn xanh
        box(x0, x1, Y-.03, Y, z0, z1, '#3f9fb0', r=0, rough=.55, noise=.08, scale=2.5)
        box(x0, x1, Y-.07, Y, z1, z1+.08, WHITE, r=.02)
    # tường trái, hai cửa sổ
    for y0, y1, z0, z1 in ((-12, -1.6, 0, ZT), (.3, 1.0, 0, ZT), (3.7, Y, 0, ZT), (-1.6, .3, 0, 1.35), (-1.6, .3, 4.15, ZT), (1.0, 3.7, 0, 1.35), (1.0, 3.7, 4.15, ZT)):
        box(XL-.3, XL, y0, y1, z0, z1, '#ffcf66', r=0, rough=.85)
    box(XL, XL+.03, -12, Y, 0, 1.2, '#3f9fb0', r=0, rough=.55); box(XL, XL+.07, -12, Y, 1.2, 1.28, WHITE, r=.02)
    for y0, y1 in ((-1.6, .3), (1.0, 3.7)):
        for z in (1.35, 2.98, 3.3, 4.15): box(XL-.1, XL+.09, y0-.06, y1+.06, z-.055, z+.055, '#1f8a72', r=.025)
        for k in range(4):
            y = y0+(y1-y0)*k/3; box(XL-.08, XL+.08, y-.05, y+.05, 1.35, 4.15, '#1f8a72', r=.025)
        for k in range(1, 8):
            y = y0+(y1-y0)*k/8; tube([(XL-.12, y, 1.4), (XL-.12, y, 2.95)], .016, DARK, smooth=False)
        box(XL, XL+.2, y0-.1, y1+.1, 1.24, 1.34, WHITE, r=.03)
    # cửa sổ trên tường bảng: khung xanh, cánh mở, song sắt
    for z in (1.35, 2.98, 4.15): box(-6.26, -4.09, Y-.12, Y+.1, z-.065, z+.065, '#1f8a72', r=.025)
    for x in (-6.2, -5.18, -4.15): box(x-.06, x+.06, Y-.1, Y+.1, 1.35, 4.15, '#1f8a72', r=.025)
    for k in range(1, 8): tube([(-6.2+2.05*k/8, Y+.14, 1.4), (-6.2+2.05*k/8, Y+.14, 2.95)], .013, DARK, smooth=False)
    box(-6.35, -4.0, Y-.22, Y, 1.22, 1.31, WHITE, r=.03)
    for x, c in ((-5.8, '#e2673c'), (-4.55, '#2f7fd0')): pot(x, Y-.13, 1.31, .13, c, '#ff6fa5')
    # trần, dầm, gờ
    box(XL, XR, -12, Y, ZT, ZT+.2, '#f4efe2', r=0, rough=.85)
    for y in (-3.6, -.6, 2.4): box(XL, XR, y-.13, y+.13, ZT-.2, ZT, '#e9d9b4', r=.03)
    box(XL, XR, Y-.14, Y, ZT-.24, ZT, WHITE, r=.04); box(XL, XL+.14, -12, Y, ZT-.24, ZT, WHITE, r=.04)


_clumps = {}


def clump(col):
    """một chùm lá (dựng một lần, sau đó nhân bản dùng chung lưới)"""
    if col not in _clumps:
        v, f = [], []
        for k in range(150):
            p = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()*rnd.uniform(.32, .5)
            a = p.orthogonal().normalized(); b = p.normalized().cross(a)
            g = rnd.uniform(0, math.tau); a, b = a*math.cos(g)+b*math.sin(g), b*math.cos(g)-a*math.sin(g)
            tip = p+p.normalized()*.04
            n = len(v); v += [p-a*.12, p+b*.065, tip+a*.12, p-b*.065]; f.append((n, n+1, n+2, n+3))
        o = mesh(v, f, col, smooth=False, rough=.45, emit=.18); _clumps[col] = o.data; bpy.data.objects.remove(o)
    return _clumps[col]


def crown(x, y, z, s, n, cols):
    for k in range(n):
        c = cols[k % len(cols)]
        px, py, pz = x+rnd.uniform(-.8, .8)*s, y+rnd.uniform(-.5, .5)*s, z+rnd.uniform(-.2, .7)*s
        ball(px, py, pz, .55*s, .55*s, .45*s, c, rough=.8, emit=.15)
        o = bpy.data.objects.new('la', clump(c)); D.SC.collection.objects.link(o); o.location = (px, py, pz); o.scale = (s,)*3
        o.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))


def outside():
    box(-30, 6, Y+.35, 40, -1.0, -.6, '#d9a870', r=0, emit=.2); box(-30, XL-.35, -12, Y+.3, -1.0, -.6, '#d9a870', r=0, emit=.2)
    for x0, y0, w in ((-15.5, 17, 7.0), (-8.4, 19, 8.0)):       # dãy lớp bên kia sân
        box(x0, x0+w, y0, y0+2, -1, 4.6, '#ffcf4f', emit=.35)
        box(x0-.2, x0+w+.2, y0-.5, y0+2.2, 4.6, 5.2, '#d9482f', r=.2, emit=.25)
        box(x0, x0+w, y0-.4, y0, 2.0, 2.2, WHITE, emit=.3)
        for k in range(int(w/1.2)):
            for z in (.4, 2.7): box(x0+.25+k*1.2, x0+.95+k*1.2, y0-.08, y0, z, z+1.2, '#2f8a72', emit=.3)
    for x, y, h, c in ((-7.6, 9.5, 1.9, None), (-5.4, 12.5, 1.6, 'phuong'), (-11.5, 8.0, 2.0, 'phuong'), (-9.5, 2.0, 1.6, None), (-9.0, -1.5, 1.8, None)):
        tube([(x, y, -1), (x+.1, y, h)], .14, '#8a5628', emit=.15)
        crown(x, y, h, 1.25, 18, ('#3fae2e', '#e8381f', '#64c832', '#ff5a22') if c else ('#3fae2e', '#64c832', '#269440'))


def pot(x, y, z, r, col, flower=None):
    lathe(x, y, z, [(0, 0), (r*.7, 0), (r, r*1.5), (r*1.15, r*1.55), (r*1.15, r*1.8), (r*.9, r*1.8), (r*.85, r*1.6)], **shine(col))
    for k in range(14):
        g = k*2.4; leaf((x, y, z+r*1.7), (math.cos(g), math.sin(g)*.5, rnd.uniform(.5, 1.4)), r*rnd.uniform(1.5, 2.3), r*.8, rnd.choice(('#3faa35', '#62c531', '#2c8f3c')), droop=.35)
    if flower:
        for k in range(6): ball(x+rnd.uniform(-r, r), y-.08, z+r*rnd.uniform(2.3, 3.4), r*.45, r*.3, r*.45, flower, rough=.5)


def board():
    x0, x1, z0, z1 = -3.45, 3.45, 1.3, 3.92
    box(x0-.14, x1+.14, Y-.1, Y, z0-.14, z1+.14, '#a8662a', r=.05, noise=.18, stretch=(.6, 4, 6))
    box(x0, x1, Y-.13, Y-.06, z0, z1, '#14503f', r=.008, rough=.6, noise=.16, scale=1.3)
    box(x0-.1, x1+.1, Y-.32, Y-.08, z0-.16, z0-.08, '#a8662a', r=.02)
    for k, c in enumerate((WHITE, '#ffe06a', '#ff8ab0', WHITE)): tube([(-2.6+k*.3, Y-.22, z0-.05), (-2.42+k*.3, Y-.24, z0-.05)], .025, c, smooth=False)
    box(1.8, 2.3, Y-.3, Y-.14, z0-.08, z0+.07, '#3a67c0', r=.04)
    yt = Y-.14
    ch = lambda s, x, z, size, col=WHITE: text(s, x, yt, z, size, col, emit=.45, font=CHALK, extrude=.001)
    ch('Thứ Hai, ngày 5 tháng 9', 0, 3.7, .22)
    ch('TOÁN', 0, 3.34, .36, '#ffe06a'); tube([(-.6, yt, 3.13), (.6, yt, 3.11)], .012, '#ffe06a', smooth=False, emit=.4)
    ch('Sĩ số: 32\nVắng: 0', -2.55, 3.45, .19)
    ch('12 × 8 = 96\n45 + 27 = 72', -2.4, 2.65, .21)
    ch('Bài tập về nhà:\ntrang 24, 25', 2.35, 2.7, .19, '#ffd0e0')
    pts = [(1.9, yt, 3.2), (3.0, yt, 3.2), (2.2, yt, 3.75), (1.9, yt, 3.2)]
    tube(pts, .012, WHITE, smooth=False, emit=.4)
    for s, x, z in (('A', 2.2, 3.82), ('B', 1.8, 3.14), ('C', 3.1, 3.14)): ch(s, x, z, .14)
    # khẩu hiệu
    box(-3.1, 3.1, Y-.09, Y, 4.28, 4.86, '#d8262c', r=.05, rough=.4)
    box(-3.02, 3.02, Y-.1, Y-.08, 4.34, 4.8, '#e8343a', r=.02, rough=.4)
    for x in (-3.0, 3.0): ball(x, Y-.11, 4.57, .08, .05, .08, GOLD, metal=.8)
    text('TIÊN HỌC LỄ - HẬU HỌC VĂN', 0, Y-.12, 4.56, .3, '#ffe25a', emit=.6)
    # loa và đồng hồ
    lathe(-3.55, Y-.02, 4.6, [(0, 0), (.34, 0), (.34, .09), (.29, .11), (0, .11)], '#2f7fd0', rough=.3).rotation_euler = (math.pi/2, 0, 0)
    lathe(-3.55, Y-.13, 4.6, [(.27, 0), (0, .012)], WHITE).rotation_euler = (math.pi/2, 0, 0)
    for dx, dz in ((0, .19), (.14, 0)): tube([(-3.55, Y-.15, 4.6), (-3.55+dx, Y-.15, 4.6+dz)], .018, DARK, smooth=False)


def world_map():
    x0, x1, z0, z1 = 3.95, 6.45, 2.0, 3.85
    box(x0-.08, x1+.08, Y-.07, Y, z0-.08, z1+.08, '#a8662a', r=.03)
    box(x0, x1, Y-.09, Y-.06, z0, z1, '#7fd0ee', r=0, rough=.5)
    for cx, cz, w, h, c in ((4.45, 3.3, .6, .42, '#f2b530'), (4.72, 2.75, .3, .6, '#8cc63a'), (5.3, 3.35, .34, .24, '#e8704c'), (5.4, 2.85, .46, .66, '#f0a040'),
                            (5.9, 3.32, .8, .46, '#8cc63a'), (6.1, 2.5, .42, .26, '#c77ad0'), (5.95, 2.95, .2, .3, '#8cc63a')):
        for k in range(6):
            ball(cx+rnd.uniform(-w, w)*.3, Y-.09, cz+rnd.uniform(-h, h)*.3, w*rnd.uniform(.4, .65), .025, h*rnd.uniform(.4, .65), c, rough=.6)
    text('BẢN ĐỒ THẾ GIỚI', (x0+x1)/2, Y-.11, z1-.14, .15, DARK, emit=.1)
    box(4.0, 6.4, Y-.06, Y, 4.25, 4.85, '#1f8a4c', r=.05)
    text('THI ĐUA DẠY TỐT\nHỌC TỐT', 5.2, Y-.08, 4.56, .2, WHITE, emit=.5)


def noticeboard():
    """bảng tin lớp và tủ sách góc phải"""
    box(6.7, 8.0, Y-.06, Y, 2.2, 3.8, '#c9884a', r=.04)
    for i in range(3):
        for j in range(3):
            x, z = 6.82+i*.38, 2.34+j*.4
            box(x, x+.3, Y-.075, Y-.06, z, z+.32, rnd.choice((WHITE, '#ffe06a', '#ff8ab0', '#8fe0c0', '#9fd0ff')), r=0)
    box(6.7, 8.1, Y-.6, Y, 0, 1.75, '#b8682a', r=.05)
    for z in (.2, .95):
        box(6.8, 8.0, Y-.62, Y-.55, z, z+.65, '#5a3418', r=0)
        x = 6.84
        while x < 7.92:
            w = rnd.uniform(.07, .13); box(x, x+w, Y-.66, Y-.6, z, z+rnd.uniform(.4, .6), rnd.choice(('#e8453c', '#2f8fd0', '#ffc21f', '#2fae8a', '#8a5ad0', WHITE)), r=.01); x += w+.008
    lathe(7.1, Y-.35, 1.75, [(0, 0), (.14, 0), (.05, .08), (.04, .18), (0, .2)], GOLD, metal=.8, rough=.3)
    ball(7.1, Y-.35, 2.14, .42, .42, .42, '#3f9fe0', rough=.25, noise=.6, scale=5.0)
    pot(7.7, Y-.35, 1.75, .14, '#f07a45')


def fan(x, y):
    tube([(x, y, ZT), (x, y, 5.12)], .035, '#c9ced6', smooth=False, metal=.8, rough=.3)
    lathe(x, y, 4.95, [(0, 0), (.14, .02), (.24, .08), (.2, .18), (.06, .22), (0, .22)], **shine('#f6f2e8'))
    for k in range(3):
        a = k*math.tau/3+.4
        o = box(.22, 1.15, -.15, .15, -.012, .012, '#2fa9c4', r=.012, rough=.25, metal=.3); o.location = (x+math.cos(a)*.68, y+math.sin(a)*.68, 5.03); o.rotation_euler = (math.radians(9), 0, a)
    lathe(x, y, ZT-.06, [(0, 0), (.14, 0), (.1, .06), (0, .06)], '#c9ced6', metal=.7)


def tubes_light():
    for x in (-3.6, 0, 3.6):
        for y in (-1.8, 1.5):
            box(x-.8, x+.8, y-.12, y+.12, ZT-.09, ZT, '#d8dde4', r=.03, metal=.5)
            tube([(x-.75, y, ZT-.12), (x+.75, y, ZT-.12)], .045, '#fffdf0', smooth=False, emit=2.0)


def book(x, y, z, col, turn=0.0, w=.34, d=.26, h=.05):
    o = box(-w/2, w/2, -d/2, d/2, 0, h, col, r=.008, rough=.5); o.location = (x, y, z+h/2); o.rotation_euler = (0, 0, turn)


def bag(x, y, z, col, s=1.0):
    box(x-.27*s, x+.27*s, y-.15*s, y+.15*s, z, z+.55*s, col, r=.14*s, rough=.45)
    box(x-.21*s, x+.21*s, y-.21*s, y-.13*s, z+.04*s, z+.28*s, col, r=.06*s, rough=.3)
    tube([(x-.19*s, y-.22*s, z+.27*s), (x+.19*s, y-.22*s, z+.27*s)], .012*s, GOLD, smooth=False, metal=.6)
    tube([(x-.1*s, y, z+.53*s), (x, y, z+.67*s), (x+.1*s, y, z+.53*s)], .025*s, DARK)


def desk(x, y, things=True):
    """bàn đôi học sinh quay lên bảng (+y), ghế băng phía sau"""
    box(x-.95, x+.95, y-.3, y+.34, .92, 1.0, WOOD, r=.03, rough=.25, noise=.2, stretch=(.6, 6, 1))
    box(x-.9, x+.9, y-.24, y+.28, .72, .76, WOOD2, r=.012)
    box(x-.86, x+.86, y+.26, y+.3, .35, .92, '#b8702e', r=.012)
    box(x-.95, x+.95, y-.85, y-.5, .54, .61, WOOD, r=.025, rough=.3, noise=.2, stretch=(.6, 6, 1))
    for sx in (-.82, .82):
        tube([(x+sx, y-.22, 0), (x+sx, y-.22, .94)], .038, '#2f6fa8', smooth=False, metal=.6, rough=.3)
        tube([(x+sx, y+.27, 0), (x+sx, y+.27, .94)], .038, '#2f6fa8', smooth=False, metal=.6, rough=.3)
        tube([(x+sx, y-.68, 0), (x+sx, y-.68, .56)], .038, '#2f6fa8', smooth=False, metal=.6, rough=.3)
        tube([(x+sx, y-.68, .12), (x+sx, y+.27, .12)], .025, '#2f6fa8', smooth=False, metal=.6)
    if things:
        for sx in (-.45, .45):
            book(x+sx, y, 1.0, rnd.choice(('#fdfdf8', '#9fd0ff', '#ff9ab0', '#8fe0a0')), rnd.uniform(-.3, .3))
            book(x+sx+rnd.uniform(-.05, .05), y+.02, 1.05, '#fdfdf8', rnd.uniform(-.2, .2), .24, .2, .012)
            tube([(x+sx+.2, y-.18, 1.02), (x+sx+.3, y+.1, 1.02)], .014, rnd.choice(('#ffc21f', '#e8453c', '#2f8fd0')), smooth=False)
        if rnd.random() < .7: bag(x+rnd.choice((-.5, .5)), y-.68, .61, rnd.choice(('#e8453c', '#2f7fd0', '#e2557f', '#2fae8a', '#8a5ad0')), .85)


def teacher():
    box(3.6, 8.0, 2.5, Y-.6, 0, .14, '#b8702e', r=.03, noise=.18, stretch=(.6, 5, 1))
    x, y = 5.0, 3.1
    box(x-.95, x+.95, y-.42, y+.42, 1.3, 1.4, '#a8581f', r=.04, rough=.22, noise=.2, stretch=(.6, 6, 1))
    box(x-.88, x+.88, y-.38, y-.3, .14, 1.3, '#c97a2e', r=.02)
    for z in (.32, .86): box(x-.74, x+.74, y-.41, y-.38, z, z+.34, WOOD2, r=.02)
    for sx in (-.86, .8): box(x+sx, x+sx+.06, y-.36, y+.36, .14, 1.3, WOOD2, r=.01)
    for k, c in enumerate(('#e8453c', '#2f8fd0', '#2fae8a', '#ffc21f')): book(x-.5, y, 1.4+k*.07, c, rnd.uniform(-.15, .15), .46, .34, .07)
    lathe(x+.5, y-.05, 1.4, [(0, 0), (.11, 0), (.15, .12), (.09, .34), (.13, .42), (0, .4)], **shine('#2f7fd0'))
    for k in range(9):
        px, pz = x+.5+rnd.uniform(-.24, .24), 2.02+rnd.uniform(-.14, .22)
        tube([(x+.5, y-.05, 1.75), (px, y-.08, pz)], .012, '#3d7a2a', smooth=False)
        ball(px, y-.1, pz, .15, .12, .15, rnd.choice(('#ff5040', '#ffd23f', '#ff8ac0')), rough=.45)
    ball(x, y-.2, 1.51, .22, .22, .2, '#e82f28', rough=.2)
    tube([(x-.25, y-.3, 1.42), (x+.3, y-.36, 1.42)], .018, '#d8a860', smooth=False)     # thước


def trash_and_broom():
    lathe(-3.95, 4.05, 0, [(0, 0), (.2, 0), (.27, .55), (.29, .58), (.24, .58), (.22, .5)], **shine('#2fae6a'))
    for k in range(3): ball(-3.95+rnd.uniform(-.1, .1), 4.05+rnd.uniform(-.08, .08), .55, .16, .16, .14, WHITE, rough=.8)
    tube([(-3.55, 4.4, 1.5), (-3.65, 4.05, .3)], .028, '#c99a5a', smooth=False)
    for k in range(14): tube([(-3.65, 4.05, .34), (-3.66+rnd.uniform(-.2, .2), 3.98+rnd.uniform(-.1, .1), 0)], .012, '#d8a840', smooth=False)
    for x, y in ((-5.9, 3.95), (7.7, 2.2)):
        lathe(x, y, 0, [(0, 0), (.24, 0), (.34, .5), (.38, .55), (.31, .56), (0, .5)], **shine('#f07a45'))
        for k in range(16):
            g = k*2.4; leaf((x, y, .55), (math.cos(g)*.5, math.sin(g)*.4, 1+k*.05), rnd.uniform(.6, 1.0), .28, rnd.choice(('#2f9e34', '#4cbf2e', '#1f8440')), droop=.4, rough=.3)


def litter():
    for k in range(34):
        x, y = rnd.uniform(-4, 4), rnd.uniform(-3, 3.6)
        o = box(-.04, .04, -.008, .008, 0, .012, rnd.choice((WHITE, '#ffe06a', '#ff8ab0')), r=.004); o.location = (x, y, .007); o.rotation_euler = (0, 0, rnd.uniform(0, 3))
    for x, y in ((1.4, -1.7), (-1.0, 2.0), (3.0, 1.6)):                  # máy bay giấy
        mesh([(x, y, .02), (x+.34, y+.1, .02), (x+.02, y+.12, .1)], [(0, 1, 2)], WHITE); mesh([(x, y, .02), (x+.34, y+.1, .02), (x+.06, y-.08, .09)], [(0, 2, 1)], '#eef2f8')


def foreground():
    desk(-2.55, -3.25, False)
    bag(-2.2, -3.25, 1.0, '#e8453c', .9)
    for k, c in enumerate(('#2f8fd0', '#ffc21f')): book(-2.85, -3.2, 1.0+k*.05, c, .2+k*.15)
    desk(4.0, -3.15, False)
    book(3.55, -3.1, 1.0, '#8fe0a0', -.3); bag(4.0, -3.1, 1.0, '#2f7fd0', .8)


shell(); outside(); board(); world_map(); noticeboard(); teacher(); trash_and_broom(); litter(); tubes_light()
for x, y in ((-3.3, 1.9), (2.9, 1.9), (-2.6, -2.0), (2.8, -2.0)): fan(x, y)
for y in (-.5, 1.25, 3.0): desk(-5.3, y)
for y in (-.9, .75): desk(4.95, y)
before = set(bpy.data.objects)
foreground()
front = set(bpy.data.objects)-before

D.sky(sun_energy=4.2, sun_rot=(50, -52, 0), strength=.8)
D.light('AREA', (.5, -6.5, 4.2), 230, '#fff2e6', rot=(72, 0, 0), size=6.0)
D.light('AREA', (0, .8, 5.45), 100, '#fff6e0', size=5.0)
D.light('AREA', (XL+.4, 1.5, 2.9), 70, '#ffe6b8', rot=(0, -90, 0), size=2.6)
D.light('AREA', (-5.1, Y-.5, 2.8), 25, '#dfeeff', rot=(-90, 0, 0), size=1.8)

a = sys.argv[sys.argv.index('--')+1:]
js = json.loads(pathlib.Path(a[1]).read_text(encoding='utf-8'))
if 'goc' in js:
    tmp = pathlib.Path(tempfile.mkdtemp())/'goc.json'; tmp.write_text(json.dumps(js['goc']))
    sys.argv[sys.argv.index('--')+2] = str(tmp)
D.SC.eevee.shadow_pool_size = '1024'                                  # nhiều đèn và lá: bộ đệm bóng mặc định bị tràn
D.run(front, samples=64)
