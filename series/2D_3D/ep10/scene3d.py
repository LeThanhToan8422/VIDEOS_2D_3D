"""Nền 3D tập 10 (chạy trong Blender): làng ven biển, đồi ruộng có đống lúa cháy, con sóng, bờ đê.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy
from kit3d import SC, lin, mat, mesh, prim, box, beam, ring, run
import plan as P

rnd = random.Random(10)
T = P.TOP

def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); SC.collection.objects.link(o); o.location = loc; return o
def to(parent, *objs):
    for o in objs: o.parent = parent
def family(o): return [o]+[c for k in o.children for c in family(k)]
def show(root, on):
    for o in family(root): o.hide_render = not on
def lamp(x, y, z, e, col):
    l = bpy.data.lights.new('den', 'POINT'); l.energy = e; l.color = col
    o = bpy.data.objects.new('den', l); SC.collection.objects.link(o); o.location = (x, y, z); return o

# ---------------------------------------------------------------- trời
wd = SC.world.node_tree
ramp = next(n for n in wd.nodes if n.type == 'VALTORGB' and len(n.color_ramp.elements) == 3)
cloud = next(n for n in wd.nodes if n.type == 'MIX_RGB')
sun = bpy.data.lights['sun']
DUSK = (('#c9704a', '#4a4e86', '#171e45'), (.5, .36, .42, 1), 2.4, (1.0, .66, .5))
NIGHT = (('#32477c', '#17244c', '#070b1e'), (.07, .1, .22, 1), 1.9, (.56, .68, 1.0))
DAY = (('#ffe2b5', '#5bb6ff', '#1552cf'), (1, 1, 1, 1), 4.2, (1.0, .76, .48))
stars = empty('sao')
for _ in range(150):
    o = prim('ball', (rnd.uniform(-90, 90), 110, rnd.uniform(14, 75)), (rnd.uniform(.2, .5),)*3, '#fff6c8', emit=2.0); o.parent = stars
to(stars, prim('ball', (22, 90, 30), (7, 2, 7), '#fdf3c4', emit=1.3))

# ---------------------------------------------------------------- đất, biển, đồi
box(-9, .6, -36, 40, -.5, 0.0, '#8a7048', noise=.18, scale=1.1)
box(-60, -9, -36, 60, -1.2, -.35, '#2a5a8a', rough=.15, noise=.06)
for _ in range(70):
    x, y = rnd.uniform(-30, -9.6), rnd.uniform(-16, 24)
    box(x, x+rnd.uniform(.5, 1.6), y, y+.09, -.35, -.3, '#bfe4ff', emit=.35)
mesh('doc', [(.5, -36, 0), (3.0, -36, T), (3.0, 40, T), (.5, 40, 0)], [(0, 1, 2, 3)], mat('#4f7a34', noise=.2, scale=2))
box(3.0, 40, -36, 40, -.5, T, '#5f8a3a', noise=.2, scale=1.6)
box(3.4, 8.4, -1.6, 4.2, T, T+.02, '#a8884a', noise=.25, scale=3)          # thửa ruộng đã gặt
for _ in range(120):
    x, y = rnd.uniform(3.4, 8.4), rnd.uniform(-1.6, 4.2)
    beam((x, y, T), (x+rnd.uniform(-.06, .06), y, T+.22), .03, '#d9b45a', noise=0)
for x, y, r in ((12, 45, 26), (34, 55, 34), (-26, 70, 22)):
    prim('cone', (x, y, r*.3), (r*1.8, r*1.8, r*.6), '#33575a', noise=.08)
for x, y in ((9, 7), (11, 3), (8, 11), (13, 9)):
    beam((x, y, T), (x, y, T+1.5), .22, '#6b3a28')
    for dz, r in ((0, 2.8), (1.1, 2.1), (2.1, 1.4)): prim('cone', (x, y, T+2.0+dz), (r, r, 1.9), '#2a5a3a', noise=.15)

def house(x, y, s=1.0):
    box(x-1.0*s, x+1.0*s, y, y+1.8*s, 0, 1.4*s, '#d9b48a', noise=.15, scale=2)
    box(x-.3*s, x+.3*s, y-.04, y, 0, 1.0*s, '#5a2c18')
    box(x+.45*s, x+.8*s, y-.04, y, .6*s, 1.0*s, '#ffcf6a', emit=1.6)
    mesh('mai', [(x-1.35*s, y-.4, 1.3*s), (x+1.35*s, y-.4, 1.3*s), (x+1.35*s, y+2.2*s, 1.3*s), (x-1.35*s, y+2.2*s, 1.3*s), (x-.7*s, y+.9*s, 2.6*s), (x+.7*s, y+.9*s, 2.6*s)],
         [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], mat('#3f4658', noise=.2, scale=3))
for x, y, s in ((-6.6, 2.0, 1.0), (-3.6, 3.6, 1.1), (-1.2, 1.6, .9), (-6.0, 7.0, 1.1), (-2.6, 9.0, 1.0), (-7.6, -.8, .8)): house(x, y, s)

# ---------------------------------------------------------------- đống lúa và lửa
flames, lights = [], []
for x, y in P.STACKS:
    prim('cyl', (x, y, T+.55), (1.3, 1.3, 1.1), '#d9a93a', noise=.3, scale=4)
    prim('cone', (x, y, T+1.6), (1.7, 1.7, 1.2), '#e8bd4a', noise=.3, scale=4)
    for k in range(10):
        h = rnd.uniform(1.0, 2.6)
        o = prim('cone', (x+rnd.uniform(-.55, .55), y+rnd.uniform(-.7, .2), T+1.2+h*.4), (rnd.uniform(.4, .8),)*2+(h,), rnd.choice(['#e8330c', '#ff5a14', '#ff8c1e', '#ffc83a']), emit=1.3)
        flames.append((o, h, o.location.z, o.scale.x, rnd.uniform(0, 6)))
    lights.append(lamp(x, y-1.8, T+2.2, 900, (1.0, .48, .16)))
village_light = lamp(-3.5, -3.0, 4.0, 260, (1.0, .78, .5))

# ---------------------------------------------------------------- sóng
wave = empty('song')
# mặt cắt con sóng cuộn (x tính từ mép trước), kéo dài theo y, mỗi lát lệch một chút
PROF = ((-30, .8), (-7, 1.0), (-4.2, 1.5), (-2.4, 2.7), (-1.3, 3.4), (-.4, 3.45), (.35, 3.0), (.55, 2.35), (.1, 2.0), (-.45, 2.1), (-.5, 1.6), (0, .8), (.8, .25), (1.3, 0))
N_, M_ = 48, len(PROF)
verts = []
for j in range(N_+1):
    y = -16+38*j/N_; bulge = .45*math.sin(j*.7)+.25*math.sin(j*1.9); tall = 1+.12*math.sin(j*1.1)+rnd.uniform(-.05, .05)
    verts += [(x+(bulge if x > -6 else 0), y, z*tall) for x, z in PROF]
faces = [(j*M_+i, j*M_+i+1, (j+1)*M_+i+1, (j+1)*M_+i) for j in range(N_) for i in range(M_-1)]
to(wave, mesh('nuoc', verts, faces, mat('#1f74a8', rough=.25, noise=.25, scale=.7), smooth=True))
for j in range(N_+1):                                                     # bọt ở đầu ngọn và chân sóng
    for i, n, r in ((4, 2, .34), (6, 4, .28), (7, 2, .2), (13, 2, .24)):
        x, y, z = verts[j*M_+i]
        for _ in range(n):
            to(wave, prim('ball', (x+rnd.uniform(-.25, .3), y+rnd.uniform(-.4, .4), z+rnd.uniform(-.18, .2)), (r*rnd.uniform(.5, 1.4),)*3, '#eef9ff', emit=.35))

# ---------------------------------------------------------------- bờ đê ban ngày
D = P.DIKE
box(D-40, D+40, -36, 1.0, -.39, .004, '#c9a063', noise=.18, scale=1.1)
box(D-40, D+40, -4.2, -1.8, 0, 1.0, '#b9a58c', bevel=.12, noise=.2, scale=2)
for row in range(2):
    x = D-12+(row % 2)*.6
    while x < D+12:
        box(x+.04, x+1.16, -4.26, -4.2, row*.45+.05, row*.45+.45, rnd.choice(['#a8937a', '#c2ac92', '#9a8872']), bevel=.02); x += 1.2
box(D-40, D+40, 8, 60, -.3, .06, '#2a86c8', rough=.2, noise=.06)
for x in range(-9, 10, 3):
    beam((D+x, 2.5, 0), (D+x+.4, 2.5, 3.4), .2, '#6b3a28')
    for dz, r in ((0, 2.2), (.8, 1.6), (1.5, 1.0)): prim('cone', (D+x+.4, 2.5, 3.2+dz), (r, r, 1.3), '#2f7d45', noise=.15)

def update(t):
    i, k = P.seg(t)
    cols, cc, se, scol = DAY if i == 12 else (DUSK if i == 1 else NIGHT)
    for e, c in zip(ramp.color_ramp.elements, cols): e.color = lin(c)
    cloud.inputs['Color2'].default_value = cc
    sun.energy = se; sun.color = scol
    show(stars, i not in (1, 12))
    f = P.fire(t)
    for o, h, z, w, ph in flames:
        o.hide_render = f <= 0
        v = f*(.82+.25*math.sin(t*17+ph))
        o.scale = (w*(.5+.5*f), w*(.5+.5*f), max(.01, h*v)); o.location.z = z-h*.4*(1-v)
    for j, l in enumerate(lights): l.data.energy = 1500*f*(.85+.2*math.sin(t*23+j*2))
    wave.location.x = P.wave_x(t)
    show(wave, i == 10)

run(P, update)
