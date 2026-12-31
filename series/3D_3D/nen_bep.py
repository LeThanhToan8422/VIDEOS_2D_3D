"""Bếp ăn gia đình: blender -b -P nen_bep.py -- <thư mục ra> <goc.json> [góc,...]
Mốc dàn cảnh: tường sau y=3.8, tường trái x=-4.7, mặt bàn cao 1.18, nhân vật đứng quanh y=0..1."""
import sys, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import do_nen as D
import bpy

box, lathe, ball, tube, leaf, mesh, rnd = D.box, D.lathe, D.ball, D.tube, D.leaf, D.mesh, D.rnd
Y = 3.8
WHITE, TEAL, TEAL2, WOOD, WOOD2, GOLD = '#fffaf0', '#0f939f', '#1bb3bd', '#c97a2e', '#8c4f1f', '#f2b530'


def shine(col, **kw): return dict(col=col, rough=.18, coat=.4, **kw)


# ---------------------------------------------------------------- vỏ phòng
def floor():
    for j in range(-22, 16):                                   # ván gỗ so le
        x = -5.0-rnd.uniform(0, 2.0)
        while x < 9:
            w = rnd.uniform(1.6, 3.0); y = j*.36
            box(x, x+w-.012, y, y+.348, -.12, 0, rnd.choice(('#e0a052', '#d89545', '#e9ad60', '#cf8a3e')), r=.008, rough=.28, noise=.16, scale=3.0, stretch=(.35, 5, 1))
            x += w


def walls():
    for x0, x1, z0, z1 in ((-4.7, -3.3, 0, 7), (.35, 9.0, 0, 7), (-3.3, .35, 0, 1.55), (-3.3, .35, 4.75, 7)):
        box(x0, x1, Y, Y+.3, z0, z1, '#ffd766', r=0, rough=.8)
    for k in range(40):                                        # giấy dán tường sọc mảnh
        x = -4.6+k*.34
        if x < -3.45 or x > .5: box(x, x+.11, Y-.008, Y, 1.42, 6.6, '#ffe08a', r=0, rough=.8)
    for y0, y1, z0, z1 in ((-9, -.4, 0, 7), (3.0, Y, 0, 7), (-.4, 3.0, 0, .9), (-.4, 3.0, 5.2, 7)):
        box(-5.0, -4.7, y0, y1, z0, z1, '#ff9a55', r=0, rough=.8)
    for y in [-3.4+k*.42 for k in range(17)]:                  # ốp gỗ chân tường trái
        if y < 3.3: box(-4.7, -4.64, y, y+.4, .14, .86, '#8fd8c6', r=.02)
    box(-4.7, -4.6, -3.5, Y, .86, .98, WHITE); box(-4.7, -4.61, -3.5, Y, 0, .16, WHITE)
    box(-4.7, -3.3, Y-.06, Y, .14, 1.3, '#8fd8c6'); box(-4.7, -3.3, Y-.11, Y, 1.3, 1.42, WHITE); box(-4.7, 9, Y-.1, Y, 0, .16, WHITE)
    box(-4.7, 9, Y-.16, Y, 6.45, 6.7, WHITE, r=.06); box(-4.7, -4.54, -3.5, Y, 6.45, 6.7, WHITE, r=.06)


def curtain(axis, fixed, a0, a1, top, bottom, col, col2):
    """rèm xếp nếp, thắt eo; axis='x' treo trên tường sau, 'y' trên tường trái"""
    n, m = 28, 16
    v = []
    for j in range(m+1):
        t = j/m; z = top+(bottom-top)*t
        pinch = 1-.55*math.exp(-((t-.62)/.17)**2)
        for i in range(n+1):
            s = i/n; a = a0+(a1-a0)*s*pinch; wave = math.sin(s*math.pi*9)*.075
            v.append((a, fixed+wave, z) if axis == 'x' else (fixed+wave, a, z))
    for c, sel in ((col, 0), (col2, 1)):
        f = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n) if (i//4) % 2 == sel]
        mesh(v, f, c, smooth=True, rough=.7)


def windows():
    for z in (1.55, 4.75): box(-3.45, .5, Y-.2, Y+.12, z-.09, z+.09, WHITE, r=.04)
    for x in (-3.3, -1.47, .35): box(x-.075, x+.075, Y-.14, Y+.12, 1.55, 4.75, WHITE, r=.03)
    box(-3.3, .35, Y-.02, Y+.08, 3.72, 3.8, WHITE, r=.02)
    for z in (.9, 3.6, 5.2): box(-4.9, -4.55, -.55, 3.15, z-.07, z+.07, WHITE, r=.04)
    for y in (-.4, .73, 1.86, 3.0): box(-4.9, -4.6, y-.06, y+.06, .9, 5.2, WHITE, r=.03)
    for x in (-3.7, .72): tube([(x, Y-.3, 5.0), (x+.001, Y-.02, 5.0)], .03, GOLD, metal=.8, rough=.3)
    tube([(-3.8, Y-.3, 5.0), (.82, Y-.3, 5.0)], .035, GOLD, smooth=False, metal=.8, rough=.3)
    for x in (-3.82, .84): ball(x, Y-.3, 5.0, .13, .13, .13, GOLD, metal=.8, rough=.3)
    curtain('x', Y-.3, -3.75, -2.75, 4.97, 1.5, '#f0433a', '#fff1dc'); curtain('x', Y-.3, .78, -.2, 4.97, 1.5, '#f0433a', '#fff1dc')
    for x in (-3.55, .58): tube([(x-.25, Y-.42, 2.82), (x, Y-.5, 2.74), (x+.25, Y-.42, 2.82)], .045, GOLD, rough=.4)
    for x, c, flower in ((-2.6, '#e2673c', '#ff6fa5'), (-1.0, '#2f7fd0', '#ffd23f'), (-.45, '#e2673c', None)):
        pot(x, Y-.12, 1.64, .15, c, flower)


def pot(x, y, z, r, col, flower=None):
    lathe(x, y, z, [(0, 0), (r*.7, 0), (r, r*1.5), (r*1.15, r*1.55), (r*1.15, r*1.8), (r*.9, r*1.8), (r*.85, r*1.6)], **shine(col))
    for k in range(14):
        g = k*2.4; leaf((x, y, z+r*1.7), (math.cos(g), math.sin(g)*.5, rnd.uniform(.5, 1.4)), r*rnd.uniform(1.5, 2.3), r*.8, rnd.choice(('#3faa35', '#62c531', '#2c8f3c')), droop=.35)
    if flower:
        for k in range(5):
            px, pz = x+rnd.uniform(-r, r), z+r*rnd.uniform(3.0, 3.9)
            for i in range(6): ball(px+math.cos(i*1.05)*r*.22, y-.06, pz+math.sin(i*1.05)*r*.22, r*.3, r*.15, r*.3, flower, rough=.5)
            ball(px, y-.1, pz, r*.22, r*.2, r*.22, '#ffb300')


def plant(x, y, s):
    lathe(x, y, 0, [(0, 0), (.25*s, 0), (.36*s, .55*s), (.4*s, .58*s), (.4*s, .68*s), (.33*s, .68*s), (.3*s, .6*s)], **shine('#f07a45'))
    for k in range(9):
        g = k*2.4; h = (1.0+k*.17)*s
        top = (x+math.cos(g)*.3*s, y+math.sin(g)*.22*s, h)
        tube([(x, y, .6*s), (x+math.cos(g)*.08*s, y, h*.75), top], .018*s, '#3d7a2a')
        for i in range(3):
            a = g+i*2.1
            leaf(top, (math.cos(a), math.sin(a)*.7, .45), .62*s, .34*s, ('#2f9e34', '#4cbf2e', '#1f8440')[(k+i) % 3], droop=.55, rough=.3)


# ---------------------------------------------------------------- tủ, bếp, đồ
def cabinets():
    box(-.55, 5.0, 3.0, Y-.05, 0, .16, '#145f68')
    for k in range(5):
        a = -.55+k*1.11
        if k == 2: continue
        box(a, a+1.09, 2.88, Y-.05, .16, 1.32, TEAL, r=.03)
        for z0, z1 in ((.24, .9), (1.0, 1.25)):
            box(a+.07, a+1.02, 2.83, 2.9, z0, z1, TEAL2, r=.03); box(a+.17, a+.92, 2.81, 2.84, z0+.08, z1-.08, TEAL, r=.02)
        tube([(a+.38, 2.77, 1.125), (a+.71, 2.77, 1.125)], .028, GOLD, smooth=False, metal=.85, rough=.25)
        ball(a+.91, 2.79, .72, .09, .09, .09, GOLD, metal=.85, rough=.25)
    # lò nướng
    a = -.55+2*1.11
    box(a, a+1.09, 2.86, Y-.05, .16, 1.32, '#e8ecef', r=.05, rough=.25, metal=.5)
    box(a+.12, a+.97, 2.83, 2.88, .28, .92, '#20242c', r=.04, rough=.08)
    tube([(a+.15, 2.78, .99), (a+.94, 2.78, .99)], .035, '#c9ced6', smooth=False, metal=.9, rough=.2)
    for i in range(4): lathe(a+.2+i*.23, 2.86, 1.18, [(0, 0), (.065, 0), (.055, .06), (0, .065)], '#d8362c', rough=.3).rotation_euler = (math.pi/2, 0, 0)
    box(-.65, 5.05, 2.78, Y-.02, 1.32, 1.45, '#fbf7ef', r=.045, rough=.15, noise=.06, scale=5.0)
    box(a+.06, a+1.03, 2.92, 3.66, 1.45, 1.47, '#1c1f26', rough=.1)
    for dx in (.3, .8): lathe(a+dx, 3.3, 1.47, [(.19, 0), (.2, .035), (.16, .04)], '#555a66', metal=.8, rough=.3)
    # gạch ốp so le
    for j in range(7):
        x = .55-(j % 2)*.2
        while x < 5.0:
            box(max(.55, x), min(5.0, x+.39), Y-.045, Y, 1.46+j*.19, 1.46+j*.19+.178, '#8fd9ea' if rnd.random() < .12 else '#fdfdf8', r=.016, rough=.08); x += .4
    # nồi, ấm, thớt, hũ, lò nướng bánh
    px = a+.3
    lathe(px, 3.3, 1.51, [(0, 0), (.25, 0), (.29, .06), (.29, .32), (.31, .34), (.27, .36), (.12, .43), (0, .44)], **shine('#ee2f22'))
    ball(px, 3.3, 1.99, .1, .1, .08, '#2b2830')
    for sg in (-1, 1): tube([(px+sg*.28, 3.3, 1.77), (px+sg*.39, 3.3, 1.79), (px+sg*.28, 3.3, 1.71)], .022, '#2b2830')
    lathe(.95, 3.35, 1.45, [(0, 0), (.25, 0), (.29, .12), (.22, .34), (.1, .41), (.05, .42), (0, .43)], **shine('#ffc21f'))
    tube([(.75, 3.35, 1.6), (.55, 3.35, 1.72), (.5, 3.35, 1.88)], .045, '#ffc21f', rough=.2)
    tube([(.77, 3.35, 1.76), (.82, 3.35, 2.05), (1.08, 3.35, 2.05), (1.13, 3.35, 1.76)], .028, '#2b2830')
    box(-.45, .2, 3.6, 3.7, 1.45, 2.3, '#d99a52', r=.09, noise=.15, stretch=(6, 1, .5)).rotation_euler = (math.radians(-6), 0, 0)
    for k, c in enumerate(('#f6efe0', '#e8704c', '#8cc26a')):
        x = 3.0+k*.36
        lathe(x, 3.42, 1.45, [(0, 0), (.13, 0), (.15, .03), (.15, .34), (.11, .39)], **shine(c))
        lathe(x, 3.42, 1.84, [(.13, 0), (.13, .08), (0, .1)], WOOD2, rough=.4)
    box(4.15, 4.85, 3.15, 3.6, 1.47, 1.95, '#2fb6e0', r=.14, rough=.15, metal=.3)
    for dx in (.12, .38): box(4.15+dx, 4.15+dx+.2, 3.28, 3.46, 1.9, 2.03, '#e3a35a', r=.04)
    # thanh treo dụng cụ
    tube([(.75, 3.66, 3.05), (2.0, 3.66, 3.05)], .025, '#c9ced6', smooth=False, metal=.9, rough=.2)
    for x, kind in ((.95, 'pan'), (1.4, 'spoon'), (1.62, 'turner'), (1.86, 'spoon')):
        tube([(x, 3.64, 3.05), (x, 3.64, 2.72 if kind != 'pan' else 2.82)], .022, WOOD2, smooth=False)
        if kind == 'pan':
            lathe(x, 3.7, 2.6, [(0, 0), (.22, 0), (.25, .08), (.21, .08), (.19, .02), (0, .02)], '#3a3f4a', metal=.7, rough=.3).rotation_euler = (math.pi/2, 0, 0)
        elif kind == 'spoon': ball(x, 3.64, 2.64, .15, .06, .2, '#c9ced6', metal=.9, rough=.2)
        else: box(x-.08, x+.08, 3.62, 3.66, 2.55, 2.74, '#c9ced6', metal=.9, rough=.2)


def hood_and_shelves():
    a = -.55+2*1.11
    mesh([(a-.05, 3.1, 3.05), (a+1.14, 3.1, 3.05), (a+1.14, Y, 3.05), (a-.05, Y, 3.05),
          (a+.3, 3.45, 3.65), (a+.79, 3.45, 3.65), (a+.79, Y, 3.65), (a+.3, Y, 3.65)],
         [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 7, 4, 0)], '#f0433a', rough=.2)
    box(a-.08, a+1.17, 3.07, Y, 2.98, 3.07, '#c9ced6', metal=.9, rough=.2)
    box(a+.34, a+.75, 3.5, Y, 3.65, 6.45, '#f0433a', r=.03, rough=.25)
    for z, x0, x1 in ((3.95, .75, 2.0), (4.85, .75, 2.0), (3.55, 3.4, 4.95), (4.55, 3.4, 4.95)):
        box(x0, x1, 3.42, Y, z, z+.09, '#b86f2c', r=.02, noise=.18, stretch=(.6, 4, 4))
        for x in (x0+.12, x1-.12): tube([(x, 3.78, z-.3), (x, 3.5, z)], .022, '#3a3f4a', smooth=False)
        x = x0+.22
        while x < x1-.15:
            kind = rnd.randrange(4); c = rnd.choice(('#f6efe0', '#2f8fd0', '#ffc21f', '#f0604a', '#2fae8a'))
            if kind == 0:
                lathe(x, 3.6, z+.09, [(0, 0), (.1, 0), (.13, .1), (.13, .3), (.08, .36), (.09, .42), (0, .43)], **shine(c))
            elif kind == 1:
                lathe(x, 3.6, z+.09, [(0, 0), (.09, 0), (.1, .2), (.085, .2), (.075, .03), (0, .03)], **shine(c))
                tube([(x+.09, 3.6, z+.25), (x+.17, 3.6, z+.2), (x+.09, 3.6, z+.14)], .016, c)
            elif kind == 2:
                lathe(x, 3.68, z+.25, [(0, 0), (.13, 0), (.16, .03), (.13, .035), (0, .02)], **shine(c)).rotation_euler = (math.radians(80), 0, 0)
            else: pot(x, 3.58, z+.09, .1, c)
            x += .36


def fridge():
    box(5.15, 6.65, 2.75, Y-.05, .08, 4.1, '#7fe0d0', r=.2, rough=.16, coat=.6)
    box(5.18, 6.62, 2.73, 2.78, 2.62, 2.66, '#3f9c92', r=.01)
    for z0, z1 in ((2.85, 3.55), (1.5, 2.45)): tube([(5.34, 2.74, z0), (5.34, 2.63, z0+.08), (5.34, 2.63, z1-.08), (5.34, 2.74, z1)], .045, '#e8ecf0', metal=.9, rough=.2)
    for x, z, c in ((5.8, 3.6, '#ff4f4f'), (6.3, 3.3, '#ffc21f'), (6.05, 2.0, '#8a5ad0')): ball(x, 2.73, z, .17, .08, .17, c, rough=.2)
    box(5.65, 6.2, 2.72, 2.75, 1.3, 1.95, WHITE, r=.01); ball(5.93, 2.71, 1.72, .2, .03, .2, '#ffc21f'); box(5.7, 6.15, 2.7, 2.72, 1.37, 1.5, '#4cbf2e')


def decor():
    for x in (-.1, 4.2):                                       # đèn thả
        tube([(x, .9 if x < 1 else 2.6, 9), (x, .9 if x < 1 else 2.6, 5.0 if x < 1 else 5.6)], .018, '#2b2830', smooth=False)
        y, z = (.9, 4.55) if x < 1 else (2.6, 5.15)
        lathe(x, y, z, [(.62, 0), (.6, .06), (.45, .32), (.2, .47), (.08, .5), (0, .5)], **shine('#f2a51f' if x < 1 else '#2fae8a'))
        ball(x, y, z+.06, .3, .3, .24, '#fff0c0', emit=5.0)
        D.light('POINT', (x, y, z-.2), 45, '#ffd9a0', size=.15)


def rug():
    for r, z, c in ((2.75, .012, '#e8413a'), (2.45, .022, '#fff1d6'), (2.1, .03, '#2fa9c4'), (1.95, .036, '#fff1d6')):
        lathe(0, .15, 0, [(r, 0), (r-.01, z), (0, z)], c, n=72, rough=.9, noise=.1, scale=14.0)


def chair(x, y):
    box(x-.46, x+.46, y, y+.82, .74, .88, '#d8873a', r=.06, rough=.35, noise=.15, stretch=(5, .6, 1))
    box(x-.4, x+.4, y+.05, y+.74, .87, .95, '#f0433a', r=.04, rough=.8)
    for sx in (-.37, .37):
        tube([(x+sx*1.1, y+.06, 0), (x+sx, y+.12, .78)], .048, WOOD2, smooth=False)
        tube([(x+sx*1.1, y+.86, 0), (x+sx, y+.74, .8), (x+sx*1.02, y+.8, 1.6), (x+sx*.95, y+.86, 2.02)], .052, WOOD2)
    tube([(x-.38, y+.85, 1.98), (x-.18, y+.9, 2.12), (x+.18, y+.9, 2.12), (x+.38, y+.85, 1.98)], .075, '#d8873a', rough=.35)
    for sx in (-.18, 0, .18): tube([(x+sx, y+.76, .86), (x+sx*1.05, y+.84, 2.08)], .028, '#d8873a', smooth=False)


# ---------------------------------------------------------------- ngoài cửa
def house(x, y, w, h, wall, roof):
    box(x, x+w, y, y+2.2, -1, h, wall, emit=.4)
    top = h+w*.42
    mesh([(x-.25, y-.25, h), (x+w+.25, y-.25, h), (x+w/2, y-.25, top), (x-.25, y+2.45, h), (x+w+.25, y+2.45, h), (x+w/2, y+2.45, top)],
         [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], roof, emit=.3)
    tube([(x-.3, y-.3, h), (x+w/2, y-.3, top+.03), (x+w+.3, y-.3, h)], .09, '#ffffff', smooth=False, emit=.45)
    box(x+w*.72, x+w*.86, y+.4, y+.8, h, top+.15, '#c2553a', emit=.3)
    ball(x+w/2, y-.27, h+w*.16, w*.16, .05, w*.16, '#2f6fc0', emit=.5)
    for k in (0, 1):
        a = x+.2+k*(w-.95)
        box(a, a+.75, y-.06, y, h-1.05, h-.25, '#ffffff', emit=.55); box(a+.07, a+.68, y-.09, y-.06, h-.98, h-.32, '#3f8fe0', emit=.45)
        box(a+.355, a+.395, y-.11, y-.09, h-.98, h-.32, '#ffffff', emit=.55)


def tree(x, y, h, s=1.0):
    tube([(x, y, -1), (x+.05, y, h)], .11*s, '#8a5628', emit=.15)
    c = rnd.choice(('#3fae2e', '#64c832', '#269440'))
    for k in range(9):
        ball(x+rnd.uniform(-.55, .55)*s, y+rnd.uniform(-.3, .3)*s, h+rnd.uniform(0, .9)*s, .85*s, .85*s, .8*s, c, emit=.2, rough=.9)


def outside():
    box(-45, 45, 4.4, 70, -1.3, -.9, '#63c82c', emit=.25, noise=.2, scale=1.5)
    box(-45, 45, 9.0, 11.5, -.92, -.86, '#8f96a8', emit=.15); box(-45, 45, 10.2, 10.3, -.87, -.84, '#ffffff', emit=.5)
    for k in range(70):                                        # hàng rào trắng
        x = -12+k*.3; box(x, x+.14, 6.4, 6.46, -.9, .25+.0, '#ffffff', r=.05, emit=.35)
    for z in (-.45, 0): box(-12, 9, 6.46, 6.5, z, z+.09, '#ffffff', emit=.35)
    house(-9.6, 14, 3.0, 1.9, '#fff6e6', '#f0483a'); house(-5.4, 17, 3.2, 2.5, '#8fdcf2', '#33508c'); house(-1.2, 14.5, 3.0, 1.8, '#ffe27a', '#d4512f')
    house(3.0, 18, 3.4, 2.6, '#ffc0b0', '#2f8a78')
    for x, y, h, s in ((-6.6, 12.6, .7, 1.0), (-2.2, 12.4, .5, .8), (2.4, 12.8, .9, 1.1), (-11, 12, 1.0, 1.2), (-4.4, 7.6, .2, .6), (1.4, 7.8, .1, .55)): tree(x, y, h, s)
    for k in range(34): tree(-30+k*1.8+rnd.uniform(-.5, .5), rnd.uniform(27, 32), rnd.uniform(.6, 1.8), 2.0)
    for y, s in ((-2.4, 1.3), (.2, 1.0), (2.2, 1.45), (4.6, 1.1)): tree(-9.0, y, .7, s)
    house(-15, 1.0, 3.0, 2.3, '#ffe0c2', '#c2482f')
    for k in range(40): ball(-6.2+rnd.uniform(-.3, .3), -3+k*.2, -.1+rnd.uniform(0, .25), .7, .7, .7, rnd.choice(('#3fae2e', '#64c832')), emit=.2)


# ---------------------------------------------------------------- bàn ăn (lớp che phía trước)
def bowl(x, y, z, r, col, rice=True):
    lathe(x, y, z, [(0, 0), (r*.5, 0), (r*.52, r*.1), (r*.85, r*.35), (r, r*.75), (r*1.02, r*.8), (r*.93, r*.79), (r*.8, r*.5), (0, r*.3)], **shine(col))
    lathe(x, y, z, [(r*.88, r*.42), (r*1.0, r*.62)], WHITE, rough=.2)
    if rice:
        lathe(x, y, z+r*.66, [(r*.9, 0), (r*.75, r*.25), (r*.45, r*.45), (0, r*.52)], '#fffdf2', rough=.7)
        for k in range(130):
            a, q = rnd.uniform(0, math.tau), math.sqrt(rnd.random())*r*.82
            o = ball(x+math.cos(a)*q, y+math.sin(a)*q, z+r*.66+r*.52*(1-(q/(r*.92))**2)+.004, r*.16, r*.08, r*.08, '#fffdf2', rough=.6); o.rotation_euler = (0, 0, rnd.uniform(0, 3.14))


def table():
    box(-1.8, 1.8, -.72, 1.02, 1.04, 1.17, '#d98436', r=.06, rough=.22, noise=.2, scale=2.0, stretch=(.5, 6, 1))
    box(-1.66, 1.66, -.6, .9, .9, 1.05, '#b8682a', r=.03)
    for x in (-1.56, 1.56):
        for y in (-.5, .8):
            lathe(x, y, 0, [(0, 0), (.075, 0), (.06, .12), (.095, .22), (.06, .32), (.085, .62), (.105, .72), (.07, .82), (.09, .92), (.09, 1.06)], '#b8682a', rough=.3)
    n = 8
    for i in range(n):
        for j in range(12):
            c = '#e8252c' if i % 2 and j % 2 else ('#ff8a80' if (i+j) % 2 else '#fffdf8')
            box(-.6+i*.15, -.45+i*.15, -.75+j*.15, -.6+j*.15, 1.17, 1.183, c, r=0, rough=.8)
        for k, c in enumerate((('#ff8a80', '#fffdf8')[i % 2], ('#e8252c', '#ff8a80')[i % 2])):
            box(-.6+i*.15, -.45+i*.15, -.765, -.75, 1.02-k*.15, 1.175-k*.15, c, r=0, rough=.8)
    bowl(-1.15, -.3, 1.17, .23, '#1f86e0'); bowl(1.15, -.3, 1.17, .23, '#1f86e0')
    # tô canh
    lathe(0, .12, 1.18, [(0, 0), (.27, 0), (.3, .04), (.46, .16), (.52, .29), (.54, .31), (.49, .31), (.43, .22), (0, .1)], **shine('#1fa98c'))
    lathe(0, .12, 1.18, [(.47, .27), (0, .27)], '#f59a26', rough=.06)
    for k in range(9):
        a, q = k*2.4, .09+(k % 3)*.11; x, y = math.cos(a)*q, .12+math.sin(a)*q
        if k % 3 == 0: ball(x, y, 1.46, .14, .14, .07, '#e8452c', rough=.2)
        elif k % 3 == 1: leaf((x, y, 1.46), (math.cos(a), math.sin(a), .25), .17, .1, '#3fae2e', droop=.2)
        else: box(x-.05, x+.05, y-.05, y+.05, 1.43, 1.5, '#fff0d0', r=.02)
    # đĩa thịt, đĩa rau, hoa quả
    lathe(.85, .55, 1.17, [(0, 0), (.22, 0), (.34, .045), (.36, .06), (.3, .055), (0, .025)], **shine(WHITE))
    for k in range(7):
        x, y, z = .85+math.cos(k*1.1)*.14*(k < 6), .55+math.sin(k*1.1)*.12*(k < 6), 1.26+(k == 6)*.09
        o = box(x-.09, x+.09, y-.07, y+.07, z-.045, z+.055, '#9a4a20', r=.045, rough=.12, noise=.35, scale=14.0); o.rotation_euler = (0, 0, k*.7)
        ball(x, y, z+.062, .035, .035, .02, '#fff2c0')
    lathe(-.8, .58, 1.17, [(0, 0), (.2, 0), (.34, .12), (.36, .14), (.31, .13), (0, .05)], '#c8823a', rough=.5)
    for dx, dy, dz, c, s in ((-.14, 0, .2, '#e82f28', .26), (.14, .04, .2, '#ff8c14', .26), (0, -.12, .19, '#e82f28', .25), (.02, .1, .2, '#ffc61a', .24), (.0, -.01, .37, '#8cc63a', .23)):
        ball(-.8+dx, .58+dy, 1.17+dz, s, s, s*.93, c, rough=.22, coat=.5)
        tube([(-.8+dx, .58+dy, 1.17+dz+s*.44), (-.8+dx+.03, .58+dy, 1.17+dz+s*.62)], .009, WOOD2, smooth=False)
    for x in (-1.6, 1.6):
        lathe(x, .45, 1.17, [(0, 0), (.09, 0), (.096, .025), (0, .025)], '#dff4ff', rough=.03, metal=.4)
        lathe(x, .45, 1.45, [(.11, 0), (.122, .015), (.108, .03)], '#eefaff', rough=.03, metal=.4)
        lathe(x, .45, 1.19, [(0, 0), (.094, 0), (.11, .24), (0, .24)], '#ffb000', rough=.08)
        tube([(x-.02, .45, 1.25), (x+.08, .45, 1.66)], .012, '#f0433a', smooth=False)
    for x in (-.72, .72):
        for d in (-.04, .04): tube([(x+d, -.66, 1.19), (x+d*.45, .02, 1.19)], .014, '#8a4a20', smooth=False)


floor(); walls(); windows(); cabinets(); hood_and_shelves(); fridge(); decor(); rug()
plant(-3.9, 2.75, 1.35); plant(7.4, 2.6, 1.25)
chair(-1.2, 1.3); chair(1.2, 1.3)
outside()
before = set(bpy.data.objects)
table()
front = set(bpy.data.objects)-before
D.sky()
D.light('AREA', (.5, -6.0, 5.0), 130, '#fff2e6', rot=(70, 0, 0), size=6.0)
D.light('AREA', (6.5, -1.0, 3.5), 60, '#bcd8ff', rot=(90, 0, 90), size=3.0)
D.run(front)
