"""Nền 3D tập 14 (chạy trong Blender): đường hành quân với bếp đất, đồi xa; hẻm núi ban đêm.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy
from kit3d import SC, lin, mat, mesh, prim, box, beam, ring, run
import plan as P

rnd = random.Random(14)

def show(objs, on):
    for o in objs: o.hide_render = not on

# ---------------------------------------------------------------- trời đổi ngày/đêm
wd = SC.world.node_tree
ramp = next(n for n in wd.nodes if n.type == 'VALTORGB' and len(n.color_ramp.elements) == 3)
cloud = next(n for n in wd.nodes if n.type == 'MIX_RGB')
sun = bpy.data.lights['sun']
SKY = {False: (('#ffd9a0', '#7fbdf5', '#2a62c4'), (1, 1, 1, 1), 4.0, (1.0, .74, .46)),
       True: (('#3b4f86', '#1b2a58', '#080d22'), (.08, .11, .24, 1), 2.1, (.56, .68, 1.0))}
def sky(night):
    cols, c, energy, sc = SKY[night]
    for e, h in zip(ramp.color_ramp.elements, cols): e.color = lin(h)
    cloud.inputs['Color2'].default_value = c; sun.energy = energy; sun.color = sc

# ---------------------------------------------------------------- đất, đường, đồi
box(-60, 60, -40, 80, -.4, 0.0, '#8a8a48', noise=.22, scale=.6)
box(-40, 40, -8.0, -2.6, 0, .02, '#c9a26a', noise=.16)
for x, s in ((-22, 1.2), (-7, .9), (9, 1.3), (24, 1.0)):
    prim('ball', (x, 46, 0), (22*s, 12, 11*s), '#5d7a52', noise=.1)
    prim('ball', (x+8*s, 42, 0), (13*s, 9, 7*s), '#73905a', noise=.1)
for _ in range(220):
    x, y = rnd.uniform(-14, 14), rnd.uniform(-20, 16)
    if -8.5 < y < -2.2: continue
    prim('cone', (x, y, .14), (.16, .16, .34), rnd.choice(['#6f8c3c', '#94a852', '#5f7c38']), noise=0)

# ---------------------------------------------------------------- bếp đất: nồi, lửa
spots = [(c*1.55+(.75 if r % 2 else 0)-7.4+rnd.uniform(-.15, .15), -1.2+r*1.5+rnd.uniform(-.15, .15)) for r in range(8) for c in range(10)]
rnd.shuffle(spots)
stoves, fires = [], []
for x, y in spots:
    stoves.append([prim('cyl', (x, y, .17), (.8, .8, .34), '#9a6444', noise=.14),
                   box(x-.17, x+.17, y-.45, y-.34, .02, .24, '#22140c', noise=0),
                   prim('ball', (x, y, .42), (.6, .6, .36), '#2e2a30', noise=0)])
    fires.append([prim('cone', (x, y-.46, .17), (.24, .12, .3), '#ff9a2a', emit=2.6),
                  prim('ball', (x+.05, y, .9), (.26, .26, .3), '#d8d4cc', noise=0)])

# cây hai bên
trees = []
for x, y in ((-10, 9), (10, 11), (-12, 1), (12, 3), (-9, 18), (8, 19)):
    trees.append(beam((x, y, 0), (x, y, 1.6), .22, '#6b3a28'))
    for dz, r in ((0, 2.2), (.9, 1.7), (1.7, 1.1)): trees.append(prim('cone', (x, y, 2.0+dz), (r, r, 1.6), '#3f6f30', noise=.15))

# ---------------------------------------------------------------- hẻm núi
gorge = []
for s in (-1, 1):
    a, b = sorted((s*3.4, s*13.0))
    gorge.append(box(a, b, -3.2, 14, 0, 4.0, '#77625a', bevel=.25, noise=.25, scale=.8))
    for _ in range(26):
        x = s*rnd.uniform(3.4, 4.2); y = rnd.uniform(-2.6, 13); z = rnd.uniform(.2, 3.4); r = rnd.uniform(.6, 1.5)
        gorge.append(prim('ball', (x, y, z), (r, r*1.3, r), rnd.choice(['#6a564e', '#86706a', '#5c4a46']), noise=.2))
    for _ in range(7):
        x, y = s*rnd.uniform(5.5, 10), rnd.uniform(3, 12); h = rnd.uniform(2, 4.5)
        gorge.append(prim('cone', (x, y, 4+h/2), (2.4, 2.4, h), '#2c4a34', noise=.15))
torches = []
for x, y in ((-3.7, -3.0), (3.7, -3.0), (-3.7, 3.0), (3.7, 3.0), (-3.7, 9.0), (3.7, 9.0), (-6.4, -2.0), (6.4, -2.0)):
    torches += [beam((x, y, 4.0), (x, y, 5.3), .06, '#4a2c1a'), prim('cone', (x, y, 5.6), (.42, .42, .7), '#ffa62a', emit=4.0)]
stars = [prim('ball', (rnd.uniform(-60, 60), 70, rnd.uniform(12, 50)), (rnd.uniform(.15, .4),)*3, '#fff6c8', emit=2.0) for _ in range(110)]
moon = prim('ball', (4.0, 60, 17), (4.5, 1.2, 4.5), '#fdf3c4', emit=1.4)

def update(t):
    i, k = P.seg(t)
    night = P.night(t)
    sky(night)
    count = 80
    if i == 0: count = 80 if k < .5 else 36
    elif i == 2: count = int(80*P.clamp(.15+k/.6))
    elif i == 3: count = 40 if k < .5 else 16
    elif i in (4, 5, 6, 7): count = 16
    elif i >= 8: count = 16
    lit = i <= 4
    for n, (s, f) in enumerate(zip(stoves, fires)):
        show(s, not night and n < count)
        show(f, not night and lit and n < count)
        if not night and lit and n < count:
            f[0].scale.z = .3*(1+.3*math.sin(t*17+n)); f[1].location.z = .8+((t*.5+n*.37) % 1.0)*.7
    show(trees, not night)
    show(gorge, night); show(stars, night); show([moon], night)
    show(torches, night and k > .45)

run(P, update)
