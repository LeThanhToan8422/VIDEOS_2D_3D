"""Phòng khách nhà Việt có tiệc sinh nhật: blender -b -P nen_phong_khach.py -- <thư mục ra> <bo/phong_khach.json> [góc,...]
Mốc dàn cảnh: tường sau y=3.8, tường trái x=-6.0, tường phải x=6.2, sofa sau trái, tủ ti vi sau phải,
bàn tiệc tâm (1.25, 1.55) mặt cao 1.18, nhân vật đứng quanh y=0."""
import sys, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import do_nen as D
import do_trong_nha as T
import bpy

box, lathe, ball, tube, leaf, mesh, rnd = D.box, D.lathe, D.ball, D.tube, D.leaf, D.mesh, D.rnd
shine, text = T.shine, T.text
Y, XL, XR, CEIL = 3.8, -6.0, 6.2, 6.9
WHITE, GOLD, DARK, WOOD, WOOD2 = T.WHITE, T.GOLD, T.DARK, '#a8561f', '#6e3414'
PARTY = ('#f0433a', '#ffc21f', '#2f8fd0', '#3fbf5e', '#9a5ad8', '#ff6fa8')


def shell():
    y = -8.6                                                   # gạch men bóng, mạch vữa
    j = 0
    while y < Y:
        x = XL; i = 0
        while x < XR:
            box(x, min(XR, x+1.2)-.018, y, y+1.18, -.12, 0, '#f6e7cc' if (i+j) % 2 else '#eedab6', r=.006, rough=.14, noise=.08, scale=2.2)
            x += 1.2; i += 1
        y += 1.2; j += 1
    box(XL, XR, -8.6, Y, -.2, -.03, '#b79c78', r=0)
    T.wall(XL-.3, XR+.3, Y, CEIL, '#ffc978', holes=((-4.55, -1.55, 1.55, 4.55),))
    for x in (XL-.3, XR): box(x, x+.3, -9, Y, 0, CEIL, '#f4a860', r=0, rough=.8)
    for a, b in ((XL, -4.69), (-1.41, XR)):                    # ốp gỗ chân tường
        box(a, b, Y-.05, Y, .14, 1.0, '#c9762f', r=.01, rough=.35, noise=.2, stretch=(5, 1, .4))
        box(a, b, Y-.1, Y, 1.0, 1.1, WOOD2)
    box(XL, XR, Y-.1, Y, 0, .16, WOOD2)
    for x0, x1 in ((XL, XL+.1), (XR-.1, XR)): box(x0, x1, -9, Y, 0, 1.1, '#c9762f', r=.02)
    box(XL, XR, Y-.18, Y, 6.3, 6.6, WHITE, r=.08)


def window():
    a, b, c, d = -4.55, -1.55, 1.55, 4.55
    T.window(a, b, c, d, Y, bars=3, frame='#8c4a1c')
    for x in [a+k*.25 for k in range(1, 12)]: tube([(x, Y+.2, c), (x, Y+.2, d)], .014, '#f4f7f9', smooth=False)
    T.rod(-5.15, -.95, Y-.3, 4.82)
    T.curtain(-5.05, -4.0, Y-.3, 4.8, 1.2, '#1fa3a0', '#e8fff8'); T.curtain(-1.05, -2.1, Y-.3, 4.8, 1.2, '#1fa3a0', '#e8fff8')
    for x in (-4.84, -1.26): tube([(x-.22, Y-.42, 2.66), (x, Y-.5, 2.58), (x+.22, Y-.42, 2.66)], .045, GOLD, rough=.4)
    T.outside(-3.0)


def sofa():
    x0, x1, y0, y1 = -5.0, -1.55, 2.15, 3.55
    col, col2 = '#1f8fa8', '#2aabc4'
    for x in (x0+.2, x1-.2):
        for y in (y0+.2, y1-.2): tube([(x, y, 0), (x, y, .3)], .08, WOOD2, smooth=False)
    box(x0, x1, y0, y1, .24, .66, col, r=.12, rough=.75)
    box(x0, x1, y1-.35, y1, .5, 1.85, col, r=.18, rough=.75)
    for k in range(3):
        a = x0+.36+k*.91
        box(a, a+.89, y0-.04, y1-.3, .62, .9, col2, r=.11, rough=.8)
        box(a+.02, a+.87, y1-.58, y1-.28, .88, 1.78, col2, r=.14, rough=.8)
    for x in (x0, x1-.38): box(x, x+.38, y0-.08, y1, .26, 1.24, col, r=.17, rough=.75)
    for x, c, rot in ((-4.35, '#ffc21f', .22), (-2.2, '#f0433a', -.2)):
        o = box(x-.34, x+.34, 2.72, 2.95, .92, 1.56, c, r=.16, rough=.85); o.rotation_euler = (math.radians(-10), rot, 0)
    T.bear(-3.35, 2.55, .9, .7, '#e88aa8', '#ffdbe6')
    T.plant(-5.45, 2.9, 1.25, '#c2553a')


def cabinet():
    x0, x1, yf = 2.75, 5.6, 2.95
    box(x0, x1, yf, Y-.06, .2, 1.3, WOOD, r=.04, rough=.22, noise=.22, stretch=(.6, 4, 4))
    box(x0-.08, x1+.08, yf-.08, Y-.04, 1.3, 1.42, WOOD2, r=.03, rough=.18)
    for x in (x0+.15, x1-.15): box(x-.09, x+.09, yf+.08, yf+.3, 0, .22, WOOD2)
    for k in range(4):
        a = x0+.07+k*.69
        box(a, a+.65, yf-.04, yf, .3, 1.2, WOOD2, r=.02); box(a+.09, a+.56, yf-.06, yf-.03, .4, 1.1, '#b9682a', r=.02, rough=.2)
        ball(a+(.54 if k % 2 == 0 else .11), yf-.09, .75, .08, .08, .08, GOLD, metal=.85, rough=.25)
    # ti vi
    box(3.15, 5.2, 3.35, 3.47, 1.64, 2.82, '#171a22', r=.04, rough=.15)
    box(3.22, 5.13, 3.335, 3.35, 1.71, 2.75, '#2a5f9a', r=0, rough=.05, emit=.35)
    for k, (dx, w, h) in enumerate(((.1, .5, .55), (.5, .7, .4), (1.1, .65, .7))):
        mesh([(3.22+dx, 3.32-k*.002, 1.71), (3.22+dx+w, 3.32-k*.002, 1.71), (3.22+dx+w/2, 3.32-k*.002, 1.71+h)], [(0, 1, 2)], ('#3fae5e', '#2f8a58', '#4cc46a')[k], emit=.4)
    ball(4.7, 3.32, 2.5, .2, .02, .2, '#ffd23f', emit=1.0)
    tube([(4.18, 3.42, 1.66), (4.18, 3.42, 1.45)], .06, DARK, smooth=False); box(3.8, 4.55, 3.2, 3.55, 1.42, 1.47, DARK)
    # lọ hoa, khung ảnh
    lathe(2.95, 3.2, 1.42, [(0, 0), (.13, 0), (.22, .18), (.19, .4), (.09, .52), (.12, .62)], **shine('#2f7fd0'))
    for k in range(9):
        a = k*2.4; px, pz = 2.95+math.cos(a)*.24*(k % 3+1)/2.2, 2.2+(k % 4)*.13
        tube([(2.95, 3.2, 1.95), (px, 3.2+math.sin(a)*.08, pz)], .012, '#2f7a2a')
        for i in range(5): ball(px+math.cos(i*1.256)*.07, 3.13, pz+math.sin(i*1.256)*.07, .09, .05, .09, PARTY[(0, 1, 5)[k % 3]], rough=.5)
        ball(px, 3.1, pz, .07, .06, .07, '#ffe27a')
    box(5.28, 5.56, 3.2, 3.27, 1.42, 1.85, GOLD, r=.02, metal=.7, rough=.3); box(5.31, 5.53, 3.18, 3.2, 1.46, 1.81, '#bfe6ff', r=0)
    ball(5.42, 3.16, 1.65, .12, .02, .12, '#ffd0a0'); ball(5.42, 3.16, 1.52, .17, .02, .13, '#f0433a')
    # kệ kính bày ly chén
    for z in (3.15, 3.95):
        box(3.0, 5.45, 3.5, Y, z, z+.08, WOOD2, r=.02)
        x = 3.22
        k = int(z*3)
        while x < 5.3:
            c = ('#fffaf0', '#2f8fd0', '#ffc21f', '#f0604a', '#2fae8a')[k % 5]
            if k % 3 == 0: lathe(x, 3.63, z+.08, [(0, 0), (.1, 0), (.14, .12), (.13, .28), (.07, .36), (.09, .42)], **shine(c))
            elif k % 3 == 1:
                lathe(x, 3.63, z+.08, [(0, 0), (.09, 0), (.1, .2), (.085, .2), (.075, .03), (0, .03)], **shine(c))
                tube([(x+.09, 3.63, z+.24), (x+.17, 3.63, z+.19), (x+.09, 3.63, z+.13)], .016, c)
            else: lathe(x, 3.7, z+.3, [(0, 0), (.16, 0), (.2, .03), (.16, .04), (0, .02)], **shine(c)).rotation_euler = (math.radians(80), 0, 0)
            x += .39; k += 1


def frame(a, b, c, d, y=Y):
    box(a-.09, b+.09, y-.09, y, c-.09, d+.09, GOLD, r=.035, metal=.7, rough=.28); box(a, b, y-.1, y-.09, c, d, '#8fd4ff', r=0, rough=.5)


def decor():
    # tranh phong cảnh đồng lúa
    a, b, c, d = 3.45, 5.15, 4.58, 5.4
    frame(a, b, c, d)
    box(a, b, Y-.115, Y-.1, c, c+.45, '#e8c22f', r=0); box(a, b, Y-.12, Y-.115, c, c+.18, '#4cae2e', r=0)
    for x, w, h in ((a+.1, .8, .42), (a+.65, .9, .3)): mesh([(x, Y-.118, c+.45), (x+w, Y-.118, c+.45), (x+w/2, Y-.118, c+.45+h)], [(0, 1, 2)], '#2f8a58')
    ball(b-.35, Y-.12, d-.25, .25, .02, .25, '#ff7a1f', emit=.5)
    # đồng hồ quả lắc
    lathe(5.75, Y-.06, 4.7, [(0, -.05), (.34, -.03), (.38, .02), (.38, .04)], **shine(WOOD2)).rotation_euler = (math.pi/2, 0, 0)
    ball(5.75, Y-.1, 4.7, .6, .03, .6, WHITE)
    tube([(5.75, Y-.13, 4.7), (5.75, Y-.13, 4.9)], .02, DARK, smooth=False); tube([(5.75, Y-.14, 4.7), (5.89, Y-.14, 4.62)], .026, DARK, smooth=False)
    box(5.6, 5.9, Y-.1, Y, 3.7, 4.35, WOOD2, r=.04); tube([(5.75, Y-.12, 4.3), (5.82, Y-.12, 3.9)], .015, GOLD, smooth=False, metal=.9); ball(5.82, Y-.13, 3.86, .16, .06, .16, GOLD, metal=.9, rough=.2)
    # lịch treo tường
    box(2.1, 2.65, Y-.04, Y, 2.7, 3.55, WHITE, r=.01); box(2.1, 2.65, Y-.05, Y-.04, 3.22, 3.55, '#e8252c', r=0)
    text('31', 2.375, Y-.06, 2.97, .3, '#e8252c', emit=.1)
    # chữ chúc mừng: mỗi chữ một thẻ treo trên dây
    s = 'CHÚC MỪNG SINH NHẬT'
    n = len(s)
    for i, ch in enumerate(s):
        x = -.62+i*.208; z = 4.62+.22*((i-(n-1)/2)/(n/2))**2
        if ch == ' ': continue
        o = box(x-.098, x+.098, Y-.12, Y-.09, z-.19, z+.19, PARTY[(i*5) % 6], r=.012, emit=.1)
        ball(x, Y-.125, z+.16, .03, .02, .03, WHITE)
        text(ch, x, Y-.14, z-.01, .21, WHITE, emit=.45)
    tube([(-.78, Y-.1, 5.07), (1.25, Y-.1, 4.78), (3.3, Y-.1, 5.07)], .012, DARK)
    # hai dây cờ tam giác
    for x0, x1, z, sag, y in ((-6.0, .4, 6.2, .65, Y-.45), (.4, 6.2, 6.25, .6, Y-.45)):
        n = int((x1-x0)/.42)
        pts = [(x0+(x1-x0)*k/n, y, z-sag*4*(k/n)*(1-k/n)) for k in range(n+1)]
        tube(pts, .014, WHITE)
        for k in range(n):
            (ax, _, az), (bx, _, bz) = pts[k], pts[k+1]
            mesh([(ax+.04, y-.02, az-.01), (bx-.04, y-.02, bz-.01), ((ax+bx)/2, y-.02, (az+bz)/2-.42)], [(0, 2, 1)], PARTY[k % 6], rough=.45, emit=.08)


def balloon(x, y, z, col, to, s=1.0):
    ball(x, y, z, .62*s, .58*s, .76*s, col, rough=.12, coat=.8)
    lathe(x, y, z-.43*s, [(.0, 0), (.07*s, 0), (.02*s, .07*s)], col, rough=.2)
    tube([(x, y, z-.43*s), (x+.1, y, (z+to[2])/2), to], .007, '#fff6e0')


def balloons():
    for cx, y, base in ((-5.0, 1.8, (-4.95, 2.3, 1.2)), (5.45, 1.6, (5.5, 2.0, .1))):
        for k, (dx, dz, dy) in enumerate(((0, .5, 0), (-.38, .05, -.1), (.36, .1, .05), (-.05, -.28, -.22))):
            balloon(cx+dx, y+dy, (3.75 if cx < 0 else 3.3)+dz, PARTY[(k*2+int(cx+9)) % 6], base)
    for x, y, c in ((-4.6, .9, '#ffc21f'), (4.6, .7, '#9a5ad8')):                      # bóng rơi trên sàn
        ball(x, y, .3, .62, .62, .6, c, rough=.12, coat=.8)


def table():
    cx, cy, z = 1.25, 1.55, 1.18
    x0, x1, y0, y1 = cx-1.35, cx+1.35, cy-.55, cy+.55
    for x in (x0+.14, x1-.14):
        for y in (y0+.14, y1-.14): lathe(x, y, 0, [(0, 0), (.07, 0), (.055, .15), (.085, .3), (.055, .45), (.075, .8), (.09, 1.05)], WOOD2, rough=.3)
    box(x0, x1, y0, y1, z-.1, z, WOOD, r=.04, rough=.2)
    # khăn trải bàn rủ, viền lượn
    box(x0-.04, x1+.04, y0-.04, y1+.04, z, z+.025, '#fff6ee', r=.008, rough=.8)
    n = 90; v = []
    for i in range(n+1):
        x = x0-.04+(x1-x0+.08)*i/n; w = math.sin(i*.7)*.035
        v += [(x, y0-.045, z+.02), (x, y0-.06+w, z-.2), (x, y0-.07+w*1.6, z-.46-.07*abs(math.sin(i*math.pi/6)))]
    mesh(v, [(i*3+k, i*3+k+1, i*3+k+4, i*3+k+3) for i in range(n) for k in (0, 1)], '#fff6ee', smooth=True, rough=.8)
    for i in range(15):
        ball(x0+.08+i*.18, y0-.1, z-.25, .09, .03, .09, PARTY[5 if i % 2 else 0], rough=.6)
    z += .025
    # bánh kem hai tầng
    bx, by = cx+.05, cy-.02
    lathe(bx, by, z, [(0, 0), (.22, 0), (.08, .04), (.07, .1), (.56, .14), (.57, .17), (0, .17)], GOLD, metal=.8, rough=.22)
    for base, r, h, col in ((.17, .48, .3, '#ffd9e4'), (.47, .34, .27, '#fff3d0')):
        lathe(bx, by, z+base, [(r, 0), (r, h-.04), (r-.04, h), (0, h)], col, rough=.45)
        lathe(bx, by, z+base+.05, [(r+.006, 0), (r+.006, .05)], '#f0607a', rough=.3)
        for k in range(int(r*44)):
            a = k*math.tau/int(r*44)
            ball(bx+math.cos(a)*(r-.02), by+math.sin(a)*(r-.02), z+base+h-.02, .1, .1, .09, '#ff6fa0', rough=.4)
            ball(bx+math.cos(a)*(r-.005), by+math.sin(a)*(r-.005), z+base+h-.09-.04*(k % 2), .05, .05, .12, '#ff6fa0', rough=.4)
    for k in range(6):
        a = k*math.tau/6+.3; x, y = bx+math.cos(a)*.21, by+math.sin(a)*.21
        ball(bx+math.cos(a+.5)*.25, by+math.sin(a+.5)*.25, z+.78, .11, .11, .11, '#e8252c', rough=.15, coat=.6)
        tube([(x, y, z+.72), (x, y, z+1.02)], .022, PARTY[(2, 3, 4)[k % 3]], smooth=False)
        ball(x, y, z+1.09, .06, .06, .12, '#ffb21f', emit=6.0)
    D.light('POINT', (bx, by-.25, z+1.3), 8, '#ffbe60', size=.1)
    # đĩa trái cây, bánh kẹo, ly nước ngọt, chai
    fx, fy = cx-.92, cy
    lathe(fx, fy, z, [(0, 0), (.18, 0), (.33, .1), (.35, .12), (.3, .11), (0, .05)], **shine('#2fae9a'))
    for dx, dy, dz, c, s in ((-.14, 0, .16, '#e82f28', .23), (.13, .04, .16, '#ff8c14', .23), (0, -.12, .15, '#8cc63a', .22), (.01, .08, .17, '#ffc61a', .22), (0, -.01, .32, '#e82f28', .2)):
        ball(fx+dx, fy+dy, z+dz, s, s, s*.93, c, rough=.22, coat=.5)
    for x, y, c in ((cx-.5, y0+.14, '#ffb000'), (cx+.66, y0+.15, '#e8452c'), (cx+1.18, cy+.12, '#7a3010')):
        lathe(x, y, z, [(0, 0), (.085, 0), (.11, .27), (0, .27)], c, rough=.08)
        lathe(x, y, z+.27, [(.11, 0), (.117, .02), (.108, .025)], '#eefaff', rough=.03, metal=.4)
        tube([(x-.02, y, z+.08), (x+.08, y, z+.47)], .012, '#f0433a', smooth=False)
    lathe(cx+.95, cy+.25, z, [(0, 0), (.13, 0), (.14, .45), (.05, .6), (.045, .72), (0, .72)], '#2f9a4a', rough=.08, coat=.6)
    lathe(cx+.95, cy+.25, z+.18, [(.143, 0), (.143, .2)], '#f4f7fb'); lathe(cx+.95, cy+.25, z+.72, [(.06, 0), (.06, .06), (0, .06)], '#e8252c')
    px = cx+.98; py = cy-.22
    lathe(px, py, z, [(0, 0), (.2, 0), (.3, .04), (.31, .05), (0, .025)], **shine('#ffd23f'))
    for k in range(14):
        a = k*2.4; q = .04+(k % 4)*.055
        ball(px+math.cos(a)*q, py+math.sin(a)*q, z+.07+(k < 4)*.07, .11, .09, .07, ('#c9762f', '#e0a050', '#f0607a', '#7a4a20')[k % 4], rough=.5)
    for x, y, c, c2, w in ((2.95, 1.65, '#2f8fd0', '#ffc21f', .62), (3.0, 1.62, '#f0433a', '#fff1dc', .42), (-.45, 1.9, '#9a5ad8', '#3fbf5e', .5)):   # hộp quà
        zz = .62 if w == .42 else 0
        box(x-w/2, x+w/2, y-w/2, y+w/2, zz, zz+w, c, r=.03, rough=.35)
        box(x-.05, x+.05, y-w/2-.006, y+w/2+.006, zz, zz+w+.006, c2, r=.004); box(x-w/2-.006, x+w/2+.006, y-.05, y+.05, zz, zz+w+.005, c2, r=.004)
        for sg in (-1, 1): tube([(x, y, zz+w), (x+sg*.17, y, zz+w+.13), (x+sg*.15, y, zz+w+.01), (x, y, zz+w)], .028, c2)


def floor_things():
    for r, z, c in ((2.3, .008, '#c8302e'), (2.02, .014, '#ffe6b0'), (1.82, .019, '#e8584a'), (1.3, .023, '#f08a5a')):     # thảm
        lathe(-.6, .35, 0, [(r, 0), (r-.01, z), (0, z)], c, n=72, rough=.95, noise=.12, scale=14.0)
    for k in range(120):                                       # hoa giấy
        x, y = rnd.uniform(-4.6, 4.8), rnd.uniform(-2.4, 2.4)
        o = box(x-.045, x+.045, y-.024, y+.024, .024, .03, rnd.choice(PARTY), r=0); o.rotation_euler = (0, 0, rnd.uniform(0, 3.1))
    # quạt đứng
    x, y = -5.25, .9
    lathe(x, y, 0, [(0, 0), (.42, 0), (.38, .08), (.1, .14), (0, .14)], '#2f8fd0', rough=.25)
    tube([(x, y, .1), (x, y, 1.9)], .05, '#c9ced6', smooth=False, metal=.9, rough=.2)
    ball(x, y, 2.02, .36, .36, .36, '#2f8fd0', rough=.25)
    for r, yy in ((.62, -.3), (.62, -.12), (.42, -.33), (.22, -.35)):
        tube([(x+math.cos(k*math.tau/16)*r, y+yy, 2.02+math.sin(k*math.tau/16)*r) for k in range(17)], .014, '#dfe6ee', metal=.8, rough=.25)
    for k in range(20):
        a = k*math.tau/20; tube([(x, y-.36, 2.02), (x+math.cos(a)*.62, y-.3, 2.02+math.sin(a)*.62)], .006, '#dfe6ee', smooth=False, metal=.8)
    for k in range(3):
        a = k*math.tau/3+.4; o = ball(x+math.cos(a)*.27, y-.22, 2.02+math.sin(a)*.27, .5, .05, .27, '#8fd4ff', rough=.15); o.rotation_euler = (0, -a, 0)


def foreground():
    """đồ sát máy ở hai góc dưới, ngoài chỗ đứng"""
    x, y = -3.8, -2.15
    box(x-.3, x+.3, y-.3, y+.3, 0, .52, '#f0433a', r=.04, rough=.35); box(x-.05, x+.05, y-.31, y+.31, 0, .53, '#ffc21f', r=.005); box(x-.31, x+.31, y-.05, y+.05, 0, .525, '#ffc21f', r=.005)
    for sg in (-1, 1): tube([(x, y, .52), (x+sg*.2, y, .7), (x+sg*.17, y, .54), (x, y, .52)], .035, '#ffc21f')
    balloon(3.95, -2.0, .72, '#2f8fd0', (4.1, -2.0, 0), .8)


shell(); window(); sofa(); cabinet(); decor(); balloons(); table(); floor_things()
before = set(bpy.data.objects)
foreground()
front = set(bpy.data.objects)-before
D.sky()
D.light('AREA', (.5, -6.0, 5.0), 140, '#fff2e6', rot=(70, 0, 0), size=6.0)
D.light('AREA', (5.6, -1.0, 3.5), 45, '#bcd8ff', rot=(90, 0, 90), size=3.0)
D.light('POINT', (0, 1.0, 5.6), 60, '#ffd9a0', size=.4)
T.run(front)
