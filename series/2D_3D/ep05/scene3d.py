"""Nền 3D tập 5 (chạy trong Blender): tường thành đêm, người rơm, mũi tên, trại địch, lửa.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy
from kit3d import SC, lin, mat, mesh, prim, box, beam, ring, run
import plan as P

rnd = random.Random(9)
T, C = P.TOP, P.CAMP

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); SC.collection.objects.link(o); o.location = loc; o.parent = parent; return o
def to(parent, *objs):
    for o in objs: o.parent = parent
def family(o): return [o]+[x for c in o.children for x in family(c)]
def show(root, on):
    for o in family(root): o.hide_render = not on

# ---------------------------------------------------------------- trời đổi ngày/đêm
wd = SC.world.node_tree
ramp = next(n for n in wd.nodes if n.type == 'VALTORGB' and len(n.color_ramp.elements) == 3)
cloud = next(n for n in wd.nodes if n.type == 'MIX_RGB')
sun = bpy.data.lights['sun']
SKY = {True: (('#ffe2b5', '#5bb6ff', '#1552cf'), (1, 1, 1, 1), 4.2, (1.0, .76, .48)),
       False: (('#3b4f86', '#1b2a58', '#080d22'), (.08, .11, .24, 1), 2.1, (.56, .68, 1.0))}

def star(x, y, z, r): prim('ball', (x, y, z), (r,)*3, '#fff6c8', emit=2.5)
stars = empty('sao')
for _ in range(150):
    o = prim('ball', (rnd.uniform(-90, 190), 110, rnd.uniform(14, 75)), (rnd.uniform(.2, .5),)*3, '#fff6c8', emit=2.0); o.parent = stars
to(stars, prim('ball', (24, 90, 30), (7, 2, 7), '#fdf3c4', emit=1.3), prim('ball', (122, 90, 26), (7, 2, 7), '#fdf3c4', emit=1.3))

# ---------------------------------------------------------------- đất, núi
box(-160, 260, -70, 100, -2, 0.0, '#6d7a45', noise=.22, scale=.5)
for x, s in ((-50, 1.3), (-12, 1.0), (30, 1.4), (70, 1.1), (112, 1.3), (150, 1.2)):
    prim('ball', (x, 78, 0), (34*s, 14, 16*s), '#3f5f72', noise=.1)
    prim('ball', (x+12*s, 74, 0), (20*s, 12, 11*s), '#4a6f74', noise=.1)
for _ in range(240):
    x, y = rnd.uniform(-22, 22), rnd.uniform(-20, -1)
    prim('cone', (x, y, .14), (.14, .14, .34), rnd.choice(['#7c9c45', '#94a852', '#5f7c38']), noise=0)

# ---------------------------------------------------------------- tường thành
box(-30, 30, 0, 6, 0, T, '#8f7c68', noise=.14, scale=.9)
for row in range(int(T/.62)):
    x = -30+(row % 2)*.8
    while x < 30:
        w = rnd.uniform(1.3, 1.9)
        box(x+.04, min(30, x+w)-.04, -.07, .02, row*.62+.04, row*.62+.58, rnd.choice(['#a8937a', '#98846d', '#b4a086', '#8a7864']), bevel=.04, noise=.16, scale=2.0)
        x += w
box(-30, 30, -.25, 6.1, T-.22, T, '#b9a68c', bevel=.05)
for k in range(-13, 14):
    box(k*2.3-.55, k*2.3+.55, -.25, .25, T, T+.8, '#a8937a', bevel=.07, noise=.14)
for x in (-13.5, 13.5):
    box(x-2.6, x+2.6, 1.0, 5.5, T, T+3.0, '#a8231f', bevel=.08)
    for dz, ex, col in ((3.0, .9, '#4a5563'), (3.45, .3, '#5b6676'), (3.9, -.4, '#4a5563')):
        box(x-2.6-ex, x+2.6+ex, 1.0-ex*.6, 5.5+ex*.6, T+dz, T+dz+.42, col, bevel=.15)
for x in (-9.2, -4.6, 4.6, 9.2):                                             # đuốc
    beam((x, 2.2, T), (x, 2.2, T+1.9), .07, '#4a2a20')
    prim('ball', (x, 2.2, T+2.15), (.42, .42, .62), '#ff9a2e', emit=4.0)
    l = bpy.data.lights.new('duoc', 'POINT'); l.energy = 260; l.color = (1.0, .55, .22); o = bpy.data.objects.new('duoc', l); SC.collection.objects.link(o); o.location = (x, 1.6, T+2.2)
for x in (-7.0, 7.0):
    beam((x, 4.2, T), (x, 4.2, T+4.2), .08, '#8a5a30')
    mesh('co', [(x, 4.2, T+4.2), (x+1.9, 4.2, T+3.8), (x+1.9, 4.2, T+2.7), (x, 4.2, T+2.9)], [(0, 1, 2, 3)], mat('#c8322b', noise=0))

# đồ trên mặt thành: rơm, giỏ tên
straw = empty('rom_dong')
for _ in range(26):
    to(straw, prim('ball', (rnd.uniform(3.6, 5.4), rnd.uniform(2.0, 3.4), T+rnd.uniform(.15, .75)), (rnd.uniform(.6, 1.0), rnd.uniform(.5, .8), rnd.uniform(.3, .5)), rnd.choice(['#e2b84e', '#d6a93e', '#efcb68']), noise=.3, scale=6))
for _ in range(60):
    x, y = rnd.uniform(-1.0, 4.5), rnd.uniform(.4, 2.6)
    to(straw, beam((x, y, T+.03), (x+rnd.uniform(-.5, .5), y+rnd.uniform(-.3, .3), T+.05), .025, '#efcb68', noise=0))
quiver = empty('gio_ten')
to(quiver, prim('cyl', (1.0, 1.4, T+.45), (.6, .6, .9), '#7a4a28'), prim('cyl', (1.0, 1.4, T+.9), (.66, .66, .1), '#c98d55'))
for dx in (-.14, .1):
    to(quiver, beam((1.0+dx, 1.4, T+.6), (1.0+dx*2.4, 1.4, T+1.75), .025, '#d9b27a', noise=0), prim('cone', (1.0+dx*2.4, 1.4, T+1.8), (.18, .18, .26), '#e8453c', noise=0))

# ---------------------------------------------------------------- người rơm
def arrow3d(parent, p, d):
    a = (p[0]+d[0], p[1]+d[1], p[2]+d[2])
    return [beam(p, a, .024, '#f0cf92', noise=0), prim('ball', a, (.11, .11, .11), '#d8423a', noise=0)]

def dummy(x, z0, name):
    """gốc ở đỉnh tường; thân treo phía dưới, z0 = chân khi thả hết"""
    root = empty(name, (x, -.55, 0)); parts = []
    zb = 0.0
    to(root, prim('cyl', (0, 0, zb+.75), (.72, .5, 1.05), '#1c1a24', noise=.1),
             prim('cone', (0, 0, zb+.17), (.9, .62, .4), '#1c1a24'),
             prim('ball', (0, 0, zb+1.6), (.66, .6, .64), '#e2b84e', noise=.35, scale=7),
             prim('cyl', (0, 0, zb+1.92), (.8, .72, .1), '#2b2730'))
    for sg in (-1, 1):
        to(root, beam((sg*.3, 0, zb+1.1), (sg*.82, 0, zb+.6), .11, '#1c1a24'),
                 prim('ball', (sg*.86, 0, zb+.55), (.26, .24, .3), '#efcb68', noise=.35, scale=8),
                 beam((sg*.18, 0, zb+.2), (sg*.24, 0, zb-.35), .09, '#d6a93e', noise=.3))
    for _ in range(9):
        p = (rnd.uniform(-.32, .32), -.24, zb+rnd.uniform(.3, 1.7))
        parts.append(arrow3d(root, p, (rnd.uniform(-.35, .35), -rnd.uniform(.45, .8), rnd.uniform(.05, .45))))
    for pair in parts: to(root, *pair)
    rope = beam((x, -.3, T+.5), (x, -.3, T-1.0), .03, '#d9c49a', noise=0)
    return root, parts, rope, z0

# hình nộm đang bện dở, dựng đứng trên mặt thành
lam = dummy(1.9, 0, 'dang_ben'); lam[2].hide_render = True
lam[0].location = (1.9, 1.5, T+.4)
for pair in lam[1]:
    for o in pair: o.hide_render = True
D = []
for j, x in enumerate(range(-13, 14)):
    xx = x*1.25+rnd.uniform(-.2, .2)
    D.append(dummy(xx, (1.0 if j % 2 else 3.3)+rnd.uniform(-.25, .25), f'rom{j}'))

# ---------------------------------------------------------------- dây của lính thật
ropes = [beam((x, -.3, T+.4), (x, -.3, T-1.0), .035, '#d9c49a', noise=0) for x in P.CLIMBERS]
def stretch(o, x, ztop, zbot):
    o.location = (x, -.3, (ztop+zbot)/2); o.scale = (o.scale[0], o.scale[1], max(.05, ztop-zbot))

# ---------------------------------------------------------------- trại địch
box(C-22, C+22, -30, 30, -.01, .012, '#8a7350', noise=.22, scale=1.4)
def tent(x, y, s, col):
    prim('cone', (x, y, 1.5*s), (3.6*s, 3.6*s, 3.0*s), col, noise=.12)
    prim('cone', (x, y-1.55*s, .7*s), (1.1*s, .5*s, 1.4*s), '#2b2130', noise=0)
    prim('ball', (x, y, 3.05*s), (.24,)*3, '#e8453c')
TENTS = ((-6.0, 6.0, 1.2), (-1.4, 9.0, 1.0), (4.6, 6.5, 1.25), (9.0, 11, 1.0), (-9.5, 13, 1.1), (1.8, 16, 1.0))
for x, y, s in TENTS: tent(C+x, y, s, rnd.choice(['#c9b48c', '#b89a6e', '#d6c29a']))
for x in (-8.0, -3.6, 3.4, 8.0):
    beam((C+x, 4.0, 0), (C+x, 4.0, 4.4), .07, '#5b3a22')
    mesh('co', [(C+x, 4.0, 4.4), (C+x+1.5, 4.0, 4.05), (C+x, 4.0, 3.4)], [(0, 1, 2)], mat('#4a4f66', noise=0))
def campfire(x, y):
    for a in range(4):
        an = a*math.pi/4; beam((x-.55*math.cos(an), y-.55*math.sin(an), .1), (x+.55*math.cos(an), y+.55*math.sin(an), .22), .09, '#4a2a18')
    prim('cone', (x, y, .62), (.7, .7, 1.1), '#ff7a1e', emit=3.0); prim('cone', (x+.08, y-.1, .5), (.36, .36, .7), '#ffd84a', emit=3.5)
    l = bpy.data.lights.new('lua', 'POINT'); l.energy = 520; l.color = (1.0, .5, .18); o = bpy.data.objects.new('lua', l); SC.collection.objects.link(o); o.location = (x, y-.6, 1.6)
campfire(C-4.4, -.4); campfire(C+4.6, 1.4)
box(C-30, C+30, 44, 48, 0, 6.0, '#8f7c68', noise=.14)                       # thành nhìn từ xa
for k in range(-13, 14): box(C+k*2.3-.55, C+k*2.3+.55, 43.8, 44.3, 6.0, 6.9, '#a8937a')

blaze = []
for x, y, s in TENTS[:4]:
    for n in range(12):
        h = rnd.uniform(.7, 1.6)*s
        blaze.append((prim('cone', (C+x+rnd.uniform(-1.2, 1.2)*s, y-rnd.uniform(.6, 1.6)*s, rnd.uniform(.9, 2.6)*s), (rnd.uniform(.35, .7),)*2+(h,),
                           rnd.choice(['#e8330c', '#ff5a14', '#ff8c1e']), emit=1.0), h))
fires = []
for x, y, _ in TENTS[:4]:
    l = bpy.data.lights.new('chay', 'POINT'); l.energy = 2400; l.color = (1.0, .45, .15); o = bpy.data.objects.new('chay', l); SC.collection.objects.link(o); o.location = (C+x, y-3.0, 2.6); fires.append(o)

def update(t):
    i, k = P.seg(t)
    day = P.day(t)
    cols, cc, se, scol = SKY[day]
    for e, c in zip(ramp.color_ramp.elements, cols): e.color = lin(c)
    cloud.inputs['Color2'].default_value = cc
    sun.energy = se; sun.color = scol
    show(stars, not day)
    d = P.dummies(t)
    for root, parts, rope, z0 in D:
        show(root, d is not None); rope.hide_render = d is None
        if d is None: continue
        down, hit = d
        z = P.lerp(T-1.9, z0, down)
        root.location.z = z; root.rotation_euler = (0, .07*math.sin(t*2.0+root.location.x), 0)
        stretch(rope, root.location.x, T+.45, z+1.9)
        n = int(hit*len(parts)+.999) if hit > 0 else 0
        for j, pair in enumerate(parts):
            for o in pair: o.hide_render = j >= n
    show(lam[0], i == 2)
    for pair in lam[1]:
        for o in pair: o.hide_render = True
    cl = P.climbers(t)
    for j, o in enumerate(ropes):
        o.hide_render = not cl
        if cl: stretch(o, P.CLIMBERS[j], T+.45, cl[j][1]+1.7)
    show(straw, i in (2, 3)); show(quiver, i == 1)
    for n, (o, h) in enumerate(blaze):
        on = i == 11; o.hide_render = not on
        if on: o.scale.z = h*(P.ease_out(k/.3)*.75+.25)*(1+.22*math.sin(t*13+n*1.7))
    for o in fires: o.hide_render = i != 11

run(P, update)
