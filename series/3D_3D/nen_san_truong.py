"""Sân trường nắng: blender -b -P nen_san_truong.py -- <thư mục ra> <bo/san_truong.json> [góc,...]
Mốc dàn cảnh: sân z=0, dãy lớp bên trái mặt tiền x=-7.2 chạy vào xa theo +y, dãy chính chắn cuối sân y=24,
cổng trường y=21, x 2..7, xà nhảy cao và nệm ở bên phải (x 3..6.6, y 2.6..4.4), nhân vật đứng quanh y=0.
File json có khoá "goc" thì chỉ lấy phần đó làm danh sách góc máy."""
import sys, math, json, pathlib, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import do_nen as D
import bpy
from mathutils import Matrix, Vector

box, lathe, ball, tube, leaf, mesh, rnd = D.box, D.lathe, D.ball, D.tube, D.leaf, D.mesh, D.rnd
WHITE, DARK, GOLD, WOOD, WOOD2 = '#fffaf0', '#2b2f3c', '#f2b530', '#d18434', '#8c4f1f'
YELLOW, TRIM, SHUT, ROOF = '#ffc83a', '#fff4dc', '#1f8a72', '#d8472c'
FONT = bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')


def shine(col): return dict(col=col, rough=.18, coat=.4)


def text(s, x, y, z, size, col, emit=.3):
    cu = bpy.data.curves.new('f', 'FONT'); cu.body = s; cu.font = FONT; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .02
    cu.materials.append(D.mat(col, emit=emit))
    o = bpy.data.objects.new('f', cu); D.SC.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (math.pi/2, 0, 0); return o


def place(build, origin, turn):
    """dựng ở gốc toạ độ (mặt tiền quay -y) rồi đặt cả cụm vào chỗ, xoay quanh trục đứng"""
    before = set(bpy.data.objects); build()
    m = Matrix.Translation(Vector(origin)) @ Matrix.Rotation(turn, 4, 'Z')
    for o in set(bpy.data.objects)-before: o.matrix_world = m @ o.matrix_basis


# ---------------------------------------------------------------- cây lá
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
        o = mesh(v, f, col, smooth=False, rough=.45); _clumps[col] = o.data; bpy.data.objects.remove(o)
    return _clumps[col]


def puff(x, y, z, s, col, core=True):
    if core: ball(x, y, z, .55*s, .55*s, .45*s, col, rough=.7)
    o = bpy.data.objects.new('la', clump(col)); D.SC.collection.objects.link(o); o.location = (x, y, z); o.scale = (s,)*3
    o.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))


def foliage(x, y, z, s, n, cols=('#4cbb2f', '#7fd43a', '#2f9636')):
    for k in range(n):
        puff(x+rnd.uniform(-.55, .55)*s, y+rnd.uniform(-.45, .45)*s, z+rnd.uniform(-.3, .55)*s, .95*s, cols[k % len(cols)])


def phuong(x, y, h, s=1.0):
    """cây phượng: thân xù, cành xoè ngang, tán rộng dẹt, hoa đỏ từng chùm"""
    br = '#7a4a2a'
    tube([(x, y, 0), (x+.15*s, y, h*.35), (x-.1*s, y, h*.62)], .3*s, br, noise=.3, scale=8.0, rough=.9)
    for k in range(6): a = k*1.05; tube([(x, y, .35), (x+math.cos(a)*.6*s, y+math.sin(a)*.5*s, 0)], .09*s, br, rough=.9)
    tips = ((-2.3, -.3, 1.0), (-1.1, .5, 1.55), (.2, -.2, 1.8), (1.4, .4, 1.5), (2.4, -.2, .9))
    for dx, dy, dz in tips:
        tube([(x-.05*s, y, h*.55), (x+dx*.45*s, y+dy*.5*s, h*.62+dz*.75*s), (x+dx*s, y+dy*s, h*.62+dz*s)], .1*s, br, rough=.9)
    for dx, dy, dz in tips+((-1.7, -.6, 1.2), (-.4, -.7, 1.3), (.8, -.6, 1.2), (1.9, -.5, 1.1), (0, .6, 2.0)):
        cx, cy, cz = x+dx*s, y+dy*s, h*.62+dz*s
        for k in range(7):
            puff(cx+rnd.uniform(-.8, .8)*s, cy+rnd.uniform(-.5, .5)*s, cz+rnd.uniform(-.22, .3)*s, .95*s, rnd.choice(('#3f9e2c', '#62bb33', '#2c8532')))
        for k in range(6):
            puff(cx+rnd.uniform(-.85, .85)*s, cy+rnd.uniform(-.8, .25)*s, cz+rnd.uniform(-.1, .55)*s, .62*s, rnd.choice(('#f5261c', '#ff4a1c', '#ff6a22')), core=False)
    lathe(x, y, 0, [(1.05*s, 0), (1.15*s, 0), (1.15*s, .34), (1.05*s, .36), (.98*s, .3)], '#e8e0d0', rough=.8)
    lathe(x, y, 0, [(1.02*s, .24), (0, .26)], '#8a5a34', rough=.95, noise=.3, scale=12.0)


def petals(cx, cy, r, n):
    for k in range(n):
        a, q = rnd.uniform(0, math.tau), r*math.sqrt(rnd.random())
        x, y = cx+math.cos(a)*q, cy+math.sin(a)*q
        leaf((x, y, .012), (rnd.uniform(-1, 1), rnd.uniform(-1, 1), .02), rnd.uniform(.07, .13), .07, rnd.choice(('#f5261c', '#ff4a1c', '#ff6a22', '#e8a22b')), droop=.04)


# ---------------------------------------------------------------- dãy lớp có hành lang
def shutters(x, z, w, h):
    box(x, x+w, 1.34, 1.42, z, z+h, TRIM, r=.03)
    box(x+.07, x+w-.07, 1.31, 1.35, z+.07, z+h-.07, '#2f4a68', r=0, rough=.1)
    box(x+w/2-.03, x+w/2+.03, 1.28, 1.32, z+.07, z+h-.07, TRIM, r=0)
    for sg in (0, 1):
        a = x-.34 if sg == 0 else x+w+.02
        box(a, a+.32, 1.3, 1.4, z, z+h, SHUT, r=.02)
        for k in range(5): box(a+.05, a+.27, 1.28, 1.31, z+.14+k*(h-.28)/5, z+.19+k*(h-.28)/5, '#2fae8a', r=0)


def door(x):
    box(x, x+1.15, 1.32, 1.42, 0, 2.35, TRIM, r=.03)
    for k in (0, 1):
        a = x+.08+k*.5
        box(a, a+.48, 1.28, 1.33, .08, 2.25, SHUT, r=.02)
        for z0, z1 in ((.22, 1.0), (1.15, 2.1)): box(a+.08, a+.4, 1.25, 1.29, z0, z1, '#2fae8a', r=.02)
        ball(a+(.4 if k == 0 else .08), 1.24, 1.1, .07, .07, .07, GOLD, metal=.8)


def block(n, floors, bay=3.0, fh=3.0, names=True):
    """n gian, mặt tiền quay -y: cột ở y=0, tường lùi y=1.4"""
    L = n*bay
    box(0, L, 1.42, 4.2, 0, floors*fh, YELLOW, r=.02, rough=.85, noise=.05, scale=1.2)
    box(-.1, L+.1, -.25, 1.42, -.05, .22, '#d8cbb4', r=.03)
    for f in range(floors):
        z = f*fh+.22
        for i in range(n):
            a = i*bay
            door(a+.25); shutters(a+1.95, z+.75, .62, 1.3)
            if names and f < floors:
                box(a+.45, a+1.2, 1.29, 1.33, z+2.42, z+2.68, '#1f5fa8', r=.02)
                text('%dA%d' % (f+1, i % 6+1), a+.82, 1.27, z+2.55, .2, WHITE, emit=.5)
        if f:
            box(-.05, L+.05, -.18, 1.42, f*fh-.02, f*fh+.22, TRIM, r=.04)
            box(0, L, -.14, .02, z+.95, z+1.05, SHUT, r=.03)
            k = .12
            while k < L:
                lathe(k, -.06, z, [(.045, 0), (.085, .3), (.035, .55), (.055, .95)], TRIM, n=10); k += .36
        box(-.05, L+.05, -.16, .2, (f+1)*fh-.34, (f+1)*fh-.02, YELLOW, r=.04)          # dầm
        for i in range(n+1):
            x = i*bay
            box(x-.17, x+.17, -.17, .17, f*fh, (f+1)*fh, YELLOW, r=.06, rough=.8)
            box(x-.23, x+.23, -.23, .23, f*fh+.2, f*fh+.42, TRIM, r=.04)
            box(x-.23, x+.23, -.23, .23, (f+1)*fh-.5, (f+1)*fh-.34, TRIM, r=.04)
    H = floors*fh
    box(-.3, L+.3, -.35, 4.4, H, H+.24, TRIM, r=.05)
    v = [(-.5, -.6, H+.24), (L+.5, -.6, H+.24), (L+.5, 2.0, H+1.7), (-.5, 2.0, H+1.7), (-.5, 4.6, H+.24), (L+.5, 4.6, H+.24)]
    mesh(v, [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)], ROOF, rough=.35, noise=.12, scale=4.0)
    k = -.4
    while k < L+.45:
        tube([(k, -.6, H+.29), (k, 2.0, H+1.75)], .055, '#b83520', smooth=False, rough=.35); k += .42
    tube([(-.5, 2.0, H+1.75), (L+.5, 2.0, H+1.75)], .12, '#b83520', smooth=False)


def buildings():
    place(lambda: block(9, 2), (-7.4, -4.0, 0), math.pi/2)
    place(lambda: block(5, 3, names=False), (-12.0, 25.0, 0), 0)
    before = set(bpy.data.objects)                             # khối sảnh giữa: biển tên, đồng hồ, khẩu hiệu
    box(-5.0, 1.0, 24.4, 25.0, 9.2, 10.7, YELLOW, r=.06)
    mesh([(-5.4, 24.3, 10.7), (1.4, 24.3, 10.7), (-2.0, 24.3, 12.3), (-5.4, 25.2, 10.7), (1.4, 25.2, 10.7), (-2.0, 25.2, 12.3)],
         [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], ROOF, rough=.35)
    box(-4.8, .8, 24.3, 24.42, 9.4, 10.5, '#c22f28', r=.08)
    text('TRƯỜNG TIỂU HỌC\nHOA PHƯỢNG', -2.0, 24.25, 9.95, .46, '#ffe25a', emit=.7)
    lathe(-2.0, 24.2, 11.3, [(0, 0), (.52, 0), (.52, .08), (0, .1)], TRIM).rotation_euler = (math.pi/2, 0, 0)
    for dx, dz in ((0, .34), (.24, 0)): tube([(-2.0, 24.06, 11.3), (-2.0+dx, 24.06, 11.3+dz)], .035, DARK, smooth=False)
    box(-6.6, 2.6, 24.6, 24.75, 5.85, 6.55, '#c22f28', r=.05)
    text('THI ĐUA DẠY TỐT - HỌC TỐT', -2.0, 24.55, 6.2, .42, WHITE, emit=.6)
    for o in set(bpy.data.objects)-before: o.location.x -= 1.2


def gate():
    y = 21.0
    for x in (2.25, 6.8):
        box(x-.4, x+.4, y-.42, y+.42, 0, 4.0, YELLOW, r=.08)
        box(x-.52, x+.52, y-.55, y+.55, 4.0, 4.28, TRIM, r=.06); box(x-.5, x+.5, y-.52, y+.52, 0, .4, '#d8cbb4', r=.05)
        ball(x, y, 4.55, .5, .5, .5, ROOF, rough=.25)
    box(2.0, 7.05, y-.16, y+.16, 4.25, 5.4, '#1f5fa8', r=.14)
    text('CỔNG TRƯỜNG\nHOA PHƯỢNG', 4.52, y-.2, 4.83, .45, WHITE, emit=.7)
    for x0 in (2.7, 4.95):                                     # hai cánh sắt mở hé
        for k in range(8):
            x = x0+k*.2
            tube([(x, y, .12), (x, y, 2.6+.3*math.sin(math.pi*k/7))], .033, '#2f6fa8', smooth=False, metal=.6)
            ball(x, y, 2.68+.3*math.sin(math.pi*k/7), .1, .1, .15, GOLD, metal=.8)
        for z in (.35, 2.2): tube([(x0, y, z), (x0+1.4, y, z)], .045, '#2f6fa8', smooth=False, metal=.6)
    box(7.2, 11.1, y, y+.3, 0, 2.0, '#ffb04a', r=.05); box(7.15, 11.15, y-.05, y+.35, 2.0, 2.15, TRIM, r=.04)
    # tường rào phải
    for k in range(-6, 17):
        yy = k*1.3
        if yy > 20.4: break
        box(11.1, 11.4, yy, yy+.3, 0, 2.2, TRIM, r=.04); box(11.14, 11.36, yy+.3, yy+1.3, 0, .9, '#ffb04a', r=.02)
        for j in range(4): tube([(11.25, yy+.45+j*.23, .9), (11.25, yy+.45+j*.23, 1.95)], .03, '#2f6fa8', smooth=False, metal=.6)
        tube([(11.25, yy+.3, 1.75), (11.25, yy+1.3, 1.75)], .03, '#2f6fa8', smooth=False, metal=.6)
    box(11.4, 40, 21.0, 21.3, 0, 2.0, '#ffb04a', r=.05)


def beyond():
    """ngoài cổng và sau tường: nhà phố và cây"""
    for k, (c, r) in enumerate((('#7fd6c4', '#d8472c'), ('#ff9478', '#33508c'), ('#b79cf0', '#d8472c'), ('#86c8ff', '#e2671a'))):
        x, y = 4.0+k*4.6, 36+(k % 2)*2
        box(x, x+4.2, y, y+2, 0, 4.0+(k % 3), c, r=.05, emit=.15)
        box(x-.2, x+4.4, y-.3, y+2.3, 4.0+(k % 3), 4.5+(k % 3), r, r=.15)
        for i in range(3):
            for z in (.8, 2.5): box(x+.4+i*1.25, x+1.2+i*1.25, y-.06, y, z, z+1.0, WHITE, r=.03, emit=.3)
    for k in range(26):
        x = -14+k*1.9
        foliage(x, rnd.uniform(42, 48), rnd.uniform(4.5, 7.0), 3.0, 4)
    for y in (2.0, 8.0, 14.5):
        tube([(13.2, y, 0), (13.3, y, 2.8)], .2, '#8a5628'); foliage(13.2, y, 3.4, 2.0, 18)


def ground():
    for j in range(-24, 30):                                    # gạch sân đỏ nâu
        for i in range(-12, 16):
            x, y = i*.8, j*.8
            if x < -7.6 or x > 11: continue
            box(x, x+.785, y, y+.785, -.2, 0, rnd.choice(('#d9925f', '#cf8556', '#e09c68', '#c87c52')), r=.02, rough=.55, noise=.16, scale=4.0)
    box(-8, 11.4, 23.2, 30, -.21, -.004, '#d08a5a', r=0, rough=.7)
    box(-45, 45, -25, 90, -.6, -.3, '#a8b06a', r=0, rough=.8)
    for x in (-5.0, -3.9, 1.35):                               # vạch chạy dẫn mắt vào xa
        box(x-.04, x+.04, -8, 17, .001, .005, WHITE, r=0, rough=.7)
    for y in (3.2, 17.0): box(-5.0, 1.35, y-.04, y+.04, .001, .006, WHITE, r=0)
    for k in range(64):                                        # vòng tròn giữa sân
        a = k/64*math.tau; b = (k+1)/64*math.tau
        tube([(-1.8+2.3*math.cos(a), 9+2.3*math.sin(a), .004), (-1.8+2.3*math.cos(b), 9+2.3*math.sin(b), .004)], .035, '#ffd23f', smooth=False)
    for k in range(800):
        x, y = rnd.uniform(-7, 9), rnd.uniform(-8, 5)
        ball(x, y, .006, rnd.uniform(.02, .06), rnd.uniform(.02, .05), .016, rnd.choice(('#a8684a', '#f0c29a', '#8f6a52', '#d8d0c4')), rough=.8)
    for k in range(18):
        x, y = rnd.uniform(-6, 7), rnd.uniform(-7, 6); pts = [(x, y, .004)]
        for i in range(4): x += rnd.uniform(-.16, .22); y += rnd.uniform(-.14, .14); pts.append((x, y, .004))
        tube(pts, .005, '#8a4a34', smooth=False)


def flag():
    x, y = 0.15, 13.0
    for k, r in enumerate((1.25, .9, .55)):
        lathe(x, y, k*.18, [(0, 0), (r, 0), (r, .16), (r-.04, .18), (0, .18)], ('#d8cbb4', '#fff4dc', '#d8cbb4')[k], rough=.7)
    tube([(x, y, .5), (x, y, 8.0)], .065, '#dfe4ea', smooth=False, metal=.8, rough=.25)
    ball(x, y, 8.08, .22, .22, .22, GOLD, metal=.9, rough=.2)
    n, m, w, h, z0 = 24, 8, 2.5, 1.65, 6.25
    wave = lambda t: math.sin(t*7.5)*.14*t
    v = [(x+.07+w*i/n, y+wave(i/n), z0+h*j/m-.18*(i/n)**2) for j in range(m+1) for i in range(n+1)]
    f = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)]
    mesh(v, f, '#e0201c', smooth=True, rough=.55, emit=.2)
    pts = []
    for k in range(10):
        a = math.pi/2+k*math.pi/5; r = .5 if k % 2 == 0 else .2
        dx = w/2+r*math.cos(a); t = dx/w
        pts.append((x+.07+dx, y+wave(t)-.1, z0+h/2+r*math.sin(a)-.18*t*t))
    cx, cy, cz = x+.07+w/2, y+wave(.5)-.1, z0+h/2-.045
    mesh(pts+[(cx, cy, cz)], [(10, k, (k+1) % 10) for k in range(10)], '#ffd814', emit=.6)
    foliage(x-1.5, y-.3, .25, .5, 5); foliage(x+1.5, y-.3, .25, .5, 5)


def high_jump():
    y = 3.1
    box(3.2, 6.7, 3.35, 4.9, 0, .5, '#1f6fd0', r=.16, rough=.45)
    box(3.22, 6.68, 3.37, 4.88, .5, .66, '#e8362c', r=.08, rough=.5)
    for x in (3.9, 4.7, 5.5): box(x, x+.09, 3.33, 3.37, .04, .48, '#fffaf0', r=.01)
    for x in (3.15, 6.55):
        lathe(x, y, 0, [(0, 0), (.27, 0), (.27, .08), (.07, .14), (0, .14)], DARK, metal=.5)
        tube([(x, y, .1), (x, y, 2.15)], .045, '#dfe4ea', smooth=False, metal=.8, rough=.25)
        for k in range(8): lathe(x, y, .55+k*.19, [(.05, 0), (.053, .05)], '#e8362c')
        box(x-.07, x+.07, y-.07, y+.02, 1.5, 1.6, DARK, r=.02)
    for k in range(10):
        a = 3.15+k*.34
        tube([(a, y-.07, 1.6), (a+.34, y-.07, 1.6)], .032, '#e8362c' if k % 2 else WHITE, smooth=False)


def bench(x, y, turn=0.0):
    def build():
        for z, d in ((.55, 0), (.55, .17)): box(-.9, .9, -.2+d, -.05+d, z, z+.08, WOOD, r=.025, noise=.18, stretch=(.6, 5, 5))
        for z in (.82, 1.04): box(-.9, .9, .16, .23, z, z+.16, WOOD, r=.025, noise=.18, stretch=(.6, 5, 5))
        for sx in (-.75, .75): tube([(sx, -.18, 0), (sx, -.14, .55), (sx, .14, .6), (sx, .22, 1.15)], .045, DARK, smooth=False, metal=.6)
    place(build, (x, y, 0), turn)


def bag(x, y, z, col, s=1.0):
    box(x-.27*s, x+.27*s, y-.15*s, y+.15*s, z, z+.55*s, col, r=.14*s, rough=.45)
    box(x-.21*s, x+.21*s, y-.21*s, y-.13*s, z+.04*s, z+.28*s, col, r=.06*s, rough=.3)
    tube([(x-.19*s, y-.22*s, z+.27*s), (x+.19*s, y-.22*s, z+.27*s)], .012*s, GOLD, smooth=False, metal=.6)
    tube([(x-.1*s, y, z+.53*s), (x, y, z+.67*s), (x+.1*s, y, z+.53*s)], .025*s, DARK)


def planter(x, y, L, along='y'):
    """bồn hoa xây dọc hè"""
    if along == 'y':
        box(x-.3, x+.3, y, y+L, 0, .42, '#e8e0d0', r=.06)
        for k in range(int(L/.45)):
            foliage(x, y+.3+k*.45, .5, .42, 2)
            for i in range(3): ball(x+rnd.uniform(.15, .34), y+.3+k*.45+rnd.uniform(-.2, .2), .55+rnd.uniform(0, .2), .1, .1, .1, rnd.choice(('#ff5fa0', '#ffd23f', '#ffffff')))


def bunting(y, z, x0, x1, sag=.7):
    cols = ('#ff4f4f', '#ffd02a', '#2fbf6a', '#2f9ff0', '#ff7fc0', '#ffffff')
    pts = [(x0+(x1-x0)*i/30, y, z-sag*math.sin(math.pi*i/30)) for i in range(31)]
    tube(pts, .012, DARK, smooth=False)
    for i, (x, py, pz) in enumerate(pts[1:-1]):
        mesh([(x-.16, py, pz), (x+.16, py, pz), (x, py-.02, pz-.36)], [(0, 1, 2)], cols[i % len(cols)], rough=.5, emit=.15)


def ball_toy(x, y, r):
    """quả bóng rổ"""
    ball(x, y, r, r*2, r*2, r*2, '#f07a1f', rough=.45, noise=.15, scale=30.0)
    for tilt in ((0, 0, 0), (math.pi/2, 0, .25), (math.pi/2, 0, 1.8)):
        m = Matrix.Translation((x, y, r)) @ (Matrix.Rotation(tilt[2], 4, 'Z') @ Matrix.Rotation(tilt[0], 4, 'X'))
        tube([tuple(m @ Vector((math.cos(k/24*math.tau)*r*1.005, math.sin(k/24*math.tau)*r*1.005, 0))) for k in range(25)], r*.035, DARK, smooth=False)


ground(); buildings(); gate(); beyond(); flag(); high_jump()
phuong(7.6, 7.5, 4.2, 1.2); phuong(-5.6, 17.5, 3.6, .9)
petals(6.6, 6.6, 3.6, 260); petals(-4.6, 16, 2.5, 60); petals(1.0, -1.0, 6.0, 90)
bench(8.6, 3.4, -math.pi/2); bench(9.0, 11.0, -math.pi/2); bag(8.5, 3.2, .63, '#e8453c', .9)
planter(-6.3, -2.0, 6.0); planter(-6.3, 6.0, 7.0); planter(10.6, -2, 4.0)
bunting(16.0, 7.2, -7.2, 11.2, 1.1)
ball_toy(1.55, 3.6, .24)
before = set(bpy.data.objects)
bench(-3.95, -2.9, .25); bag(-3.6, -2.95, .63, '#2f7fd0', .9)
foliage(3.9, -3.2, .15, .55, 8)
for k in range(14): ball(3.9+rnd.uniform(-.5, .5), -3.55, .2+rnd.uniform(0, .3), .11, .11, .11, rnd.choice(('#ff5fa0', '#ffd23f', '#ffffff', '#ff5040')))
lathe(3.9, -3.2, -.2, [(0, 0), (.45, 0), (.6, .4), (.52, .42), (0, .35)], **shine('#f07a45'))
front = set(bpy.data.objects)-before

D.sky(sun_energy=5.0, sun_rot=(52, 40, 0), strength=.66)
for o in D.SC.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.color = D.lin('#ffdfa8')[:3]
D.light('AREA', (-1.0, -9.0, 4.5), 150, '#dfeaff', rot=(76, 0, -5), size=8.0)
for n in D.SC.world.node_tree.nodes:                            # trời nhạt hơn: không giành mắt với sân
    if n.type == 'VALTORGB' and len(n.color_ramp.elements) == 3:
        e = n.color_ramp.elements; e[0].color = D.lin('#e2f4ff'); e[1].position = .08; e[1].color = D.lin('#7cc6ff'); e[2].position = .6; e[2].color = D.lin('#2f86e8')
D.haze(16, 70, '#a8d2ff', .45)

a = sys.argv[sys.argv.index('--')+1:]
js = json.loads(pathlib.Path(a[1]).read_text(encoding='utf-8'))
if 'goc' in js:
    tmp = pathlib.Path(tempfile.mkdtemp())/'goc.json'; tmp.write_text(json.dumps(js['goc']))
    sys.argv[sys.argv.index('--')+2] = str(tmp)
D.SC.eevee.shadow_pool_size = '1024'                                  # nhiều đèn và lá: bộ đệm bóng mặc định bị tràn
D.run(front, samples=64)
