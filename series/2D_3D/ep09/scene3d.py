"""Nền 3D tập 9 (chạy trong Blender): sân rồng cột đỏ, bàn đặt vỏ ốc; sân làng nhà tranh, luỹ tre.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from kit3d import SC, lin, mat, mesh, prim, box, beam, ring, run
import plan as P

rnd = random.Random(9)

# ---------------------------------------------------------------- sân rồng
box(-30, 30, -36, 16, -.4, 0.0, '#b9603a', noise=.15, scale=.9)
for x in range(-20, 20):
    for y in range(-18, 8):
        if (x+y) % 2 == 0: box(x*1.3+.03, x*1.3+1.27, y*1.3+.03, y*1.3+1.27, 0, .006+rnd.uniform(0, .006), '#cf7a4a', noise=.18, scale=2)
box(-2.6, 2.6, -18, 6, 0, .02, '#b3252a', noise=.08)
box(-6, 6, 3.6, 8, 0, .5, '#d9b56a', bevel=.08, noise=.15)
box(-1.3, 1.3, 4.6, 5.4, .5, 1.5, '#e0a51f', bevel=.1, metal=.4); box(-1.5, 1.5, 5.3, 5.7, .5, 3.8, '#c8322b', bevel=.12)
prim('ball', (0, 5.15, 3.4), (.8, .3, .8), '#ffd23f', metal=.6, noise=0)
for x in (-7.5, -4.5, 4.5, 7.5):
    for y in (-2.0, 4.5):
        prim('cyl', (x, y, 3.6), (.8, .8, 7.2), '#b3252a', noise=.1); prim('cyl', (x, y, .2), (1.2, 1.2, .4), '#d9d2c4'); prim('cyl', (x, y, 7.2), (1.1, 1.1, .35), '#ffd23f', metal=.4)
box(-9.5, 9.5, 6.8, 7.4, 0, 7.4, '#e6c48a', noise=.12, scale=1.4)
for x in range(-8, 9, 4): box(x-1.1, x+1.1, 6.7, 6.8, 1.6, 5.0, '#7a2a1c', bevel=.05)
for k, (w, z) in enumerate(((10.6, 7.4), (9.4, 8.2), (8.0, 9.0))):
    box(-w, w, -2.8+k*.9, 8.0, z, z+.55, '#2f7d5a' if k % 2 == 0 else '#256a4c', bevel=.15)
    for sg in (-1, 1): prim('cone', (sg*w, -2.8+k*.9, z+.8), (.5, .5, 1.0), '#ffd23f', rot=(0, sg*.9, 0))

def shell(cx, cy, z, s):
    """vỏ ốc xoắn: chuỗi khối tròn nhỏ dần"""
    for j in range(70):
        a = j*.21; r = s*(1-j/78)
        prim('ball', (cx+r*math.cos(a), cy, z+r*math.sin(a)), (s*.72*(1-j/82),)*3, '#e8d3b0' if (j//5) % 2 else '#b9845a', noise=.05)
box(-1.2, 1.2, -2.2, -.8, 1.0, 1.2, '#7a3d22', bevel=.05)
for x in (-1.0, 1.0):
    for y in (-2.0, -1.0): beam((x, y, 0), (x, y, 1.05), .08, '#5a2c18')
box(-.95, .95, -2.05, -.95, 1.2, 1.3, '#ffd23f', bevel=.04, noise=0)
shell(0, -1.5, 2.0, .62)

# ---------------------------------------------------------------- sân làng
V = P.VIL
box(V-40, V+40, -36, 50, -.39, .004, '#c9a063', noise=.18, scale=1.1)
box(V-40, V-9, 3, 40, 0, .03, '#6fbf3f', noise=.2, scale=2); box(V+9, V+40, 3, 40, 0, .03, '#6fbf3f', noise=.2, scale=2)
for x, y in ((-3.6, 5.0), (5.2, 7.5)):
    box(V+x-2.2, V+x+2.2, y, y+3, 0, 2.6, '#e0b878', noise=.15, scale=2)
    box(V+x-.6, V+x+.6, y-.05, y, 0, 1.9, '#6b3a28')
    mesh('mai', [(V+x-3.0, y-.8, 2.4), (V+x+3.0, y-.8, 2.4), (V+x+3.0, y+3.8, 2.4), (V+x-3.0, y+3.8, 2.4), (V+x-1.8, y+1.5, 4.8), (V+x+1.8, y+1.5, 4.8)],
         [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], mat('#c99a3c', noise=.3, scale=3))
for _ in range(46):
    x = V+rnd.choice((-1, 1))*rnd.uniform(7, 14); y = rnd.uniform(1, 16); h = rnd.uniform(5, 9); d = rnd.uniform(-.8, .8)
    beam((x, y, 0), (x+d, y, h), .09, rnd.choice(['#6a9a3a', '#88b04a']))
    for _ in range(5): prim('ball', (x+d+rnd.uniform(-.8, .8), y+rnd.uniform(-.5, .5), h+rnd.uniform(-1.4, .5)), (1.1, .5, .45), rnd.choice(['#4f9a35', '#66ad3f']), noise=.1)
for x, y, r in ((-28, 45, 24), (6, 55, 32), (34, 44, 20)):
    prim('cone', (V+x, y, r*.3), (r*1.8, r*1.8, r*.6), '#5f9a8a', noise=.08)
for _ in range(90):
    x, y = V+rnd.uniform(-8, 8), rnd.uniform(-11, 3)
    prim('ball', (x, y, .03), (rnd.uniform(.1, .3),)*2+(.08,), rnd.choice(['#a8845a', '#7fae46', '#d9bd85']), noise=0)

run(P, lambda t: None)
