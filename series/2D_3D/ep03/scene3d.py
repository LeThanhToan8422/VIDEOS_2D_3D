"""Nền 3D tập 3 (chạy trong Blender): bến sông, thuyền, voi, đá, sân rồng, bể nước.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy
from kit3d import SC, lin, mat, mesh, prim, box, beam, ring, run
import plan as P

rnd = random.Random(5)

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); SC.collection.objects.link(o); o.location = loc; o.parent = parent; return o
def to(parent, *objs):
    for o in objs: o.parent = parent
def family(o): return [o]+[x for c in o.children for x in family(c)]
def show(root, on):
    for o in family(root): o.hide_render = not on

def tree(x, y, s=1.0, z=0.0):
    beam((x, y, z), (x, y, z+2.3*s), .17*s, '#8a5a30')
    for dx, dz, r in ((0, 3.2, 2.1), (-.75, 2.7, 1.5), (.8, 2.75, 1.45), (.15, 4.0, 1.35)):
        prim('ball', (x+dx*s, y+rnd.uniform(-.2, .2), z+dz*s), (r*s,)*3, rnd.choice(['#57b32a', '#73c933', '#43992a']), noise=.22, scale=3.0)

# ---------------------------------------------------------------- sông, bến, bờ xa
box(-70, 70, -110, 90, -3, 0.0, '#2e8fc4', rough=.12, metal=.35, noise=.16, scale=.35)        # mặt nước
for _ in range(260):                                                                         # gợn sóng
    x, y = rnd.uniform(-24, 28), rnd.uniform(-16, 26)
    if x < -2.0 and -6 < y < 8: continue
    box(x, x+rnd.uniform(.4, 1.4), y, y+.05, 0, .012, '#a9def2', noise=0)
box(-60, -2.2, -5.0, 8.0, -1.0, P.PIER-.12, '#7a5334', noise=.2)
for k in range(130):
    x = -2.2-k*.45
    box(x-.43, x, -5.0, 8.0, P.PIER-.12, P.PIER+rnd.uniform(-.008, .008), rnd.choice(['#c98d55', '#b97d48', '#d69c62']), bevel=.015, noise=.18, scale=2.0)
for x in range(-30, -1, 3):
    for y in (-5.05, 7.9): beam((x, y, -1), (x, y, 1.35), .17, '#5b3b24'); prim('ball', (x, y, 1.4), (.4, .4, .3), '#8a5a30')
for x in (-6.0, -15.5, -19.0):
    for dx, s in ((0, .9), (.8, .7)): prim('cyl', (x+dx, 6.4, P.PIER+s*.55), (s, s, s*1.1), '#a8653a', noise=.15); prim('cyl', (x+dx, 6.4, P.PIER+s*.55), (s*1.04, s*1.04, .12), '#4a3226')
def bank(y0, col, h):
    box(-60, 60, y0, y0+12, 0, h, col, bevel=.3, noise=.2, scale=.5)
bank(26, '#7cb84a', 1.0); bank(38, '#5f9c3f', 2.4)
for x in range(-44, 46, 5): tree(x+rnd.uniform(-1.5, 1.5), 29+rnd.uniform(-1, 3), rnd.uniform(.8, 1.2), 1.0)
def house(x, y, w, z, wall='#f2d9a6', roof='#b4462f'):
    box(x-w/2, x+w/2, y, y+3, z, z+2.3, wall, bevel=.08)
    for dz, ex in ((2.3, .7), (2.65, .25), (3.0, -.25)):
        box(x-w/2-ex, x+w/2+ex, y-ex, y+3+ex, z+dz, z+dz+.36, roof, bevel=.1)
    for d in (-w*.26, w*.26): box(x+d-.35, x+d+.35, y-.08, y, z, z+1.5, '#6b3a28', bevel=.03)
for x in range(-36, 40, 11): house(x+rnd.uniform(-2, 2), 33, rnd.uniform(4, 6), 1.0, rnd.choice(['#f2d9a6', '#f0c2a0', '#e8e0c0']))
for x, s in ((-46, 1.4), (-18, 1.0), (14, 1.3), (42, 1.1)):
    prim('ball', (x, 70, 0), (30*s, 14, 18*s), '#5f97a8', noise=.1)
    prim('ball', (x+11*s, 68, 0), (18*s, 12, 12*s), '#6fa9a0', noise=.1)

# ---------------------------------------------------------------- thuyền
def boat(name):
    root = empty(name)
    L, Wd = 4.1, 1.8
    deckp = [(-L, -Wd), (L-1.0, -Wd), (L+.6, 0), (L-1.0, Wd), (-L, Wd)]
    mid = [(x, y, -.85) for x, y in deckp]
    top = [(x, y, 0.0) for x, y in deckp]
    bot = [(x*.82, y*.6, -1.5) for x, y in deckp]
    v = top+mid+bot; n = 5
    f = [tuple(range(n))]
    for a in (0, n):
        f += [(a+i, a+n+i, a+n+(i+1) % n, a+(i+1) % n) for i in range(n)]
    f.append(tuple(range(2*n+n-1, 2*n-1, -1)))
    to(root, mesh(name+'_vo', v, f, mat('#8a5230', noise=.18, scale=1.6)))
    for z in (-.02, -.62):
        for (x0, y0), (x1, y1) in zip(deckp, deckp[1:]+deckp[:1]):
            to(root, beam((x0, y0, z), (x1, y1, z), .09, '#5b331d'))
    for k in range(-8, 8):
        to(root, box(k*.5+.02, k*.5+.48, -Wd+.1, Wd-.1, .0, .03, rnd.choice(['#d9a46a', '#cb955c']), noise=.15, scale=3))
    for x, y in ((-L, Wd), (-1.5, Wd), (1.2, Wd)):
        to(root, beam((x, y, 0), (x, y, .7), .08, '#5b331d'))
    to(root, beam((-L, Wd, .7), (L-1.0, Wd, .7), .07, '#8a5230'))
    mk = empty(name+'_vach', parent=root)
    to(mk, box(-2.6, .6, -Wd-.07, -Wd+.02, P.MARK-.055, P.MARK+.055, '#ff2b22', emit=.7))
    return root, mk

main_boat, main_mark = boat('thuyen'); main_boat.location = (P.BX, 0, .9)
plank = box(-2.7, -1.4, -.8, 1.4, -.06, .06, '#b97d48', bevel=.02)

def stone(loc, s, parent=None):
    o = prim('ball', loc, (s*rnd.uniform(.95, 1.35), s*rnd.uniform(.9, 1.2), s*rnd.uniform(.7, .95)), rnd.choice(['#9d9890', '#857f78', '#b3ada2', '#77716c']),
             rot=(rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), rnd.uniform(0, 6)), noise=.2, scale=3.0)
    o.parent = parent; return o

def pile(n, cx, cy, z, parent, nx=8, ny=3, s=.78):
    out = []; layer = 0
    while len(out) < n:
        a, b = max(1, nx-layer), max(1, ny-layer)
        for i in range(a):
            for j in range(b):
                if len(out) >= n: break
                out.append(stone((cx+(i-(a-1)/2)*s*.92+rnd.uniform(-.06, .06), cy+(j-(b-1)/2)*s*.95, z+s*.34+layer*s*.55), s, parent))
        layer += 1
    return out
cargo = pile(P.NSTONE, .1, .2, 0.0, main_boat)

# ---------------------------------------------------------------- voi
def voi(name):
    root = empty(name); g, d = '#9aa3b2', '#7d8698'
    to(root, prim('ball', (-.25, 0, 1.95), (3.0, 2.05, 2.1), g, noise=.08))
    hips = []
    for x, y in ((-1.1, -.62), (.6, -.62), (-1.1, .62), (.6, .62)):
        h = empty(name+'_hong', (x, y, 1.45), root); hips.append(h)
        to(h, prim('cyl', (0, 0, -.72), (.68, .68, 1.45), g if y < 0 else d, noise=.08))
        for dx in (-.18, 0, .18): to(h, prim('ball', (dx+.04, -.3, -1.38), (.16, .1, .13), '#f3ead6', noise=0))
    head = empty(name+'_dau', (1.25, 0, 2.55), root)
    to(head, prim('ball', (.15, 0, .0), (1.65, 1.55, 1.6), g, noise=.08))
    for sy in (-1, 1):
        to(head, prim('ball', (-.3, sy*.92, .05), (.3, 1.15, 1.45), d, rot=(0, 0, sy*.55), noise=.08))
        to(head, prim('ball', (-.18, sy*.95, .05), (.2, .8, 1.05), '#d99aa0', rot=(0, 0, sy*.55), noise=0))
        to(head, prim('ball', (.82, sy*.4, .2), (.2, .26, .34), '#ffffff', noise=0), prim('ball', (.91, sy*.42, .19), (.1, .15, .21), '#141014', noise=0))
        to(head, beam((.72, sy*.32, -.42), (1.45, sy*.42, -.72), .09, '#fff6e0'), beam((1.45, sy*.42, -.72), (1.78, sy*.46, -.52), .06, '#fff6e0'))
    pts = [(.82, -.12), (1.22, -.55), (1.34, -1.05), (1.38, -1.5), (1.62, -1.72), (1.92, -1.55)]
    for j, ((x0, z0), (x1, z1)) in enumerate(zip(pts, pts[1:])):
        r = .34-j*.04
        to(head, beam((x0, 0, z0), (x1, 0, z1), r, g, noise=.08), prim('ball', (x1, 0, z1), (r*2,)*3, g, noise=.08))
    to(root, beam((-1.68, 0, 2.3), (-2.05, 0, 1.3), .08, d), prim('ball', (-2.07, 0, 1.2), (.22, .22, .34), '#4a3c3c'))
    to(root, prim('ball', (-.3, 0, 2.93), (1.5, 1.5, .34), '#c8322b', noise=0), prim('ball', (-.3, 0, 3.03), (1.1, 1.1, .3), '#ffce3a', noise=0))
    return root, hips, head

vroot, vhips, vhead = voi('voi')

# ---------------------------------------------------------------- cân, đống đá trên bờ
def scale(x, y, z, s=1.0, rice=True):
    for dx in (-1.3, 1.3): beam((x+dx*s, y, z), (x, y, z+3.0*s), .11*s, '#6b3a28')
    beam((x-1.8*s, y, z+2.75*s), (x+1.8*s, y, z+2.75*s), .08*s, '#3b3b45', metal=.7)
    prim('ball', (x, y, z+3.0*s), (.34*s,)*3, '#ffce3a', metal=.7)
    for sg in (-1, 1):
        for d in (-.45, .45): beam((x+sg*1.7*s, y, z+2.75*s), (x+(sg*1.7+d)*s, y, z+1.05*s), .022*s, '#4a3c2c')
        prim('cyl', (x+sg*1.7*s, y, z+1.0*s), (1.25*s, 1.25*s, .1*s), '#c9963f', metal=.7, rough=.35)
    if rice:
        for dz, dx in ((1.35, -.22), (1.35, .28), (1.78, .02)): prim('ball', (x+(-1.7+dx)*s, y, z+dz*s), (.62*s, .55*s, .58*s), '#e9d9a8', noise=.2)
    else:
        stone((x-1.7*s, y, z+1.4*s), .75*s)
    for k in range(3): prim('cyl', (x+1.7*s, y, z+(1.15+k*.17)*s), ((.55-k*.1)*s, (.55-k*.1)*s, .16*s), '#4a4f5c', metal=.8)

scale(-8.4, 1.0, P.PIER, 1.0, rice=False)
pile(60, -5.6, 4.6, P.PIER, None, nx=6, ny=4, s=.8)
pile(12, -10.2, 2.2, P.PIER, None, nx=3, ny=3, s=.7)

# ---------------------------------------------------------------- sân rồng
C = P.CT
box(C-30, C+30, -30, 30, -.6, -.02, '#b9876a')
for i in range(-14, 15):
    for j in range(-14, 9):
        box(C+i*1.2+.03, C+i*1.2+1.17, j*1.2+.03, j*1.2+1.17, -.04, rnd.uniform(0, .012), rnd.choice(['#d8a982', '#cf9e78', '#e0b48c']), bevel=.015, noise=.18, scale=1.8)
box(C-2.0, C+2.0, -14, 8.6, .0, .03, '#b8322c', noise=.12)
for sx in (-2.0, 2.0): box(C+sx-.12, C+sx+.12, -14, 8.6, .0, .045, '#ffce3a')
box(C-16, C+16, 9.0, 15, 0, 1.0, '#e9dfc8', bevel=.1)
for k in range(3): box(C-3.0, C+3.0, 9.0-(k+1)*.45, 9.0-k*.45, 0, .75-k*.25, '#d8cdb4', bevel=.04)
box(C-15, C+15, 12.5, 14, 1.0, 6.2, '#e8c27a', noise=.1)
for x in range(-14, 15, 4):
    prim('cyl', (C+x, 10.2, 3.6), (.75, .75, 5.2), '#b8322c', rough=.35); prim('cyl', (C+x, 10.2, 1.15), (1.05, 1.05, .3), '#8d8577')
for x in range(-12, 13, 4):
    box(C+x-1.0, C+x+1.0, 12.3, 12.5, 1.6, 4.2, '#7a2a22', bevel=.05)
    for k in range(4): box(C+x-.85+k*.48, C+x-.7+k*.48, 12.22, 12.32, 1.8, 4.0, '#ffce3a', noise=0)
for dz, ex, col in ((6.2, 2.4, '#d9862c'), (6.8, 1.4, '#e8a23a'), (7.4, .4, '#d9862c')):
    box(C-15-ex, C+15+ex, 9.4-ex*.5, 15, dz, dz+.62, col, bevel=.2, noise=.14, scale=4)
for x in range(-16, 17): prim('cyl', (C+x, 8.2, 6.35), (.34, .34, .5), '#b4571f')
def lantern(x, y):
    beam((x, y, 0), (x, y, 3.2), .08, '#4a2a20'); prim('ball', (x, y, 3.45), (.85, .85, 1.0), '#ff4a2e', emit=.6)
    for dz in (2.95, 3.95): prim('cyl', (x, y, dz), (.45, .45, .14), '#ffce3a', metal=.6)
for x in (-6.0, 6.0, -10.5, 10.5): lantern(C+x, 5.5)
for x in (-7.5, 7.5):
    prim('cyl', (C+x, 1.5, .55), (1.3, 1.3, 1.1), '#3a7a8a', rough=.3); prim('ball', (C+x, 1.5, 1.6), (1.5, 1.5, 1.3), '#43992a', noise=.25, scale=4)
prim('cyl', (C-6.2, -.5, 1.0), (1.8, 1.8, 1.5), '#c8322b'); ring(C-6.2, -.5, 1.77, .55, .92, '#ffce3a')
scale(C-3.3, 4.4, 0.0, .95, rice=True)
for dx, dz in ((0, .4), (.9, .4), (.45, 1.05)): prim('ball', (C-7.2+dx, 3.4, dz), (.85, .8, .8), '#e9d9a8', noise=.2)
for x in (-22, -18, 18, 22): tree(C+x, 7, 1.3)

# ---------------------------------------------------------------- bể nước: hai cái chậu
D = P.DM
box(D-14, D+14, 3.0, 3.4, -6, 9, '#f2cf9a', noise=.14, scale=.8)
for x in range(-7, 8, 2): box(D+x-.06, D+x+.06, 2.9, 3.0, -6, 9, '#d9ad76', noise=0)
box(D-12, D+12, -3.4, 3.0, -2.0, -1.6, '#8a5230', bevel=.08, noise=.2, scale=2)
water = bpy.data.materials.new('nuoc'); water.use_nodes = True; water.surface_render_method = 'BLENDED'
b = water.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin('#35a7e0'); b.inputs['Alpha'].default_value = .42; b.inputs['Roughness'].default_value = .1
tank = box(D-3.0, D+3.0, -1.0, 1.4, -1.55, .3, '#35a7e0'); tank.data.materials[0] = water
box(D-3.05, D+3.05, -1.03, -.99, .28, .34, '#e8f8ff', emit=.5)
for x in (-3.05, 3.05):
    for y in (-1.02, 1.42): beam((D+x, y, -1.6), (D+x, y, 1.1), .055, '#c9d6e2', metal=.6)
def basin(x):
    root = empty('chau', (x, 0, .3))
    to(root, prim('cyl', (0, 0, 0), (2.3, 1.7, .9), '#e8564a', rough=.35))
    to(root, prim('cyl', (0, 0, .47), (2.45, 1.85, .1), '#ff8a75', rough=.35))
    return root
basins = [basin(D-1.45), basin(D+1.45)]
light_stone = [stone((0, 0, .85), .8, basins[0])]
heavy = [stone(p, .8, basins[1]) for p in ((-.45, 0, .82), (.45, 0, .82), (0, -.1, 1.35))]

# ---------------------------------------------------------------- hai thuyền so sánh
boat_a, mark_a = boat('ss_voi'); boat_a.location = (0, P.SO+5.0, .35); boat_a.scale = (.92,)*3       # thuyền sau chở voi
boat_b, mark_b = boat('ss_da'); boat_b.location = (0, P.SO-3.0, .35); boat_b.scale = (.92,)*3        # thuyền trước chở đá
pile(P.NSTONE, .1, .1, 0.0, boat_b)

def update(t):
    i, k = P.seg(t)
    dk = P.deck(t)
    main_boat.location = (P.BX, 0, dk)
    main_boat.rotation_euler = (.012*math.sin(t*2.1), 0, 0)
    show(main_mark, P.mark_on(t))
    for j, o in enumerate(cargo): o.hide_render = j >= P.stones(t)
    a, b = math.atan2(dk-P.PIER, 1.3), (dk+P.PIER)/2
    plank.location = (-2.05, .3, b); plank.rotation_euler = (0, -a, 0); plank.hide_render = i not in (0, 6, 7)
    pos, yaw, walking = P.elephant(t)
    vroot.location = pos; vroot.rotation_euler = (0, 0, yaw); vroot.scale = (.92,)*3 if i == 10 else (1.12,)*3
    for j, h in enumerate(vhips): h.rotation_euler = (0, .32*math.sin(t*7+(0 if j in (0, 3) else math.pi)) if walking else 0, 0)
    vhead.rotation_euler = (.05*math.sin(t*2.6), .06*math.sin(t*(7 if walking else 1.9)), 0)
    show(basins[0], True); show(basins[1], True)
    n = 0 if i != 9 else int(P.clamp((k-.2)/.55)*3.99)
    for j, o in enumerate(heavy): o.hide_render = j >= n
    basins[0].location.z = .3-.16+.015*math.sin(t*3)
    basins[1].location.z = .3-.16*P.ease_out(n/1.0)-.17*max(0, n-1)+.015*math.sin(t*3+1)

run(P, update)
