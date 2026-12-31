"""Nền 3D tập 8 (chạy trong Blender): cây cổ thụ có hốc tổ ong, đồng hoa, núi xa; bãi tuyết.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from kit3d import SC, lin, mat, mesh, prim, box, beam, ring, run
import plan as P

rnd = random.Random(8)

box(-60, 60, -40, 80, -.4, 0.0, '#5aa83c', noise=.2, scale=.9)
for _ in range(260):                                                     # cỏ, hoa
    x, y = rnd.uniform(-14, 14), rnd.uniform(-14, 10)
    if rnd.random() < .5:
        beam((x, y, 0), (x, y, .5), .025, '#3f8a2c', noise=0)
        prim('ball', (x, y, .55), (.3, .3, .16), rnd.choice(['#ffd23f', '#ff6f9c', '#ffffff', '#b06be0', '#ff8a3c']), noise=0)
    else:
        for d in (-.12, 0, .12): prim('cone', (x+d, y, .2), (.12, .12, .45), '#3f8a2c', rot=(0, d*2, 0), noise=0)
for x, y, r in ((-30, 50, 26), (8, 60, 34), (38, 48, 22)):
    prim('cone', (x, y, r*.35), (r*1.8, r*1.8, r*.7), '#5f8fb0', noise=.08)
# cây cổ thụ có hốc tổ
prim('cyl', (0, 2.6, 6), (7.2, 3.4, 12), '#7a4a28', noise=.3, scale=2.6)
for k in range(26):
    a = rnd.uniform(-1.3, 1.3); x, y = 3.62*math.sin(a), 2.6-1.72*math.cos(a)
    beam((x, y, rnd.uniform(0, 3)), (x, y, rnd.uniform(5, 11)), rnd.uniform(.05, .11), '#5c3820', noise=0)
prim('cyl', (0, .95, 4.0), (4.4, 4.8, .2), '#3a2414', rot=(math.pi/2, 0, 0), noise=.2)
prim('cyl', (0, .82, 4.0), (3.8, 4.2, .12), '#1d1009', rot=(math.pi/2, 0, 0), noise=0)
for row in range(5):                                                     # bánh tổ sáp
    n = (4, 5, 4, 3, 2)[row]
    for c in range(n):
        x = (c-(n-1)/2)*.6; z = 5.6-row*.52
        prim('cyl', (x, .7, z), (.66, .66, .24), '#f2b521', rot=(math.pi/2, 0, 0), noise=.1)
        prim('cyl', (x, .56, z), (.44, .44, .08), rnd.choice(['#c9860c', '#e09a10', '#a86c08']), rot=(math.pi/2, 0, 0), noise=0)
for sg in (-1, 1):
    beam((sg*3, 2.4, 7), (sg*7, 1.8, 9.5), .4, '#7a4a28', noise=.25)
    for _ in range(34):
        prim('ball', (sg*rnd.uniform(3.2, 9), rnd.uniform(1.0, 3.6), rnd.uniform(8, 12.5)), (rnd.uniform(1.0, 2.0),)*3, rnd.choice(['#3f9a3a', '#56b341', '#2f7d34']), noise=.15)
for _ in range(30):
    prim('ball', (rnd.uniform(-4, 4), rnd.uniform(1.5, 4), rnd.uniform(9, 13)), (rnd.uniform(1.4, 2.4),)*3, rnd.choice(['#3f9a3a', '#56b341', '#2f7d34']), noise=.15)
for x, y, h in ((-9, 7, 7), (10, 9, 8), (-13, 14, 9), (14, 16, 7)):
    beam((x, y, 0), (x, y, h*.5), .4, '#7a4a28')
    for dz, r in ((0, 3.6), (1.4, 2.8), (2.6, 1.8)): prim('cone', (x, y, h*.55+dz), (r, r, 2.4), '#2f7d34', noise=.15)

# bãi tuyết
C = P.SNOW
box(C-40, C+40, -30, 40, -.39, .01, '#eef4ff', noise=.08, scale=.8)
for _ in range(90):
    prim('ball', (C+rnd.uniform(-9, 9), rnd.uniform(-9, 8), rnd.uniform(.3, 8)), (.1,)*3, '#ffffff', emit=.8)
for x, y in ((-4.5, 3), (4.8, 4), (-7, 8), (7.5, 9), (0, 11)):
    beam((C+x, y, 0), (C+x, y, 1.6), .25, '#6b3a28')
    for dz, r in ((0, 3.0), (1.2, 2.3), (2.3, 1.5)):
        prim('cone', (C+x, y, 2.2+dz), (r, r, 2.0), '#3f7a6a', noise=.15); prim('cone', (C+x, y, 2.75+dz), (r*.5, r*.5, .9), '#ffffff', noise=0)
for z, r in ((.7, 1.4), (1.75, 1.0), (2.55, .7)): prim('ball', (C+2.4, 0, z), (r,)*3, '#ffffff', noise=0)
for d in (-.14, .14): prim('ball', (C+2.4+d, -.34, 2.62), (.1,)*3, '#141014', noise=0)
prim('cone', (C+2.4, -.5, 2.5), (.12, .12, .4), '#ff8a1f', rot=(math.pi/2, 0, 0), noise=0)

run(P, lambda t: None)
