"""Nền 3D tập 13 (chạy trong Blender): tháp nghiêng Pisa trên bãi cỏ, dây cáp, khối chì, máy khoan.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy
from mathutils import Vector
from kit3d import SC, lin, mat, mesh, prim, box, beam, ring, run
import plan as P

rnd = random.Random(13)

def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); SC.collection.objects.link(o); o.location = loc; return o
def to(parent, *objs):
    for o in objs: o.parent = parent
def show(objs, on):
    for o in objs: o.hide_render = not on

box(-60, 60, -40, 80, -.4, 0.0, '#5aa83c', noise=.18, scale=.9)
box(-4.2, 4.2, -40, -1.5, 0, .02, '#e8ddc4', noise=.12)
ring(0, 0, .02, 2.2, 3.6, '#e8ddc4', noise=.1)
for _ in range(220):
    x, y = rnd.choice((-1, 1))*rnd.uniform(4.6, 14), rnd.uniform(-16, 12)
    prim('ball', (x, y, .06), (.18, .18, .1), rnd.choice(['#ffd23f', '#ffffff', '#3f8a2c', '#3f8a2c']), noise=0)
# nhà xa và cây
for x, y, w, h, c in ((-12, 26, 7, 4, '#e8c49a'), (-4, 34, 8, 5, '#d99a6a'), (6, 30, 7, 3.6, '#f2d9b0'), (14, 24, 6, 4.4, '#c9825a')):
    box(x-w/2, x+w/2, y, y+3, 0, h, c, noise=.15, scale=2)
    box(x-w/2-.2, x+w/2+.2, y-.2, y+3.2, h, h+.5, '#b5563a', bevel=.1)
    for k in range(int(w)-1): box(x-w/2+.6+k, x-w/2+1.0+k, y-.05, y, 1.2, 2.4, '#5a3a2a')
for x, y in ((-10, 6), (10, 8), (-13, -2), (13, 0)):
    beam((x, y, 0), (x, y, 1.6), .22, '#6b3a28')
    for dz, r in ((0, 2.2), (.9, 1.7), (1.7, 1.1)): prim('cone', (x, y, 2.0+dz), (r, r, 1.6), '#2f7d34', noise=.15)

# ---------------------------------------------------------------- tháp
tower = empty('thap', (0, 0, 0))
W, T, D = '#f4efe2', '#d9cdb4', '#8a7a60'
def disc(z0, z1, r, col): to(tower, prim('cyl', (0, 0, (z0+z1)/2), (r*2, r*2, z1-z0), col, noise=.06))
disc(0, 1.7, 1.7, W); disc(1.7, 1.9, 1.85, T)
for a in range(16):
    an = a*math.pi/8
    to(tower, beam((1.75*math.cos(an), 1.75*math.sin(an), .1), (1.75*math.cos(an), 1.75*math.sin(an), 1.6), .1, T, noise=0))
z = 1.9
for f in range(6):
    disc(z, z+1.18, 1.34, D)
    for a in range(18):
        an = a*math.pi/9+f*.1
        to(tower, beam((1.6*math.cos(an), 1.6*math.sin(an), z), (1.6*math.cos(an), 1.6*math.sin(an), z+1.05), .09, W, noise=0))
    disc(z+1.05, z+1.32, 1.78, W); z += 1.32
disc(z, z+1.1, 1.15, W); disc(z+1.1, z+1.35, 1.35, T)
for a in range(8):
    an = a*math.pi/4
    to(tower, prim('ball', (1.14*math.cos(an), 1.14*math.sin(an), z+.55), (.36, .36, .62), '#3a2a20', noise=0))

# dây cáp, khối chì, máy khoan
cables = [beam((0, y, 5), (-9, y*4, 0), .05, '#2b2730', noise=0) for y in (-1.3, 1.3)]
lead = []
for row in range(3):
    for j in range(4-row):
        lead.append(box(-4.4+row*.3+j*.62, -3.86+row*.3+j*.62, -.9, .4, row*.42, row*.42+.4, '#6a707c', bevel=.05, noise=.1))
drill = [box(-6.2, -4.8, -2.4, -1.2, 0, 1.0, '#ffb020', bevel=.12), box(-6.0, -5.2, -2.3, -1.3, 1.0, 1.7, '#e8453c', bevel=.1),
         beam((-4.9, -1.8, 1.3), (-2.2, -1.2, 0), .14, '#8a93a2', noise=0)]
for x in (-6.0, -5.0): drill.append(prim('cyl', (x, -2.45, .3), (.6, .6, .2), '#1d1410', rot=(math.pi/2, 0, 0)))
bit = drill[2]

def set_cable(o, a, b):
    a, b = Vector(a), Vector(b); d = b-a
    o.location = (a+b)/2; o.scale = (o.scale[0], o.scale[1], d.length); o.rotation_quaternion = d.to_track_quat('Z', 'Y')

def update(t):
    i, k = P.seg(t)
    a = math.radians(P.lean(t))
    tower.rotation_euler = (0, a, 0)
    for o, y in zip(cables, (-1.3, 1.3)):
        set_cable(o, (5*math.sin(a)-1.5*math.cos(a), y, 5*math.cos(a)+1.5*math.sin(a)), (-9, y*4, 0))
    show(cables, i == 2 and k > .2)
    show(lead, i >= 2 and i <= 8)
    for n, o in enumerate(lead): o.hide_render = o.hide_render or (i == 2 and n > (k-.4)*20)
    show(drill, i in (0, 5, 6, 7) and not (i == 5 and k < .4))

run(P, update)
