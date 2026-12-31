"""Phòng ngủ trẻ em ban ngày: blender -b -P nen_phong_ngu.py -- <thư mục ra> <bo/phong_ngu.json> [góc,...]
Mốc dàn cảnh: tường sau y=3.8, tường trái x=-5.7, tường phải x=6.3, trần z=6.8, giường trái, bàn học phải,
cân sức khoẻ tại (1.35, -.35) mặt cân z=.14, nhân vật đứng quanh y=0."""
import sys, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import do_nen as D
import do_trong_nha as T
import bpy

box, lathe, ball, tube, leaf, mesh, rnd = D.box, D.lathe, D.ball, D.tube, D.leaf, D.mesh, D.rnd
shine, text = T.shine, T.text
Y, XL, XR, CEIL = 3.8, -5.7, 6.3, 6.8
WHITE, GOLD, DARK, WOOD, WOOD2 = T.WHITE, T.GOLD, T.DARK, '#d98a3a', '#96561f'
TOY = ('#f0433a', '#ffc21f', '#2f8fd0', '#3fae4e', '#8a5ad0', '#ff7aa8')


def shell():
    for j in range(-24, 11):                                   # ván gỗ so le
        x = XL-rnd.uniform(0, 2.0)
        while x < XR:
            w = rnd.uniform(1.6, 3.0); y = j*.36
            box(max(x, XL), min(XR, x+w-.012), y, y+.348, -.12, 0, rnd.choice(('#e3a75a', '#d99a4a', '#ecb568', '#d08f42')), r=.008, rough=.3, noise=.16, scale=3.0, stretch=(.35, 5, 1))
            x += w
    T.wall(XL-.3, XR+.3, Y, CEIL, '#7cc4ec', holes=((-2.7, .7, 1.75, 4.75),))
    for x in [XL+.2+k*.42 for k in range(29)]:                 # giấy dán tường: sọc mảnh và chấm
        if x < -3.0 or x > .95: box(x, x+.09, Y-.008, Y, 1.35, 6.5, '#8ccfee', r=0, rough=.8)
    for x, col in ((XL-.3, '#9fd6f2'), (XR, '#9fd6f2')): box(x, x+.3, -9, Y, 0, CEIL, col, r=0, rough=.8)
    for a, b in ((XL, -2.84), (.84, XR)):                      # ốp chân tường
        box(a, b, Y-.05, Y, .14, 1.22, '#fff3d8'); box(a, b, Y-.11, Y, 1.22, 1.34, WHITE)
        x = a+.12
        while x < b-.45: box(x, x+.4, Y-.07, Y-.05, .3, 1.08, '#ffe9bd', r=.02); x += .52
    box(XL, XR, Y-.1, Y, 0, .16, WHITE)
    for x0, x1 in ((XL, XL+.1), (XR-.1, XR)):
        box(x0, x1, -9, Y, 0, .16, WHITE); box(x0, x1, -9, Y, 1.22, 1.34, WHITE)
    # trần: không đổ bóng để nắng vẫn vào phòng
    before = set(bpy.data.objects)
    box(XL, XR, -9, Y+.3, CEIL, CEIL+.2, '#f6e3bd', r=0, rough=.85, emit=.03)
    for o in set(bpy.data.objects)-before: o.visible_shadow = False
    for a, b, c, d in ((XL, XR, Y-.2, Y), (XL, XL+.2, -9, Y), (XR-.2, XR, -9, Y)):
        box(a, b, c, d, CEIL-.24, CEIL, WHITE, r=.08)


def ceiling():
    x, y = -.2, .9                                             # quạt trần
    before = set(bpy.data.objects)
    for r_, z_, c in ((1.95, .02, '#fff6e2'), (1.82, .035, '#f2c777'), (1.72, .045, '#f9e8c6')):      # phào tròn quanh quạt
        lathe(x, y, CEIL, [(0, -z_), (r_-.02, -z_), (r_, 0)], c, n=72, rough=.8)
    for sx, sy, s_ in ((-3.6, 2.6, .2), (-2.9, 1.7, .13), (-4.3, 1.2, .16), (3.9, 2.9, .18), (4.6, 1.8, .12), (-3.1, 3.2, .1), (1.9, 3.1, .12)):   # sao dán trần
        pts = [(sx+math.cos(i*math.pi/5)*(s_ if i % 2 == 0 else s_*.45), sy+math.sin(i*math.pi/5)*(s_ if i % 2 == 0 else s_*.45), CEIL-.01) for i in range(10)]
        mesh(pts, [tuple(range(9, -1, -1))], '#d9f56a', emit=.25)
    for o in set(bpy.data.objects)-before: o.visible_shadow = False                # hoạ tiết dán trần không đổ bóng lên tường
    lathe(x, y, CEIL-.1, [(0, 0), (.22, 0), (.26, .1), (0, .1)], '#e9ecef', metal=.5, rough=.3)
    tube([(x, y, CEIL), (x, y, CEIL-.62)], .045, '#c9ced6', smooth=False, metal=.9, rough=.25)
    z = CEIL-.82
    lathe(x, y, z, [(0, -.06), (.24, -.02), (.34, .08), (.3, .2), (.1, .26), (0, .26)], **shine('#f4f1e8'))
    ball(x, y, z-.05, .26, .26, .12, GOLD, metal=.8, rough=.25)
    for k in range(4):
        a = k*math.pi/2+.45; c, s = math.cos(a), math.sin(a)
        pts = [(.36, -.09), (.6, -.19), (1.55, -.23), (1.68, 0), (1.55, .23), (.6, .19), (.36, .09)]
        v = [(x+c*p-s*q, y+s*p+c*q, z+.08+dz+q*.12) for dz in (0, .035) for p, q in pts]
        n = len(pts)
        mesh(v, [tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))]+[(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)], '#c4622a', rough=.25)
        tube([(x+c*.28, y+s*.28, z+.08), (x+c*.55, y+s*.55, z+.09)], .035, GOLD, smooth=False, metal=.8, rough=.3)
    tube([(x+.2, y, z), (x+.22, y, z-.45)], .008, DARK, smooth=False); ball(x+.22, y, z-.5, .08, .08, .1, GOLD, metal=.8, rough=.3)
    # bóng đèn tròn thả dây và đèn tuýp trên tường
    bx, by = 2.5, 1.6
    tube([(bx, by, CEIL), (bx+.03, by, CEIL-.5), (bx, by, CEIL-.85)], .02, DARK)
    lathe(bx, by, CEIL-1.08, [(.16, 0), (.15, .1), (.09, .24), (0, .26)], '#2fae8a', rough=.2)
    ball(bx, by, CEIL-1.17, .28, .28, .32, '#fff2b8', emit=4.0)
    D.light('POINT', (bx, by, CEIL-1.45), 25, '#ffe0a0', size=.18)
    for dx in (-.9, .9): box(-1.0+dx-.06, -1.0+dx+.06, Y-.14, Y, 5.42, 5.62, '#cfd6de', r=.02)
    tube([(-1.9, Y-.14, 5.52), (-.1, Y-.14, 5.52)], .06, '#f4fbff', smooth=False, emit=1.6)
    lathe(-4.6, -.2, CEIL-.06, [(0, 0), (.18, 0), (.2, .06)], WHITE)
    D.light('AREA', (0, -1.0, 3.6), 16, '#fff0da', rot=(180, 0, 0), size=4.0)    # hắt lên trần


def windows():
    a, b, c, d = -2.7, .7, 1.75, 4.75
    T.window(a, b, c, d, Y, bars=3)
    for x in [a+k*.26 for k in range(1, 13)]: tube([(x, Y+.2, c), (x, Y+.2, c+.95)], .016, '#e9eef2', smooth=False)     # song sắt
    tube([(a, Y+.2, c+.95), (b, Y+.2, c+.95)], .028, '#e9eef2', smooth=False)
    box(a-.25, b+.25, Y-.36, Y-.05, c-.16, c-.06, WHITE, r=.03)
    T.rod(-3.25, 1.25, Y-.3, 5.02)
    T.curtain(-3.15, -2.2, Y-.3, 5.0, 1.45, '#ffb21f', '#fff1dc'); T.curtain(1.15, .2, Y-.3, 5.0, 1.45, '#ffb21f', '#fff1dc')
    for x in (-2.93, .93): tube([(x-.22, Y-.42, 2.82), (x, Y-.5, 2.74), (x+.22, Y-.42, 2.82)], .045, '#f0433a', rough=.4)
    for x, col in ((-.15, '#e2673c'), (.35, '#2f8fd0')): T.plant(x, Y-.22, .28, col, z=c-.06)
    T.outside(-1.0)


def bed():
    x0, x1, y0, y1 = -5.62, -3.45, .25, 3.68
    for x in (x0+.1, x1-.1):
        for y in (y0+.1, y1-.1): box(x-.09, x+.09, y-.09, y+.09, 0, .36, WOOD2)
    box(x0, x1, y0, y1, .3, .62, WOOD, r=.07, rough=.3, noise=.15, stretch=(5, .6, 4))
    box(x0+.06, x1-.06, y0+.06, y1-.06, .6, .92, WHITE, r=.14, rough=.85)
    box(x0, x1+.06, y0, 2.55, .72, 1.02, '#e8413a', r=.14, rough=.85)                    # chăn
    box(x0, x1+.07, 2.35, 2.66, .74, 1.07, '#fff1d6', r=.14, rough=.85)
    for i in range(3):
        for j in range(5):
            px, py = x0+.45+i*.66+(j % 2)*.2, .55+j*.4
            for k in range(5):
                a = k*math.tau/5+.3; ball(px+math.cos(a)*.085, py+math.sin(a)*.085, 1.022, .09, .09, .02, '#ffd23f', rough=.8)
            ball(px, py, 1.025, .08, .08, .025, WHITE)
    ball(-4.55, 3.15, 1.1, 1.35, .7, .42, '#8fd9ea', rough=.9)
    box(x0, x1, y1-.06, y1+.08, .3, 2.05, WOOD, r=.08, rough=.3)
    tube([(x0+.08, y1, 2.02), (x0+.6, y1, 2.35), ((x0+x1)/2, y1, 2.45), (x1-.6, y1, 2.35), (x1-.08, y1, 2.02)], .09, WOOD2)
    box(x0, x1, y0-.08, y0+.06, .2, 1.25, WOOD, r=.08, rough=.3)
    for x in (x0+.05, x1-.05): ball(x, y0-.01, 1.32, .2, .2, .2, WOOD2, rough=.3)
    T.bear(-3.95, 2.75, .98, .78)
    ball(-4.9, 1.8, 1.12, .3, .3, .3, '#2f8fd0', rough=.2)


def desk():
    x0, x1, yf, z = 1.15, 4.35, 2.55, 1.42
    box(x0, x1, yf, Y-.08, z-.12, z, WOOD, r=.035, rough=.25, noise=.18, stretch=(.6, 4, 4))
    for x in (x0+.08, x1-.08):
        for y in (yf+.1, Y-.18): box(x-.055, x+.055, y-.055, y+.055, 0, z-.1, WHITE)
    box(x1-.95, x1-.12, yf+.06, Y-.1, .2, z-.12, '#2fa9c4', r=.03)
    for k, (a, b) in enumerate(((.28, .55), (.62, .89), (.96, 1.24))):
        box(x1-.9, x1-.17, yf+.03, yf+.08, a, b, '#43c0da', r=.02); ball(x1-.53, yf, (a+b)/2, .09, .07, .09, GOLD, metal=.8, rough=.3)
    # màn hình đang chơi game
    mx, my = 2.35, 3.3
    box(mx-.82, mx+.82, my, my+.09, 1.68, 2.74, '#20242c', r=.05, rough=.2)
    box(mx-.74, mx+.74, my-.012, my, 1.76, 2.66, '#4fc4ff', r=0, emit=.9)
    e = my-.022
    def px(a, b, c, d, col, emit=.8): box(mx+a, mx+b, e-.01, e, c, d, col, r=0, emit=emit)
    px(-.74, .74, 1.76, 1.94, '#4cbf2e'); px(-.74, .74, 1.76, 1.84, '#a0602a')
    for a, c in ((-.5, 2.2), (-.22, 2.2), (.06, 2.2)): px(a, a+.24, c, c+.14, '#e8862c')
    for a in (-.38, -.1, .18): ball(mx+a, e-.02, 2.46, .1, .02, .12, '#ffd23f', emit=1.2)
    px(.34, .5, 1.94, 2.12, '#e8342c'); px(.36, .48, 2.12, 2.24, '#ffd0a0'); px(.33, .52, 2.23, 2.29, '#e8342c')
    px(-.55, -.37, 1.94, 2.06, '#8a5ad0'); px(.56, .66, 1.94, 2.16, '#1f8440'); px(.53, .69, 2.16, 2.22, '#1f8440')
    for a in (-.68, -.56, -.44): ball(mx+a, e-.02, 2.57, .08, .02, .08, '#ff3b5c', emit=1.0)
    tube([(mx, my+.1, 1.8), (mx, my+.12, 1.45)], .07, DARK, smooth=False)
    box(mx-.35, mx+.35, my-.1, my+.25, z, z+.05, DARK, r=.02)
    # bàn phím, chuột, tay cầm
    box(mx-.62, mx+.34, 2.66, 2.99, z, z+.06, '#3a3f52', r=.025)
    for i in range(11):
        for j in range(3): box(mx-.58+i*.08, mx-.52+i*.08, 2.69+j*.09, 2.76+j*.09, z+.055, z+.085, '#f0433a' if (i, j) in ((1, 1), (2, 0), (2, 1), (3, 1)) else '#dfe6ee', r=.012)
    ball(mx+.56, 2.8, z+.06, .17, .26, .11, '#e8342c', rough=.2)
    box(mx+.78, mx+1.12, 2.62, 2.86, z, z+.09, '#8a5ad0', r=.06, rough=.25)
    for dx, col in ((.86, '#ffd23f'), (1.04, '#3fae4e')): ball(mx+dx, 2.72, z+.1, .06, .06, .04, col)
    # vở, sách, bút, đèn học
    for k, (col, a) in enumerate((('#fffdf6', .18), ('#2f8fd0', -.1))):
        o = box(1.22+k*.04, 1.72+k*.04, 2.66, 3.06, z+k*.035, z+.035+k*.035, col, r=.008, rough=.7); o.rotation_euler = (0, 0, a)
    for k in range(5): box(1.3, 1.64, 2.72+k*.065, 2.732+k*.065, z+.07, z+.074, '#7aa8d8', r=0)
    tube([(1.45, 2.62, z+.09), (1.82, 2.82, z+.09)], .022, '#ffc21f', smooth=False)
    lathe(3.65, 3.35, z, [(0, 0), (.14, 0), (.15, .32), (.13, .32)], **shine('#f0433a'))
    for k in range(6):
        a = k*1.05; tube([(3.65, 3.35, z+.1), (3.65+math.cos(a)*.17, 3.35+math.sin(a)*.1, z+.58)], .016, TOY[k], smooth=False)
    lathe(1.45, 3.45, z, [(0, 0), (.22, 0), (.2, .05), (0, .07)], **shine('#3fae4e'))
    tube([(1.45, 3.45, z+.05), (1.28, 3.45, z+.75), (1.6, 3.35, z+1.12)], .03, '#3fae4e')
    o = lathe(1.68, 3.32, z+.92, [(.26, 0), (.22, .12), (.08, .24), (0, .25)], **shine('#3fae4e')); o.rotation_euler = (0, math.radians(-25), 0)
    ball(1.68, 3.32, z+.95, .17, .17, .12, '#fff2b8', emit=2.0)
    # ghế xoay ra một bên
    cx, cy = 3.55, 1.85
    box(cx-.44, cx+.44, cy-.4, cy+.4, .74, .9, '#f0433a', r=.08, rough=.7)
    tube([(cx, cy, .2), (cx, cy, .76)], .06, '#c9ced6', smooth=False, metal=.9, rough=.25)
    for k in range(5):
        a = k*math.tau/5+.2; p = (cx+math.cos(a)*.45, cy+math.sin(a)*.45, .1)
        tube([(cx, cy, .25), p], .045, DARK, smooth=False); ball(p[0], p[1], .08, .15, .15, .15, DARK, rough=.3)
    tube([(cx+.36, cy, .82), (cx+.52, cy, 1.0), (cx+.54, cy, 1.7)], .045, '#c9ced6', metal=.9, rough=.25)
    box(cx+.42, cx+.58, cy-.38, cy+.38, 1.35, 2.05, '#f0433a', r=.08, rough=.7)


def shelves():
    for z, a, b in ((3.15, 1.35, 3.95), (4.1, 2.55, 4.35)):
        box(a, b, 3.45, Y, z, z+.09, WOOD, r=.02, noise=.18, stretch=(.6, 4, 4))
        for x in (a+.15, b-.15): tube([(x, 3.78, z-.3), (x, 3.52, z)], .022, DARK, smooth=False)
    x = 1.45
    while x < 2.55:                                            # sách
        w, h = rnd.uniform(.09, .15), rnd.uniform(.42, .66)
        box(x, x+w-.008, 3.5, 3.76, 3.24, 3.24+h, rnd.choice(TOY), r=.012); box(x+.015, x+w-.024, 3.49, 3.5, 3.24+h*.7, 3.24+h*.82, '#fff1c0', r=0)
        x += w
    lathe(2.95, 3.6, 3.24, [(0, 0), (.14, 0), (.04, .05), (.035, .17)], GOLD, metal=.8, rough=.3)       # quả địa cầu
    ball(2.95, 3.6, 3.67, .52, .52, .52, '#2f8fd0', rough=.25)
    for dx, dz, s in ((-.08, .08, .2), (.1, -.05, .17), (-.02, -.13, .1)): ball(2.95+dx, 3.24, 3.67+dz, s, .08, s*.8, '#4cbf2e')
    # người máy
    box(3.45, 3.79, 3.52, 3.74, 3.24, 3.65, '#c9ced6', r=.05, metal=.6, rough=.3); box(3.5, 3.74, 3.53, 3.72, 3.67, 3.91, '#dfe6ee', r=.05, metal=.5, rough=.3)
    for dx in (-.055, .055): ball(3.62+dx, 3.52, 3.8, .06, .03, .06, '#ff3b3b', emit=2.0)
    ball(3.62, 3.51, 3.47, .11, .03, .11, '#ffc21f', emit=.8)
    # cúp, xe đồ chơi, khủng long
    lathe(2.8, 3.6, 4.19, [(0, 0), (.13, 0), (.13, .07), (.04, .1), (.04, .22), (.16, .36), (.19, .55), (.16, .55)], GOLD, metal=.85, rough=.22)
    box(3.2, 3.75, 3.5, 3.7, 4.27, 4.203, '#f0433a', r=.06); box(3.32, 3.6, 3.52, 3.68, 4.201, 4.306, '#f0433a', r=.06)
    for dx in (.1, .45): ball(3.2+dx, 3.49, 4.27, .15, .06, .15, DARK)
    ball(4.05, 3.6, 4.35, .38, .26, .28, '#3fae4e'); ball(4.2, 3.57, 4.308, .23, .2, .2, '#3fae4e'); ball(4.24, 3.47, 4.2002, .05, .03, .05, DARK)
    tube([(3.9, 3.6, 4.30), (3.7, 3.6, 4.24), (3.6, 3.6, 4.200)], .05, '#3fae4e')
    for dx in (-.08, .08): tube([(4.05+dx, 3.6, 4.30), (4.05+dx, 3.6, 4.20)], .055, '#2c8f3c', smooth=False)


def poster(a, b, c, d, bg):
    box(a-.06, b+.06, Y-.05, Y, c-.06, d+.06, WHITE, r=.015); box(a, b, Y-.065, Y-.05, c, d, bg, r=0, rough=.6)
    for x in (a, b):
        for z in (c, d): ball(x, Y-.07, z, .08, .04, .08, '#f0433a')


def decor():
    poster(1.3, 2.45, 4.2, 5.55, '#202a6a')                   # tên lửa
    cx, y = 1.875, Y-.09
    lathe(cx, y, 4.75, [(.17, 0), (.2, .3), (.15, .55), (0, .75)], '#f4f7fb', rough=.3).scale = (1, .25, 1)
    ball(cx, y-.06, 5.17, .17, .04, .17, '#4fc4ff', emit=.4)
    for sg in (-1, 1): mesh([(cx+sg*.16, y, 5.0), (cx+sg*.38, y, 4.68), (cx+sg*.16, y, 4.75)], [(0, 1, 2)], '#f0433a')
    ball(cx, y, 4.62, .2, .03, .32, '#ff9a1f', emit=1.0)
    for k in range(12): ball(1.4+rnd.random()*.95, Y-.07, 4.45+rnd.random()*1.2, .035, .02, .035, '#fff6b0', emit=1.5)
    poster(3.15, 4.35, 4.75, 5.75, '#3fae4e')                   # bóng đá
    ball(3.75, Y-.08, 5.34, .6, .05, .6, WHITE)
    for k in range(5):
        a = k*math.tau/5+math.pi/2; ball(3.75+math.cos(a)*.2, Y-.11, 5.34+math.sin(a)*.2, .13, .03, .13, DARK)
    ball(3.75, Y-.11, 5.34, .17, .03, .17, DARK)
    text('GOAL!', 3.75, Y-.08, 4.91, .24, '#fff6b0', emit=.6)
    # đồng hồ, tranh vẽ của bé dán tường
    lathe(-3.75, Y-.05, 4.9, [(0, -.06), (.46, -.04), (.5, .02), (.5, .05)], **shine('#f0433a')).rotation_euler = (math.pi/2, 0, 0)
    ball(-3.75, Y-.1, 4.9, .82, .03, .82, WHITE)
    for k in range(12): ball(-3.75+math.cos(k*math.pi/6)*.33, Y-.13, 4.9+math.sin(k*math.pi/6)*.33, .05, .02, .05, DARK)
    tube([(-3.75, Y-.14, 4.9), (-3.75, Y-.14, 5.16)], .022, DARK, smooth=False); tube([(-3.75, Y-.15, 4.9), (-3.56, Y-.15, 4.82)], .028, DARK, smooth=False)
    for k, (a, c) in enumerate(((-5.25, 3.35), (-4.3, 3.6), (-4.95, 4.35))):
        box(a, a+.72, Y-.03, Y, c, c+.55, '#fffdf6', r=0, rough=.8)
        ball(a+.54, Y-.04, c+.4, .15, .02, .15, '#ffc21f'); box(a+.05, a+.67, Y-.045, Y-.03, c+.05, c+.14, '#4cbf2e', r=0)
        mesh([(a+.12, Y-.05, c+.3), (a+.46, Y-.05, c+.3), (a+.29, Y-.05, c+.46)], [(0, 1, 2)], '#f0433a')
        box(a+.17, a+.41, Y-.05, Y-.04, c+.13, c+.3, ('#2f8fd0', '#8a5ad0', '#ff7aa8')[k], r=0)
    # tủ quần áo
    x0, x1 = 4.62, 6.22
    box(x0, x1, 2.75, Y-.05, .12, 4.15, '#2fae9a', r=.08, rough=.25)
    box(x0-.08, x1+.05, 2.7, Y-.02, 4.12, 4.3, WHITE, r=.05)
    for a in (x0+.07, x0+.82):
        box(a, a+.7, 2.71, 2.76, .35, 3.95, '#44c6b0', r=.03)
        box(a+.12, a+.58, 2.69, 2.72, 2.3, 3.75, '#2fae9a', r=.02); box(a+.12, a+.58, 2.69, 2.72, .55, 2.05, '#2fae9a', r=.02)
    for x in (x0+.68, x0+.92): tube([(x, 2.67, 1.85), (x, 2.67, 2.35)], .035, GOLD, smooth=False, metal=.85, rough=.25)
    for k, col in enumerate(('#ffc21f', '#e8413a')): box(x0+.2+k*.1, x0+1.2-k*.05, 2.9, 3.6, 4.3+k*.25, 4.54+k*.25, col, r=.09)
    # ba lô đi học dựa tủ
    box(4.4, 5.15, 2.3, 2.68, .02, .95, '#2f6fd0', r=.2, rough=.6); box(4.52, 5.03, 2.22, 2.34, .1, .5, '#ffc21f', r=.08, rough=.6)
    tube([(4.6, 2.5, .93), (4.77, 2.5, 1.14), (4.95, 2.5, .93)], .035, DARK)


def scale_():
    x, y = 1.35, -.35
    box(x-.52, x+.52, y-.36, y+.38, .0, .13, '#f4f7fb', r=.07, rough=.15, coat=.5)
    for sx in (-.27, .27):
        box(x+sx-.18, x+sx+.18, y-.1, y+.3, .128, .14, '#2fa9c4', r=.005, rough=.6)
        for k in range(5): box(x+sx-.13, x+sx+.13, y-.05+k*.07, y-.03+k*.07, .139, .144, '#e9fbff', r=0)
    box(x-.22, x+.22, y-.34, y-.13, .128, .142, '#20242c', r=.005, rough=.08)
    for k in range(9):
        a = math.radians(30+k*15); tube([(x+math.cos(a)*.17, y-.3+math.sin(a)*.12, .146), (x+math.cos(a)*.2, y-.3+math.sin(a)*.14, .146)], .005, WHITE, smooth=False)
    tube([(x, y-.31, .148), (x+.07, y-.18, .148)], .009, '#ff3b3b', smooth=False, emit=1.0)
    box(x-.54, x+.54, y-.38, y+.4, .03, .075, '#f0433a', r=.02, rough=.2)


def floor_things():
    for r, z, c in ((2.35, .008, '#2f7fd0'), (2.05, .014, '#fff1d6'), (1.75, .019, '#ffb21f'), (1.6, .023, '#fff1d6')):   # thảm
        lathe(-.9, .9, 0, [(r, 0), (r-.01, z), (0, z)], c, n=72, rough=.95, noise=.1, scale=14.0)
    for k in range(14):                                        # khối xếp hình
        x, y = -2.55+rnd.uniform(-.65, .65), 2.3+rnd.uniform(-.45, .45); c = TOY[k % 6]
        o = box(x-.13, x+.13, y-.09, y+.09, .02, .17, c, r=.02); o.rotation_euler = (0, 0, rnd.uniform(0, 3))
        for dx in (-.06, .06): ball(x+dx*math.cos(o.rotation_euler[2]), y+dx*math.sin(o.rotation_euler[2]), .18, .075, .075, .05, c)
    for k, c in enumerate(TOY[:4]): box(-3.02+k*.03, -2.72+k*.02, 1.9, 2.18, .02+k*.19, .2+k*.19, c, r=.025)
    ball(.45, 2.55, .33, .66, .66, .66, WHITE, rough=.3)
    for dx, dz in ((0, 0), (-.2, .17), (.22, .14), (-.17, -.2), (.2, -.18)): ball(.45+dx, 2.26+abs(dx)*.4+abs(dz)*.2, .33+dz, .17, .08, .17, DARK)
    # ô tô đồ chơi
    box(-.95, -.15, 2.05, 2.42, .12, .34, '#f0433a', r=.09, rough=.2); box(-.72, -.34, 2.09, 2.38, .32, .53, '#ffc21f', r=.09, rough=.2)
    box(-.68, -.38, 2.075, 2.1, .36, .49, '#bfeaff', r=.02, rough=.05)
    for x in (-.78, -.32):
        ball(x, 2.04, .13, .25, .12, .25, DARK); ball(x, 1.98, .13, .11, .04, .11, '#dfe6ee', metal=.8)
    # sọt đồ chơi
    lathe(.95, 3.2, 0, [(0, 0), (.36, 0), (.45, .7), (.48, .72), (.4, .72), (.34, .1), (0, .1)], **shine('#ff7aa8'))
    for dx, dz, c in ((-.15, .72, '#ffc21f'), (.18, .76, '#2f8fd0'), (0, .92, '#3fae4e')): ball(.95+dx, 3.2, dz, .34, .34, .34, c, rough=.3)
    T.plant(5.6, 1.7, .8, '#2f8fd0')
    # dép
    for x, y in ((-3.0, .5), (-2.95, .82)):
        ball(x, y, .045, .44, .22, .09, '#3fae4e', rough=.4); tube([(x-.02, y-.09, .07), (x+.05, y, .17), (x-.02, y+.09, .07)], .022, WHITE)


def foreground():
    """đồ sát máy ở hai góc dưới, ngoài chỗ đứng"""
    for k, (c, s) in enumerate((('#8a5ad0', .46), ('#ffc21f', .34))):
        box(-3.85+k*.08, -3.85+s+k*.08, -2.25, -2.25+s, k*.44, k*.44+s*.95, c, r=.06)
    ball(3.75, -2.1, .3, .6, .6, .6, '#e8342c', rough=.2, coat=.4)
    tube([(3.46, -2.2, .33), (3.75, -2.42, .36), (4.04, -2.2, .33)], .03, WHITE)


shell(); ceiling(); windows(); bed(); desk(); shelves(); decor(); floor_things(); scale_()
before = set(bpy.data.objects)
foreground()
front = set(bpy.data.objects)-before
D.sky()
D.light('AREA', (.5, -6.0, 5.0), 150, '#fff2e6', rot=(70, 0, 0), size=6.0)
D.light('AREA', (5.6, -1.0, 3.5), 45, '#bcd8ff', rot=(90, 0, 90), size=3.0)
T.run(front)
