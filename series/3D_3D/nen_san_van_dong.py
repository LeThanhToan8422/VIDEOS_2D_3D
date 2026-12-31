"""Sân vận động ngày hội: blender -b -P nen_san_van_dong.py -- <thư mục ra> <bo/san_van_dong.json | goc.json> [góc,...]
Mốc dàn cảnh: sân z=0, đường chạy x -2.3..2.3 chạy vào xa theo +y, bục (-3.55, 9), nhảy cao (3.7, 9), khán đài cung tròn bán kính 27..37."""
import sys, math, json, pathlib, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import do_nen as D
import bpy, bmesh
from mathutils import Matrix, Vector

box, lathe, ball, tube, mesh, rnd = D.box, D.lathe, D.ball, D.tube, D.mesh, D.rnd
WHITE, DARK, GOLD = '#fffaf0', '#2b2f3c', '#f2b530'
FONT = bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')
FLAG = ('#ff4f4f', '#ffd02a', '#2fbf6a', '#2f9ff0', '#ff7fc0', '#ff8a1f')


def text(s, x, y, z, size, col, emit=.3):
    cu = bpy.data.curves.new('f', 'FONT'); cu.body = s; cu.font = FONT; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .02
    cu.materials.append(D.mat(col, emit=emit))
    o = bpy.data.objects.new('f', cu); D.SC.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (math.pi/2, 0, 0); return o


# ---------------------------------------------------------------- khán giả
SKIN = ('#ffcf9e', '#f2b27c', '#d99362', '#ffdcb4')
HAIR = ('#1d1a22', '#3c2117', '#5a3018', '#8a4a1c', '#17161f', '#c9862a')
SHIRT = ('#ff4f4f', '#ffd02a', '#2fbf6a', '#2f9ff0', '#ff7fc0', '#ffffff', '#ff8a1f', '#8a5ad0', '#19c2c2', '#e8342c', '#3457c8')


def join(parts):
    """gộp [(bmesh, vật liệu)] thành một lưới nhiều vật liệu để nhân bản"""
    me = bpy.data.meshes.new('p'); bm = bmesh.new()
    for i, (b, m) in enumerate(parts):
        for f in b.faces: f.material_index = i; f.smooth = True
        tmp = bpy.data.meshes.new('tmp'); b.to_mesh(tmp); b.free(); bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
        me.materials.append(m)
    bm.to_mesh(me); bm.free(); return me


def sph(c, s, sub=2, cut=None):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1)
    if cut: bmesh.ops.delete(b, geom=[v for v in b.verts if cut(v.co)], context='VERTS')
    bmesh.ops.scale(b, vec=s, verts=b.verts); bmesh.ops.translate(b, vec=c, verts=b.verts); return b


def limb(p0, p1, r0, r1):
    b = bmesh.new(); d = Vector(p1)-Vector(p0)
    bmesh.ops.create_cone(b, cap_ends=True, segments=10, radius1=r0, radius2=r1, depth=d.length)
    bmesh.ops.transform(b, matrix=Matrix.Translation((Vector(p0)+Vector(p1))/2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), verts=b.verts)
    return b


def person(shirt, hair, skin, style, pose):
    """người ngồi/đứng trên khán đài, quay -y, chân ở gốc, cao chừng 1.45"""
    m = lambda c, r=.6: D.mat(c, rough=r)
    parts = [(limb((0, 0, .1), (0, 0, .78), .27, .2), m(shirt)), (sph((0, 0, .77), (.22, .18, .14)), m(shirt)),
             (limb((0, 0, .8), (0, 0, .95), .08, .08), m(skin)), (sph((0, 0, 1.14), (.25, .24, .26), 3), m(skin, .55))]
    # tóc: chỏm sau và mái, chừa mặt
    parts.append((sph((0, .015, 1.155), (.272, .265, .282), 3, lambda c: c.y < -.25 and c.z < .5 or c.z < -.45), m(hair, .45)))
    if style == 1: parts.append((sph((0, .08, 1.45), (.11, .11, .1)), m(hair, .45)))
    if style == 2:
        for sx in (-1, 1): parts.append((sph((sx*.28, .03, 1.08), (.09, .09, .17)), m(hair, .45)))
    if style == 3: parts += [(sph((0, -.02, 1.3), (.28, .29, .15), 2, lambda c: c.z < -.1), m(shirt, .5)), (sph((0, -.27, 1.3), (.16, .14, .025)), m(shirt, .5))]
    for sx in (-1, 1): parts.append((sph((sx*.085, -.232, 1.13), (.028, .02, .042), 1), m('#20161a', .3)))
    parts.append((sph((0, -.232, 1.02), (.06, .018, .035 if pose else .016), 1), m('#8a2f35')))
    for sx in (-1, 1):
        sh = (sx*.2, 0, .72)
        if pose == 2 or (pose == 1 and sx > 0): el, ha = (sx*.4, -.03, .98), (sx*.45, -.05, 1.36)
        else: el, ha = (sx*.33, -.08, .45), (sx*.14, -.24, .4)
        parts += [(limb(sh, el, .085, .07), m(shirt)), (limb(el, ha, .065, .05), m(skin)), (sph(ha, (.075, .06, .08), 1), m(skin))]
    return join(parts)


PEOPLE = []


def crowd_protos():
    for k in range(36):
        PEOPLE.append(person(SHIRT[k % len(SHIRT)], HAIR[(k*5+1) % len(HAIR)], SKIN[(k*3) % len(SKIN)], k % 4, (0, 0, 1, 2, 0, 2)[(k//4+k) % 6]))


def put(me, loc, yaw, s=1.0):
    o = bpy.data.objects.new('kg', me); D.SC.collection.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, yaw); o.scale = (s,)*3; return o


# ---------------------------------------------------------------- khán đài
def arc(R, a0, a1, z0, z1, col, depth=.3, **kw):
    """đai cong quanh gốc; góc 0 = hướng +y"""
    n = max(2, int((a1-a0)*R/1.2)); v = []
    for i in range(n+1):
        a = a0+(a1-a0)*i/n
        for r, z in ((R, z0), (R, z1), (R+depth, z1), (R+depth, z0)): v.append((r*math.sin(a), r*math.cos(a), z))
    f = [(i*4+k, i*4+(k+1) % 4, i*4+4+(k+1) % 4, i*4+4+k) for i in range(n) for k in range(4)]
    f += [(0, 3, 2, 1), (n*4, n*4+1, n*4+2, n*4+3)]
    return mesh(v, f, col, **kw)


A = math.radians(46)
AISLES = [math.radians(d) for d in (-31, -10, 10, 31)]


def stands():
    R0, ROWS, DR, DZ, Z0 = 27.0, 9, 1.05, .66, 1.2
    arc(R0-.5, -A, A, 0, Z0, '#2f6fc8', .4, rough=.6)
    arc(R0-.55, -A, A, Z0, Z0+.14, WHITE, .5)
    # băng rôn trên tường chắn
    for i, (deg, s, c) in enumerate(((-24, 'NGÀY HỘI THỂ THAO', '#e8453c'), (0, 'CỐ LÊN!', '#ff8a1f'), (21, 'VỀ ĐÍCH', '#17a589'))):
        a = math.radians(deg); r = R0-.62; w = .55+len(s)*.33
        place(lambda: (box(-w/2, w/2, -.05, .05, .2, 1.0, c, r=.08), text(s, 0, -.08, .6, .46, WHITE)), (r*math.sin(a), r*math.cos(a), 0), -a)
    for j in range(ROWS):
        R = R0+j*DR; z = Z0+j*DZ
        arc(R, -A, A, z-DZ, z, ('#c3ccdc', '#aab4c8')[j % 2], DR, rough=.8)
        arc(R+.62, -A, A, z, z+.32, ('#3b82d8', '#e8564a')[(j//3) % 2], .12)
        a = -A+.02
        while a < A-.02:
            if min(abs(a-x) for x in AISLES) > .022 and rnd.random() < .96:
                r = R+.3+rnd.uniform(-.08, .08); p = rnd.choice(PEOPLE); h = z+rnd.uniform(-.04, .08)
                put(p, (r*math.sin(a), r*math.cos(a), h), -a+rnd.uniform(-.25, .25), rnd.uniform(.88, 1.02))
                if rnd.random() < .07:
                    c = rnd.choice(FLAG); x, y = r*math.sin(a)+.3, r*math.cos(a)-.3
                    tube([(x, y, h+.5), (x+.04, y, h+1.7)], .018, WHITE, smooth=False)
                    mesh([(x+.04, y, h+1.7), (x+.6, y-.02, h+1.52+rnd.uniform(-.1, .2)), (x+.03, y, h+1.3)], [(0, 1, 2)], c, emit=.2)
            a += rnd.uniform(.66, .8)/R
        for x in AISLES:
            r = R; place(lambda: (box(-.42, .42, -.05, .5, -.02, .34, '#f4efe4', r=.03), box(-.42, .42, .5, 1.05, .34, .66, '#e4ded0', r=.03)), (r*math.sin(x), r*math.cos(x), z-.02), -x)
    top = Z0+ROWS*DZ; Rt = R0+ROWS*DR
    arc(Rt, -A, A, top-DZ, top+1.5, '#3457a8', .5)
    arc(Rt-.1, -A, A, top+1.5, top+1.75, WHITE, .7)
    # cột cờ trên mép khán đài
    for i in range(17):
        a = -A+.03+i*(2*A-.06)/16
        if .02 < a < .28: continue
        x, y = (Rt+.2)*math.sin(a), (Rt+.2)*math.cos(a); h = top+1.7
        tube([(x, y, h), (x, y, h+2.4)], .06, '#e8ecef', smooth=False, metal=.6, rough=.3)
        ball(x, y, h+2.45, .24, .24, .24, GOLD, metal=.7)
        v = [(x+k*.3, y-.1-math.sin(k*1.4+i)*.18, h+2.35-dz-k*.04) for k in range(7) for dz in (0, 1.0)]
        mesh(v, [(k*2, k*2+1, k*2+3, k*2+2) for k in range(6)], FLAG[i % len(FLAG)], smooth=True, emit=.18)


def place(build, origin, turn):
    before = set(bpy.data.objects); build()
    bpy.context.view_layer.update()
    m = Matrix.Translation(Vector(origin)) @ Matrix.Rotation(turn, 4, 'Z')
    for o in set(bpy.data.objects)-before: o.matrix_world = m @ o.matrix_basis


def scoreboard(x, y, z):
    box(x-5.0, x+5.0, y, y+.7, z, z+4.0, '#22346a', r=.25, rough=.3)
    box(x-4.65, x+4.65, y-.05, y, z+.3, z+2.9, '#10182e', r=.08, rough=.15)
    box(x-4.65, x+4.65, y-.08, y, z+3.05, z+3.75, '#e8453c', r=.1)
    text('BẢNG TỶ SỐ', x, y-.11, z+3.4, .56, WHITE, emit=.6)
    for i, (lop, so, c) in enumerate((('LỚP 6A', '12', '#ffd02a'), ('LỚP 6B', '09', '#5fe0ff'))):
        cx = x-2.3+i*4.6
        text(lop, cx, y-.1, z+2.35, .6, WHITE, emit=.8); text(so, cx, y-.1, z+1.15, 1.45, c, emit=1.6)
    text(':', x, y-.1, z+1.25, 1.3, WHITE, emit=.8)
    for k in range(26): ball(x-4.75+k*.38, y-.03, z+.12, .13, .1, .13, '#fff2b8', emit=2.0)


def floodlight(x, y, h):
    tube([(x, y, 0), (x, y, h)], .2, '#c9ced6', smooth=False, metal=.6, rough=.3)
    box(x-1.3, x+1.3, y-.2, y+.2, h, h+1.3, '#3a4256', r=.12)
    for i in range(5):
        for j in range(2): ball(x-1.0+i*.5, y-.22, h+.35+j*.6, .38, .14, .38, '#fff6cc', emit=2.2)


# ---------------------------------------------------------------- mặt sân
def ground():
    box(-45, 45, -20, 60, -.6, -.06, '#57b534', r=0, rough=.85, noise=.18, scale=4.0)
    for k in range(-16, 24):                                     # cỏ cắt sọc
        for x0, x1 in ((-26, -2.45), (2.45, 26)): box(x0, x1, k*1.5, k*1.5+.75, -.08, -.045, '#6cc93f', r=0, rough=.85, noise=.15, scale=9.0)
    box(-2.25, 2.25, -20, 26, -.1, -.01, '#d9553a', r=0, rough=.75, noise=.2, scale=14.0)
    for x in (-2.25, -.75, .75, 2.25): box(x-.045, x+.045, -20, 26, -.05, .0, '#fdf6ea', r=0, rough=.6)
    for x in (-2.45, 2.45): box(x-.14, x+.14, -20, 26, -.08, .03, WHITE, r=.04)
    for i in range(20):                                          # vạch đích ca rô
        for j in range(3): box(-2.2+i*.22, -2.2+i*.22+.22, 2.3+j*.22, 2.52+j*.22, -.05, .004, DARK if (i+j) % 2 else WHITE, r=0)
    n = 60
    for k in range(n):                                            # đường vòng trước khán đài
        arc(21.5, -A+k*2*A/n, -A+(k+1)*2*A/n, -.05, .006, '#d9553a', 3.6, rough=.75)
    for r in (21.5, 22.7, 23.9, 25.1): arc(r, -A, A, -.02, .02, '#fdf6ea', .1)
    for k in range(1400):                                         # hạt cao su, cỏ
        x, y = rnd.uniform(-2.2, 2.2), rnd.uniform(-8, 5)
        ball(x, y, -.005, rnd.uniform(.02, .045), rnd.uniform(.02, .045), .014, rnd.choice(('#a83a28', '#ef7a55', '#8f2f22')), rough=.8)
    for k in range(1500):
        x = rnd.choice((-1, 1))*rnd.uniform(2.65, 9); y = rnd.uniform(-7, 9); c = rnd.choice(('#3f9e28', '#7fd43a', '#5cbf30'))
        for i in range(3):
            dx, dy = rnd.uniform(-.06, .06), rnd.uniform(-.06, .06)
            mesh([(x+dx-.018, y+dy, -.05), (x+dx+.018, y+dy, -.05), (x+dx*1.8, y+dy*1.8, rnd.uniform(.03, .12))], [(0, 1, 2)], c, rough=.8)
    for k in range(60):                                           # hoa giấy rơi
        x, y = rnd.uniform(-6, 6), rnd.uniform(-6, 7)
        o = box(-.05, .05, -.03, .03, 0, .008, rnd.choice(FLAG), r=0, emit=.15); o.location = (x, y, .012); o.rotation_euler.z = rnd.uniform(0, 3)


# ---------------------------------------------------------------- đồ thi đấu
def podium(x, y):
    for dx, h, c, s in ((-1.05, .85, '#d9dee8', '2'), (0, 1.25, '#ffc21f', '1'), (1.05, .6, '#e08a45', '3')):
        box(x+dx-.52, x+dx+.52, y-.55, y+.55, 0, h, c, r=.07, rough=.25, coat=.4)
        box(x+dx-.55, x+dx+.55, y-.58, y+.58, h-.1, h, WHITE, r=.03)
        text(s, x+dx, y-.57, h*.45, .48, WHITE, emit=.4)


def trophy(x, y):
    lathe(x, y, 0, [(0, 0), (.4, 0), (.42, .6), (0, .6)], '#2f6fc8', rough=.3)
    lathe(x, y, .58, [(.43, 0), (.43, .08), (0, .08)], WHITE)
    lathe(x, y, .66, [(0, 0), (.26, 0), (.24, .09), (.07, .16), (.07, .37), (.26, .49), (.35, .84), (.39, .89), (.32, .89), (.23, .58), (0, .53)], GOLD, metal=.9, rough=.18)
    for sg in (-1, 1): tube([(x+sg*.31, y, 1.45), (x+sg*.52, y, 1.36), (x+sg*.25, y, 1.14)], .033, GOLD, metal=.9, rough=.2)


def high_jump(x, y):
    """đệm sau xà, máy quay nhìn thẳng"""
    box(x-1.75, x+1.75, y+.2, y+2.3, 0, .28, '#2b3450', r=.08)
    for i in range(3): box(x-1.72+i*1.15, x-1.72+i*1.15+1.14, y+.22, y+2.28, .24, .72, ('#2476e0', '#3b92f5')[i % 2], r=.18, rough=.45)
    box(x-1.0, x+1.0, y+.17, y+.22, .3, .66, WHITE, r=.05); text('NHẢY CAO', x, y+.14, .48, .27, '#2476e0')
    for sg in (-1, 1):
        px = x+sg*1.95
        lathe(px, y, 0, [(0, 0), (.3, 0), (.26, .12), (0, .14)], DARK, metal=.5)
        tube([(px, y, 0), (px, y, 2.35)], .06, '#e8ecef', smooth=False, metal=.7, rough=.25)
        ball(px, y, 2.4, .18, .18, .18, '#e8453c')
        for k in range(8): box(px-.075, px+.075, y-.075, y+.075, .5+k*.22, .53+k*.22, DARK, r=0)
    for k in range(13): tube([(x-1.95+k*.3, y-.05, 1.82), (x-1.95+(k+1)*.3, y-.05, 1.82)], .055, '#e8362c' if k % 2 else WHITE, smooth=False)


def balloons(x, y, z0, n, s=1.0):
    for k in range(n):
        px, py, pz = x+rnd.uniform(-.8, .8)*s, y+rnd.uniform(-.4, .4), z0+rnd.uniform(-.7, .9)*s
        c = FLAG[(k+int(abs(x))) % len(FLAG)]
        ball(px, py, pz, .72*s, .72*s, .86*s, c, rough=.12, coat=.6)
        lathe(px, py, pz-.5*s, [(0, 0), (.08*s, 0), (.02*s, .08*s), (0, .09*s)], c)
        tube([(px, py, pz-.5*s), (px+(x-px)*.5+.05, y, pz-1.3*s), (x, y, z0-2.0*s)], .008, '#f4efe4')
    box(x-.18, x+.18, y-.18, y+.18, 0, .35, '#3457a8', r=.06)
    tube([(x, y, .3), (x, y, z0-2.0*s)], .025, WHITE, smooth=False)


def bunting(p0, p1, sag=.5, n=26):
    a, b = Vector(p0), Vector(p1)
    pts = [a.lerp(b, i/n)-Vector((0, 0, sag*math.sin(math.pi*i/n))) for i in range(n+1)]
    tube([tuple(p) for p in pts], .014, DARK, smooth=False)
    for i, p in enumerate(pts[1:-1]):
        w = (b-a).length/n*.36
        mesh([(p.x-w, p.y, p.z), (p.x+w, p.y, p.z), (p.x, p.y-.02, p.z-w*2.1)], [(0, 1, 2)], FLAG[i % len(FLAG)], emit=.2)


def props():
    podium(-3.3, 9.2); trophy(6.15, 4.4)
    high_jump(3.45, 8.6)
    balloons(-5.9, 6.0, 3.7, 9, .9); balloons(6.0, 6.2, 3.9, 9, .9)
    for x, y in ((-10, 17), (10.5, 17), (-13.5, 12), (13.5, 12)): balloons(x, y, 3.3, 6, 1.1)
    for x in (-7.4, 7.4):
        tube([(x, 7.5, 0), (x, 7.5, 6.4)], .07, '#e8ecef', smooth=False, metal=.6, rough=.3)
    bunting((-7.4, 7.5, 6.3), (-.5, 9, 7.7), .7); bunting((.5, 9, 7.7), (7.4, 7.5, 6.3), .7)
    # hàng rào, thùng nước, cọc tiêu, bóng
    for x in (-5.6, 5.9):
        for k in range(3):
            y = 2.6+k*.55
            lathe(x+k*.1*(1 if x < 0 else -1), y, 0, [(0, 0), (.22, 0), (.22, .05), (.12, .08), (.03, .5), (0, .51)], '#ff7a1f', rough=.4)
            lathe(x+k*.1*(1 if x < 0 else -1), y, .22, [(.09, 0), (.07, .1)], WHITE)
    lathe(-4.9, 1.9, 0, [(0, 0), (.34, 0), (.36, .7), (.3, .76), (0, .8)], '#2f9ff0', rough=.25, coat=.4); lathe(-4.9, 1.9, .3, [(.358, 0), (.365, .16)], WHITE)
    ball(4.95, 2.0, .3, .6, .6, .6, '#ffffff', rough=.35)
    for k in range(6):                                            # mảng đen trên bóng
        g = k*math.tau/5; d = .19 if k else 0.0
        ball(4.95+math.cos(g)*d, 2.0-math.sqrt(.09-d*d)+.012, .3+math.sin(g)*d, .1, .035, .1, DARK)
    for i, x in enumerate((-13, -10.2, 10.2, 13)):              # lều bạt
        y = 19.0 if abs(x) < 12 else 16.5; c = ('#e8453c', '#2f9ff0', '#ffb000', '#2fbf6a')[i]
        for dx in (-1.1, 1.1): tube([(x+dx, y, 0), (x+dx, y, 1.9)], .05, WHITE, smooth=False)
        for k in range(6):
            a, b = -1.3+k*.433, -1.3+(k+1)*.433
            mesh([(x+a, y-.5, 1.9), (x+b, y-.5, 1.9), (x, y+.3, 2.9)], [(0, 1, 2)], c if k % 2 else WHITE)
            mesh([(x+a, y-.5, 1.9), (x+b, y-.5, 1.9), (x+(a+b)/2, y-.52, 1.55)], [(0, 2, 1)], c if k % 2 else WHITE)
        box(x-1.0, x+1.0, y-.2, y+.2, 0, .75, c, r=.06)
        for k in range(5): lathe(x-.7+k*.35, y-.05, .75, [(0, 0), (.08, 0), (.08, .22), (.03, .3), (0, .3)], FLAG[(k+i) % len(FLAG)], rough=.2)
        for k in (-.5, .55): put(rnd.choice(PEOPLE), (x+k, y+.45, .35), 0, 1.05)


def scenery():
    crowd_protos(); ground(); stands(); props()
    before = set(bpy.data.objects); scoreboard(0, 0, 0); bpy.context.view_layer.update()
    m = Matrix.Translation((5.6, 25.4, 6.25)) @ Matrix.Scale(.74, 4)
    for o in set(bpy.data.objects)-before: o.matrix_world = m @ o.matrix_basis
    for x in (3.0, 8.2): tube([(x, 25.9, 0), (x, 25.9, 6.4)], .15, '#8a929c', smooth=False, metal=.6, rough=.35)
    for x in (-19, 20): floodlight(x, 36, 12.0)
    for k in range(40):                                           # hàng cây sau khán đài
        x = -40+k*2.05; y = 46+rnd.uniform(-2, 3)
        for i in range(5):
            ball(x+rnd.uniform(-1.2, 1.2), y+rnd.uniform(-1, 1), rnd.uniform(5.6, 8.6), 2.3, 2.0, 2.1, ('#3faa35', '#62c531', '#2c8f3c')[i % 3], rough=.8, noise=.2, scale=3.0)
    for x, z, c in ((-10.5, 12.0, '#ff4f4f'), (-9.6, 12.8, '#ffd02a'), (-7.0, 14.2, '#2f9ff0'), (13.0, 13.5, '#ff7fc0'), (13.8, 12.6, '#2fbf6a'), (-2.0, 14.0, '#ff8a1f')):
        ball(x, 34, z, .8, .8, .95, c, rough=.15, coat=.5, emit=.08)
        tube([(x, 34, z-.48), (x+.12, 34, z-1.2), (x-.05, 34, z-2.0)], .012, '#f4efe4')


scenery()
D.sky(sun_energy=4.8, sun_rot=(50, 38, 0), strength=.62)
for n in D.SC.world.node_tree.nodes:
    if n.type == 'VALTORGB' and len(n.color_ramp.elements) == 3:
        e = n.color_ramp.elements; e[0].color = D.lin('#e2f4ff'); e[1].position = .08; e[1].color = D.lin('#7cc6ff'); e[2].position = .5; e[2].color = D.lin('#1f74e0')
D.light('AREA', (1.5, -9.0, 5.0), 150, '#dfeaff', rot=(76, 0, 8), size=8.0)
D.haze(16, 54, '#b4d6ff', .52)

args = sys.argv[sys.argv.index('--')+1:]                       # nhận cả bo/<tên>.json (lấy phần "goc")
spec = json.loads(pathlib.Path(args[1]).read_text(encoding='utf-8'))
if 'goc' in spec:
    t = pathlib.Path(tempfile.mkdtemp())/'goc.json'; t.write_text(json.dumps(spec['goc']))
    sys.argv[sys.argv.index('--')+2] = str(t)
D.run(set(), samples=64)
