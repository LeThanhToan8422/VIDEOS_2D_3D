"""Nền 3D tập 4 (chạy trong Blender): đường đua, khán đài, sáu con ngựa, xe lăn gỗ, túi vàng.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy
from kit3d import SC, lin, mat, mesh, prim, box, beam, ring, run
import plan as P

rnd = random.Random(7)

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); SC.collection.objects.link(o); o.location = loc; o.parent = parent; return o
def to(parent, *objs):
    for o in objs: o.parent = parent
def family(o): return [o]+[x for c in o.children for x in family(c)]
def show(root, on):
    for o in family(root): o.hide_render = not on

def tree(x, y, s=1.0):
    beam((x, y, 0), (x, y, 2.3*s), .17*s, '#8a5a30')
    for dx, dz, r in ((0, 3.2, 2.1), (-.75, 2.7, 1.5), (.8, 2.75, 1.45), (.15, 4.0, 1.35)):
        prim('ball', (x+dx*s, y+rnd.uniform(-.2, .2), dz*s), (r*s,)*3, rnd.choice(['#57b32a', '#73c933', '#43992a']), noise=.22, scale=3.0)

def flag(x, y, col, h=4.2):
    beam((x, y, 0), (x, y, h), .07, '#8a5a30'); prim('ball', (x, y, h+.1), (.24,)*3, '#ffce3a', metal=.6)
    mesh('co', [(x, y, h), (x+1.5, y, h-.35), (x, y, h-.95)], [(0, 1, 2)], mat(col, noise=0))

# ---------------------------------------------------------------- đất, đường đua, rào
box(-160, 160, -60, 90, -2, 0.0, '#79b648', noise=.18, scale=.5)
box(-30, 30, -2.8, 4.2, -.02, .012, '#d9a56b', noise=.2, scale=1.4)
for y in (-.0+.6, 4.2, -2.8):
    box(-30, 30, y-.05, y+.05, .012, .02, '#fff3d6', noise=0)
for _ in range(260):
    prim('ball', (rnd.uniform(-22, 22), rnd.uniform(-2.6, 4.0), .02), (rnd.uniform(.05, .16),)*2+(.04,), rnd.choice(['#b98552', '#e8bd85', '#a9764a']), noise=0)
for x in range(-28, 29, 2):
    beam((x, 4.9, 0), (x, 4.9, 1.1), .09, '#a8231f')
beam((-28, 4.9, 1.05), (28, 4.9, 1.05), .08, '#e8453c'); beam((-28, 4.9, .6), (28, 4.9, .6), .06, '#e8453c')
for k in range(8):                                                      # vạch đích kẻ ô
    for j in range(2):
        box(P.FINISH+j*.35, P.FINISH+(j+1)*.35, -2.8+k*.875, -2.8+(k+1)*.875, .012, .025, '#1d1410' if (k+j) % 2 else '#ffffff', noise=0)
for y in (-3.0, 4.4): flag(P.FINISH+.35, y, '#e8453c', 5.0)
for x in range(-27, 28, 6): flag(x+rnd.uniform(-.5, .5), 6.2, rnd.choice(['#e8453c', '#ffd23f', '#3a6fc4']))

def stands(cx, y0, w):
    """khán đài có người xem: đầu tròn, áo màu"""
    for r in range(3):
        box(cx-w, cx+w, y0+r*1.3, y0+r*1.3+1.3, 0, .7+r*.75, '#b98552', bevel=.06, noise=.18)
        x = cx-w+.5
        while x < cx+w-.4:
            z = .7+r*.75
            prim('cyl', (x, y0+r*1.3+.6, z+.45), (.62, .5, .9), rnd.choice(['#e8453c', '#3a6fc4', '#ffd23f', '#8a4aa8', '#2f9a3c', '#f4ead2']), noise=0)
            prim('ball', (x, y0+r*1.3+.55, z+1.18), (.66,)*3, '#fdfbf6', noise=0)
            for d in (-.13, .13): prim('ball', (x+d, y0+r*1.3+.23, z+1.2), (.09,)*3, '#141014', noise=0)
            x += rnd.uniform(.85, 1.1)
stands(-12, 7.6, 9); stands(8, 7.6, 9)
for x in range(-44, 46, 5): tree(x+rnd.uniform(-1.5, 1.5), 17+rnd.uniform(-1, 4), rnd.uniform(.9, 1.3))
for x, s in ((-40, 1.3), (-8, 1.0), (24, 1.4), (100, 1.3), (-105, 1.2)):
    prim('ball', (x, 62, 0), (34*s, 14, 17*s), '#6f9fb0', noise=.1)
    prim('ball', (x+12*s, 58, 0), (20*s, 12, 11*s), '#80ae9a', noise=.1)

# ---------------------------------------------------------------- khán đài vua
V = P.PV
box(V-12.0, V+12, -40, 10, -.01, .01, '#d8b98a', noise=.2, scale=1.2)
box(V+.0, V+4.2, -.6, 2.6, 0, 1.0, '#c9b48c', bevel=.08)
box(V+.15, V+4.05, -.45, 2.45, 1.0, 1.03, '#b8322c', noise=.1)
for x in (V+.35, V+3.85):
    for y in (-.3, 2.2): prim('cyl', (x, y, 3.0), (.34, .34, 4.0), '#b8322c', rough=.35)
for dz, ex, col in ((5.0, .7, '#d9862c'), (5.45, .2, '#e8a23a'), (5.9, -.35, '#d9862c')):
    box(V+.2-ex, V+4.0+ex, -.6-ex, 2.6+ex, dz, dz+.42, col, bevel=.14)
box(V+1.6, V+2.9, 1.4, 1.9, 1.0, 3.1, '#e0a51f', bevel=.08, metal=.5)     # ngai
for x in (-5.5, -3.0, 6.0, 8.0): flag(V+x, 4.5, '#e8453c' if x > 0 else '#3a6fc4')
for x in range(-20, 21, 6): tree(V+x, 14+rnd.uniform(-2, 2), 1.2)
for x in (-16, -8): flag(V+x, 3.0, '#ffd23f')
box(V-17, V-7, 6.0, 6.6, 0, 2.6, '#c9b48c', bevel=.1)

# ---------------------------------------------------------------- sân xếp ngựa
L = P.LU
box(L-14, L+14, -13, 13, -.01, .012, '#d9a56b', noise=.2, scale=1.2)
for y in (-9.0, -3.0, 3.0, 9.0): box(L-7, L+7, y-.06, y+.06, .012, .022, '#fff3d6', noise=0)
for x in range(-12, 13, 3): flag(L+x, 14.0, rnd.choice(['#e8453c', '#3a6fc4', '#ffd23f']))
for x in range(-24, 25, 5): tree(L+x, 19+rnd.uniform(-2, 2), 1.2)

# ---------------------------------------------------------------- ngựa
def horse(name, coat, mane, cloth, skinny=False):
    root = empty(name); body = empty(name+'_than', parent=root)
    th = .72 if skinny else 1.0
    to(body, prim('ball', (-.1, 0, 2.0), (2.55, 1.12*th, 1.25*th), coat, noise=.1),
             prim('ball', (.72, 0, 2.08), (1.05, 1.02*th, 1.18*th), coat, noise=.1), prim('ball', (-.95, 0, 2.1), (1.1, 1.08*th, 1.2*th), coat, noise=.1))
    if skinny:
        for x in (-.55, -.2, .15):
            for sy in (-1, 1): to(body, beam((x, sy*.41, 2.3), (x+.1, sy*.43, 1.75), .035, '#6e543c'))
    to(body, prim('ball', (-.15, 0, 2.55-(.14 if skinny else 0)), (1.05, 1.2*th, .34), cloth, noise=0),
             prim('ball', (-.15, 0, 2.66-(.14 if skinny else 0)), (.66, .9*th, .2), '#ffce3a', noise=0))
    hips = []
    for x, y in ((-.95, -.33), (.72, -.33), (-.95, .33), (.72, .33)):
        h = empty(name+'_hong', (x, y, 1.75), body); hips.append(h)
        to(h, beam((0, 0, 0), (.05, 0, -.85), .17*th, coat), beam((.05, 0, -.85), (0, 0, -1.6), .11*th, coat), prim('ball', (.02, 0, -.85), (.3*th,)*3, coat),
              prim('cyl', (.04, 0, -1.68), (.3, .3, .18), '#2b1d14', noise=0))
    neck = empty(name+'_co', (.9, 0, 2.3), body)
    droop = .45 if skinny else 0.0
    end = (.72, 0, .98-droop)
    to(neck, beam((0, 0, 0), end, .3*th, coat, noise=.1), prim('ball', end, (.62*th,)*3, coat))
    to(neck, prim('ball', (end[0]+.34, 0, end[2]-.1), (.98, .54*th, .56), coat, rot=(0, .35, 0), noise=.08),
             prim('ball', (end[0]+.74, 0, end[2]-.26), (.42, .44*th, .42), '#e8cfae' if not skinny else '#cbb59a', noise=0))
    for sy in (-1, 1):
        to(neck, prim('cone', (end[0]-.02, sy*.17, end[2]+.42), (.2, .2, .44), coat),
                 prim('ball', (end[0]+.36, sy*.27*th, end[2]+.06), (.17, .1, .2), '#ffffff', noise=0),
                 prim('ball', (end[0]+.4, sy*.31*th, end[2]+.06), (.09, .08, .12), '#141014', noise=0))
    for j in range(7):
        u = j/6; to(neck, prim('ball', (end[0]*u-.2, 0, end[2]*u+.24), (.34, .26, .46), mane, noise=.1))
    tail = empty(name+'_duoi', (-1.4, 0, 2.3), body)
    to(tail, beam((0, 0, 0), (-.55, 0, -.45), .15*th, mane), beam((-.55, 0, -.45), (-.68, 0, -1.2), .19*th, mane), prim('ball', (-.69, 0, -1.28), (.4*th, .36*th, .55), mane))
    root.scale = (P.SCALE[name],)*3
    return root, body, hips, neck, tail

H = {
    'V1': horse('V1', '#2f2620', '#141010', '#e8453c'), 'V2': horse('V2', '#8a4f28', '#3a2012', '#e8453c'), 'V3': horse('V3', '#c98d55', '#7a5030', '#e8453c'),
    'D1': horse('D1', '#f1ece0', '#a89f8c', '#3a6fc4'), 'D2': horse('D2', '#7c8290', '#3c404c', '#3a6fc4'), 'D3': horse('D3', '#a98a64', '#6e543c', '#3a6fc4', skinny=True),
}

# ---------------------------------------------------------------- xe của Tôn Tẫn, túi vàng
cart = empty('xe')
to(cart, box(-.75, .75, -.45, .55, .55, .72, '#a8653a', bevel=.04), box(-.75, .75, .45, .62, .72, 1.85, '#8a5230', bevel=.05))
for sy in (-.55, .66):
    for n, (r, col) in enumerate(((.55, '#5b331d'), (.42, '#c98d55'), (.12, '#3a2412'))):
        to(cart, prim('cyl', (-.2, sy-.04*n if sy < 0 else sy+.04*n, .55), (r*2, r*2, .1), col, rot=(math.pi/2, 0, 0)))
to(cart, beam((.75, -.3, .65), (1.35, -.3, .95), .05, '#5b331d'))

bag = empty('tui')
to(bag, prim('ball', (0, 0, .42), (1.0, .9, .85), '#e0a51f', metal=.45, noise=.12), prim('cone', (0, 0, .98), (.55, .55, .5), '#c98d1a', rot=(math.pi, 0, 0)),
        prim('cyl', (0, 0, .86), (.34, .34, .12), '#c8322b'))
for dx, dy in ((.55, -.35), (.72, .0), (-.6, -.3), (.35, -.55)):
    to(bag, prim('cyl', (dx, dy, .06), (.3, .3, .1), '#ffd23f', metal=.8, rough=.3))

def update(t):
    hs = P.horses(t)
    for name, (root, body, hips, neck, tail) in H.items():
        on = name in hs; show(root, on)
        if not on: continue
        x, y, yaw, running = hs[name]; ph = t*11+ord(name[1])
        root.location = (x, y, 0); root.rotation_euler = (0, 0, yaw)
        body.location.z = .16*abs(math.sin(ph)) if running else 0.0
        body.rotation_euler = (0, .05*math.sin(ph) if running else 0.0, 0)
        for j, h in enumerate(hips):
            h.rotation_euler = (0, .7*math.sin(ph+(0, math.pi*.9, .5, math.pi*1.4)[j]) if running else 0.0, 0)
        neck.rotation_euler = (0, (.14*math.sin(ph*2) if running else .05*math.sin(t*1.7+ord(name[1]))), 0)
        tail.rotation_euler = (0, .5+.2*math.sin(ph) if running else .08*math.sin(t*2.3), 0)
    c = P.cart(t); show(cart, c is not None)
    if c: cart.location = c
    bag.location = P.gold(t)

run(P, update)
