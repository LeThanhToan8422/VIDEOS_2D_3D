"""Nền 3D tập 2 (chạy trong Blender): phố, hai hố thử nắp, mặt cắt giếng cống.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy, bmesh
from mathutils import Vector
import plan as P

ARGS = sys.argv[sys.argv.index('--')+1:]
OUT = pathlib.Path(ARGS[0]); OUT.mkdir(parents=True, exist_ok=True)
PCT = int(ARGS[1]) if len(ARGS) > 1 else 100
rnd = random.Random(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene

def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in c)+(1.0,)

MATS = {}
def mat(col, rough=.8, metal=0.0, emit=0.0, noise=.12, scale=1.2):
    """màu phẳng, loang rất nhẹ: khối sạch, không thành vân nhiễu"""
    key = (col, rough, metal, emit, noise, scale)
    if key not in MATS:
        m = bpy.data.materials.new(col); m.use_nodes = True; nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        if emit: b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = emit
        elif noise:
            geo = nt.nodes.new('ShaderNodeNewGeometry')
            nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 2
            nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7
            mr.inputs['To Min'].default_value = 1-noise; mr.inputs['To Max'].default_value = 1+noise*.6
            nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
            mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'; mul.inputs[0].default_value = lin(col)[:3]
            nt.links.new(mr.outputs['Result'], mul.inputs['Scale']); nt.links.new(mul.outputs['Vector'], b.inputs['Base Color'])
        MATS[key] = m
    return MATS[key]

def mesh(name, verts, faces, m, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); SC.collection.objects.link(o); return o

_c = {}
def prim(kind, loc, size, col, rot=(0, 0, 0), bevel=0.0, **kw):
    """khối cơ bản; bevel > 0 bo cạnh (theo mét)"""
    o = None
    bm = bmesh.new()
    if kind == 'box':
        bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', profile=.5)
        scale = (1, 1, 1)
    elif kind == 'cyl':
        bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=.5, radius2=.5, depth=1); scale = size
    elif kind == 'cone':
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=.5, radius2=0, depth=1); scale = size
    else:
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.5); scale = size
    me = bpy.data.meshes.new(kind); bm.to_mesh(me); bm.free(); me.materials.append(mat(col, **kw))
    if kind == 'ball':
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(kind, me); SC.collection.objects.link(o)
    o.location = loc; o.scale = scale; o.rotation_euler = rot; return o

def box(x0, x1, y0, y1, z0, z1, col, **kw):
    return prim('box', ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0), col, **kw)

def beam(a, b, r, col, **kw):
    a, b = Vector(a), Vector(b); d = b-a
    o = prim('cyl', (a+b)/2, (r*2, r*2, d.length), col, **kw)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); return o

def ring(cx, cy, z, r0, r1, col, n=56, **kw):
    """vành phẳng"""
    v = [(cx+r*math.cos(i/n*6.28318), cy+r*math.sin(i/n*6.28318), z) for r in (r0, r1) for i in range(n)]
    return mesh('vanh', v, [(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], mat(col, **kw))

# ---------------------------------------------------------------- phố
def ground_with_holes(x0, x1, y0, y1, holes, col, z=0.0):
    """mặt đất phẳng khoét các ô vuông (cx, cy, nửa cạnh)"""
    xs = sorted({x0, x1, *[h[0]+s*h[2] for h in holes for s in (-1, 1)]})
    ys = sorted({y0, y1, *[h[1]+s*h[2] for h in holes for s in (-1, 1)]})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            mx, my = (a+b)/2, (c+d)/2
            if any(abs(mx-h[0]) < h[2] and abs(my-h[1]) < h[2] for h in holes): continue
            mesh('dat', [(a, c, z), (b, c, z), (b, d, z), (a, d, z)], [(0, 1, 2, 3)], mat(col, .9, noise=.14, scale=.7))

R = P.HOLE
ground_with_holes(-70, 70, -40, 4.6, [(*P.SQ, R), (*P.RD, R)], '#5b6273')
box(-70, 70, 4.6, 9.4, -.2, .16, '#e6c9a0', bevel=.05)                     # vỉa hè
box(-70, 70, 4.45, 4.75, -.1, .24, '#fff3da', bevel=.06)
box(-70, 70, 9.4, 40, -.2, .1, '#8fbf55')
for x in range(-66, 68, 5):                                                # vạch đường
    if abs(x-P.SQ[0]) < 4 or abs(x-P.RD[0]) < 4: continue
    box(x, x+2.6, 2.35, 2.65, 0, .012, '#ffd23f')

def road_detail(n, xr, yr, z=.006, keep=((P.SQ, 2.2), (P.RD, 2.2), (P.GRATE, 1.6))):
    for _ in range(n):
        x, y = rnd.uniform(*xr), rnd.uniform(*yr)
        if any(abs(x-c[0]) < r and abs(y-c[1]) < r for c, r in keep): continue
        k = rnd.random()
        if k < .55: prim('ball', (x, y, z), (rnd.uniform(.05, .16), rnd.uniform(.05, .14), .04), rnd.choice(['#8b93a6', '#3f4556', '#a9a294']), noise=0)
        elif k < .8:                                   # vết nứt gấp khúc
            a = rnd.uniform(0, 6.3)
            for j in range(4):
                a += rnd.uniform(-.7, .7); L = rnd.uniform(.18, .4)
                box(-L/2, L/2, -.012, .012, 0, .004, '#31364a', noise=0).location = (x+math.cos(a)*L/2, y+math.sin(a)*L/2, z)
                bpy.context.scene.collection.objects[-1].rotation_euler.z = a; x += math.cos(a)*L; y += math.sin(a)*L
        elif k < .9: prim('cyl', (x, y, z), (rnd.uniform(.5, 1.3), rnd.uniform(.4, 1.0), .004), '#474e60', noise=.2)    # mảng vá
        else: prim('ball', (x, y, z+.03), (.18, .11, .03), rnd.choice(['#e0a93a', '#c96a2a', '#8fae3f']), rot=(0, 0, rnd.uniform(0, 6)), noise=0)  # lá rụng
road_detail(800, (-32, 14), (-3.0, 4.2))
# tiền cảnh: vỉa hè gần máy lát gạch so le, có bó vỉa; lớp chất liệu cho nửa dưới khung
NEAR = -3.25
box(-42, 20, -16, NEAR, -.1, .012, '#6e5a55', noise=0)                      # mạch vữa
for row in range(22):
    y1 = NEAR-.1-row*.56; x = -42+(row % 2)*.43
    while x < 20:
        box(x+.03, x+.83, y1-.52, y1-.03, .0, .05+rnd.uniform(0, .012), rnd.choice(['#d99a7a', '#c9826a', '#e2ad86', '#cf9274']), bevel=.02, noise=.18, scale=2.2)
        x += .86
for x in range(-42, 20): box(x+.02, x+.98, NEAR-.12, NEAR+.12, -.02, .11, '#e9dfc8', bevel=.035)
for x, y, rx_, ry_ in ((-1.6, -2.55, 1.5, .75), (2.1, 1.35, 1.1, .6), (-7.5, -1.9, 1.9, .9), (-19.0, -2.3, 1.6, .8), (6.2, 1.6, 1.4, .7)):   # vũng nước
    prim('cyl', (x, y, .004), (rx_, ry_, .006), '#3b5a86', rough=.03, metal=.55, noise=0)
for _ in range(90):                                                        # cỏ mọc kẽ bó vỉa
    prim('cone', (rnd.uniform(-30, 16), NEAR+rnd.uniform(.1, .2), .09), (.09, .09, rnd.uniform(.12, .24)), rnd.choice(['#73c933', '#43992a']), noise=0)
for x in range(-60, 60, 1): box(x+.02, x+.98, 4.75, 4.95, -.05, .2, ('#fff3da', '#c9bda3')[x % 2], bevel=.04)      # đá bó vỉa

def house(x, y, w, h, col, roof):
    box(x-w/2, x+w/2, y, y+5, 0, h, col, bevel=.14)
    box(x-w/2-.3, x+w/2+.3, y-.35, y+5.2, h, h+.45, roof, bevel=.12)
    nx = max(2, int(w/1.7))
    for floor in range(int((h-2.6)/2.1)+1):
        zc = 3.1+floor*2.1
        if zc+.8 > h: break
        for j in range(nx):
            xc = x-w/2+w*(j+.5)/nx
            box(xc-.55, xc+.55, y-.1, y+.1, zc-.65, zc+.65, '#fff6e2', bevel=.04)
            box(xc-.42, xc+.42, y-.14, y+.05, zc-.52, zc+.52, '#3d79c9', rough=.15, noise=0)
            box(xc-.7, xc+.7, y-.3, y+.1, zc-.82, zc-.66, roof, bevel=.04)
    box(x-.75, x+.75, y-.12, y+.1, 0, 2.2, '#7a4a34', bevel=.05)           # cửa
    box(x-w*.34, x+w*.34, y-.24, y-.08, 2.72, 2.98, roof, bevel=.05)        # biển hiệu
    for j in range(7): box(x-w*.26+w*.52*j/7, x-w*.26+w*.52*j/7+w*.045, y-.27, y-.2, 2.79, 2.91, '#fff6e2', noise=0)
    for d in (-1, 1):                                                       # chậu hoa hai bên cửa
        px = x+d*1.15
        box(px-.26, px+.26, y-.75, y-.3, 0, .42, '#b4584a', bevel=.05)
        for _ in range(6): prim('ball', (px+rnd.uniform(-.2, .2), y-.52+rnd.uniform(-.12, .12), .55+rnd.uniform(0, .16)), (.26,)*3, rnd.choice(['#57b32a', '#43992a', '#ff6f91', '#ffd23f']), noise=0)
    n = 8
    for j in range(n):                                                     # mái hiên sọc
        box(x-w*.42+w*.84*j/n, x-w*.42+w*.84*(j+1)/n, y-1.15, y, 2.45, 2.6, ('#ffffff', roof)[j % 2], rot=(-.2, 0, 0))

COLS = [('#f2795c', '#a93f3a'), ('#ffc55a', '#c4582f'), ('#5fc2b4', '#2b6f86'), ('#f7a1a8', '#a84a72'), ('#9fb8f0', '#4a4f9c'), ('#ffe3a3', '#d9603a')]
x, j = -62.0, 0
while x < 62:
    w = rnd.uniform(5.0, 7.4); h = rnd.uniform(5.6, 10.2)
    house(x+w/2, 10.6+rnd.uniform(0, .8), w, h, *COLS[j % 6]); x += w+rnd.uniform(.5, 1.3); j += 1
for k in range(26):                                                        # nhà cao phía sau
    x = -65+k*5.2+rnd.uniform(-1.5, 1.5); h = rnd.uniform(9, 20); w = rnd.uniform(3.5, 5)
    box(x-w/2, x+w/2, 24, 28, 0, h, rnd.choice(['#c9b8e8', '#b4cdf2', '#f0c2b8']), bevel=.2)
    for zz in range(3, int(h)-1, 2): box(x-w/2+.4, x+w/2-.4, 23.9, 24.1, zz, zz+.8, '#eef6ff', noise=0)

def tree(x, y, s=1.0):
    beam((x, y, 0), (x, y, 2.3*s), .17*s, '#8a5a30')
    for dx, dz, r in ((0, 3.2, 2.1), (-.75, 2.7, 1.5), (.8, 2.75, 1.45), (.15, 4.0, 1.35)):
        prim('ball', (x+dx*s, y+rnd.uniform(-.2, .2), dz*s), (r*s,)*3, rnd.choice(['#57b32a', '#73c933', '#43992a']), noise=.22, scale=3.0)
def lamp(x, y):
    beam((x, y, 0), (x, y, 4.3), .09, '#2f4257', metal=.6); prim('ball', (x, y, 4.55), (.6, .6, .6), '#fff1b0', emit=.9)
    prim('cone', (x, y, 4.95), (.85, .85, .35), '#2f4257')
def hydrant(x, y):
    prim('cyl', (x, y, .45), (.5, .5, .9), '#e8352b', rough=.35); prim('ball', (x, y, .92), (.52, .52, .4), '#e8352b', rough=.35)
    beam((x-.42, y, .55), (x+.42, y, .55), .13, '#b8241f')
def cone_(x, y):
    box(x-.34, x+.34, y-.34, y+.34, 0, .09, '#2b2b33', bevel=.02); prim('cone', (x, y, .56), (.56, .56, .98), '#ff7a1a', rough=.5)
    prim('cyl', (x, y, .5), (.34, .34, .13), '#ffffff', noise=0)
def barrier(x, y):
    for dx in (-.9, .9): beam((x+dx, y, 0), (x+dx, y, 1.05), .07, '#3b3b45')
    for j in range(6): box(x-1.05+j*.35, x-.7+j*.35, y-.08, y+.08, .72, 1.05, ('#ffffff', '#e8352b')[j % 2])
for x in range(-55, 60, 9): tree(x+rnd.uniform(-1, 1), 8.0, rnd.uniform(.85, 1.15))
for x in (-44, -29, -19, -7.5, 5.5, 15, 27, 40): lamp(x, 5.3)
for x, y in ((-4.6, 5.9), (4.2, 6.1), (13.0, 5.4), (-33, 5.8)): hydrant(x, y)
for x, y in ((3.6, 1.9), (4.5, 2.7), (-3.9, 2.5), (P.SQ[0]+3.4, 1.6), (P.RD[0]-3.4, 1.4), (P.GRATE[0]+4.4, 1.6)): cone_(x, y)
for x, y in ((-6.0, 3.6), (7.0, 3.6), (P.SQ[0]+1.0, 4.0), (P.RD[0]-.5, 4.0)): barrier(x, y)

def bench(x, y):
    for dz, dy in ((.5, 0), (.56, .16), (.86, .32), (1.08, .36)): box(x-.95, x+.95, y+dy-.07, y+dy+.07, dz, dz+.09, '#a8653a', bevel=.02)
    for d in (-.8, .8): box(x+d-.06, x+d+.06, y-.08, y+.4, 0, .52, '#2f4257', bevel=.02)
def bin_(x, y):
    prim('cyl', (x, y, .55), (.72, .72, 1.1), '#2b8a6e', rough=.4); prim('cyl', (x, y, 1.14), (.82, .82, .12), '#1f6651')
    for k in range(3): ring(x, y, 1.21, .1+k*.08, .13+k*.08, '#17493b')
for x in range(-50, 56, 12): bench(x+2.5, 7.2); bin_(x+5.0, 6.9)
for x in range(-60, 62, 1): box(x+.02, x+.98, 5.0, 9.3, .13, .175+rnd.uniform(0, .006), ('#e6c9a0', '#dcbb92')[x % 2], bevel=.02)   # gạch vỉa hè xa

def manhole(cx, cy, z=0.0, r=1.0):
    prim('cyl', (cx, cy, z+.02), (2*r, 2*r, .05), '#6f7887', metal=.75, rough=.45)
    ring(cx, cy, z+.05, r*.86, r*.96, '#aab4c2', metal=.8, rough=.35)
    ring(cx, cy, z+.05, r*.5, r*.58, '#444c5a', metal=.6)
    for k in range(10):
        a = k*math.pi/5
        prim('box', (cx+r*.71*math.cos(a), cy+r*.71*math.sin(a), z+.055), (r*.2, r*.07, .02), '#c3ccd8', rot=(0, 0, a), metal=.7)
for x, y in ((-3.0, 1.2), (3.2, -2.6), (-33, 0), (20, 0)): manhole(x, y)

# hố vuông thử nắp: miệng sâu + khung thép + nắp đặt bên cạnh
sx, sy = P.SQ
def pit(cx, cy, col='#171019'):
    box(cx-R, cx+R, cy-R, cy+R, -3.05, -3.0, col, noise=0)
    for dx, dy, w, d in ((-R, 0, .06, 2*R), (R, 0, .06, 2*R), (0, -R, 2*R, .06), (0, R, 2*R, .06)):
        box(cx+dx-w/2, cx+dx+w/2, cy+dy-d/2, cy+dy+d/2, -3, 0, '#3a2a35')
pit(sx, sy)
for dx, dy, w, d in ((-R-.14, 0, .28, 2*R+.56), (R+.14, 0, .28, 2*R+.56), (0, -R-.14, 2*R, .28), (0, R+.14, 2*R, .28)):
    box(sx+dx-w/2, sx+dx+w/2, sy+dy-d/2, sy+dy+d/2, -.02, .09, '#d5dde8', metal=.6, rough=.35, bevel=.03)

def square_lid(side=2.52):
    """nắp vuông (hơi lớn hơn miệng), tâm ở gốc, nằm phẳng"""
    root = bpy.data.objects.new('nap_vuong', None); SC.collection.objects.link(root)
    parts = [prim('box', (0, 0, 0), (side, side, .14), '#7f8a9c', metal=.55, rough=.4, bevel=.05),
             prim('box', (0, 0, .075), (side*.78, side*.78, .03), '#5b6577', metal=.6, rough=.45)]
    parts += [prim('box', (0, k*side*.19, .1), (side*.56, .11, .035), '#c5cfdd', metal=.7) for k in (-1, 0, 1)]
    for o in parts: o.parent = root
    return root

def round_lid(r=P.ROLL_R+.13):
    root = bpy.data.objects.new('nap_tron', None); SC.collection.objects.link(root)
    parts = [prim('cyl', (0, 0, 0), (2*r, 2*r, .16), '#566070', metal=.35, rough=.65)]
    for z in (.086, -.086):
        parts += [ring(0, 0, z, r*.82, r*.93, '#97a2b4', metal=.4, rough=.6), ring(0, 0, z, r*.4, r*.5, '#3f4756', metal=.6)]
        parts += [prim('box', (r*.66*math.cos(k*math.pi/4), r*.66*math.sin(k*math.pi/4), z), (r*.24, r*.08, .02), '#97a2b4', rot=(0, 0, k*math.pi/4), metal=.4, rough=.6) for k in range(8)]
    for o in parts: o.parent = root
    return root

# tiền cảnh quanh công trường: xẻng, hộp đồ nghề, đống đá
def toolbox(x, y):
    box(x-.45, x+.45, y-.22, y+.22, 0, .4, '#e8352b', bevel=.05); beam((x-.28, y, .58), (x+.28, y, .58), .045, '#2b2b33')
    for d in (-.28, .28): beam((x+d, y, .4), (x+d, y, .58), .04, '#2b2b33')
def rubble(x, y, n=14):
    for _ in range(n): prim('ball', (x+rnd.gauss(0, .35), y+rnd.gauss(0, .25), .1), (rnd.uniform(.15, .42),)*3, rnd.choice(['#8a7a6a', '#a8957c', '#6f6257']))
toolbox(-2.9, -2.1); rubble(3.4, -1.6); rubble(P.SQ[0]-2.9, -.6); toolbox(P.RD[0]+3.1, -.7); rubble(P.GRATE[0]-3.6, -1.6)
# nắp vuông dựng cạnh ông thợ ở cảnh đầu + chồng nắp của sếp
lean = square_lid(1.9); lean.location = (.95, -.2, .92); lean.rotation_euler = (math.radians(82), 0, math.radians(-12))
for k in range(5):
    o = square_lid(1.6); o.location = (3.3+rnd.uniform(-.1, .1), .9, .1+k*.19); o.rotation_euler.z = rnd.uniform(-.2, .2)

sq_demo = square_lid()                                                     # nắp thử ở hố vuông

# hố tròn thử nắp: miệng tròn + gờ (bù góc ô vuông bằng mặt đường)
rx, ry = P.RD
pit(rx, ry)
n = 56
corner = []
for i in range(n):
    a = i/n*6.28318; c, s = math.cos(a), math.sin(a); m = max(abs(c), abs(s))
    corner.append((rx+R*c/m, ry+R*s/m, 0.0))
inner = [(rx+(R-.12)*math.cos(i/n*6.28318), ry+(R-.12)*math.sin(i/n*6.28318), 0.0) for i in range(n)]
mesh('mieng', inner+corner, [(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], mat('#5b6273', .9, noise=.14, scale=.7))
ring(rx, ry, .03, R-.14, R+.16, '#d5dde8', metal=.6, rough=.35)
ring(rx, ry, -.25, R-.34, R-.12, '#e0a344', metal=.4)                      # gờ đỡ
rd_demo = round_lid()
roll = round_lid()

# hố ga vuông cuối video
gx, gy = P.GRATE
box(gx-1.1, gx+1.1, gy-1.1, gy+1.1, 0, .03, '#20161f', noise=0)
for k in range(-4, 5): box(gx+k*.23-.05, gx+k*.23+.05, gy-1.05, gy+1.05, .03, .1, '#aab4c2', metal=.7, rough=.35)
for dx, dy, w, d in ((-1.17, 0, .2, 2.54), (1.17, 0, .2, 2.54), (0, -1.17, 2.14, .2), (0, 1.17, 2.14, .2)):
    box(gx+dx-w/2, gx+dx+w/2, gy+dy-d/2, gy+dy+d/2, 0, .13, '#ffd23f', bevel=.03)

# ---------------------------------------------------------------- mặt cắt giếng cống
C, S, F = P.CY, P.SHAFT, P.FLOOR
STRATA = [(0, -.35, '#5b6273'), (-.35, -1.1, '#c98a4c'), (-1.1, -2.9, '#a8653a'), (-2.9, -4.4, '#8a4a34'), (-4.4, F-.4, '#6d3a36'), (F-.4, -16, '#4d2b37')]
for z1, z0, col in STRATA:
    if z0 >= F-.4:
        for a, b in ((-30, -S-.3), (S+.3, 30)): box(a, b, C, C+6, z0, z1, col, noise=.2, scale=.9)
    else: box(-30, 30, C, C+6, z0, z1, col, noise=.2, scale=.9)
box(-S-.3, S+.3, C, C+6, F-.4, F, '#4d2b37')
for _ in range(150):                                                       # đá trong đất
    x = rnd.uniform(-12, 12); z = rnd.uniform(-12, -.6)
    if abs(x) < S+.7 and z > F-.6: continue
    s = rnd.uniform(.12, .5)
    prim('ball', (x, C-.02, z), (s*rnd.uniform(1, 1.6), .2, s), rnd.choice(['#e0b98a', '#b98c6a', '#d9a066', '#97705c']))
beam((-30, C-.25, -1.9), (-S-.3, C-.25, -1.9), .24, '#2f8f86', metal=.4); beam((S+.3, C-.25, -3.6), (30, C-.25, -3.6), .34, '#c4503a', metal=.4)
# lòng giếng: gạch
box(-S-.3, S+.3, C+1.5, C+1.7, F, -.35, '#2a1a26', noise=0)
for x, z in ((-1.2, -2.6), (-.5, -4.9), (.6, -3.7)): prim('ball', (x, C+1.34, z), (rnd.uniform(.5, .8), .08, rnd.uniform(.3, .6)), '#4f8a3f', noise=.35, scale=4.0)   # rêu
beam((-S, C+1.15, -3.3), (-S+.7, C+1.15, -3.3), .2, '#5c6473', metal=.7)
prim('ball', (-S+.72, C+1.14, -3.75), (.1, .1, .22), '#8fd8ff', emit=.5)
for x in (-.9, -.3, .5): beam((x, C+.2, -.36), (x+rnd.uniform(-.1, .1), C+.2, -.36-rnd.uniform(.25, .7)), .03, '#6b4a2a')     # rễ cây
for d, e in ((-1, 38.0), (1, 26.0)):                                       # đèn hắt trong giếng
    l = bpy.data.lights.new('g', 'POINT'); l.energy = e*4; l.color = (1.0, .72, .45) if d < 0 else (.55, .75, 1.0); l.shadow_soft_size = .4
    o = bpy.data.objects.new('g', l); SC.collection.objects.link(o); o.location = (d*.9, C-.3, -1.6 if d < 0 else -4.6)
row, z = 0, F
while z < -.5:
    x = -S-.2+(row % 2)*.35
    while x < S:
        a, b = max(-S, x), min(S, x+.66)
        if b-a > .12: box(a, b, C+1.36, C+1.52, z+.04, min(z+.42, -.4), rnd.choice(['#b4584a', '#9d473f', '#c4695a', '#8c3f42']), bevel=.03)
        x += .7
    z += .46; row += 1
for sgn in (-1, 1):
    box(min(sgn*S, sgn*(S+.3)), max(sgn*S, sgn*(S+.3)), C-.02, C+1.5, F, -.35, '#d8c6b0', bevel=.04)    # thành giếng
    box(min(sgn*(S-.22), sgn*S), max(sgn*(S-.22), sgn*S), C-.04, C+1.5, -.34, -.2, '#e0a344', bevel=.02, metal=.4)   # gờ đỡ
    box(min(sgn*S, sgn*(S+.45)), max(sgn*S, sgn*(S+.45)), C-.06, C+1.5, -.2, .07, '#d5dde8', bevel=.03, metal=.6, rough=.35)  # khung miệng
box(-S, S, C-.02, C+1.5, F-.02, F+.06, '#1e9bd0', rough=.08, noise=.3, scale=2.0)        # nước đáy
for x in (.95, 1.3): beam((x, C+1.2, F), (x, C+1.2, -.4), .05, '#c3ccd8', metal=.8)      # thang
for k in range(12): beam((.95, C+1.2, F+.3+k*.47), (1.3, C+1.2, F+.3+k*.47), .04, '#c3ccd8', metal=.8)
prim('ball', (-1.1, C+1.3, -1.2), (.28, .2, .28), '#ffd97a', emit=1.6)
# mặt đường trên khối đất, sau giếng
box(-30, -S-.45, C, C+6, -.04, .0, '#5b6273'); box(S+.45, 30, C, C+6, -.04, .0, '#5b6273'); box(-S-.45, S+.45, C+1.6, C+6, -.04, .0, '#5b6273')
box(-30, 30, C+6, C+9, -.2, .2, '#e6c9a0', bevel=.05)
x, j = -26.0, 0
while x < 26:
    w = rnd.uniform(4.6, 6.6); h = rnd.uniform(3.6, 6.4)
    house(x+w/2, C+9.5, w, h, *COLS[(j+2) % 6]); x += w+rnd.uniform(.6, 1.6); j += 1
for x in (-9, 8.4, 16, -18): tree(x, C+7.6)
lamp(-4.8, C+3.4); cone_(2.6, C+.9); cone_(3.5, C+1.7); barrier(5.6, C+2.6); hydrant(-6.6, C+2.0)

fall = square_lid(2.36)                                                    # nắp rơi trong giếng
ledge_lid = round_lid(1.46)                                                # nắp tròn bị gờ giữ

def update(t):
    i, k = P.seg(t)
    sq_demo.location = (sx, sy, .2+1.6*max(0.0, math.sin(min(1.0, k*1.6)*math.pi))*(i == 5))
    sq_demo.rotation_euler = (0, 0, math.radians(45)*P.ease((k-.3)/.3) if i == 5 else 0)
    rd_demo.location = (rx, ry, .14+(1.0*max(0.0, math.sin(min(1.0, k*1.5)*math.pi)) if i == 6 else 0))
    rd_demo.rotation_euler = (0, 0, t*2.2 if i == 6 else 0)
    x = P.roll_x(t)
    roll.location = (x, -.9, P.ROLL_R+.13)
    roll.rotation_mode = 'XYZ'; roll.rotation_euler = (math.pi/2, (x+5)/(P.ROLL_R+.13), 0)
    u = P.ease_out((t-P.KICK)/.35)                                         # bị đạp: đổ ngửa ra sau, nảy một cái
    a = math.radians(82)*(1-u)+math.radians(6)*math.sin(min(1.0, max(0.0, t-P.KICK-.35)/.3)*math.pi)
    lean.location = (1.2+.8*u, -.5+.6*u, .09+.95*abs(math.sin(a))); lean.rotation_euler = (a, 0, math.radians(-12)-.5*u)
    f = P.fall_lid(t)
    fall.hide_render = False
    if f is None:                                                          # chưa rơi: nắp nằm trên mặt đường cạnh ông thợ
        fall.location = (-4.1, C+.3, .1); fall.rotation_euler = (0, 0, .3)
        if i == 3: fall.location = (-4.1, C+.3, -50)                      # đang đội trên đầu (vẽ 2D)
    else:
        z, spin, stand = f
        fall.location = (.1, C+.3, z); fall.rotation_mode = 'XYZ'; fall.rotation_euler = (stand, spin, 0)
    for o in fall.children: o.hide_render = fall.location.z < -20 or i == 7
    for o in lean.children: o.hide_render = i not in (0, 1)
    # nắp tròn: nghiêng gần dựng đứng, tụt xuống rồi tì vào gờ
    if i == 7:
        u = P.ease((k-.08)/.3); v = P.ease((k-.45)/.25)
        tilt = math.radians(68)*u*(1-v)
        drop = .35*math.sin(min(1.0, max(0.0, k-.45)/.2)*math.pi)
        ledge_lid.location = (0, C+.2, .05+1.4*(1-u)+.75*math.sin(tilt)-drop*(k > .45))
        ledge_lid.rotation_euler = (0, tilt, 0)
    else:
        ledge_lid.location = (0, C+.2, -.1); ledge_lid.rotation_euler = (0, 0, 0)
    hide = i in (2, 3, 4)
    for o in ledge_lid.children: o.hide_render = hide

# ---------------------------------------------------------------- trời, mây, nắng
wd = bpy.data.worlds.new('w'); SC.world = wd; wd.use_nodes = True; nt = wd.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
ramp = nt.nodes.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
e[0].position = .0; e[0].color = lin('#ffe2b5'); e[1].position = .16; e[1].color = lin('#5bb6ff')
ramp.color_ramp.elements.new(.7).color = lin('#1552cf')
nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 4.0); nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 7
nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .53; cr.color_ramp.elements[1].position = .65
nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
mix = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(cr.outputs['Color'], mix.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], mix.inputs['Color1']); mix.inputs['Color2'].default_value = (1, 1, 1, 1)
bg = nt.nodes.new('ShaderNodeBackground'); nt.links.new(mix.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = .6
ow = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs['Background'], ow.inputs['Surface'])
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.2; sun.color = (1.0, .76, .48); sun.angle = math.radians(1.2)
so = bpy.data.objects.new('sun', sun); SC.collection.objects.link(so); so.rotation_euler = (math.radians(58), math.radians(-44), math.radians(8))

cam = bpy.data.cameras.new('c'); cam.sensor_fit = 'VERTICAL'; cam.clip_end = 2000
co = bpy.data.objects.new('c', cam); SC.collection.objects.link(co); SC.camera = co
SC.render.engine = 'BLENDER_EEVEE_NEXT'
SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = P.W, P.H, PCT
SC.render.image_settings.file_format = 'JPEG'; SC.render.image_settings.quality = 93
SC.view_settings.view_transform = 'Standard'
ee = SC.eevee; ee.taa_render_samples = 16; ee.use_shadows = True
if hasattr(ee, 'use_raytracing'): ee.use_raytracing = True

n = int(P.TOTAL*P.FPS)
frames = range(n) if len(ARGS) <= 2 else [int(v) for v in ARGS[2].split(',')]
for f in frames:
    path = OUT/f'{f:05d}.jpg'
    if path.exists(): continue
    t = f/P.FPS
    update(t)
    eye, tgt, fov = P.camera(t)
    co.location = eye; co.rotation_euler = (Vector(tgt)-Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    cam.angle = math.radians(fov)
    cam.dof.use_dof = True; cam.dof.focus_distance = P.focus(t, eye, tgt); cam.dof.aperture_fstop = .24   # cảnh tí hon: xa thì nhoè
    SC.render.filepath = str(path); bpy.ops.render.render(write_still=True)
print('XONG')
