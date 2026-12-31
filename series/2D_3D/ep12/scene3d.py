"""Nền 3D tập 12 (chạy trong Blender): bến cảng mùa đông, bến xứ nóng, bến Ấn Độ, thuyền gỗ chở đá.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy
from kit3d import SC, lin, mat, mesh, prim, box, beam, ring, run
import plan as P

rnd = random.Random(12)

def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); SC.collection.objects.link(o); o.location = loc; return o
def to(parent, *objs):
    for o in objs: o.parent = parent

def dock(X, ground, plank):
    box(X-40, X+40, -36, 1.5, -.39, .004, ground, noise=.15, scale=1.1)
    for k in range(-24, 24):
        box(X+k*.55+.02, X+k*.55+.53, -1.2, 2.2, -.1, .06+rnd.uniform(0, .02), plank, noise=.25, scale=3)
    for x in range(-12, 13, 3): prim('cyl', (X+x, 2.1, .3), (.45, .45, .9), '#5a2c18')
for X, sea in ((0, '#2a6a9a'), (P.HOT, '#1f9ac0'), (P.IND, '#2a9a9a')):
    box(X-45, X+45, 1.8, 90, -.9, -.12, sea, rough=.15, noise=.08)
    for _ in range(60):
        x, y = X+rnd.uniform(-20, 20), rnd.uniform(3, 30)
        box(x, x+rnd.uniform(.6, 1.8), y, y+.12, -.12, -.07, '#cdeeff', emit=.3)

# quê nhà: bến gỗ, tuyết, nhà gạch
dock(0, '#c9ced8', '#8a5a34')
for x, y, c in ((-11, 26, '#9a4a3a'), (-6, 30, '#7a5a4a'), (7, 28, '#8a3f34'), (12, 24, '#6a4a5a')):
    box(x-1.8, x+1.8, y, y+2, -.1, 4.2, c, noise=.2, scale=2)
    mesh('mai', [(x-2.1, y-.3, 4.1), (x+2.1, y-.3, 4.1), (x+2.1, y+2.3, 4.1), (x-2.1, y+2.3, 4.1), (x, y-.3, 5.8), (x, y+2.3, 5.8)],
         [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], mat('#eef4ff', noise=.06))
    for dx in (-1, 0, 1):
        for z in (1.2, 2.8): box(x+dx-.3, x+dx+.3, y-.06, y, z-.4, z+.4, '#ffe0a0', emit=.7)
for _ in range(70): prim('ball', (rnd.uniform(-9, 9), rnd.uniform(-10, 8), rnd.uniform(1.5, 10)), (.1,)*3, '#ffffff', emit=.8)

# xứ nóng: cát, cọ, lều; Ấn Độ: đền vòm
def palm(x, y, h):
    beam((x, y, 0), (x+.6, y, h), .2, '#8a5a30')
    for a in range(7):
        an = a*.9
        prim('ball', (x+.6+1.1*math.cos(an), y+1.1*math.sin(an), h-.15), (2.4, .55, .25), '#2f9a3c', rot=(0, .35, an), noise=.1)
H = P.HOT
dock(H, '#e8c084', '#a87a4c')
for x, y, h in ((-6.4, .2, 5.6), (6.0, .6, 6.2), (-9, -4, 5)): palm(H+x, y, h)
prim('ball', (H+9, 60, 17), (7, 2, 7), '#fff2a0', emit=2.0)
I = P.IND
dock(I, '#d9a46a', '#8a5a34')
for x, h in ((-9, 3.6), (-4.5, 5.2), (5, 4.4), (9.5, 3.4)):
    box(I+x-1.7, I+x+1.7, 24, 27, -.1, h, '#f2d9b0', noise=.1)
    prim('ball', (I+x, 25.5, h), (3.2, 3.0, 3.4), '#e8a84a', noise=.08); prim('cone', (I+x, 25.5, h+2.2), (.5, .5, 1.4), '#ffd23f', metal=.5)
    for dx in (-.9, 0, .9): box(I+x+dx-.3, I+x+dx+.3, 23.95, 24, .2, 2.0, '#7a3d22', bevel=.1)
for x, y, h in ((-7.4, .4, 5.4), (7.2, .2, 5.8)): palm(I+x, y, h)

# thuyền gỗ
ship = empty('thuyen', (0, 5.0, 0))
to(ship, mesh('than', [(-5.2, -1.4, 1.6), (5.4, -1.4, 1.6), (5.4, 1.4, 1.6), (-5.2, 1.4, 1.6), (-3.6, -.9, -.3), (3.4, -.9, -.3), (3.4, .9, -.3), (-3.6, .9, -.3)],
              [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1)], mat('#7a3d22', noise=.25, scale=2.5)),
   box(-5.3, 5.5, -1.52, -1.4, 1.35, 1.75, '#c98a4c', bevel=.04), box(-5.0, 5.2, -1.46, -1.4, .55, .72, '#c98a4c'))
for x in (-3.9, 3.9):
    to(ship, beam((x, .6, 1.5), (x, .6, 8.2), .14, '#5a2c18'))
    for z0, z1, w in ((2.9, 5.0, 1.5), (5.4, 7.6, 1.2)):
        to(ship, mesh('buom', [(x-w, .5, z1), (x+w, .5, z1), (x+w*1.12, .1, z0), (x-w*1.12, .1, z0)], [(0, 1, 2, 3)], mat('#c9bb98', noise=.12)))
to(ship, mesh('co', [(-3.9, .6, 8.2), (-2.7, .6, 7.95), (-3.9, .6, 7.7)], [(0, 1, 2)], mat('#e8453c', noise=0)))
blocks = []
for row, n in ((0, 6), (1, 5), (2, 3)):
    for j in range(n):
        x = (j-(n-1)/2)*.92
        o = prim('box', (x, -.7, 2.02+row*.82), (.84, .9, .76), '#8fd0f2', bevel=.12, rough=.08, emit=.08)
        o.parent = ship; blocks.append((o, x, 1.62+row*.82, row))

def update(t):
    i, k = P.seg(t)
    v = P.ice(t)
    ship.location.x = P.ship_x(t); ship.location.z = .05*math.sin(t*2.2)
    for n, (o, x, base, row) in enumerate(blocks):
        s = max(0.02, v*1.15-(row*.12)) if v < 1 else 1.0
        s = min(1.0, s)
        o.hide_render = v < .5 and row == 2
        o.scale = (s, s, s); o.location.z = base+.38*s

run(P, update)
