"""Nền 3D tập 7 (chạy trong Blender): sân khấu trò chơi ba cửa có dê và ô tô, bức tường trăm cửa.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy
from kit3d import SC, lin, mat, mesh, prim, box, beam, ring, run
import plan as P

rnd = random.Random(7)

def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); SC.collection.objects.link(o); o.location = loc; return o
def to(parent, *objs):
    for o in objs: o.parent = parent

# ---------------------------------------------------------------- sân khấu
box(-30, 30, -34, 14, -.4, 0.0, '#3b2a55', rough=.35, noise=.1, scale=.8)
for r, col in ((7.0, '#ffd23f'), (10.0, '#e8453c'), (13.0, '#3c7be0')):
    ring(0, -3.0, .012, r-.16, r, col, emit=.5)
for x in range(-20, 21):                                     # màn nhung
    beam((x*.9, 4.2, 0), (x*.9, 4.2, 15), .55, '#8a1f36' if x % 2 else '#a8293f', noise=.1)
box(-4.95, 4.95, -.05, .35, 4.5, 5.4, '#e8a23a', bevel=.08, metal=.4)
for k in range(21):
    prim('ball', (-4.7+k*.47, -.12, 4.95), (.22,)*3, '#fff1b8', emit=1.6)
edges = [-4.95]+[v for x in P.DOORS for v in (x-1.18, x+1.18)]+[4.95]
for a, b in zip(edges[::2], edges[1::2]):
    box(a, b, -.05, .3, 0, 4.5, '#2f62b0', bevel=.04)
box(-4.95, 4.95, 2.1, 2.4, 0, 4.5, '#f2d7a0', noise=.08)    # lòng sau cửa
for x in (-4.95, -1.6, 1.6, 4.95):
    box(x-.08, x+.08, .3, 2.1, 0, 4.5, '#c9a86a')

doors = []
for j, x in enumerate(P.DOORS):
    h = empty('cua%d' % j, (x-1.15, -.14, 0))
    to(h, box(0, 2.3, -.08, .08, .02, 4.46, '#c96a2c', bevel=.04, noise=.2, scale=2.2))
    for z0, z1 in ((.35, 2.05), (2.4, 4.1)):
        to(h, box(.3, 2.0, -.13, -.08, z0, z1, '#a8531f', bevel=.03))
    to(h, prim('ball', (1.95, -.2, 2.2), (.24,)*3, '#ffd23f', metal=.6, noise=0))
    doors.append(h)

def goat(name):
    g = empty(name)
    W, D = '#f4efe2', '#8a6a4a'
    to(g, prim('ball', (0, .1, .95), (1.5, .85, .95), W, noise=.06))
    for x, y in ((-.45, -.1), (.45, -.1), (-.45, .3), (.45, .3)):
        to(g, beam((x, y, 0), (x, y, .75), .09, W), prim('cyl', (x, y, .09), (.22, .22, .18), '#3a2a1c'))
    to(g, beam((.35, -.05, 1.1), (.45, -.3, 1.6), .2, W))
    to(g, prim('ball', (.45, -.4, 1.75), (.7, .62, .66), W, noise=.04), prim('ball', (.45, -.68, 1.6), (.42, .34, .32), '#e8d8c0', noise=0))
    for sg in (-1, 1):
        to(g, prim('cone', (.45+sg*.2, -.35, 2.2), (.17, .17, .48), D, rot=(.3, sg*.4, 0), noise=0))
        to(g, prim('ball', (.45+sg*.42, -.35, 1.82), (.42, .14, .2), '#d8c2a0', noise=0))
        to(g, prim('ball', (.45+sg*.14, -.7, 1.84), (.12,)*3, '#141014', noise=0))
    to(g, prim('cone', (.45, -.72, 1.28), (.18, .14, .34), D, rot=(math.pi, 0, 0), noise=0))
    to(g, beam((-.68, .1, 1.1), (-.88, .1, 1.4), .07, W))
    return g
goats = {0: goat('de0'), 2: goat('de2')}

# ô tô sau cửa giữa
red = '#e8332b'
box(-1.05, 1.05, .55, 1.6, .38, 1.05, red, bevel=.2, rough=.25)
box(-.65, .55, .65, 1.5, 1.0, 1.65, red, bevel=.24, rough=.25)
for x in (-.34, .24): box(x-.24, x+.24, .6, .66, 1.12, 1.5, '#bfe4ff', bevel=.03, noise=0)
for x in (-.65, .65):
    prim('cyl', (x, .55, .38), (.66, .66, .22), '#1d1410', rot=(math.pi/2, 0, 0)); prim('cyl', (x, .42, .38), (.3, .3, .06), '#c9d2de', rot=(math.pi/2, 0, 0), metal=.7)
prim('ball', (1.02, .6, .78), (.2,)*3, '#fff1b8', emit=1.4)

# ---------------------------------------------------------------- tường trăm cửa
C = P.WALL
box(C-60, C-6, -40, 14, -.39, .004, '#3b2a55', noise=.1); box(C-6, C+60, -40, 14, -.39, .006, '#3b2a55', noise=.1)
box(C-30, C+30, 1.2, 1.6, 0, 22, '#27365f', noise=.12, scale=.5)
box(C-5.1, C+5.1, .32, 1.2, 0, 14.7, '#2f62b0', bevel=.08)
cells = []
for n in range(100):
    x, _, z = P.cell(n)
    box(x-.4, x+.4, .26, .34, z-.6, z+.6, '#f2d7a0', noise=0)
    prim('ball', (x, .14, z), (.52, .22, .56), '#f4efe2', noise=0)
    for sg in (-1, 1):
        prim('cone', (x+sg*.15, .1, z+.36), (.12, .1, .3), '#8a6a4a', rot=(0, sg*.45, 0), noise=0)
        prim('ball', (x+sg*.1, .0, z+.05), (.09,)*3, '#141014', noise=0)
    h = empty('o%d' % n, (x-.41, -.14, z))
    to(h, box(0, .82, -.05, .05, -.62, .62, '#ffd23f' if n in (P.MINE, P.OTHER) else '#c96a2c', bevel=.03, noise=.1),
          prim('ball', (.68, -.09, 0), (.1,)*3, '#ffffff', noise=0))
    cells.append(h)

def update(t):
    for j, h in enumerate(doors): h.rotation_euler = (0, 0, -1.75*P.door(j, t))
    for j, g in goats.items():
        g.location, g.rotation_euler = P.goat(j, t)[0], (0, 0, P.goat(j, t)[1])
    for n, h in enumerate(cells): h.rotation_euler = (0, 0, -1.7*P.wall_open(n, t))

run(P, update)
