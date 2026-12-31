"""Phố đầu ngõ nhìn dọc, có cột đèn: blender -b -P nen_pho.py -- <thư mục ra> <goc.json> [góc,...]
Mốc dàn cảnh: vỉa hè z=0 (x từ -6 đến 3), cột đèn tại (0, 0.15), đường x 3..10 chạy vào xa theo +y, nhà hai bên."""
import sys, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import do_nen as D
import bpy
from mathutils import Matrix, Vector

box, lathe, ball, tube, leaf, mesh, rnd = D.box, D.lathe, D.ball, D.tube, D.leaf, D.mesh, D.rnd
WHITE, DARK, GOLD, GLASS = '#fffaf0', '#2b2f3c', '#f2b530', '#bfeaff'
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


def foliage(x, y, z, s, n, cols=('#4cbb2f', '#7fd43a', '#2f9636')):
    for k in range(n):
        c = cols[k % len(cols)]
        px, py, pz = x+rnd.uniform(-.55, .55)*s, y+rnd.uniform(-.45, .45)*s, z+rnd.uniform(-.3, .55)*s
        ball(px, py, pz, .55*s, .55*s, .5*s, c, rough=.7)
        o = bpy.data.objects.new('la', clump(c)); D.SC.collection.objects.link(o); o.location = (px, py, pz); o.scale = (.95*s,)*3
        o.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))


def tree(x, y, h, s=1.0, pot=True):
    tube([(x, y, 0), (x+.08*s, y, h*.5), (x-.03*s, y, h)], .11*s, '#8a5628')
    for sg in (-1, 1): tube([(x+.05*s, y, h*.65), (x+sg*.45*s, y, h+.15*s)], .05*s, '#8a5628')
    foliage(x, y, h+.3*s, 1.15*s, 16)
    if pot: lathe(x, y, 0, [(0, .05), (.55, .05), (.55, .12), (0, .12)], '#7a5a3a', rough=.9); lathe(x, y, 0, [(.55, 0), (.62, 0), (.62, .16), (.55, .16)], '#c9bba8')


# ---------------------------------------------------------------- nhà
def shop(w, h, wall, trim, awn, sign, goods):
    """mặt tiền rộng w, quay -y, mép trái ở x=0"""
    box(0, w, .35, 3.0, 0, h, wall, r=.03, rough=.85)
    box(0, w, 0, .35, 3.0, h, wall, r=.03, rough=.85)                                   # mảng tường trên, nhô ra
    for x0, x1 in ((0, .22), (w-.22, w)): box(x0, x1, -.02, .35, 0, 3.0, wall, r=.04, rough=.85)
    box(-.08, w+.08, -.16, .5, h, h+.22, trim, r=.05); box(-.04, w+.04, -.09, .4, h-.16, h, trim, r=.03)
    box(0, w, -.1, .35, 2.82, 3.02, trim, r=.04)
    # trong tiệm: nền sáng, kệ hàng
    box(.22, w-.22, .33, .36, 0, 2.82, '#ffe0a0', r=0, emit=.55)
    for z in (.75, 1.45, 2.15):
        box(.25, w-1.35, .08, .33, z, z+.06, '#b9743a', r=.01)
        x = .42
        while x < w-1.45:
            c = rnd.choice(goods); k = {'BÁNH MÌ': 3, 'GAME': 4, 'KEM': 5, 'SÁCH': 6, 'HOA': 7}.get(sign, rnd.randrange(3))
            if k == 3: o = ball(x, .2, z+.14, .34, .2, .17, rnd.choice(('#e0963c', '#c97a28', '#f0b458')), rough=.55)
            elif k == 4: box(x-.14, x+.14, .14, .2, z+.06, z+.36, '#2b2f3c', r=.03); box(x-.09, x+.09, .13, .14, z+.12, z+.3, rnd.choice(('#60ffd0', '#ff7ad0', '#ffd23f')), r=0, emit=1.2)
            elif k == 5:
                lathe(x, .2, z+.06, [(0, 0), (.09, .2), (0, .2)], '#e3a04a', rough=.6); ball(x, .2, z+.31, .2, .2, .18, rnd.choice(('#ff8ac0', '#fff1d6', '#9a5a34', '#8fe0c0')), rough=.35)
            elif k == 6: box(x-.05, x+.05, .12, .3, z+.06, z+.06+rnd.uniform(.3, .46), c, r=.008, rough=.6)
            elif k == 7:
                lathe(x, .2, z+.06, [(0, 0), (.08, 0), (.11, .16), (0, .16)], '#f07a45', rough=.4)
                for i in range(5): ball(x+rnd.uniform(-.09, .09), .16, z+.3+rnd.uniform(-.05, .09), .1, .1, .1, c, rough=.6)
            elif k == 0: lathe(x, .2, z+.06, [(0, 0), (.1, 0), (.11, .25), (.06, .32), (0, .33)], **shine(c))
            elif k == 1: box(x-.11, x+.11, .12, .28, z+.06, z+.06+rnd.uniform(.2, .4), c, r=.04, rough=.3)
            else: ball(x, .2, z+.19, .24, .24, .24, c, rough=.25)
            x += rnd.uniform(.27, .34)
    for x in (.22, w-1.3, w-.26): box(x, x+.06, -.04, .04, .1, 2.82, WHITE, r=.015)      # khung kính
    box(.22, w-1.24, -.08, .12, 0, .55, trim, r=.04)
    dx = w-1.22
    box(dx, dx+.96, .02, .1, 0, 2.3, '#9a5a2e', r=.04); box(dx+.13, dx+.83, -.02, .02, 1.0, 2.1, GLASS, r=.02, emit=.35, rough=.05)
    ball(dx+.82, -.03, .95, .09, .09, .09, GOLD, metal=.8, rough=.25); box(dx-.05, dx+1.0, -.25, .1, 0, .09, '#b9b3a8', r=.02)
    # mái hiên vải dốc, diềm lượn
    n = max(4, int(w/.42)); step = w/n
    for k in range(n):
        a, b = k*step, (k+1)*step; c = awn if k % 2 else WHITE
        mesh([(a, -.02, 2.84), (b, -.02, 2.84), (b, -.85, 2.42), (a, -.85, 2.42)], [(0, 3, 2, 1)], c, rough=.55)
        pts = [(a, -.85, 2.42)]+[(a+step*i/8, -.85, 2.42-.16-.1*math.sin(math.pi*i/8)) for i in range(9)]+[(b, -.85, 2.42)]
        mesh(pts, [tuple(range(len(pts)))], c, rough=.55)
    box(.45, w-.45, -.14, 0, 3.12, 3.62, trim, r=.07); text(sign, w/2, -.165, 3.37, min(.34, (w-1.2)/len(sign)*1.35), WHITE, emit=.55)
    # cửa sổ tầng trên, ban công, điều hoà
    for z in [4.0+i*1.55 for i in range(int((h-4.2)//1.55)+1)]:
        m = max(1, int(w/1.7))
        for k in range(m):
            x = (k+.5)*w/m-.45
            box(x, x+.9, -.07, 0, z, z+1.05, WHITE, r=.035); box(x+.08, x+.82, -.085, -.06, z+.08, z+.97, '#4f9fe0', r=0, emit=.2, rough=.06)
            box(x+.43, x+.47, -.1, -.08, z+.08, z+.97, WHITE, r=0)
            kieu = rnd.randrange(5)
            if kieu == 0:                                            # rèm vén
                col = rnd.choice(('#ff8a80', '#ffe08a', '#fff6e8', '#8fe0c0'))
                for a0, a1 in ((x+.08, x+.3), (x+.6, x+.82)): box(a0, a1, -.095, -.085, z+.08, z+.97, col, r=0, rough=.8)
            elif kieu == 1: box(x+.08, x+.82, -.095, -.085, z+.6, z+.97, rnd.choice(('#ffd45e', '#f07a45')), r=0, rough=.8)   # mành kéo nửa
            elif kieu == 2: box(x+.08, x+.82, -.095, -.085, z+.08, z+.97, '#ffe7a8', r=0, emit=.7); box(x+.43, x+.47, -.11, -.095, z+.08, z+.97, WHITE, r=0)   # đèn sáng
            for sg in (0, 1): box(x-.3+sg*1.22, x-.02+sg*1.22, -.06, 0, z, z+1.05, trim, r=.02)
            box(x-.1, x+1.0, -.3, 0, z-.17, z-.02, '#c97a2e', r=.04)
            for i in range(3): foliage(x+.12+i*.33, -.2, z+.05, .3, 2)
            if rnd.random() < .35:
                for i in range(7): ball(x+.1+i*.12, -.24, z+.1+rnd.uniform(-.03, .08), .09, .09, .09, rnd.choice(('#ff5fa0', '#ffd23f', '#ff5040')))
        if rnd.random() < .6:
            box(w-.55, w-.05, -.28, 0, z-.75, z-.35, '#eef2f4', r=.07); lathe(w-.3, -.29, z-.55, [(0, 0), (.15, 0), (.13, .02), (0, .03)], '#8a929c').rotation_euler = (math.pi/2, 0, 0)


def blade(x, y, z, label, col):
    """biển vẫy chìa ra vỉa hè, quay mặt về máy quay"""
    w = .25+.27*len(label)
    box(x, x+w, y-.04, y+.04, z, z+.55, col, r=.1, rough=.25); box(x+.05, x+w-.05, y-.055, y-.04, z+.05, z+.5, col, r=.06, emit=.35)
    text(label, x+w/2, y-.07, z+.27, .28, WHITE, emit=.8)
    tube([(x-.35, y, z+.75), (x+w, y, z+.75)], .022, DARK, smooth=False);
    for px in (x+.1, x+w-.1): tube([(px, y, z+.75), (px, y, z+.55)], .012, DARK, smooth=False)


SHOPS = (('#ffd45e', '#c22f28', '#e8453c', 'PHỞ BÒ'), ('#7fd6c4', '#1f5fa8', '#2f7fd0', 'TẠP HOÁ'), ('#ff9478', '#1f8a4c', '#2fbf6a', 'BÁNH MÌ'),
         ('#b79cf0', '#4a2f86', '#ffb000', 'GAME'), ('#86c8ff', '#e2671a', '#ff8a1f', 'KEM'), ('#ffc9a0', '#b03560', '#e2557f', 'SÁCH'),
         ('#a8dc78', '#c22f28', '#e8453c', 'HOA'), ('#ffe08a', '#2f8a78', '#17a589', 'CHÈ'))
GOODS = ('#ff5a4f', '#ffc21f', '#8a5ad0', '#2fbf6a', '#ff8ac0', '#2f8fd0', '#fff1d6')


def street_side(x, turn, y0, first, count, far):
    y = y0
    for i in range(count):
        wall, trim, awn, sign = SHOPS[(first+i) % len(SHOPS)]
        w = rnd.uniform(3.4, 4.4); h = rnd.uniform(5.0, 7.4)
        origin = (x, y, 0) if turn > 0 else (x, y+w, 0)
        place(lambda: shop(w, h, wall, trim, awn, sign, GOODS), origin, turn)
        if i < far: blade(x+.45 if turn > 0 else x-.45-(.25+.27*len(sign)), y+w*.5, 3.55, sign, trim)
        y += w+.04


def ground():
    for j in range(-22, 36):                                    # gạch vỉa hè
        for i in range(-10, 5):
            x = i*.62+(j % 2)*.31; y = j*.62
            if x < -6 or x > 2.6: continue
            box(x, x+.605, y, y+.605, -.2, 0, rnd.choice(('#d9a06a', '#cf935f', '#e3ad76', '#c4855a')), r=.025, rough=.55, noise=.15, scale=5.0)
    box(-6.6, 3.0, 22, 60, -.21, -.005, '#d3985f', r=0, rough=.6)
    for k in range(-14, 60): box(2.72, 3.02, k*1.0, k*1.0+.98, -.2, .07, '#f4efe4' if k % 2 else '#e8453c', r=.03)
    box(3.0, 10.0, -20, 90, -.35, -.1, '#545c70', r=0, rough=.55, noise=.12, scale=7.0)
    for k in range(-5, 30): box(6.43, 6.57, k*2.6, k*2.6+1.4, -.11, -.095, '#ffd23f', r=0, emit=.15)
    for k in range(8): box(3.25+k*.85, 3.7+k*.85, 6.0, 8.0, -.11, -.096, '#f6f4ee', r=0)
    box(10.0, 13.0, -20, 90, -.3, .05, '#dfb184', r=.03, noise=.15, scale=3.0); box(-40, 45, -25, 100, -.6, -.4, '#7cc444', r=0)


def ground_detail():
    for k in range(900):
        x, y = rnd.uniform(-6, 2.6), rnd.uniform(-8, 6)
        ball(x, y, .006, rnd.uniform(.02, .07), rnd.uniform(.02, .06), .018, rnd.choice(('#b98560', '#f0c9a0', '#8f6a52', '#d8d0c4')), rough=.7)
    for k in range(26):                                          # vết nứt
        x, y = rnd.uniform(-5, 2), rnd.uniform(-7, 5); pts = [(x, y, .004)]
        for i in range(4): x += rnd.uniform(-.16, .22); y += rnd.uniform(-.14, .14); pts.append((x, y, .004))
        tube(pts, .006, '#8a5a40', smooth=False)
    for k in range(60):                                          # cỏ mọc kẽ gạch sát chân tường và bó vỉa
        x = rnd.choice((rnd.uniform(-6.0, -5.6), rnd.uniform(2.45, 2.68))); y = rnd.uniform(-7, 14)
        for i in range(5): leaf((x, y, 0), (rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), 1), rnd.uniform(.12, .22), .035, rnd.choice(('#4cbb2f', '#7fd43a')), droop=.4)
    for x, y in ((-2.6, -1.6), (5.2, -2.0)):
        z = 0 if x < 3 else -.09
        lathe(x, y, z, [(.52, 0), (.5, .012), (0, .012)], '#7d8796', metal=.7, rough=.35)
        for i in range(-3, 4): box(x-.36, x+.36, y+i*.11-.025, y+i*.11+.025, z+.012, z+.02, '#545c6b', r=.008, metal=.7)
    for k in range(700):
        x, y = rnd.uniform(3.1, 9.9), rnd.uniform(-8, 12)
        ball(x, y, -.1, rnd.uniform(.02, .05), rnd.uniform(.02, .05), .012, rnd.choice(('#7b849a', '#3f465a', '#9aa3b8')), rough=.6)


def lamp(x, y, s=1.0):
    lathe(x, y, 0, [(0, 0), (.34*s, 0), (.34*s, .12), (.22*s, .2), (.2*s, .55), (.14*s, .65), (.11*s, .75), (.095*s, 5.6), (.14*s, 5.65), (.14*s, 5.75), (0, 5.8)], '#1f6f6a', rough=.22, metal=.5)
    for z in (1.0, 3.2, 5.2): lathe(x, y, z, [(.11*s, 0), (.15*s, .05), (.11*s, .1)], GOLD, rough=.22, metal=.85)
    for sg in (-1, 1):
        tube([(x, y, 5.55), (x+sg*.45, y, 6.05), (x+sg*.85, y, 5.78)], .045, '#1f6f6a', metal=.5, rough=.25)
        tube([(x, y, 5.15), (x+sg*.28, y, 5.5), (x+sg*.42, y, 5.95)], .025, GOLD, metal=.85, rough=.25)
        lathe(x+sg*.85, y, 5.34, [(0, 0), (.15, .02), (.24, .32), (.3, .34), (.1, .5), (.05, .56), (0, .57)], '#1f6f6a', rough=.22, metal=.5)
        ball(x+sg*.85, y, 5.42, .28, .28, .24, '#fff2b8', emit=2.5)


def car(x, y, col, turn):
    def build():
        box(-.95, .95, -1.9, 1.9, .28, .95, col, r=.32, rough=.14, coat=.6)
        box(-.82, .82, -.75, 1.15, .9, 1.6, col, r=.34, rough=.14, coat=.6)
        box(-.84, .84, -.55, .95, 1.03, 1.42, '#6fb8e8', r=.12, rough=.04, metal=.4)
        box(-.72, .72, -.78, 1.18, 1.03, 1.42, '#6fb8e8', r=.12, rough=.04, metal=.4)
        for sx in (-.92, .92):
            for sy in (-1.15, 1.2):
                lathe(sx-.12, sy, .36, [(0, 0), (.36, 0), (.38, .12), (.36, .24), (0, .24)], '#22242c', rough=.7).rotation_euler = (0, math.pi/2, 0)
                lathe(sx-.135, sy, .36, [(0, 0), (.19, 0), (.2, .27), (0, .27)], '#dfe4ea', metal=.9, rough=.2).rotation_euler = (0, math.pi/2, 0)
        for sx in (-.6, .6): ball(sx, -1.9, .66, .26, .1, .18, '#fff4c0', emit=1.2); ball(sx, 1.9, .66, .22, .1, .16, '#ff3b30', emit=.8)
        box(-.55, .55, -1.94, -1.88, .42, .55, '#dfe4ea', r=.02, metal=.9, rough=.2)
        for sy in (-.76, .2, 1.16): box(-.86, .86, sy-.035, sy+.035, 1.0, 1.45, col, r=.02, rough=.14, coat=.6)
        for sx in (-.97, .97): ball(sx, -.82, 1.08, .22, .16, .16, col, rough=.14, coat=.6)
    place(build, (x, y, -.1), turn)


def bunting(y, z, x0, x1, sag=.55):
    cols = ('#ff4f4f', '#ffd02a', '#2fbf6a', '#2f9ff0', '#ff7fc0', '#ffffff')
    pts = [(x0+(x1-x0)*i/24, y, z-sag*math.sin(math.pi*i/24)) for i in range(25)]
    tube(pts, .012, DARK, smooth=False)
    for i, (x, py, pz) in enumerate(pts[1:-1]):
        mesh([(x-.16, py, pz), (x+.16, py, pz), (x, py-.02, pz-.36)], [(0, 1, 2)], cols[i % len(cols)], rough=.5, emit=.15)


def bike(x, y):
    for dx in (-.55, .55):
        tube([(x+dx+.34*math.cos(a/16*math.tau), y, .36+.34*math.sin(a/16*math.tau)) for a in range(17)], .035, '#22242c', smooth=False)
        for a in range(6): tube([(x+dx, y, .36), (x+dx+.32*math.cos(a), y, .36+.32*math.sin(a))], .007, '#c9ced6', smooth=False)
    tube([(x-.55, y, .36), (x-.1, y, .36), (x-.25, y, .9), (x+.38, y, .86), (x-.1, y, .36)], .03, '#e8453c', smooth=False)
    tube([(x+.55, y, .36), (x+.36, y, 1.05), (x+.55, y, 1.12)], .028, '#e8453c', smooth=False); tube([(x-.25, y, .9), (x-.28, y, 1.0)], .028, DARK, smooth=False)
    box(x-.42, x-.14, y-.07, y+.07, .99, 1.05, DARK, r=.03); box(x+.5, x+.85, y-.18, y+.18, .9, 1.15, '#c99a5a', r=.05)


def scenery():
    street_side(-6.0, math.pi/2, -6.5, 0, 9, 4)
    street_side(13.0, -math.pi/2, -4.0, 3, 10, 3)
    for k, (wall, trim, awn, sign) in enumerate(SHOPS[:5]):      # dãy nhà chắn cuối phố
        place(lambda: shop(5.0, rnd.uniform(5.5, 8.5), wall, trim, awn, sign, GOODS), (-10+k*5.1, 46+(k % 2), 0), 0)
    for y in (7.0, 15.0, 24.0): tree(2.0, y, 2.5, .95)
    for y in (3.5, 12.0, 21.0, 30.0): tree(11.2, y, 2.6, 1.05)
    for k in range(34): foliage(-24+k*1.6, rnd.uniform(54, 60), rnd.uniform(7.0, 10.0), 3.2, 3)
    lamp(0, .15);
    for y in (11.0, 22.0): lamp(2.3, y, .9)
    car(4.7, 9.5, '#e8362c', 0); car(8.3, 17.0, '#ffc21f', math.pi); car(4.8, 27.0, '#2f9ff0', 0); car(8.4, 3.0, '#35c4a8', math.pi)
    bunting(6.5, 5.6, -6.0, 13.0, .9); bunting(17.0, 5.8, -6.0, 13.0, .9)


def props():
    for z in (.5, .66): box(-5.0, -3.4, 2.7+(z-.5)*.2, 3.1, z, z+.09, '#c97a2e', r=.03, noise=.15, stretch=(.6, 5, 5))
    for z in (.95, 1.2): box(-5.0, -3.4, 3.14, 3.22, z, z+.17, '#c97a2e', r=.03, noise=.15, stretch=(.6, 5, 5))
    for x in (-4.85, -3.55): tube([(x, 2.75, 0), (x, 2.8, .55), (x, 3.15, .6), (x, 3.22, 1.45)], .045, DARK, smooth=False, metal=.6)
    lathe(2.35, 1.7, 0, [(0, 0), (.2, 0), (.2, .1), (.15, .14), (.15, .62), (.2, .66), (.17, .78), (.08, .88), (0, .9)], **shine('#ee2f22'))
    ball(2.35, 1.7, .94, .09, .09, .09, GOLD, metal=.7)
    for sg in (-1, 1): ball(2.35+sg*.17, 1.7, .46, .13, .13, .13, '#ee2f22', rough=.2)
    bike(-3.3, 5.2)
    for x, y in ((-5.4, .6), (-5.4, 6.8), (-1.9, 4.6), (2.2, 4.4)):
        lathe(x, y, 0, [(0, 0), (.26, 0), (.38, .44), (.41, .48), (.34, .5), (0, .44)], **shine('#f07a45'))
        foliage(x, y, .68, .58, 7)
        for k in range(9): ball(x+rnd.uniform(-.3, .3), y-.28, .7+rnd.uniform(0, .35), .1, .1, .1, rnd.choice(('#ff6fa5', '#ffd23f', '#ffffff', '#ff5040')))
    box(-5.0, -4.3, -1.6, -.9, 0, .8, '#d99a52', r=.05, noise=.2, stretch=(1, 1, 8)); box(-4.9, -4.45, -1.5, -1.05, .8, 1.25, '#e8b064', r=.04, noise=.2, stretch=(1, 1, 8))
    for k in range(70):
        x, y = rnd.uniform(-5, 2.5), rnd.uniform(-6, 8)
        leaf((x, y, .015), (rnd.uniform(-1, 1), rnd.uniform(-1, 1), .02), .17, .09, rnd.choice(('#e8a22b', '#b8c232', '#e0602a')), droop=.05)


ground(); ground_detail(); scenery(); props()
D.sky(sun_energy=5.2, sun_rot=(56, 42, 0), strength=.62)
for o in D.SC.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.color = D.lin('#ffd9a0')[:3]        # nắng xiên từ phải: bóng dài, mặt nhà bên trái sáng
D.light('AREA', (-1.5, -9.0, 4.5), 130, '#dfeaff', rot=(76, 0, -8), size=8.0)
for n in D.SC.world.node_tree.nodes:                            # trời nhạt hơn: không giành mắt với phố
    if n.type == 'VALTORGB' and len(n.color_ramp.elements) == 3:
        e = n.color_ramp.elements; e[0].color = D.lin('#e2f4ff'); e[1].position = .08; e[1].color = D.lin('#7cc6ff'); e[2].position = .6; e[2].color = D.lin('#2f86e8')
D.haze(14, 62, '#a8d2ff', .5)
D.run(set(), samples=64)
