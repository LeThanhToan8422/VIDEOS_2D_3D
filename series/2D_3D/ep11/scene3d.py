"""Nền 3D tập 11 (chạy trong Blender): bờ biển lạ, thuyền buồm, quả đồi, sợi dây da vây quanh.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy
from kit3d import SC, lin, mat, mesh, prim, box, beam, ring, run
import plan as P

rnd = random.Random(11)
HX, HY = P.HILL

box(-6, 40, -36, 30, -.5, 0.0, '#e0b878', noise=.12, scale=1.1)          # bãi cát
box(-60, -6, -36, 8, -.9, -.2, '#2a86c8', rough=.15, noise=.06); box(-60, 60, 30, 120, -.9, -.05, '#2a86c8', rough=.15, noise=.06)
box(-60, -6, 8, 30, -.5, 0.0, '#e0b878', noise=.12)
for k in range(46): prim('ball', (-6+rnd.uniform(-.25, .25), -26+k*.75, -.12), (rnd.uniform(.4, .9), .8, .18), '#ffffff', emit=.25)
for _ in range(150):
    x, y = rnd.uniform(-5.6, 12), rnd.uniform(-12, 14)
    prim('ball', (x, y, .03), (rnd.uniform(.08, .26),)*2+(.08,), rnd.choice(['#c9a063', '#f2d9a8', '#b98f5a', '#ffffff']), noise=0)

# quả đồi: vòm nửa elip
R, H, NR, NA = (4.7, 3.5), 2.8, 10, 40
verts = []
for r in range(NR+1):
    v = r/NR*math.pi/2
    for a in range(NA):
        an = a/NA*2*math.pi
        verts.append((HX+R[0]*math.cos(v)*math.cos(an), HY+R[1]*math.cos(v)*math.sin(an), H*math.sin(v)))
faces = [(r*NA+a, r*NA+(a+1) % NA, (r+1)*NA+(a+1) % NA, (r+1)*NA+a) for r in range(NR) for a in range(NA)]
mesh('doi', verts, faces, mat('#5fa83a', noise=.25, scale=1.6), smooth=True)
def on_hill(x, y):
    q = 1-((x-HX)/R[0])**2-((y-HY)/R[1])**2
    return H*math.sqrt(max(0, q))
for _ in range(90):
    x, y = HX+rnd.uniform(-4.2, 4.2), HY+rnd.uniform(-3.1, 3.1)
    z = on_hill(x, y)
    if z <= .3: continue
    if rnd.random() < .25 and abs(x-HX) > 1.6:
        beam((x, y, z-.1), (x, y, z+.6), .08, '#6b3a28'); prim('ball', (x, y, z+1.0), (rnd.uniform(.7, 1.1),)*3, rnd.choice(['#2f7d34', '#3f9a3a']), noise=.15)
    else: prim('ball', (x, y, z+.05), (.22, .22, .14), rnd.choice(['#ffd23f', '#ff6f9c', '#ffffff', '#3f8a2c']), noise=0)
for x, y, h in ((9, 10, 5), (12, 4, 4.4), (8, 16, 5.6), (-3, 17, 5)):     # cọ
    beam((x, y, 0), (x+.5, y, h), .2, '#8a5a30')
    for a in range(7):
        an = a*.9
        prim('ball', (x+.5+1.1*math.cos(an), y+1.1*math.sin(an), h-.15), (2.4, .55, .25), '#2f9a3c', rot=(0, .35, an), noise=.1)

# thuyền buồm neo ven bờ
for bx, by, s in ((-10.5, 6.0, 1.0), (-13.5, 18.0, .8)):
    mesh('than', [(bx-2.6*s, by-1.0*s, .9*s), (bx+2.6*s, by-1.0*s, .9*s), (bx+2.6*s, by+1.0*s, .9*s), (bx-2.6*s, by+1.0*s, .9*s),
                  (bx-1.6*s, by-.6*s, -.3), (bx+1.6*s, by-.6*s, -.3), (bx+1.6*s, by+.6*s, -.3), (bx-1.6*s, by+.6*s, -.3)],
         [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1)], mat('#7a3d22', noise=.2, scale=2))
    beam((bx, by, .8), (bx, by, 5.4*s), .1*s, '#5a2c18')
    mesh('buom', [(bx-1.8*s, by, 4.9*s), (bx+1.8*s, by, 4.9*s), (bx+2.1*s, by-.5, 2.0*s), (bx-2.1*s, by-.5, 2.0*s)], [(0, 1, 2, 3)], mat('#f4ead2', noise=.05))
for x, y, r in ((18, 55, 26), (38, 46, 20)):
    prim('cone', (x, y, r*.28), (r*1.8, r*1.8, r*.56), '#8a9a5a', noise=.1)

# sợi dây da quanh chân đồi: hiện dần
N_ = 96
cord = []
for j in range(N_):
    a, b = P.on_rope(j/N_), P.on_rope((j+1)/N_)
    cord.append(beam((a[0], a[1], .32), (b[0], b[1], .32), .1, '#8a2f1a', noise=0))
    if j % 8 == 0: cord.append(beam((a[0], a[1], 0), (a[0], a[1], .6), .09, '#5a2c18', noise=0))
keys = []
for j in range(N_):
    keys.append(j/N_)
    if j % 8 == 0: keys.append(j/N_)

def update(t):
    u = P.rope(t)
    for o, k in zip(cord, keys): o.hide_render = k >= u

run(P, update)
