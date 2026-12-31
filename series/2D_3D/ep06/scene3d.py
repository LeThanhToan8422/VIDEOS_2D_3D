"""Nền 3D tập 6 (chạy trong Blender): đại sảnh kính, thang nâng có lò xo và chốt, kho hàng thang cũ, phố nhà cao tầng.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy
from mathutils import Vector
from kit3d import SC, lin, mat, mesh, prim, box, beam, ring, run
import plan as P

rnd = random.Random(12)

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); SC.collection.objects.link(o); o.location = loc; o.parent = parent; return o
def to(parent, *objs):
    for o in objs: o.parent = parent
def span(o, a, b):
    """đặt thanh trụ nối a tới b"""
    a, b = Vector(a), Vector(b); d = b-a
    o.location = (a+b)/2; o.scale = (o.scale[0], o.scale[1], max(.001, d.length)); o.rotation_quaternion = d.to_track_quat('Z', 'Y')

# ---------------------------------------------------------------- đại sảnh khung sắt, kính
box(-30, 30, -30, 16, -.5, 0.0, '#8a5a34', noise=.18, scale=1.4)
for k in range(-30, 30):
    box(k*1.0+.02, k*1.0+.98, -30, 16, 0, .006+rnd.uniform(0, .006), rnd.choice(['#b98552', '#a8754a', '#c99662']), noise=.2, scale=2.2)
for x in range(-16, 17, 4):
    beam((x, 14, 0), (x, 14, 10), .2, '#2f6e8a')
    pts = [(x+2-2*math.cos(a*math.pi/8), 14, 10+2*math.sin(a*math.pi/8)) for a in range(9)]
    for a, b in zip(pts, pts[1:]): beam(a, b, .13, '#2f6e8a')
for z in (3.4, 6.8, 10.0): beam((-18, 14, z), (18, 14, z), .12, '#e8c25a', metal=.4)
for x in range(-14, 15, 7):
    mesh('co', [(x-1.0, 13.7, 9.2), (x+1.0, 13.7, 9.2), (x+1.0, 13.7, 7.4), (x, 13.7, 7.9), (x-1.0, 13.7, 7.4)], [(0, 1, 2, 3, 4)], mat(('#c8322b', '#2f62b0', '#e0a51f')[(x//7) % 3], noise=0))
def khangia(cx, y0, n, spread):
    """đám đông 3D ở xa"""
    for _ in range(n):
        x, y = cx+rnd.uniform(-spread, spread), y0+rnd.uniform(0, 4)
        col = rnd.choice(['#3a3344', '#7d1f1c', '#2f62b0', '#2f9a3c', '#8a4aa8', '#c98d55'])
        prim('cone', (x, y, .75), (.95, .8, 1.5), col, noise=0); prim('ball', (x, y, 1.75), (.66,)*3, '#fdfbf6', noise=0)
        for d in (-.12, .12): prim('ball', (x+d, y-.31, 1.78), (.09,)*3, '#141014', noise=0)
        if rnd.random() < .6:
            prim('cyl', (x, y, 2.18), (.46, .46, .4), '#1d1410'); prim('cyl', (x, y, 2.0), (.72, .72, .06), '#1d1410')
khangia(-8, 5.0, 26, 5); khangia(8, 5.0, 26, 5); khangia(0, 7.5, 22, 4)

# ---------------------------------------------------------------- hai thanh dẫn có răng cưa, ròng rọc, tời
for sg in (-1, 1):
    box(sg*1.75-.16, sg*1.75+.16, .15, .55, 0, 11.0, '#8a5230', bevel=.03, noise=.2, scale=2)
    for n in range(2, 52):
        z = n*.2; x0 = sg*1.6
        mesh('rang', [(x0, .12, z), (x0-sg*.17, .12, z), (x0, .12, z+.18), (x0, .5, z), (x0-sg*.17, .5, z), (x0, .5, z+.18)],
             [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)], mat('#4a4f5c', metal=.7, noise=0))
box(-2.3, P.SIDE+.5, .1, .6, 10.9, 11.3, '#6b3a28', bevel=.05)
for x in (0, P.SIDE):
    prim('cyl', (x, -.02, 10.75), (.8, .8, .2), '#3b3b45', rot=(math.pi/2, 0, 0), metal=.8)
beam((P.SIDE+.5, .3, 0), (P.SIDE+.5, .3, 10.9), .16, '#6b3a28')
box(P.SIDE-.45, P.SIDE+.45, -.3, .5, 0, .35, '#6b3a28', bevel=.05)
prim('cyl', (P.SIDE, .05, .55), (.55, .55, .9), '#c98d55', rot=(0, math.pi/2, 0))
beam((0, -.05, 11.1), (P.SIDE, -.05, 11.1), .035, '#e6cf98', noise=0)

def rope(a, b, r=.05):
    o = beam(a, b, r, '#e6cf98', noise=0); return o
r_main = rope((0, 0, 5), (0, 0, 11))
r_side = rope((P.SIDE, -.05, P.SIDE_Z), (P.SIDE, -.05, 10.9))       # nhánh bên, phần trên chỗ chặt
r_low = rope((P.SIDE, -.05, .8), (P.SIDE, -.05, P.SIDE_Z))
r_end = rope((P.SIDE, -.05, .9), (P.SIDE+.35, -.3, .1))

# ---------------------------------------------------------------- sàn nâng: khung, lò xo, hai chốt
car = empty('san')
to(car, box(-1.42, 1.42, -.95, 1.0, -.16, .14, '#c98d55', bevel=.03, noise=.2, scale=2.4), box(-1.5, 1.5, -1.0, -.92, -.22, .18, '#7a4a28', bevel=.02))
for x in (-1.32, 1.32):
    to(car, beam((x, .6, 0), (x, .6, 3.15), .09, '#7a4a28'), beam((x, -.85, .1), (x, -.85, .95), .06, '#7a4a28'), beam((x, -.85, .95), (x, .6, 1.1), .05, '#7a4a28'))
to(car, box(-1.45, 1.45, .45, .75, 3.0, 3.24, '#8a5230', bevel=.03))
spring = [rope((0, 0, 0), (0, 0, 1), .075) for _ in range(12)]
for o in spring: o.data.materials[0] = mat('#3c7be0', rough=.3, metal=.6, noise=0)
pawls = []
for sg in (-1, 1):
    b = box(sg*.62-.42, sg*.62+.42, .02, .34, 3.3, 3.52, '#e8453c', bevel=.02, noise=0)
    tip = prim('cone', (sg*1.14, .18, 3.41), (.3, .34, .28), '#e8453c', rot=(0, sg*math.pi/2, 0), noise=0)
    link = rope((0, .18, 3.6), (sg*.5, .18, 3.45), .03); link.data.materials[0] = mat('#2b2730', metal=.5, noise=0)
    pawls.append((sg, b, tip, link))

# ---------------------------------------------------------------- kho hàng: thang cũ không chốt
O = P.OLD
box(O-14, O+14, -20, 10, -.3, .008, '#9a7a58', noise=.22, scale=1.3)
box(O-12, O+12, 4.0, 4.6, 0, 9, '#b7573f', noise=.16, scale=1.4)
for row in range(18):
    x = O-12+(row % 2)*.6
    while x < O+12:
        box(x+.04, x+1.16, 3.95, 4.02, row*.45+.04, row*.45+.41, rnd.choice(['#c96a4c', '#b25a42', '#d27a5a']), bevel=.02, noise=.14); x += 1.2
for sg in (-1, 1): beam((O+sg*1.6, .4, 0), (O+sg*1.6, .4, 8.5), .14, '#6b3a28')
box(O-1.9, O+1.9, .2, .6, 8.4, 8.8, '#6b3a28', bevel=.04)
old = empty('thang_cu')
to(old, box(-1.45, 1.45, -.9, .9, -.16, .14, '#a87a4c', bevel=.03, noise=.25, scale=2.4))
for x, y, s in ((.75, .2, .85), (-.95, .35, .65)):
    to(old, box(x-s/2, x+s/2, y-s/2, y+s/2, .14, .14+s, '#d6a25a', bevel=.04, noise=.2), box(x-s/2-.02, x+s/2+.02, y-s/2-.02, y-s/2, .14+s*.42, .14+s*.58, '#8a5230'))
for x in (-1.3, 1.3): to(old, beam((x, 0, 0), (0, 0, 2.9), .03, '#e6cf98', noise=0))
old_rope = rope((O, 0, 6), (O, 0, 8.4))
for x, z in ((O-3.8, 0), (O+3.6, 0), (O+3.9, .9), (O+4.6, 0)):
    box(x-.45, x+.45, 1.6, 2.5, z, z+.9, '#c9914f', bevel=.04, noise=.2)

# ---------------------------------------------------------------- phố nhà chọc trời
C = P.CITY
box(C-60, C+60, -40, 90, -.3, .008, '#8d929c', noise=.15, scale=.8)
towers = []
for x, y, w, h, col in ((-9.5, 14, 4.6, 17, '#4f9ac9'), (-3.6, 19, 4.4, 24, '#e8a23a'), (2.4, 15, 4.2, 20, '#7d6ab8'), (8.2, 20, 4.8, 27, '#4fb08a'), (13.5, 16, 4.0, 15, '#c96a4c'), (-15, 21, 4.6, 19, '#c96a8c')):
    root = empty('thap', (C+x, y, 0))
    to(root, box(-w/2, w/2, 0, 3, 0, h, col, bevel=.15, noise=.08))
    for zz in range(1, int(h), 2):
        for k in range(3):
            xx = -w/2+.45+k*(w-.9)/2
            to(root, box(xx-.38, xx+.38, -.08, 0, zz+.2, zz+1.2, '#fff1b8' if rnd.random() < .35 else '#bfe4ff', noise=0))
    to(root, box(-w/4, w/4, .7, 2.3, h, h+1.3, col, bevel=.15), beam((0, 1.5, h+1.3), (0, 1.5, h+3.4), .09, '#c9d6e2', metal=.7))
    towers.append(root)
for x in (-7.0, 6.6): beam((C+x, -.5, 0), (C+x, -.5, 3.2), .09, '#3a3344'); prim('ball', (C+x, -.5, 3.4), (.6,)*3, '#fff1b8', emit=1.2)

def update(t):
    i, k = P.seg(t)
    z, e, cut = P.lift(t), P.engage(t), P.cut(t)
    car.location = (0, 0, z)
    # lò xo: dây căng thì cong lên, đứt thì bung phẳng
    bend = .72*(1-e)
    pts = [(-1.05+2.1*n/12, -.02, z+3.38+bend*math.sin(math.pi*n/12)) for n in range(13)]
    for o, a, b in zip(spring, pts, pts[1:]): span(o, a, b)
    apex = z+3.38+bend
    for sg, bar, tip, link in pawls:
        dx = sg*.34*e
        bar.location = (sg*.62+dx, .18, z+3.02); tip.location = (sg*1.12+dx, .18, z+3.02)
        span(link, (0, .18, apex-.3*(1-e)-.1), (sg*(.3+.34*e), .18, z+3.1))
    loose = .5 if cut else 0.0
    if cut: span(r_main, (0, 0, apex), (.55, -.1, apex+1.5))       # đầu dây đứt rũ xuống
    else: span(r_main, (0, 0, apex), (0, 0, 10.9))
    r_side.hide_render = cut; r_end.hide_render = not cut
    od = P.old_drop(t); old.location = (O, 0, od)
    if i == 1 and k >= .38: span(old_rope, (O, 0, 6.6), (O+.3, 0, 8.4))
    else: span(old_rope, (O, 0, od+2.9), (O, 0, 8.4))
    u = P.tower(t)
    for n, root in enumerate(towers): root.scale = (1, 1, max(.03, P.clamp(u*1.5-n*.09)))

run(P, update)
