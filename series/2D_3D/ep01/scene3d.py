"""Nền 3D (chạy trong Blender): hẻm núi đá đỏ, cầu treo, xích đu, cầu đá năm 1831.
blender -b -P scene3d.py -- <thư mục ra> [tỉ lệ %] [khung đầu:khung cuối:bước | k1,k2,...]"""
import sys, math, random, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy, bmesh
from mathutils import Vector, noise
import plan as P

ARGS = sys.argv[sys.argv.index('--')+1:]
OUT = pathlib.Path(ARGS[0]); OUT.mkdir(parents=True, exist_ok=True)
PCT = int(ARGS[1]) if len(ARGS) > 1 else 100
rnd = random.Random(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene

def lin(h):
    """'#rrggbb' -> màu tuyến tính"""
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in c)+(1.0,)

MATS = {}
def grain(m, scale=(1.6, 1.6, 1.6), amount=.45, bump=.35):
    """loang đậm nhạt + gồ ghề theo nhiễu, để bề mặt không trơn một màu"""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale
    nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 5; nz.inputs['Roughness'].default_value = .65
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7
    mr.inputs['To Min'].default_value = 1-amount; mr.inputs['To Max'].default_value = 1+amount*.6
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'
    src = b.inputs['Base Color']
    if src.is_linked: nt.links.new(src.links[0].from_socket, mul.inputs[0])
    else: mul.inputs[0].default_value = src.default_value[:3]
    nt.links.new(mr.outputs['Result'], mul.inputs['Scale']); nt.links.new(mul.outputs['Vector'], src)
    if bump:
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .25
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

WOOD = {'#b9793f', '#a5662f', '#c98a4c', '#955a2a', '#8d6a48', '#7c5a3c', '#9a7854', '#8a5a30', '#d9b277', '#6b4426', '#f2e3c2'}
def mat(col, rough=.85, metal=0.0, emit=0.0):
    key = (col, rough, metal, emit)
    if key not in MATS:
        m = bpy.data.materials.new(col); m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        if emit: b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = emit
        elif col in WOOD: grain(m, (.9, 6, 6), .26, .25)                   # vân gỗ thưa, mép ván rõ
        elif metal: grain(m, (9, 9, 9), .4, .3)
        elif col not in ('#1d74c9', '#2a9be0'): grain(m, (2.2, 2.2, 2.2), .28, .25)
        MATS[key] = m
    return MATS[key]

def vmat():
    m = bpy.data.materials.new('vc'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .92
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'c'
    nt.links.new(a.outputs['Color'], b.inputs['Base Color']); return grain(m, (.8, .8, 3.2), .5, .8)
VC = vmat()

def obj(name, verts, faces, material, cols=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    me.materials.append(material)
    if cols:
        layer = me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER'); i = 0
        for fi, poly in enumerate(me.polygons):
            for v in poly.vertices: layer.data[i].color = cols[v] if len(cols) == len(verts) else cols[fi]; i += 1
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); SC.collection.objects.link(o); return o

# ---------------------------------------------------------------- khối cơ bản
def _mesh_of(kind):
    bm = bmesh.new()
    if kind == 'box': bmesh.ops.create_cube(bm, size=1)
    elif kind == 'cyl': bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=.5, radius2=.5, depth=1)
    elif kind == 'cone': bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=.5, radius2=0, depth=1)
    elif kind == 'ball': bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.5)
    me = bpy.data.meshes.new(kind); bm.to_mesh(me); bm.free(); return me
BASE = {k: _mesh_of(k) for k in ('box', 'cyl', 'cone', 'ball')}
_cache = {}
def prim(kind, loc, size, col, rot=(0, 0, 0), rough=.85, metal=0.0, emit=0.0):
    key = (kind, col, rough, metal, emit)
    if key not in _cache:
        me = BASE[kind].copy(); me.materials.append(mat(col, rough, metal, emit)); _cache[key] = me
    o = bpy.data.objects.new(kind, _cache[key]); SC.collection.objects.link(o)
    o.location = loc; o.scale = size; o.rotation_euler = rot; return o

def beam(a, b, r, col, **kw):
    a, b = Vector(a), Vector(b); d = b-a
    o = prim('cyl', (a+b)/2, (r*2, r*2, d.length), col, **kw)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); return o

def place_beam(o, a, b):
    a, b = Vector(a), Vector(b); d = b-a
    o.location = (a+b)/2; o.scale.z = d.length; o.rotation_quaternion = d.to_track_quat('Z', 'Y')

# ---------------------------------------------------------------- hẻm núi: vách đá phân tầng
BANDS = ['#c2321a', '#f0661f', '#ff9130', '#a8261a', '#e04a1e', '#ffb347', '#8c1c1c', '#ea7524']
def band(z, x):
    i = int((z+noise.noise((x*.03, z*.11, 0))*2.2+200)/2.3)
    c = lin(BANDS[(i*5+i//3) % len(BANDS)])
    deepk = P.clamp((-z-8)/34)                  # càng sâu càng ngả tím
    tint = lin('#4a1670')
    return tuple(c[j]*(1-deepk*.75)+tint[j]*deepk*.75 for j in range(3))+(1.0,)

def wall(side, ylo, yhi):
    """side -1: bờ tây (x<-HALF), +1: bờ đông; mặt vách nhìn vào hẻm"""
    ys = [ylo+(yhi-ylo)*i/460 for i in range(461)]
    zs = [0.0, -.6]+[-.6-(i*1.05) for i in range(1, 40)]
    verts, faces, cols = [], [], []
    for zi, z in enumerate(zs):
        for y in ys:
            out = noise.noise((y*.055, side*3.1, 0))*6+noise.noise((y*.21, side*9.0, z*.05))*1.6
            step = (-z)*.16+noise.noise((y*.04, z*.35, side*5.0))*2.4
            step += abs(noise.noise((y*.42, side*7.0, z*.03)))*2.6+noise.noise((y*.9, z*.9, side))*.5   # cột đá + mẻ
            near = P.clamp((abs(y)-3)/9)        # chân cầu phẳng đúng mép
            off = (out+step)*near if zi > 0 else out*near*.6
            x = side*(P.HALF+.5-off*.55) if zi else side*(P.HALF-.2-off*.55)
            verts.append((x, y, z))
    n = len(ys)
    for zi in range(len(zs)-1):
        for j in range(n-1):
            a = zi*n+j; f = (a, a+1, a+n+1, a+n)
            faces.append(f if side > 0 else f[::-1])
            cols.append(band((zs[zi]+zs[zi+1])/2, ys[j]))
    obj(f'wall{side}', verts, faces, VC, cols)
    # mặt đất trên bờ
    top, tf, tc = [], [], []
    xs = [0, 1.5, 3, 5, 8, 10, 12, 14, 16, 19, 22, 26, 30, 36, 43, 51, 60, 75, 95, 130, 200, 320]
    for y in ys:
        ex = verts[ys.index(y)][0]
        for d in xs:
            z = 0.0 if d < 9 else noise.noise((d*.06, y*.04, side))*1.6*min(1, (d-9)/10)
            top.append((ex+side*d, y, z))
    m = len(xs)
    def mixc(a, b, k): return tuple(x+(y-x)*k for x, y in zip(a, b))
    for i in range(n):
        for j in range(m):
            v = noise.noise((ys[i]*.09, xs[j]*.11, side*2.0)); w = noise.noise((ys[i]*.031, xs[j]*.037, side*5.0))
            sand = mixc(lin('#b96a3c'), lin('#cf8a55'), P.clamp(.5+v))
            grass = mixc(mixc(lin('#566b34'), lin('#7f8f48'), P.clamp(.5+v*1.2)), lin('#a39a55'), P.clamp(w*1.6))
            tc.append(mixc(sand, grass, P.clamp((xs[j]-4+w*9)/5))[:3]+(1.0,))
    for i in range(n-1):
        for j in range(m-1):
            a = i*m+j; f = (a, a+1, a+m+1, a+m)
            tf.append(f if side < 0 else f[::-1])
    obj(f'top{side}', top, tf, VC, tc)

wall(-1, -90, 190); wall(1, -90, 190)

# sông dưới đáy
obj('river', [(-40, -200, -37), (40, -200, -37), (40, 340, -37), (-40, 340, -37)], [(0, 1, 2, 3)], grain(mat('#1d74c9', .08), (.5, .16, 1), .5, .9))
for _ in range(14):                                       # đá ngầm sát hai vách, có vành bọt
    x, y = rnd.choice((-1, 1))*rnd.uniform(7, 15), rnd.uniform(-80, 180); s = rnd.uniform(.5, 1.8)
    prim('ball', (x, y, -36.8), (s*1.2, s*1.5, s*.9), rnd.choice(['#3d3346', '#4a3a4e', '#352c40']), rot=(rnd.random()*.4, rnd.random()*.4, rnd.random()*6))

def rock(x, y, z, s, col):
    prim('ball', (x, y, z), (s*rnd.uniform(.8, 1.4), s*rnd.uniform(.8, 1.4), s*rnd.uniform(.5, .9)), col, rot=(rnd.random(), rnd.random(), rnd.random()*6))

def leaf_mesh(col, seed):
    """một chùm lá: vài trăm chiếc lá nhỏ trên mặt cầu đường kính 1"""
    r = random.Random(seed); v, f = [], []
    for _ in range(340):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()*r.uniform(.36, .54)
        a = d.orthogonal().normalized(); b2 = d.cross(a).normalized(); n = len(v); w = r.uniform(.055, .095)
        tw = d.normalized()*r.uniform(-.04, .04)
        v += [tuple(d+a*w), tuple(d+b2*w*.55+tw), tuple(d-a*w), tuple(d-b2*w*.55-tw)]; f.append((n, n+1, n+2, n+3))
    me = bpy.data.meshes.new('la'); me.from_pydata(v, [], f); me.update(); me.materials.append(mat(col, .7)); return me
LEAF = [leaf_mesh(c, i) for i, c in enumerate(('#2f8f1e', '#4fb822', '#86d62a', '#1f6e2a', '#b6dd2c'))]
def clump(x, y, z, size):
    o = bpy.data.objects.new('tan', rnd.choice(LEAF)); SC.collection.objects.link(o)
    o.location = (x, y, z); o.scale = (size, size, size*.85); o.rotation_euler = (rnd.random(), rnd.random(), rnd.random()*6)

def tree(x, y, z, s=1.0):
    beam((x, y, z), (x+rnd.uniform(-.2, .2), y, z+2.4*s), .18*s, '#8a5a30')
    for d in (-1, 1): beam((x, y, z+1.5*s), (x+d*.8*s, y+rnd.uniform(-.4, .4), z+2.5*s), .08*s, '#8a5a30')
    prim('ball', (x, y, z+2.9*s), (1.7*s,)*3, '#2b7a20')
    for _ in range(9):
        clump(x+rnd.uniform(-1, 1)*s, y+rnd.uniform(-1, 1)*s, z+rnd.uniform(2.2, 3.7)*s, rnd.uniform(1.3, 2.1)*s)

def cactus(x, y, z, s=1.0):
    beam((x, y, z), (x, y, z+2.4*s), .26*s, '#2f8a57')
    for d, h in ((-1, 1.0), (1, 1.45)):
        beam((x, y, z+h*s), (x+d*.65*s, y, z+h*s), .15*s, '#2f8a57'); beam((x+d*.65*s, y, z+h*s), (x+d*.65*s, y, z+(h+.8)*s), .15*s, '#2f8a57')

# mỏm đá, cây, xương rồng rải hai bờ
for side in (-1, 1):
    for _ in range(150):
        d = rnd.uniform(1, 90); y = rnd.uniform(-70, 180); x = side*(P.HALF+d)
        if abs(y) < 7 and d < 14: continue
        if side < 0 and abs(x-P.SWING[0]) < 9 and abs(y-P.SWING[1]) < 9: continue
        r = rnd.random()
        if r < .35 and d > 6: tree(x, y, 0, rnd.uniform(.9, 1.7))
        elif r < .5: cactus(x, y, 0, rnd.uniform(.8, 1.3))
        else: rock(x, y, 0, rnd.uniform(.5, 1.8), rnd.choice(['#c96a3a', '#b35634', '#d98c58']))

# bụi cỏ
def tufts(n, xr, yr, z=0.0, cols=('#5d7030', '#83893c', '#a89c52')):
    buckets = {c: ([], []) for c in cols}
    for _ in range(n):
        x, y = rnd.uniform(*xr), rnd.uniform(*yr)
        v, f = buckets[rnd.choice(cols)]
        for _b in range(5):
            ox, oy = x+rnd.uniform(-.18, .18), y+rnd.uniform(-.18, .18); h = rnd.uniform(.14, .36); w = .035; b = len(v)
            v += [(ox-w, oy, z), (ox+w, oy, z), (ox+rnd.uniform(-.12, .12), oy+rnd.uniform(-.1, .1), z+h)]; f.append((b, b+1, b+2))
    for c, (v, f) in buckets.items(): obj('tuft', v, f, mat(c, .9))

tufts(450, (-55, -23.5), (-16, 30)); tufts(300, (23.5, 45), (-18, 16))
for side in (-1, 1):
    for _ in range(90):
        x = side*(P.HALF+rnd.uniform(.2, 14)); y = rnd.uniform(-20, 20)
        rock(x, y, .02, rnd.uniform(.08, .28), rnd.choice(['#c9b08a', '#a88a66', '#e0c9a0']))

# sỏi trải đường hai đầu cầu + hoa dại
PEB = []
for i, c in enumerate(('#e8c79a', '#c79a70', '#a8765a', '#d9a066', '#f3dcb4')):
    me = BASE['ball'].copy(); me.materials.append(mat(c, .75)); PEB.append(me)
def pebble(x, y, z, s):
    o = bpy.data.objects.new('soi', rnd.choice(PEB)); SC.collection.objects.link(o)
    o.location = (x, y, z); o.scale = (s*rnd.uniform(.8, 1.5), s*rnd.uniform(.8, 1.3), s*.55); o.rotation_euler.z = rnd.random()*6
for _ in range(420):
    side = rnd.choice((-1, 1)); x = side*(P.HALF+rnd.uniform(.1, 13)**1.0); y = rnd.gauss(0, 3.4)
    pebble(x, y, .02, rnd.uniform(.08, .24))
for _ in range(0):
    side = rnd.choice((-1, 1)); x = side*(P.HALF+rnd.uniform(.6, 30)); y = rnd.uniform(-28, 34)
    if abs(y) < 3: continue
    beam((x, y, 0), (x, y, .24), .012, '#3f9a1f')
    prim('ball', (x, y, .28), (.16, .16, .09), rnd.choice(['#ff2d55', '#ffd000', '#ffffff', '#b44bff', '#ff7a00']))

# núi bàn xa chân trời: khối đá gồ ghề, sọc tầng, chân xoè
def mesa(cx, cy, w, h, seed):
    r = random.Random(seed); N = 34; levels = [(-6, 1.55), (h*.18, 1.18), (h*.3, .98), (h*.55, .9), (h*.58, .8), (h*.86, .76), (h, .7)]
    cols_ = [lin(c) for c in ('#8e2f6e', '#b8406a', '#e0605a', '#c04468', '#f0855a', '#d65a5a', '#ffa366')]
    v, f, c = [], [], []
    for li, (z, k) in enumerate(levels):
        for i in range(N):
            a = i/N*6.283
            rr = w*.5*k*(1+.42*noise.noise((math.cos(a)*1.7+seed, math.sin(a)*1.7, li*.25))+.13*noise.noise((a*5, seed, li)))
            v.append((cx+rr*math.cos(a), cy+rr*math.sin(a), z+(noise.noise((a*3, seed, li*2.0))*h*.04 if li else 0)))
    for li in range(len(levels)-1):
        for i in range(N):
            f.append((li*N+i, li*N+(i+1) % N, (li+1)*N+(i+1) % N, (li+1)*N+i))
            sh = 1+.28*noise.noise((i*.9, li*3.0, seed)); c.append(tuple(min(1, x*sh) for x in cols_[li][:3])+(1.0,))
    f.append(tuple((len(levels)-1)*N+i for i in range(N))); c.append(lin('#ffb877'))
    obj('nui', v, f, VC, c)
for k in range(46):
    a = rnd.uniform(0, 6.283); R = rnd.uniform(170, 340); x, y = R*math.cos(a), 40+R*math.sin(a)
    if abs(x) < 55: x += 100
    mesa(x, y, rnd.uniform(20, 62), rnd.uniform(16, 52), k+1)
# rừng cây và bụi phía xa cho đỡ trống
for _ in range(420):
    side = rnd.choice((-1, 1)); x = side*(P.HALF+rnd.uniform(24, 130)); y = rnd.uniform(-90, 200)
    z = rnd.uniform(.6, 2.2)
    clump(x, y, z, rnd.uniform(2.0, 4.6))

# ---------------------------------------------------------------- hội đua ở hai đầu cầu: lều, thùng, cổng, cờ
def tent(x, y, c1, c2):
    for k in range(8):
        a = k*math.pi/4
        beam((x+1.7*math.cos(a), y+1.7*math.sin(a), 0), (x+1.7*math.cos(a), y+1.7*math.sin(a), 1.9), .06, '#f2e3c2')
    prim('cyl', (x, y, 2.05), (3.9, 3.9, .35), c2); prim('cone', (x, y, 3.2), (4.1, 4.1, 2.0), c1)
    prim('ball', (x, y, 4.35), (.4, .4, .4), '#ffd000'); prim('box', (x, y, .5), (2.0, 1.0, 1.0), '#c98a4c')
def barrel(x, y, z=0):
    prim('cyl', (x, y, z+.55), (.85, .85, 1.1), '#a5662f')
    for h in (.2, .9): prim('cyl', (x, y, z+h), (.9, .9, .09), '#3c3a3c', metal=.7)
def crate(x, y, s=1.0, z=0):
    prim('box', (x, y, z+s/2), (s, s, s), '#d9b277', rot=(0, 0, rnd.uniform(-.3, .3)))
def gate(x, y0, y1, cloth):
    for y in (y0, y1): beam((x, y, 0), (x, y, 4.4), .12, '#8a5a30'); prim('ball', (x, y, 4.55), (.4, .4, .4), '#ffd000')
    n = 9
    for k in range(n):
        for r in range(2):
            prim('box', (x, y0+(k+.5)*(y1-y0)/n, 3.55+r*.4), (.08, (y1-y0)/n, .4), cloth[(k+r) % 2])
for side, x in ((-1, -31.0), (1, 30.0)):
    tent(x+side*-3, 9.5, '#e8332b' if side < 0 else '#2f6fc4', '#fff3d6')
    if side > 0: tent(x+5, 13.0, '#ffb000', '#fff3d6')
    for k in range(4): barrel(x+side*(k*1.0-2), 5.6+(k % 2)*.5)
    crate(x+side*2.6, 6.2, 1.1); crate(x+side*3.6, 6.0, .8); crate(x+side*2.7, 6.2, .7, z=1.1)
gate(-22.9, 5.0, 11.0, ('#ffffff', '#e8332b'))
gate(23.4, 3.0, 9.5, ('#ffffff', '#1d1410'))

# ---------------------------------------------------------------- cầu treo chính
PX = [-P.HALF+.45+i*.72 for i in range(int((2*P.HALF-.9)/.72)+1)]
planks = [prim('box', (x, 0, 0), (.6, 3.3, .14), rnd.choice(['#b9793f', '#a5662f', '#c98a4c', '#955a2a'])) for x in PX]
for o in planks: o.rotation_euler.z = rnd.uniform(-.03, .03)
HX = [-P.HALF+i*(2*P.HALF/16) for i in range(17)]
def post_z(x, t): return P.deck(x, t)
rails, hangers, unders = [], [], []
for side in (-1.55, 1.55):
    rl = [beam((HX[i], side, 1.25), (HX[i+1], side, 1.25), .11, '#d9b277') for i in range(16)]
    ul = [beam((HX[i], side, -.1), (HX[i+1], side, -.1), .16, '#6b4426') for i in range(16)]
    hg = [beam((x, side, 0), (x, side, 1.25), .04, '#8a6238') for x in HX]
    rails.append((side, rl)); unders.append((side, ul)); hangers.append((side, hg))
for sx in (-1, 1):
    for side in (-1.7, 1.7):
        x = sx*(P.HALF+.25)
        beam((x, side, -1), (x, side, 3.4), .24, '#8a5a30'); prim('ball', (x, side, 3.55), (.6, .6, .45), '#e0a344')
        beam((x, side, 3.3), (x+sx*5, side*1.25, 0), .06, '#d9b277')
# cờ đuôi nheo ở hai đầu
for sx in (-1, 1):
    for i in range(12):
        y = -1.7+3.4*i/11; x = sx*(P.HALF+.25)
        prim('cone', (x, y, 3.05-.35*math.sin(math.pi*i/11)), (.28, .05, .42), ['#e8453c', '#ffcf3f', '#2f9fe0', '#4cb860'][i % 4], rot=(math.pi, 0, math.pi/2))
# con chốt rỉ + đế (bờ đông, phía máy quay)
prim('box', (P.HALF+.1, -1.7, .28), (.8, .5, .56), '#5d6673', metal=.7, rough=.45)
boltA = beam((P.HALF-.55, -2.02, .35), (P.HALF-.55, -1.38, .35), .17, '#8a4a22', metal=.8, rough=.5)
boltB = prim('cyl', (P.HALF-.55, -2.08, .35), (.55, .55, .14), '#b0602a', rot=(math.pi/2, 0, 0), metal=.8, rough=.45)
def splinters(dy, dz, ang):
    """một đoạn nứt: khe đen và dăm gỗ sáng tước ra"""
    at = Vector((P.HALF-.735, -1.72+dy, .35+dz)); parts = [prim('box', at, (.03, .07, .27), '#0b0603', rot=(ang, 0, 0))]
    for _ in range(5):
        d = Vector((-1.0, rnd.uniform(-.8, .8), rnd.uniform(-.8, 1.0))).normalized()
        p0 = at+Vector((0, rnd.uniform(-.06, .06), rnd.uniform(-.09, .09)))
        o = prim('cone', p0+d*.09, (.055, .055, rnd.uniform(.16, .3)), rnd.choice(['#ffe2ac', '#f2c27a']), emit=.35)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); parts.append(o)
    return parts
crackm = [splinters(*a) for a in ((-.13, .05, .9), (0, -.03, -.8), (.13, .05, .9))]
debris = [prim('box', (0, 0, -500), (rnd.uniform(.15, .6), rnd.uniform(.1, .3), rnd.uniform(.06, .12)), '#b9793f') for _ in range(36)]
DV = [(rnd.uniform(-22, 20), rnd.uniform(-2.5, 2.5), rnd.uniform(-1, 5), rnd.uniform(-3, 3), rnd.uniform(-9, 9), rnd.uniform(0, .5)) for _ in debris]

def update_bridge(t):
    dead = P.fallen(t)
    for x, o in zip(PX, planks):
        z = P.deck(x, t); dzdx = (P.deck(x+.2, t)-P.deck(x-.2, t))/.4
        o.location.z = z-.07; o.rotation_euler.y = -math.atan(dzdx)
    for (side, rl), (_, ul), (_, hg) in zip(rails, unders, hangers):
        zs = [P.deck(x, t) for x in HX]
        for i in range(16):
            place_beam(rl[i], (HX[i], side, zs[i]+1.25), (HX[i+1], side, zs[i+1]+1.25))
            place_beam(ul[i], (HX[i], side, zs[i]-.1), (HX[i+1], side, zs[i+1]-.1))
        for i, x in enumerate(HX): place_beam(hg[i], (x, side, zs[i]-.1), (x, side, zs[i]+1.25))
    strain = .5*P.ease((t-P.at(8, .6))/(P.at(8, .95)-P.at(8, .6)))+.5*P.ease((t-P.at(11, 0))/(P.CRACK-P.at(11, 0)))
    for k, group in enumerate(crackm):
        for o in group: o.hide_render = strain < (k+1)*.22
    boltB.location.y = -2.08; boltB.location.x = P.HALF-.55; boltB.location.z = .35
    if t > P.CRACK:
        f = t-P.CRACK
        boltB.location = (P.HALF-.55-1.5*f, -2.08-2.5*f, .35+5*f-7*f*f)
    for o, (x, y, vz, vx, spin, delay) in zip(debris, DV):
        f = t-P.CRACK-delay
        if f <= 0: o.location = (0, 0, -500); continue
        o.location = (x+vx*f, y, P.deck(x, P.CRACK)+vz*f-9*f*f); o.rotation_euler = (spin*f, spin*f*.7, 0)

# ---------------------------------------------------------------- ly nước thuỷ tinh trên ván
def clear(name, col, alpha, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Alpha'].default_value = alpha; b.inputs['Roughness'].default_value = rough
    b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = .18
    m.surface_render_method = 'BLENDED'; return m
def tube(name, r0, r1, z0, z1, m, cap_top=False):
    n = 40; v = [(r*math.cos(i/n*6.2832), r*math.sin(i/n*6.2832), z) for r, z in ((r0, z0), (r1, z1)) for i in range(n)]
    f = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n))[::-1]]
    if cap_top: f.append(tuple(range(n, 2*n)))
    return obj(name, v, f, m, smooth=False)
cup_root = bpy.data.objects.new('ly', None); SC.collection.objects.link(cup_root)
glass_o = tube('thuytinh', .26, .36, 0, 1.0, clear('tt', '#dff4ff', .22, .05))
water_o = tube('nuoc', .24, .30, .03, .56, clear('nc', '#1e9bff', .82, .15), cap_top=True)
rim_o = [beam((.36*math.cos(i/28*6.2832), .36*math.sin(i/28*6.2832), 1.0), (.36*math.cos((i+1)/28*6.2832), .36*math.sin((i+1)/28*6.2832), 1.0), .02, '#ffffff', emit=.6) for i in range(28)]
for o in [glass_o, water_o, *rim_o]: o.parent = cup_root
puddle = prim('cyl', (0, 0, -500), (1.3, 1.1, .02), '#1e9bff', emit=.25)
drops = [prim('ball', (0, 0, -500), (.09, .09, .09), '#8fd4ff', emit=.4) for _ in range(9)]
def update_cup(t):
    seen, grow, tip = P.cup_state(t); c = Vector(P.cup_pos(t))
    for o in [glass_o, water_o, *rim_o]: o.hide_render = not seen
    wave = math.sin(2*math.pi*P.RUNG*t)
    cup_root.location = c; cup_root.rotation_euler = (-1.5*tip, 0, 0)          # đổ về phía máy quay
    water_o.rotation_euler = (.2*grow*wave*(1-tip), .1*grow*wave, 0)
    water_o.scale = (1, 1, 1-.75*tip)
    puddle.location = c+Vector((0, -.9, .02)) if seen and tip > .35 else (0, 0, -500); puddle.scale = (1.3*tip, 1.1*tip, .02)
    for j, o in enumerate(drops):
        u = (t*2.3+j/9) % 1; a = j*2.4
        o.location = c+Vector((.5*u*math.cos(a), .5*u*math.sin(a), 1.0+1.5*u-1.9*u*u)) if seen and grow > .55 and tip < .5 else (0, 0, -500)

# ---------------------------------------------------------------- xích đu
sx_, sy_ = P.SWING
for dy in (-1.7, 1.7):
    for dx in (-1.6, 1.6): beam((sx_+dx*1.0, sy_+dy, 0), (sx_, sy_+dy, P.SWING_TOP), .17, '#c8463c')
beam((sx_, sy_-2.0, P.SWING_TOP), (sx_, sy_+2.0, P.SWING_TOP), .2, '#c8463c')
ropes = [beam((sx_, sy_+d, P.SWING_TOP), (sx_, sy_+d, 1.1), .045, '#e8d3a0') for d in (-.75, .75)]
seat = prim('box', (sx_, sy_, 1.1), (.8, 1.7, .14), '#ffc93c')
for _ in range(260):
    x, y = sx_+rnd.uniform(-12, 12), sy_+rnd.uniform(-7, 12)
    col = rnd.choice(['#ff5f6d', '#ffd23f', '#ffffff', '#b06cff'])
    prim('ball', (x, y, .22), (.14, .14, .1), col)
for i in range(22):
    x = sx_-11+i; prim('box', (x, sy_+8, .55), (.14, .1, 1.1), '#f2e3c2')
for z in (.45, .85): prim('box', (sx_-.5, sy_+8, z), (22, .08, .1), '#f2e3c2')
tree(sx_-9, sy_+11, 0, 2.0); tree(sx_+7, sy_+12, 0, 1.7)

def update_swing(t):
    a = P.swing_angle(t) if P.seg(t)[0] == 7 else 0.0
    px, pz = sx_+P.SWING_LEN*math.sin(a), P.SWING_TOP-P.SWING_LEN*math.cos(a)
    seat.location = (px, sy_, pz-.08); seat.rotation_euler.y = -a
    for o, d in zip(ropes, (-.75, .75)): place_beam(o, (sx_, sy_+d, P.SWING_TOP), (px, sy_+d, pz))

# ---------------------------------------------------------------- khu năm 1831: cầu trụ đá trên sông, phố cổ
OY = P.OY
for sx in (-1, 1):
    obj('bank', [(sx*14, OY-90, 0), (sx*140, OY-90, 0), (sx*140, OY+110, 0), (sx*14, OY+110, 0)], [(0, 1, 2, 3) if sx > 0 else (3, 2, 1, 0)], mat('#5fb32a'))
    prim('box', (sx*14.6, OY, -5), (1.4, 200, 10), '#d79a5c')
    for dy in (-2.6, 2.6):
        for k in range(9): prim('box', (sx*15.2, OY+dy, k*.8+.4), (1.7-(k % 2)*.12, 1.3-(k % 2)*.12, .76), '#f0c98a' if k % 2 else '#dca86a')
        prim('box', (sx*15.2, OY+dy, 7.5), (2.2, 1.8, .5), '#ffe0a3')
obj('river2', [(-14, OY-200, -9), (14, OY-200, -9), (14, OY+200, -9), (-14, OY+200, -9)], [(0, 1, 2, 3)], grain(mat('#2a9be0', .08), (.6, .2, 1), .45, .9))
for _ in range(120):
    x = rnd.choice((-1, 1))*rnd.uniform(19, 70); y = OY+rnd.uniform(3, 95)
    w, h = rnd.uniform(3, 6), rnd.uniform(3, 8)
    prim('box', (x, y, h/2), (w, w, h), rnd.choice(['#ffd27a', '#ff9a4d', '#f0643c', '#fff0c2', '#6fd0c4']))
    prim('cone', (x, y, h+1.1), (w*1.45, w*1.45, 2.2), rnd.choice(['#c9302a', '#2f6fc4', '#e0552a']), rot=(0, 0, math.pi/4))
for _ in range(60):
    x = rnd.choice((-1, 1))*rnd.uniform(16, 50); y = OY+rnd.uniform(-40, 60)
    if y < OY+2 and abs(x) < 30: continue
    tree(x, y, 0, rnd.uniform(.8, 1.4))
tufts(500, (-30, -16), (OY-20, OY+4), cols=('#4aa81c', '#8ccc2c')); tufts(500, (16, 30), (OY-20, OY+4), cols=('#4aa81c', '#8ccc2c'))
PX2 = [-13.6+i*.7 for i in range(40)]
planks2 = [prim('box', (x, OY, 0), (.6, 3.4, .14), rnd.choice(['#8d6a48', '#7c5a3c', '#9a7854'])) for x in PX2]
H2 = [-14+i*2 for i in range(15)]
def chain_z(x): return 1.6+5.6*(x/15.2)**2
chains2 = []
for dy in (-1.9, 1.9):
    ch = [beam((H2[i], OY+dy, chain_z(H2[i])), (H2[i+1], OY+dy, chain_z(H2[i+1])), .13, '#3c3a3c', metal=.8, rough=.5) for i in range(14)]
    vs = [beam((x, OY+dy, 0), (x, OY+dy, chain_z(x)), .05, '#4a474a', metal=.6) for x in H2]
    for s in (-1, 1): beam((s*15.2, OY+dy, 7.2), (s*24, OY+dy, 0), .13, '#3c3a3c', metal=.8)
    chains2.append((dy, ch, vs))

def update_bridge2(t):
    for x, o in zip(PX2, planks2):
        o.location.z = P.deck2(x, t)-.07; o.rotation_euler.y = -math.atan((P.deck2(x+.2, t)-P.deck2(x-.2, t))/.4)
    broke = P.clamp((t-P.CRACK2)/1.0)
    for dy, ch, vs in chains2:
        def cz(x): return chain_z(x)-14*((x+14)/28)**2*broke*broke*(1 if x < 14 else 0)
        for i in range(14): place_beam(ch[i], (H2[i], OY+dy, cz(H2[i])), (H2[i+1], OY+dy, cz(H2[i+1])))
        for i, x in enumerate(H2): place_beam(vs[i], (x, OY+dy, P.deck2(x, t)), (x, OY+dy, max(cz(x), P.deck2(x, t)+.05)))

# ---------------------------------------------------------------- trời, mây, nắng
wd = bpy.data.worlds.new('w'); SC.world = wd; wd.use_nodes = True; nt = wd.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
ramp = nt.nodes.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
e[0].position = .0; e[0].color = lin('#ffd9a0'); e[1].position = .14; e[1].color = lin('#43a7ff')
e2 = ramp.color_ramp.elements.new(.66); e2.color = lin('#0a3fc4')
nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 4.2); nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 7; nz.inputs['Roughness'].default_value = .62
nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .52; cr.color_ramp.elements[1].position = .66
nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
mix = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(cr.outputs['Color'], mix.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], mix.inputs['Color1']); mix.inputs['Color2'].default_value = (1, 1, 1, 1)
bg = nt.nodes.new('ShaderNodeBackground'); nt.links.new(mix.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = .8
ow = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs['Background'], ow.inputs['Surface'])

sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 5.2; sun.color = (1.0, .76, .46); sun.angle = math.radians(1.0)
so = bpy.data.objects.new('sun', sun); SC.collection.objects.link(so); so.rotation_euler = (math.radians(56), math.radians(-30), math.radians(22))

cam = bpy.data.cameras.new('c'); cam.sensor_fit = 'VERTICAL'; cam.clip_end = 2000
co = bpy.data.objects.new('c', cam); SC.collection.objects.link(co); SC.camera = co

SC.render.engine = 'BLENDER_EEVEE_NEXT'
SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = P.W, P.H, PCT
SC.render.image_settings.file_format = 'JPEG'; SC.render.image_settings.quality = 93
SC.view_settings.view_transform = 'Standard'
ee = SC.eevee; ee.taa_render_samples = 16; ee.use_shadows = True
if hasattr(ee, 'use_raytracing'): ee.use_raytracing = True                 # bóng kẽ (AO) và ánh hắt

def haze():
    """càng xa càng ngả sương xanh: tách lớp gần - xa"""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt = m.node_tree; out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if not out or not out.inputs['Surface'].is_linked: continue
        cd = nt.nodes.new('ShaderNodeCameraData')
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 28; mr.inputs['From Max'].default_value = 300; mr.inputs['To Max'].default_value = .6
        nt.links.new(cd.outputs['View Distance'], mr.inputs['Value'])
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = lin('#8fb8e8')
        mix = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(mr.outputs['Result'], mix.inputs['Fac']); nt.links.new(out.inputs['Surface'].links[0].from_socket, mix.inputs[1])
        nt.links.new(em.outputs['Emission'], mix.inputs[2]); nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
haze()

def frames():
    n = int(P.TOTAL*P.FPS)
    if len(ARGS) <= 2: return range(n)
    a = ARGS[2]
    if ':' in a:
        s, e, st = (int(v) for v in a.split(':')); return range(s, min(e, n), st)
    return [int(v) for v in a.split(',')]

for f in frames():
    path = OUT/f'{f:05d}.jpg'
    if path.exists(): continue
    t = f/P.FPS
    update_bridge(t); update_swing(t); update_bridge2(t); update_cup(t)
    eye, tgt, fov = P.camera(t)
    co.location = eye; co.rotation_euler = (Vector(tgt)-Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    cam.angle = math.radians(fov)
    for hook in getattr(P, 'HOOKS', ()): hook(f, t, eye, tgt, fov)      # series khác thêm vật vào cảnh (3D_3D: nhân vật 3D)
    SC.render.filepath = str(path); bpy.ops.render.render(write_still=True)
print('XONG')
