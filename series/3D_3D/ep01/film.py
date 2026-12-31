"""Dựng hình tập 1 (chạy trong Blender): các bối cảnh, diễn xuất và máy quay theo mã cảnh trong lines.py.
blender -b -P film.py -- <timeline.json> <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
import sys, math, random, json, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import bpy, bmesh
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
import chars3d as C
import os
import toon as T

ARGS = sys.argv[sys.argv.index('--')+1:]
TL = json.loads(pathlib.Path(ARGS[0]).read_text('utf-8'))
OUT = pathlib.Path(ARGS[1]); OUT.mkdir(parents=True, exist_ok=True)
PCT = int(ARGS[2]) if len(ARGS) > 2 else 100
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
rnd = random.Random(3)

# ---------------------------------------------------------------- khối cơ bản
def box(col, size, loc, line=.02, rot=(0, 0, 0), bevel=.08, emit=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(size)*bevel, segments=2, affect='EDGES')
    o = C._new('hop', bm, col, None, loc, line=line, emit=emit)
    for p in o.data.polygons: p.use_smooth = False
    o.rotation_euler = rot; return o
def cyl(col, r, h, loc, line=.02, rot=(0, 0, 0), r2=None, seg=28, emit=0.0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = C._new('tru', bm, col, None, loc, line=line, emit=emit)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    o.rotation_euler = rot; return o
def ball(col, size, loc, line=.03, emit=0.0): return C.ball(col, size, None, loc, line=line, emit=emit)

def room(x, wall, floor, plank=True):
    """phòng hở: sàn, tường sau, hai tường bên chéo ra ngoài"""
    box(floor, (16, 12, .2), (x, 0, -.1), line=0, bevel=0)
    if plank:
        for k in range(-7, 8): box('#7a4a30', (.03, 12, .01), (x+k*1.05, 0, .003), line=0, bevel=0)
    box(wall, (16, .3, 7.5), (x, 4.2, 3.75), line=0, bevel=0)
    box('#fdf0dc', (16, .12, .3), (x, 4.0, .15), line=.015)
    for s in (-1, 1): box(wall, (.3, 9, 7.5), (x+s*7.6, 0, 3.75), line=0, bevel=0)

def window(x, z, y=4.0, w=2.0, h=1.6, sky='#8fd4ff'):
    box('#fdf6e8', (w+.25, .14, h+.25), (x, y, z)); box(sky, (w, .06, h), (x, y-.08, z), line=0, emit=.5)
    box('#fdf6e8', (.09, .06, h), (x, y-.13, z), line=0); box('#fdf6e8', (w, .06, .09), (x, y-.13, z), line=0)
    for dx, dz in ((-.5, .3), (.45, .1)): ball('#ffffff', (.6, .05, .25), (x+dx*w/2, y-.11, z+dz*h/2), line=0, emit=.7)

def frame_pic(x, z, col):
    box('#8a5a30', (1.1, .1, .85), (x, 3.98, z)); box(col, (.9, .06, .66), (x, 3.9, z), line=0)
    ball('#fff2a8', (.22, .04, .22), (x-.2, 3.85, z+.1), line=0, emit=.4); box('#3d8a3a', (.9, .05, .22), (x, 3.86, z-.22), line=0)

def plant(x, y, s=1.0):
    cyl('#c8603d', .28*s, .5*s, (x, y, .25*s), r2=.36*s)
    for k in range(7):
        a = k*2.4; ball(rnd.choice(['#4f9a3a', '#66ad3e', '#3d8a3a']), (.5*s, .45*s, .62*s), (x+math.cos(a)*.22*s, y+math.sin(a)*.18*s, .72*s+rnd.uniform(0, .42)*s))

def table(x, y, w, d, h, col='#b9793f'):
    box(col, (w, d, .14), (x, y, h))
    for sx in (-1, 1):
        for sy in (-1, 1): box('#8a5a30', (.12, .12, h), (x+sx*(w/2-.15), y+sy*(d/2-.12), h/2))

def chair(x, y, col='#d9a066', back=1):
    box(col, (.75, .75, .1), (x, y, .62))
    for sx in (-1, 1):
        for sy in (-1, 1): box('#8a5a30', (.08, .08, .6), (x+sx*.3, y+sy*.3, .3))
    box(col, (.75, .1, .85), (x, y+back*.35, 1.1))

def scale_(x, y):
    box('#e8e6ee', (1.5, 1.15, .2), (x, y, .1)); box('#3c3a48', (.62, .08, .12), (x, y-.6, .12)); box('#7bffb0', (.46, .02, .07), (x, y-.645, .12), line=0, emit=1.5)

def cat(x, y, z=0.0, yaw=0.0):
    e = bpy.data.objects.new('meo', None); SC.collection.objects.link(e); e.location = (x, y, z); e.rotation_euler.z = yaw; e.scale = (.74,)*3
    def part(col, size, loc, line=.022): o = C.ball(col, size, e, loc, line=line); return o
    part('#f2a03d', (.62, .72, .62), (0, .05, .34)); part('#f2a03d', (.62, .52, .52), (0, -.14, .82))
    for s in (-1, 1):
        part('#f2a03d', (.17, .1, .26), (s*.2, -.12, 1.1)); part(C.INK, (.075, .05, .11), (s*.13, -.395, .86), line=0); part('#ffffff', (.16, .2, .1), (s*.14, -.32, .06))
    part('#ff8fa0', (.06, .04, .045), (0, -.405, .76), line=0); part('#fff0d8', (.34, .2, .22), (0, -.3, .7), line=0)
    part('#f2a03d', (.13, .13, .72), (.34, .34, .46))
    return e

def tree(x, y, s=1.0):
    box('#8a5a30', (.45*s, .45*s, 2.4*s), (x, y, 1.2*s), line=.04)
    for dx, dy, dz, r in ((0, 0, 3.5, 2.4), (-.9, .1, 2.9, 1.7), (.95, -.1, 3.0, 1.65), (.1, .2, 4.5, 1.5)):
        ball(rnd.choice(['#4f9a3a', '#66ad3e', '#3d8a3a']), (r*s, r*s*.9, r*s*.85), (x+dx*s, y+dy*s, dz*s), line=.05)

# ---------------------------------------------------------------- bối cảnh (mỗi nơi cách nhau 100 m theo X)
X = {'yard': 0, 'bed': 100, 'bath': 200, 'class': 300, 'gym': 400, 'street': 500, 'kitchen': 600, 'party': 700}

def build_yard(x):
    box('#d9a066', (60, 60, .2), (x, 0, -.1), line=0, bevel=0); box('#c8553d', (60, 5.0, .02), (x, .4, .01), line=0, bevel=0)
    for y in (-1.6, .4, 2.4): box('#fdf6e8', (60, .09, .02), (x, y, .03), line=0, bevel=0)
    box('#f2c879', (22, 3, 6.4), (x-3, 17, 3.2), line=.035); box('#c8553d', (23, 3.6, .7), (x-3, 17, 6.75), line=.035)
    box('#7a4a34', (2.0, .15, 3.0), (x-3, 15.45, 1.5), line=.05)
    for i in range(9):
        for z in (1.6, 3.6, 5.3):
            if i == 4 and z < 3: continue
            box('#5fa8d8', (1.3, .1, 1.0), (x-12.4+i*2.35, 15.45, z), line=.05)
    for i in range(48): box('#fdf6e8', (.1, .1, .9), (x-19+i*.8, 9.5, .45))
    box('#fdf6e8', (38, .08, .12), (x, 9.5, .72), line=.015)
    for a, b in ((-13, 11), (-8, 12.8), (8, 11.5), (12, 9.8), (15, 14), (-18, 9)): tree(x+a, b, rnd.uniform(.9, 1.15))
    box('#3c3a48', (.2, .2, 5.4), (x+5.25, 3.5, 2.7)); box('#3c3a48', (1.3, .14, .14), (x+4.65, 3.4, 4.7)); ball('#ffe27a', (.65, .65, .65), (x+5.25, 3.5, 5.6), emit=1.2)
    for _ in range(130):
        a, b = x+rnd.uniform(-15, 15), rnd.uniform(3.4, 9)
        ball(rnd.choice(['#7fae3f', '#96bf48', '#c9b05a']), (rnd.uniform(.15, .45), rnd.uniform(.15, .3), rnd.uniform(.1, .3)), (a, b, .05), line=.012)
    for a, b, c in ((-11, 30, '#f2795c'), (3, 34, '#5fc2b4'), (15, 28, '#f7a1a8'), (-24, 26, '#9fb8f0'), (25, 33, '#ffc55a')):
        box(c, (8, 4, rnd.uniform(8, 12)), (x+a, b, 4), line=0)

def build_bed(x):
    room(x, '#6fb7c9', '#c98a4c')
    window(x-3.6, 3.4, sky='#24306a'); ball('#fff2a8', (.45, .05, .45), (x-3.2, 3.82, 3.8), line=0, emit=1.5)
    frame_pic(x+1.0, 3.7, '#f2795c'); frame_pic(x+2.6, 3.3, '#5fc2b4')
    box('#8a5a30', (2.4, 3.2, .55), (x-4.6, 2.0, .3)); box('#f7f2ff', (2.2, 3.0, .3), (x-4.6, 1.95, .72)); box('#4a6fd0', (2.28, 2.0, .34), (x-4.6, 1.3, .76)); box('#ffffff', (1.6, .7, .3), (x-4.6, 3.1, .98), bevel=.3)
    table(x+2.2, 1.5, 2.6, 1.2, 1.15)
    box('#2b2b36', (1.3, .1, .85), (x+2.6, 1.75, 1.75)); box('#57e0ff', (1.14, .04, .68), (x+2.6, 1.68, 1.76), line=0, emit=1.3); box('#2b2b36', (.14, .14, .2), (x+2.6, 1.75, 1.28))
    box('#e84a6f', (.55, .4, .1), (x+1.3, 1.3, 1.28), rot=(0, 0, .2)); box('#ffffff', (.5, .36, .03), (x+1.3, 1.3, 1.35), rot=(0, 0, .2), line=.01)
    box('#d86a3a', (2.0, .12, 3.6), (x+5.6, 4.0, 1.8)); ball('#ffd23f', (.16, .16, .16), (x+4.95, 3.87, 1.7))
    box('#8a5a30', (2.2, .7, .12), (x-.9, 3.8, 3.0))
    for k in range(8): box(rnd.choice(['#e84a6f', '#4a6fd0', '#ffd23f', '#3d8a3a']), (.16, .5, rnd.uniform(.4, .7)), (x-1.85+k*.27, 3.75, 3.38), line=.012)
    cyl('#e8d3a0', 2.0, .03, (x-.2, -.4, .02), line=0); cyl('#e0605a', 1.45, .03, (x-.2, -.4, .03), line=0)
    plant(x-1.9, 3.2, 1.2)
    ball('#ff7a1a', (.55, .55, .55), (x+4.4, .3, .28))

def build_bath(x):
    room(x, '#9fd8d0', '#dfe6ee', plank=False)
    for i in range(-7, 8):
        box('#c3ccd8', (.03, 12, .01), (x+i*1.1, 0, .004), line=0, bevel=0)
    for k in range(-5, 6): box('#c3ccd8', (16, .03, .01), (x, k*1.1, .004), line=0, bevel=0)
    for k in range(1, 4): box('#7fc4bc', (16, .03, .04), (x, 4.03, k*.9), line=0, bevel=0)
    for i in range(-7, 8): box('#7fc4bc', (.04, .03, 2.9), (x+i*1.1, 4.03, 1.45), line=0, bevel=0)
    box('#fdf6e8', (2.0, .9, 1.1), (x-3.2, 3.4, .55)); box('#ffffff', (1.6, .75, .25), (x-3.2, 3.35, 1.2), bevel=.3)
    box('#fdf6e8', (1.7, .1, 2.0), (x-3.2, 4.0, 2.9)); box('#bfeaff', (1.45, .05, 1.75), (x-3.2, 3.92, 2.9), line=0, emit=.35)
    for k, c in enumerate(('#ff5f6d', '#4a9fe0', '#ffd23f')): cyl(c, .09, .5, (x-3.8+k*.25, 3.2, 1.55))
    box('#e0605a', (.1, 1.0, 1.6), (x+4.2, 3.9, 2.0)); box('#fdf6e8', (1.3, .12, .12), (x+3.6, 3.9, 2.85))
    scale_(x, -.1); window(x+2.4, 3.9, w=1.5, h=1.2); plant(x+3.3, 2.6)

def build_class(x):
    room(x, '#f4dca0', '#b9793f')
    box('#8a5a30', (6.4, .16, 2.9), (x, 4.0, 2.9)); box('#1f5a46', (6.1, .1, 2.6), (x, 3.9, 2.9), line=0)
    for body, dx, z, sz in (('Thứ Hai', -1.6, 3.85, .42), ('12 × 8 = ?', .5, 3.1, .7), ('KIỂM TRA VỞ BÀI TẬP', 0, 2.1, .4)):
        cu = bpy.data.curves.new('phan', 'FONT'); cu.body = body; cu.size = sz; cu.align_x = 'CENTER'; cu.font = bpy.data.fonts.load(r'C:\Windows\Fonts\arial.ttf', check_existing=True)
        cu.materials.append(C.mat('#f4fff8', .9, .5)); o = bpy.data.objects.new('phan', cu); SC.collection.objects.link(o); o.location = (x+dx, 3.83, z); o.rotation_euler.x = math.pi/2
    window(x-5.2, 3.2, w=1.8, h=2.0); window(x+5.2, 3.2, w=1.8, h=2.0)
    for a in (-3.6, 3.6):
        for b in (1.2, -1.2):
            table(x+a, b, 1.7, .9, 1.0); box(rnd.choice(['#e84a6f', '#4a6fd0', '#ffd23f']), (.5, .36, .09), (x+a-.2, b, 1.11), rot=(0, 0, rnd.uniform(-.4, .4)))
            chair(x+a, b+.75)
    cyl('#3c3a48', .05, 1.4, (x, .6, 6.3)); cyl('#d9d4e0', .3, .24, (x, .6, 5.55))
    fan = bpy.data.objects.new('quat', None); SC.collection.objects.link(fan); fan.location = (x, .6, 5.5)
    for k in range(4):
        a = k*math.pi/2
        o = box('#c8553d', (1.7, .34, .05), (math.cos(a)*1.1, math.sin(a)*1.1, 0), rot=(0, 0, a)); o.parent = fan
    return fan

def build_gym(x):
    box('#d9a066', (40, 30, .2), (x, 0, -.1), line=0, bevel=0)
    for k in range(-18, 19): box('#b97f45', (.03, 30, .01), (x+k*.8, 0, .003), line=0, bevel=0)
    box('#fdf6e8', (14, .1, .01), (x, -1.6, .012), line=0, bevel=0); box('#fdf6e8', (14, .1, .01), (x, 3.0, .012), line=0, bevel=0)
    bm = [(math.cos(i/40*6.283)*1.6, math.sin(i/40*6.283)*1.6) for i in range(40)]
    for i, (a, b) in enumerate(bm): box('#fdf6e8', (.28, .09, .01), (x+a, .7+b, .014), line=0, bevel=0, rot=(0, 0, i/40*6.283+math.pi/2))
    box('#5a86c8', (30, .4, 9), (x, 7.0, 4.5), line=0, bevel=0); box('#3f62a0', (30, .1, 1.6), (x, 6.75, .8), line=0, bevel=0)
    for k in range(-3, 4): window(x+k*3.4, 6.3, y=6.7, w=1.8, h=1.4)
    box('#3c3a48', (.22, .22, 3.6), (x+3.9, 2.4, 1.8)); box('#fdf6e8', (1.9, .14, 1.2), (x+3.9, 2.1, 3.9), line=.05); box('#e8352b', (.7, .04, .46), (x+3.9, 2.0, 3.72), line=0); box('#fdf6e8', (.55, .04, .32), (x+3.9, 1.97, 3.72), line=0)
    for i in range(20):
        a = i/20*6.283
        box('#ff7a1a', (.14, .06, .06), (x+3.9+math.cos(a)*.43, 1.56+math.sin(a)*.43, 3.45), rot=(0, 0, a+math.pi/2), line=.012)
    for k in range(-2, 3): cyl('#ffffff', .012, .6, (x+3.9+k*.17, 1.3, 3.15), line=0)
    for k in range(3):
        box('#c8553d', (4.5, .8, .35), (x-6.2, 3.0+k*.85, .18+k*.45))
    for a, b in ((-4.6, .2), (6.0, -.4)): ball('#ff7a1a', (.6, .6, .6), (x+a, b, .3))
    for k, c in enumerate(('#ffd23f', '#e84a6f', '#2fb59a', '#4a6fd0', '#ffd23f', '#e84a6f', '#2fb59a', '#4a6fd0', '#ffd23f')):
        cyl(c, .35, .6, (x-6+k*1.5, 6.7, 3.6), r2=0.0, rot=(math.pi, 0, 0), seg=3)

def build_street(x):
    box('#8d8896', (40, 30, .2), (x, 0, -.1), line=0, bevel=0); box('#e6c9a0', (40, 4, .12), (x, 3.4, .03), line=.015, bevel=0)
    for a, w, h, c, r in ((-9, 5, 5.5, '#f2795c', '#a93f3a'), (-3.4, 5, 6.6, '#ffc55a', '#c4582f'), (2.4, 5.6, 5.0, '#5fc2b4', '#2b6f86'), (8.4, 5.4, 6.2, '#f7a1a8', '#a84a72')):
        box(c, (w, 2, h), (x+a, 6.6, h/2), line=.07); box(r, (w+.3, 2.4, .35), (x+a, 6.6, h+.1), line=.05)
        for dx in (-1.2, 1.2):
            box('#3d79c9', (1.1, .1, 1.2), (x+a+dx, 5.55, 3.7), line=.05)
        for j in range(8): box(('#ffffff', r)[j % 2], (w*.1, 1.1, .12), (x+a-w*.35+j*w*.1, 5.1, 2.5), rot=(.25, 0, 0), line=.01)
    # hàng bún
    table(x+2.6, .9, 2.4, 1.0, 1.05, '#c8553d')
    cyl('#c3ccd8', .42, .55, (x+3.6, .9, 1.4)); cyl('#f0b060', .37, .03, (x+3.6, .9, 1.69), line=0)
    for k in range(5): ball('#ffffff', (.1+k*.035,)*3, (x+3.75+math.sin(k*1.9)*.14, .9, 1.9+k*.22), line=0, emit=.55)
    for k in range(3): cyl('#ffffff', .2, .16, (x+1.7+k*.45, .65, 1.2), r2=.27)
    cyl('#3c3a48', .05, 3.4, (x+4.3, 1.5, 1.7)); cyl('#e8352b', 1.9, .7, (x+4.3, 1.5, 3.6), r2=.05, seg=10)
    box('#fdf6e8', (2.0, .12, .55), (x+2.6, .35, .55), line=.03)
    for a in (-5.5, 6.8): cyl('#2b7a3f', .05, 2.0, (x+a, 2.0, 1.0)); ball('#57b32a', (1.6, 1.4, 1.5), (x+a, 2.0, 2.6))
    box('#3c3a48', (.16, .16, 4.4), (x-3.6, 2.2, 2.2)); ball('#ffe27a', (.55, .55, .55), (x-3.6, 2.2, 4.6), emit=1.0)

def build_kitchen(x):
    room(x, '#f2a77c', '#c98a4c')
    window(x-.2, 3.6, sky='#3a3f7a', w=2.4, h=1.5); frame_pic(x+3.0, 3.5, '#8a5ac8')
    box('#f7f2ff', (1.5, .9, 3.2), (x-5.4, 3.5, 1.6)); box('#3c3a48', (.08, .08, .8), (x-4.85, 3.0, 2.2))
    box('#fdf6e8', (3.4, .9, 1.15), (x+4.6, 3.5, .58)); box('#3c3a48', (1.2, .7, .08), (x+4.6, 3.45, 1.2))
    cyl('#c3ccd8', .34, .4, (x+4.3, 3.4, 1.45))
    table(x, .5, 4.6, 1.7, 1.12)
    cyl('#fdf6e8', .5, .26, (x, .3, 1.34), r2=.66); cyl('#e0903a', .57, .03, (x, .3, 1.47), line=0)
    for k in range(5): ball(rnd.choice(['#57b32a', '#e8352b']), (.16, .16, .1), (x+rnd.uniform(-.3, .3), .3+rnd.uniform(-.25, .25), 1.5), line=.01)
    for a in (-1.6, 1.6):
        cyl('#fdf6e8', .24, .2, (x+a, 0, 1.3), r2=.32); ball('#ffffff', (.46, .46, .26), (x+a, 0, 1.42), line=.01)
        box('#8a5a30', (.04, .8, .03), (x+a+.42, 0, 1.21), line=.008)
    cyl('#ffe27a', .55, .45, (x, .5, 4.6), r2=.15, emit=.8); cyl('#3c3a48', .02, 2.6, (x, .5, 6.1), line=0)
    plant(x+2.9, 2.9, 1.1)

def build_party(x):
    room(x, '#b79cf0', '#c98a4c')
    for k in range(-9, 10):
        cyl(['#ffd23f', '#e84a6f', '#2fb59a', '#4a9fe0'][k % 4], .3, .55, (x+k*.75, 3.9, 4.9-.35*math.cos(k*.5)), r2=0.0, rot=(math.pi, 0, 0), seg=3)
    for a, b, z, c in ((-5.2, 2.6, 3.3, '#e84a6f'), (-4.4, 3.0, 4.1, '#ffd23f'), (-5.8, 3.3, 4.4, '#4a9fe0'), (5.0, 2.8, 3.6, '#2fb59a'), (5.7, 3.2, 4.4, '#e84a6f')):
        ball(c, (.85, .85, 1.05), (x+a, b, z)); cyl('#3c3a48', .008, z-.5, (x+a, b, (z-.5)/2), line=0)
    table(x-3.3, 1.6, 2.2, 1.2, 1.05, '#fdf6e8')
    cyl('#f7a1a8', .7, .45, (x-3.3, 1.6, 1.36)); cyl('#fff0d8', .72, .1, (x-3.3, 1.6, 1.62))
    for k in range(5):
        a = k*1.26; cyl('#4a9fe0', .035, .36, (x-3.3+math.cos(a)*.4, 1.6+math.sin(a)*.4, 1.86), line=.008); ball('#ffb000', (.09, .09, .15), (x-3.3+math.cos(a)*.4, 1.6+math.sin(a)*.4, 2.11), line=0, emit=2.0)
    for a, c in ((3.2, '#ffd23f'), (4.3, '#2fb59a')):
        box(c, (.9, .9, .8), (x+a, 1.8, .4)); box('#e8352b', (.14, .94, .84), (x+a, 1.8, .4), line=0); ball('#e8352b', (.35, .25, .22), (x+a, 1.8, .9))
    plant(x+6.2, 2.9, 1.2)

def painting():
    """tranh vẽ 'bạn' với cái mũi củ khoai"""
    e = bpy.data.objects.new('tranh', None); SC.collection.objects.link(e)
    def ch(o): o.parent = e; return o
    ch(box('#8a5a30', (1.9, .1, 2.2), (0, 0, 0), line=.03)); ch(box('#fff9ee', (1.66, .06, 1.96), (0, -.06, 0), line=0))
    ch(ball('#ffd9b0', (1.15, .06, 1.15), (0, -.1, .14), line=.025))
    for s in (-1, 1): ch(ball(C.INK, (.12, .05, .15), (s*.27, -.15, .36), line=0))
    ch(ball('#c98a5a', (.56, .24, .44), (.03, -.18, .06), line=.03))
    ch(ball('#8a1f2a', (.34, .05, .1), (0, -.14, -.25), line=0))
    ch(ball('#3a2316', (.85, .06, .34), (0, -.11, .72), line=0))
    for dx, a in ((-.18, -.6), (.06, .2), (.28, .9)): o = ch(ball('#3a2316', (.14, .05, .34), (dx, -.12, .9), line=0)); o.rotation_euler.y = a
    for dx, dz in ((-.07, .06), (.07, .06), (0, -.04)): ch(ball('#ff5a6e', (.17, .04, .17), (.6+dx, -.12, .6+dz), line=0))
    for k, c in enumerate(('#e84a6f', '#ffd23f', '#4a9fe0', '#2fb59a')): ch(ball(c, (.2, .04, .2), (-.6+k*.4, -.12, -.75), line=0))
    return e

def shelf(x, z, y=3.8):
    box('#8a5a30', (2.2, .55, .1), (x, y, z))
    a = x-.95
    while a < x+.9:
        w, h = rnd.uniform(.16, .42), rnd.uniform(.3, .7); c = rnd.choice(['#e84a6f', '#4a6fd0', '#ffd23f', '#3d8a3a', '#f2795c', '#fdf6e8'])
        if rnd.random() < .6: box(c, (w, .4, h), (a+w/2, y-.02, z+.05+h/2), line=.012)
        else: cyl(c, w*.55, h*.7, (a+w/2, y-.02, z+.05+h*.35), line=.012)
        a += w+.08

def poster(x, z, col, y=3.96):
    box('#fdf6e8', (1.0, .06, 1.3), (x, y, z), line=.015); box(col, (.84, .04, 1.14), (x, y-.05, z), line=0)
    ball('#fdf6e8', (.34, .03, .34), (x, y-.09, z+.2), line=0); box('#fdf6e8', (.6, .02, .07), (x, y-.09, z-.25), line=0); box('#fdf6e8', (.44, .02, .07), (x, y-.09, z-.4), line=0)

def wainscot(x, col):
    box(col, (15, .06, 1.15), (x, 4.03, .58), line=.012, bevel=0); box('#fdf6e8', (15, .12, .1), (x, 4.0, 1.18), line=.01, bevel=0)

ASSETS = pathlib.Path(os.environ.get('ASSETS_3D', pathlib.Path.home()/'tdk_work'/'assets_3d'))
FURN = ASSETS/'do_dac'/'addons'
_props = {}
def prop(name, x, y, z=0.0, s=1.2, yaw=0.0):
    """đồ đạc KayKit (CC0); nhập một lần, lần sau nhân bản chung lưới"""
    if name not in _props:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(next(FURN.glob('*/Assets/gltf/'+name+'.gltf'))))
        _props[name] = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
        for o in _props[name]:
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        base = _props[name]
    else:
        base = []
        for src in _props[name]:
            o = src.copy(); SC.collection.objects.link(o); o.parent = None; base.append(o)
    e = bpy.data.objects.new(name, None); SC.collection.objects.link(e); e.location = (x, y, z); e.rotation_euler.z = yaw; e.scale = (s,)*3
    for o in base:
        m = o.get('goc') or [v for row in o.matrix_world for v in row]
        o['goc'] = list(m)
        o.parent = e; o.matrix_parent_inverse.identity(); o.matrix_basis = Matrix([m[i*4:i*4+4] for i in range(4)])
    return e

def furnish():
    b, k, c, t = X['bed'], X['kitchen'], X['class'], X['party']
    prop('lamp_standing', b-2.9, 3.4); prop('cabinet_medium_decorated', b+3.9, 3.5); prop('shelf_B_large_decorated', b+.6, 3.75, 4.6)
    prop('rug_rectangle_stripes_A', b+1.0, -.1, .02, 1.5); prop('pillow_A', b-4.6, 3.0, 1.0, 1.4)
    prop('cabinet_medium_decorated', k-3.2, 3.5, s=1.35); prop('shelf_B_large_decorated', k+2.4, 3.75, 4.3); prop('shelf_B_small_decorated', k-5.0, 3.75, 4.4)
    for a in (-1.6, 1.6): prop('chair_A_wood', k+a, 1.7, s=1.25)
    prop('cabinet_small_decorated', c-6.3, 3.4, s=1.4); prop('cabinet_medium_decorated', c+4.2, 3.5, s=1.2)
    prop('couch_pillows', t+.4, 3.1, s=1.35); prop('lamp_standing', t-2.0, 3.4); prop('rug_oval_A', t, .1, .02, 1.8); prop('cabinet_medium_decorated', t-5.4, 3.4)

def decorate():
    wainscot(X['bed'], '#4a93a8'); poster(X['bed']+4.0, 3.2, '#8a5ac8'); shelf(X['bed']-2.2, 2.0); plant(X['bed']+6.4, 2.4, 1.3)
    wainscot(X['class'], '#d8a860'); shelf(X['class']-6.0, 1.9); shelf(X['class']+6.0, 1.9); plant(X['class']-6.4, 2.8, 1.2)
    for k, c in enumerate(('#e84a6f', '#4a9fe0', '#2fb59a')): poster(X['class']-4.4+k*.01+(k*8.8 if k < 2 else 4.4), 5.0 if k == 2 else 4.9, c)
    wainscot(X['kitchen'], '#d97a52'); shelf(X['kitchen']-2.8, 2.8); shelf(X['kitchen']+4.6, 2.6); shelf(X['kitchen']-2.8, 4.0); plant(X['kitchen']-6.4, 2.6, 1.3)
    for k in range(5): box(('#fdf6e8', '#f2c879')[k % 2], (.5, .05, .5), (X['kitchen']+1.0+k*.55, 4.0, 1.9), line=.01)
    wainscot(X['party'], '#9078d0'); window(X['party']-1.0, 3.0, sky='#ffb37a', w=2.2, h=1.7); poster(X['party']+2.6, 3.0, '#e84a6f'); shelf(X['party']+4.4, 2.0); poster(X['party']-3.4, 3.0, '#2fb59a')
    for _ in range(160):
        box(rnd.choice(['#ffd23f', '#e84a6f', '#2fb59a', '#4a9fe0']), (.1, .05, .012), (X['party']+rnd.uniform(-6, 6), rnd.uniform(-3, 3), .012), line=0, bevel=0, rot=(0, 0, rnd.uniform(0, 3)))
    def cloud(x, y, z, k):
        for dx, dz, r in ((0, 0, 3.0), (2.1, -.3, 2.2), (-2.2, -.4, 2.0), (.8, .8, 2.0)): ball('#ffffff', (r*k*1.3, r*k*.7, r*k), (x+dx*k, y, z+dz*k), line=0, emit=.55)
    for a, b, c, k in ((-22, 42, 13, 1.3), (4, 48, 16, 1.0), (24, 40, 12, 1.1)): cloud(X['yard']+a, b, c, k)
    for a, b, c, k in ((-12, 24, 9, .7), (8, 28, 10, .8)): cloud(X['street']+a, b, c, k)
    for a in range(-40, 44, 13): ball('#8fbf6a', (20, 8, rnd.uniform(9, 16)), (X['yard']+a, 44, 0), line=0)
    for a, col in ((-6.6, '#4a6fd0'), (6.6, '#e84a6f')):                                  # ghế băng, thùng rác ngoài sân
        box('#8a5a30', (2.2, .6, .14), (X['yard']+a, 6.0, .7)); box('#8a5a30', (2.2, .12, .7), (X['yard']+a, 6.3, 1.2))
        for d in (-.9, .9): box('#3c3a48', (.12, .5, .7), (X['yard']+a+d, 6.0, .35))
        cyl(col, .36, .9, (X['yard']+a*1.45, 6.2, .45))
    for x_, c1, c2 in ((X['party']+5.6, '#e0605a', '#c8463c'), (X['kitchen']-6.2, '#d9a066', '#b9793f'), (X['class']+6.4, '#6fb7c9', '#4a93a8')):
        box(c2, (1.5, .8, 1.5), (x_, 3.4, .75))
        for z_ in (.45, 1.05): box(c1, (1.25, .06, .45), (x_, 2.98, z_)); ball('#ffd23f', (.12, .12, .12), (x_, 2.93, z_))
        cyl('#3c3a48', .04, .7, (x_, 3.4, 1.85)); cyl('#ffe9a8', .42, .5, (x_, 3.4, 2.35), r2=.24, emit=.7)
    for x_ in (X['bed'], X['class'], X['party'], X['kitchen'], X['bath']):
        box('#8a5a30', (16, .34, .34), (x_, 3.95, 6.1), line=.02)
        for d in (-6.8, 6.8): box('#8a5a30', (.34, .34, 6.2), (x_+d, 3.9, 3.1), line=.02)
    cyl('#e8d3a0', 2.3, .02, (X['kitchen'], .2, .01), line=0); poster(X['gym']-5.2, 3.0, '#e8352b', y=6.72); poster(X['gym']+5.2, 3.0, '#ffd23f', y=6.72)

FAN = None
for name, x in X.items():
    r = globals()['build_'+name](x)
    if name == 'class': FAN = r
decorate()
furnish()
CATS = {k: cat(-900, 0) for k in ('a',)}
PAINT = painting(); PAINT.location = (-900, 0, 0)
ROCK = ball('#8d8896', (.45, .4, .34), (-900, 0, 0))
BAG = box('#4a6fd0', (.62, .34, .72), (-900, 0, 0), bevel=.2)
SLIPPER = box('#d8605a', (.2, .46, .09), (-900, 0, 0), bevel=.3)
BOOK = box('#e84a6f', (.55, .4, .1), (-900, 0, 0))

# ---------------------------------------------------------------- diễn viên
P = {'bap': T.person('bap'), 'me': T.person('me', 1.16), 'na': T.person('na', .95), 'thay': T.person('thay', 1.04), 'bo': T.person('bo', 1.16), 'khang': T.person('khang', .96), 'co': T.person('co', 1.06)}
EXTRA = {'ban1': T.person('ban1', .9), 'ban2': T.person('ban2', .86)}
P.update(EXTRA)

def tree_hide(o, hide):
    o.hide_render = hide
    for c in o.children: tree_hide(c, hide)

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(k): k = clamp(k); return k*k*(3-2*k)
def lerp(a, b, k): return a+(b-a)*k

class Frame:
    """một khung đang dựng: ai ở đâu, máy ở đâu"""
    def __init__(self, place, u, t, loud):
        self.x, self.u, self.t, self.loud, self.seen = X[place], u, t, loud, set()
    def act(self, who, x, y, z=0.0, yaw=0.0, mood='flat', dang=None, arms=('down', 'down'), legs=('stand', 'stand'), lean=0.0, tilt=0.0, turn=0.0, roll=0.0, pitch=0.0, say=False):
        p = P[who]; self.seen.add(who); t = self.t; ph = sum(map(ord, who))*.7
        idle = math.sin(t*3.0+ph)
        if dang is None and arms == ('down', 'down'): arms = REST.get(who, arms)
        ml, mt = {'angry': (.13, 0), 'shock': (-.13, 0), 'smug': (-.07, .1), 'worry': (.07, -.11), 'happy': (0, .07*math.sin(t*2.6+ph))}.get(mood, (0, 0))
        lean += ml; tilt += mt*(1 if x < 0 else -1)
        p['root'].location = (self.x+x, y, z+max(0.0, idle)*.015)
        p['root'].rotation_euler = (pitch, roll, yaw)
        T.face(p, mood)
        T.pose(p, dang or '_', arms, legs, lean+.015*idle, tilt+.02*math.sin(t*1.7+ph), turn+.07*math.sin(t*1.3+ph))
        blink = (t*.8+ph) % 3.4 < .12
        for e in p['eyes']: e.scale = (1, 1, .15 if blink else (1.25 if mood == 'shock' else 1))
        if say:
            if self.loud > .02: p['mouth'].hide_render = False; p['lip'].hide_render = True
            s = p['mouth'].scale; v = clamp(self.loud*9)
            p['mouth'].scale = (s[0]*(1-.2*v)+.2*v, 1, max(s[2], .4+3.0*v))
        return p
    def cam(self, e0, e1, g0, g1, lens=42, k=None):
        k = ease(self.u) if k is None else k
        self.eye = tuple(lerp(a, b, k)+(self.x if i == 0 else 0) for i, (a, b) in enumerate(zip(e0, e1)))
        self.tgt = tuple(lerp(a, b, k)+(self.x if i == 0 else 0) for i, (a, b) in enumerate(zip(g0, g1)))
        self.lens = lens
    def put(self, o, x, y, z, rot=(0, 0, 0)):
        o.location = (self.x+x, y, z); o.rotation_euler = rot

REST = {'khang': ('hips', 'hips'), 'co': ('back', 'back'), 'me': ('down', 'hips'), 'na': ('back', 'back'), 'bo': ('hips', 'hips'), 'thay': ('back', 'back'), 'ban2': ('cross', 'cross'), 'ban1': ('down', 'hold')}
def hop(t, rate, h): return abs(math.sin(t*math.pi*rate))*h

SHOTS = {}
def shot(place):
    def reg(fn): SHOTS[fn.__name__] = (place, fn); return fn
    return reg

def hanging(f, u):
    """bạn lơ lửng chổng ngược bên cột đèn"""
    sway = math.sin(f.t*2.4)*.12
    f.act('bap', 3.5, 3.0, 4.35+.12*math.sin(f.t*2.1), roll=2.28+sway*.6, mood='shock', arms=('cheer', 'wide'), legs=('splay', 'kick'))

@shot('yard')
def den(f):
    u = f.u; hanging(f, u)
    f.act('na', 6.3, 2.4, yaw=-.5, mood='shock', dang='shock')
    f.act('ban1', 1.4, 3.8, yaw=.4, mood='shock', arms=('down', 'up'))
    f.cam((3.9, -4.2, 2.0), (2.9, -6.8, 1.6), (4.2, 3.0, 3.1), (3.8, 3.0, 2.8), 38, k=ease((u-.35)/.6))
@shot('yard')
def den2(f):
    u = f.u; hanging(f, u)
    jump = hop(f.t, 1.3, .35)
    f.act('me', 1.95, 2.3, jump, yaw=-.45, mood='angry', arms=('hips', 'up'), lean=.14, legs=('step', 'back'))
    f.put(SLIPPER, 2.6, 2.0, 2.72+jump, (0, -.5+.4*math.sin(f.t*9), .3))
    f.cam((.6, -4.6, 1.2), (1.6, -3.8, 1.6), (2.8, 2.6, 2.4), (3.1, 2.6, 2.6), 40)
@shot('yard')
def quaylai(f):
    u = f.u; hanging(f, u)
    f.act('me', 2.3, 2.3, yaw=-.4, mood='worry', arms=('hips', 'hips'))
    f.cam((1.4, -8.6, 1.8), (-7.0, -17.0, 8.0), (3.4, 3.0, 2.7), (0, 6, 2.0), 36)

@shot('bed')
def hoc(f):
    u = f.u
    f.act('bap', 2.0, .4, yaw=math.pi-.35, mood='happy', arms=('hold', 'hold'), turn=0)
    f.act('me', lerp(5.6, 3.9, ease(u*2)), 1.9, yaw=-.9, mood='flat', arms=('hips', 'point'), say=True)
    f.cam((-2.6, -6.4, 3.2), (-.8, -5.8, 2.8), (2.6, 1.2, 1.7), (3.0, 1.2, 1.7), 40)
@shot('bed')
def hoc2(f):
    u = f.u
    f.act('bap', 2.0, .3, yaw=.45, mood='smug', arms=('hold', 'hold'), say=u > .45, turn=-.2+.2*math.sin(f.t*5))
    f.act('me', 4.3, 2.4, yaw=-.7, mood='flat', arms=('hips', 'hips'))
    f.cam((.6, -4.6, 1.9), (1.3, -3.6, 1.75), (2.2, .4, 1.65), (2.15, .3, 1.75), 52)
@shot('bed')
def hoc3(f):
    u = f.u
    f.act('bap', .4, -.2, yaw=-.15, mood='smug', arms=('hips', 'wave'), turn=.15)
    f.put(BOOK, -1.0, -1.0, .06, (0, 0, .4))
    f.cam((-1.6, -5.2, 3.0), (.6, -4.4, 1.7), (-.5, -.6, .4), (.3, -.2, 1.7), 46, k=ease((u-.25)/.5))

@shot('bath')
def can(f):
    u = f.u
    step = ease((u-.1)/.3)
    f.act('bap', lerp(-1.9, 0, step), -.1, .2*step+math.sin(math.pi*step)*.35, mood='flat' if u < .6 else 'shock', legs=('step', 'back') if 0 < step < 1 else ('stand', 'stand'), turn=0)
    f.cam((2.6, -6.8, 2.6), (.8, -6.0, 2.0), (-.4, 0, 1.4), (0, -.2, 1.5), 44, k=ease((u-.35)/.5))
@shot('bath')
def mung(f):
    u = f.u
    j = hop(f.t, 1.6, .7)
    f.act('bap', 0, -.1, .2+j, mood='happy', arms=('cheer', 'cheer'), legs=('bent', 'kick') if j > .3 else ('knock', 'stand'), yaw=.25*math.sin(f.t*3))
    f.cam((-1.8, -5.6, .9), (1.4, -5.2, 1.3), (0, 0, 1.9), (0, 0, 2.0), 40)
@shot('bath')
def rang(f):
    u = f.u
    f.act('bap', -.7, .3, yaw=.55, mood='smug', arms=('hips', 'hips'), say=u > .55, lean=-.08)
    f.act('me', 1.6, .9, yaw=-.75, mood='flat' if u < .5 else 'worry', arms=('down', 'point'), say=u < .4)
    f.cam((-1.0, -7.0, 2.3), (-.2, -6.2, 2.1), (.3, .4, 1.6), (.2, .4, 1.6), 46)
@shot('bath')
def rang2(f):
    u = f.u
    f.act('bap', 0, -.1, .2+.5*ease((u-.4)/.4)+.05*math.sin(f.t*5), mood='flat' if u < .4 else 'happy', arms=('wide', 'wide') if u > .4 else ('down', 'down'))
    f.cam((.2, -2.8, .6), (1.6, -7.0, 2.2), (0, -.55, .4), (0, 0, 1.9), 42, k=ease((u-.3)/.3))
@shot('bath')
def rang3(f):
    u = f.u
    z = .55+.55*ease(u)+.08*math.sin(f.t*2.5)
    f.act('bap', 0, -.1, z, mood='happy', arms=('cheer', 'shrug'), legs=('dangle', 'kick'), roll=.22*math.sin(f.t*1.8))
    f.act('me', 2.3, .8, yaw=-.8, mood='shock', arms=('wide', 'wide'))
    f.cam((-2.6, -6.4, 2.6), (-1.0, -7.0, 1.7), (.5, .2, 1.7), (.7, .2, 2.0), 42)

@shot('class')
def lop(f):
    u = f.u
    f.act('co', -1.6, .2, yaw=.7, mood='worry', arms=('hips', 'point'), say=u < .4)
    f.act('bap', 1.0, -.2, yaw=-.55, mood='smug' if u > .45 else 'worry', arms=('shrug', 'shrug') if u > .45 else ('back', 'back'), legs=('knock', 'stand'), say=u > .5)
    f.act('ban1', 3.6, 1.7, yaw=-.2, mood='shock'); f.act('ban2', -3.6, 1.7, yaw=.2)
    f.cam((-.4, -8.2, 3.0), (.3, -6.6, 2.4), (0, .3, 1.6), (.1, .1, 1.7), 44)
@shot('class')
def lop2(f):
    u = f.u
    x = lerp(-3.2, 2.6, u); j = hop(f.t, 1.9, .9)
    f.act('bap', x, -.6, j, yaw=1.2, mood='happy', arms=('wide', 'wide'), legs=('step', 'back') if j > .35 else ('stand', 'stand'), lean=.12)
    f.act('ban1', 3.6, 1.7, yaw=-.6, mood='shock', dang='shock'); f.act('thay', -4.6, .6, yaw=1.0, mood='shock')
    f.cam((x*.5-1, -6.8, .8), (x*.5+1, -6.8, 1.0), (x, -.4, 1.9), (x, -.4, 1.9), 36)
@shot('class')
def hieu(f):
    u = f.u
    f.act('bap', 0, -.6, yaw=0, mood='shock' if u < .4 else 'smug', arms=('down', 'cheer') if u > .4 else ('face', 'face'), turn=0, tilt=.08 if u > .4 else 0)
    f.cam((0, -5.6, 1.6), (0, -3.6, 1.9), (0, -.6, 1.9), (0, -.6, 2.0), 50)
@shot('class')
def hieu2(f):
    u = f.u
    f.act('bap', -1.2, -.4, yaw=.3, mood='flat' if u < .5 else 'smug', arms=('down', 'think') if u < .5 else ('shrug', 'shrug'), lean=-.05, tilt=.1)
    f.act('ban1', 1.4, -.2, yaw=-.4, mood='happy', arms=('down', 'point'), say=True)
    f.cam((2.2, -6.0, 2.8), (-1.4, -5.8, 2.2), (0, -.2, 1.5), (-.3, -.2, 1.6), 44)

@shot('gym')
def nhay(f):
    u = f.u
    k = clamp((u-.45)/.5); j = math.sin(math.pi*k)*3.6
    f.act('bap', -.4, 0, j, yaw=.2, mood='worry' if u < .42 else 'happy', arms=('hold', 'down') if u < .42 else ('up', 'up'), legs=('stand', 'back') if u < .42 else ('step', 'back'), lean=.1 if u < .42 else -.1, say=u < .3)
    f.act('thay', -2.8, .9, yaw=.9, mood='flat' if u < .5 else 'shock', arms=('hips', 'hips') if u < .5 else ('wide', 'wide'))
    f.act('ban1', 2.0, 1.4, math.sin(math.pi*clamp(k*1.6))*.7, yaw=-.5, mood='shock', arms=('up', 'down')); f.act('ban2', 3.2, .6, yaw=-.7, mood='shock')
    f.cam((-1.0, -9.0, 1.4), (-.4, -10.5, .9), (0, .4, 1.6), (0, .4, 2.8), 36, k=ease((u-.4)/.4))
@shot('gym')
def thay(f):
    u = f.u
    f.act('thay', -1.15, 0, yaw=.6, mood='shock', dang='point', say=u < .45)
    f.act('bap', 1.05, -.1, yaw=-.6, mood='smug', arms=('hips', 'hips'), tilt=-.08, say=u > .55)
    f.cam((-2.4, -5.0, 2.4) if u < .45 else (2.0, -4.2, 1.6), (-2.0, -4.6, 2.3) if u < .45 else (1.5, -3.7, 1.6), (-.3, 0, 1.9) if u < .45 else (.6, 0, 1.6), (-.3, 0, 1.9) if u < .45 else (.7, 0, 1.6), 46)
@shot('gym')
def thay2(f):
    u = f.u
    f.act('thay', -.9, .2, yaw=.45, mood='happy', arms=('hold', 'wave'), say=True, lean=.06)
    f.act('bap', 1.2, -.2, .25*ease((u-.3)/.3)+.05*math.sin(f.t*4), yaw=-.5, mood='worry', arms=('wide', 'wide') if u > .3 else ('down', 'down'))
    f.put(BOOK, -.45, -.55, 1.5, (1.2, 0, .2))
    f.cam((.2, -7.2, 2.0), (.2, -6.0, 2.4), (.1, 0, 1.6), (.1, 0, 1.8), 46)
@shot('gym')
def ro(f):
    u = f.u
    k = ease(u/.75)
    x, y, z = lerp(-1.5, 3.4, k), lerp(0, 1.3, k), math.sin(math.pi*min(.72, k*.72))*3.3 if u < .75 else 2.6-((u-.75)*4)**2*.3
    f.act('bap', x, y, max(0, z), yaw=.9, mood='happy', arms=('down', 'up'), legs=('step', 'back'), lean=.2)
    f.act('ban1', -.5, 2.4, yaw=.8, mood='shock', dang='shock'); f.act('thay', 1.0, 3.4, yaw=.7, mood='shock', arms=('wide', 'wide'))
    f.put(BAG, -900, 0, 0)
    f.cam((-1.6, -6.4, .7), (1.6, -5.4, 1.4), (1.0, .8, 2.4), (3.4, 1.4, 3.4), 36)
@shot('yard')
def san(f):
    u = f.u
    k = clamp((u-.12)/.76); x = lerp(-8, 8, k); z = math.sin(math.pi*k)*6.0
    f.act('bap', x, .6, z, yaw=1.1, mood='happy', arms=('wide', 'wide'), legs=('step', 'back'), lean=.25)
    for who, a, b, yw in (('thay', -4.0, 2.4, .5), ('na', 2.6, 2.0, -.4), ('ban1', 5.2, 3.0, -.6), ('ban2', -1.0, 3.6, 0)):
        f.act(who, a, b, yaw=yw, mood='shock', arms=('wide', 'wide') if a < x else ('down', 'up'))
    f.cam((-2.5, -12.5, .7), (2.5, -12.5, .7), (x*.6, .8, 1.0+z*.75), (x*.6, .8, 1.0+z*.75), 30)
@shot('gym')
def san2(f):
    u = f.u
    f.put(ROCK, -900, 0, 0)
    f.act('thay', 0, 1.2, yaw=0, mood='worry', arms=('shrug', 'shrug'))
    f.act('bap', -2.2, -.2, .9+.15*math.sin(f.t*3), yaw=.5, mood='smug', arms=('hips', 'hips'), roll=.1*math.sin(f.t*2))
    f.act('ban2', 2.0, -.2, yaw=-.7, mood='angry', arms=('hips', 'point'), legs=('step', 'back'), lean=.18, say=u > .4); f.act('ban1', 3.4, .5, yaw=-.7, mood='angry', arms=('cross', 'cross'))
    f.cam((-.8, -7.4, 1.4), (.9, -6.8, 2.0), (.1, .3, 1.7), (.3, .3, 1.7), 40)
@shot('yard')
def fan(f):
    u = f.u
    f.act('bap', 0, .2, 1.0+.1*math.sin(f.t*3), mood='smug', arms=('hips', 'wave'), turn=.2*math.sin(f.t*2))
    for j, (who, a, b) in enumerate((('na', -2.0, -.3), ('ban1', 1.9, -.4), ('ban2', -3.4, 1.2), ('thay', 3.4, 1.6))):
        f.act(who, a, b, hop(f.t+j*.3, 2.0, .35), yaw=(.6 if a < 0 else -.6), mood='happy', arms=('up', 'up') if j % 2 == 0 else ('down', 'up'))
    f.cam((-3.4, -7.8, 1.0), (2.4, -8.4, 2.8), (0, .2, 2.0), (0, .2, 2.1), 36)
@shot('yard')
def fan2(f):
    u = f.u
    f.act('na', -1.3, 0, yaw=.6, mood='worry' if u < .5 else 'shock', arms=('down', 'point'), say=u < .4)
    f.act('bap', .9, -.1, .7+.9*ease((u-.72)/.25), yaw=-.55, mood='smug', arms=('hips', 'hold'), say=.5 < u < .72, lean=-.1)
    f.cam((.3, -6.4, 1.9), (.5, -5.2, 2.2), (-.1, 0, 1.7), (.2, 0, 2.4), 44, k=ease((u-.5)/.4))

@shot('class')
def quat(f):
    u = f.u
    k = ease((u-.55)/.18); shake = math.sin(f.t*40)*.04 if .42 < u < .55 else 0
    z = lerp(0, 3.45, k)
    f.act('bap', shake, -.1 if k < .5 else .6, z, mood='worry' if u < .42 else 'shock', arms=('down', 'hold') if .3 < u < .55 else (('wide', 'wide') if k else ('down', 'down')),
          lean=-.25 if .42 < u < .55 else (.3 if u > .55 else 0), legs=('splay', 'step') if k > .2 else ('stand', 'stand'))
    f.act('ban1', 2.4, 1.0, yaw=-.7, mood='shock' if k else 'flat'); f.act('ban2', -2.4, 1.0, yaw=.7, mood='shock' if k else 'flat')
    f.cam((0, -7.0, 2.0), (0, -8.4, 1.6), (0, .2, 1.6), (0, .5, 3.6), 38, k=ease((u-.5)/.25))
@shot('class')
def quat2(f):
    u = f.u
    a = f.t*2.6
    f.act('bap', math.cos(a)*2.2, .6+math.sin(a)*1.3, 3.3+.12*math.sin(a*2), yaw=a+math.pi, mood='shock', arms=('wide', 'wide'), legs=('step', 'back'), lean=.7)
    f.act('co', 0, 2.0, yaw=0, mood='angry', arms=('hips', 'point'))
    for who, x_, y_ in (('na', -2.0, -.4), ('ban1', 2.0, -.4), ('ban2', -3.8, 1.4)): f.act(who, x_, y_, yaw=math.pi+x_*.1, mood='flat')
    f.cam((-4.2, -7.0, 4.4), (3.0, -7.6, 3.4), (0, .6, 2.6), (0, .6, 2.8), 34)

@shot('street')
def gio(f):
    u = f.u
    f.act('bap', -4.0+.3*math.sin(f.t*11), -.4, max(0, (u-.5)*.8), yaw=1.2, mood='worry', arms=('wide', 'wide'), roll=-.35*ease(u), lean=-.2)
    f.act('ban1', -6.2, 1.2, yaw=1.0, mood='worry', arms=('hold', 'hold'), lean=.3)
    f.cam((-3.0, -7.8, 1.5), (-4.6, -6.4, 2.0), (-4.2, 0, 1.5), (-4.0, 0, 1.7), 40)
@shot('street')
def gio2(f):
    u = f.u
    k = ease((u-.05)/.8); x = lerp(-7.5, .4, k); z = 1.2+math.sin(math.pi*k)*1.9
    f.act('bap', x, -.3, z, yaw=1.0, mood='shock', arms=('up', 'wide'), legs=('splay', 'step'), roll=k*math.pi*4, pitch=.2)
    f.act('me', 1.6, 1.8, yaw=-.4, mood='shock' if u > .5 else 'flat')
    f.cam((x*.5-1.5, -9.0, 1.5), (x*.5+1.0, -8.4, 2.0), (x, 0, z+.8), (x*.6+.8, .4, 1.8), 36)
@shot('street')
def gio3(f):
    u = f.u
    f.act('co', 3.1, 2.1, yaw=-.35, mood='flat' if u < .5 else 'smug', arms=('hips', 'hold'), say=u > .35)
    f.act('bap', .6, -.1, .9+.1*math.sin(f.t*4), yaw=.55, mood='worry', arms=('wide', 'wide'), legs=('step', 'back'), roll=.12*math.sin(f.t*2.6))
    f.cam((-.6, -6.2, 2.2), (.9, -5.4, 2.0), (1.7, .6, 1.8), (2.0, .8, 1.8), 42)

@shot('kitchen')
def da(f):
    u = f.u
    k = ease((u-.2)/.3)
    f.act('bap', -.3, -1.5, .7*(1-ease((u-.55)/.2))+.04*math.sin(f.t*3), yaw=.2, mood='worry' if u < .6 else 'smug', arms=('hold', 'hold'))
    f.put(BAG, .9, -1.7, .36)
    f.put(ROCK, lerp(-.25, .9, k), lerp(-2.05, -1.7, k), lerp(1.65, .55, k)+math.sin(math.pi*k)*.8)
    f.cam((-.4, -7.0, 2.2), (1.4, -6.2, 1.8), (.2, -1.2, 1.3), (.3, -1.4, 1.2), 46)
@shot('kitchen')
def da2(f):
    u = f.u
    f.act('me', 1.7, -1.1, yaw=-.7, mood='worry' if u < .7 else 'angry', arms=('hips', 'point'), say=u < .4)
    f.act('bap', -.8, -1.6, yaw=.5, mood='smug' if u > .45 else 'worry', arms=('hold', 'hold'), say=.45 < u < .65, lean=.22)
    f.put(BAG, -1.15, -1.2, 1.15, (0, 0, .5))
    k = ease((u-.7)/.2)
    f.put(ROCK, -.6 if u > .68 else -900, -1.3, lerp(4.0, 1.75, k))
    f.cam((-.2, -7.2, 2.3), (-.2, -6.0, 2.0), (.3, -1.2, 1.6), (.2, -1.3, 1.6), 46)
@shot('bath')
def meo(f):
    u = f.u
    f.act('bap', -1.3, -.1, .35+.12*math.sin(f.t*2.5), mood='worry', arms=('shrug', 'wide'), legs=('dangle', 'bent'), tilt=.12*math.sin(f.t*2))
    scale2 = True
    c = CATS['a']; f.put(c, 1.5, -.3, 0, (0, 0, -.3))
    f.put(BAG, -2.5, .5, .36); f.put(ROCK, -2.9, -.3, .17)
    f.cam((-1.6, -7.2, 2.6), (.4, -6.6, 2.0), (-.2, -.1, 1.45), (.2, -.1, 1.45), 42)
@shot('bath')
def meo2(f):
    u = f.u
    c = CATS['a']; k = ease((u-.05)/.3)
    f.put(c, lerp(1.8, .42, k), -.15, .2*k+math.sin(math.pi*k)*.7, (0, 0, -.2))
    drop = ease((u-.4)/.15)
    f.act('bap', -.45, -.1, .2+.75*drop+.04*math.sin(f.t*3), mood='flat' if u < .4 else 'shock', arms=('down', 'down') if u < .4 else ('wide', 'wide'))
    f.cam((.6, -6.0, 1.9), (-.2, -7.0, 2.3), (0, -.1, 1.3), (0, -.1, 2.0), 42)

@shot('kitchen')
def quyet(f):
    u = f.u
    f.act('bap', 0, -1.6, mood='angry' if u > .3 else 'flat', arms=('hips', 'cheer') if u > .3 else ('cross', 'cross'), turn=0, lean=-.05)
    f.cam((-.8, -5.8, .5), (0, -5.0, .7), (0, -1.6, 1.8), (0, -1.6, 2.0), 42)

def family(f, bap, me='flat', bo='flat', me_pose=('down', 'down'), bo_pose=('down', 'down'), me_say=False, bo_say=False, bap_say=False, bap_pose=('down', 'down'), turn=True):
    f.act('me', -2.1, 1.7, yaw=.45 if turn else 0, mood=me, arms=me_pose, say=me_say)
    f.act('bo', 2.1, 1.8, yaw=-.45 if turn else 0, mood=bo, arms=bo_pose, say=bo_say)
    f.act('bap', 0, 1.75, .42, mood=bap, arms=bap_pose, say=bap_say)

@shot('kitchen')
def canh(f):
    u = f.u
    family(f, 'flat' if u < .55 else 'worry', me='happy' if u < .65 else 'shock', me_say=u < .45, me_pose=('down', 'point'), bap_say=u > .6)
    f.cam((-1.2, -7.6, 3.4), (-.6, -6.0, 2.8), (-.5, 1.0, 1.7), (-.7, 1.2, 1.8), 46)
@shot('kitchen')
def canh2(f):
    u = f.u
    family(f, 'worry', me='angry', bo='angry' if u > .3 else 'flat', me_pose=('cross', 'cross'), bo_pose=('hips', 'hips'), bap_pose=('back', 'back'))
    f.put(CATS['a'], .95, -.1, 1.2, (0, 0, -.5 if u > .55 else 1.9))
    cuts = ((-2.1, -3.0, 2.4), (-2.1, 1.7, 2.3)) if u < .3 else ((2.1, -3.0, 2.5), (2.1, 1.8, 2.45)) if u < .58 else ((.95, -3.2, 2.1), (.95, 0, 1.8))
    a, b = cuts
    f.cam(a, (a[0], a[1]+.6, a[2]), b, b, 50, k=ease((u % .3)/.3))
@shot('kitchen')
def toc(f):
    u = f.u
    family(f, 'flat' if u < .55 else 'smug', bo='happy' if u < .75 else 'shock', me='flat' if u < .75 else 'worry', bo_say=u < .45, bo_pose=('down', 'wave') if u < .75 else ('wide', 'wide'), bap_say=u > .55, bap_pose=('down', 'point') if u > .55 else ('down', 'down'))
    f.cam((.4, -6.8, 3.0), (1.0, -5.4, 2.6), (.6, 1.4, 1.9), (1.0, 1.6, 2.1), 46)
@shot('kitchen')
def phat(f):
    u = f.u
    s = math.sin(f.t*9)
    f.act('bap', 3.9, 1.9, .45, yaw=math.pi-.7, mood='worry', arms=('hold', 'hold'), lean=.12+.04*s)
    for k in range(3): f.put(ROCK, -900, 0, 0)
    f.act('me', 1.9, 1.0, yaw=-.2, mood='angry', arms=('hips', 'point'))
    f.cam((.2, -5.6, 4.0), (1.4, -4.8, 3.4), (3.0, 1.8, 1.7), (3.1, 1.9, 1.8), 42)
@shot('kitchen')
def phat2(f):
    u = f.u
    f.act('me', -2.6, .9, yaw=math.pi+.2, mood='flat', arms=('cross', 'cross'))
    f.act('bo', 2.6, 1.0, yaw=math.pi-.2, mood='flat')
    f.act('bap', 0, -1.4, mood='worry', arms=('back', 'back'), legs=('knock', 'knock'), lean=.14, turn=.3*math.sin(f.t*2.2))
    f.put(CATS['a'], 1.3, -1.6, 0, (0, 0, -.3+ease((u-.45)/.2)*math.pi))
    f.cam((0, -7.6, 3.6), (0, -9.0, 4.6), (0, -.4, 1.2), (0, -.2, 1.0), 40)
@shot('kitchen')
def ngon(f):
    u = f.u
    family(f, 'happy' if u > .6 else 'flat', me='happy', bo='happy', me_pose=('down', 'hold'), bo_say=u > .55, bap_pose=('down', 'hold'))
    f.cam((2.6, -6.2, 3.6), (-.2, -6.8, 2.8), (0, 1.2, 1.7), (0, 1.3, 1.8), 42)

@shot('party')
def sinhnhat(f):
    u = f.u
    j = hop(f.t, 1.7, .25)
    f.act('na', -1.0, .3, j, yaw=.4, mood='happy', arms=('up', 'wave'), say=True)
    f.act('bap', 1.3, -.1, yaw=-.5, mood='happy', arms=('down', 'wave'))
    f.act('ban1', 3.0, 1.0, j, yaw=-.5, mood='happy', arms=('up', 'up')); f.act('ban2', -2.8, .4, yaw=.5, mood='happy')
    f.cam((-3.6, -8.4, 3.2), (-.6, -7.2, 2.4), (-.4, .6, 1.7), (0, .2, 1.7), 40)

def present(f, y=-.55, z=1.15):
    f.put(PAINT, -.15, y, z, (0, .06*math.sin(f.t*2), .25))
    PAINT.scale = (.52, .52, .52)

@shot('party')
def tranh(f):
    u = f.u
    k = ease((u-.4)/.3)
    f.act('na', -1.05, .1, yaw=.55, mood='worry' if u < .7 else 'happy', arms=('down', 'hold') if k else ('hips', 'hips'), tilt=.07)
    f.act('bap', 1.2, 0, yaw=-.55, mood='flat' if u < .6 else 'shock')
    f.put(PAINT, lerp(-1.6, -.25, k), lerp(.5, -.35, k), lerp(.7, 1.2, k), (0, 0, lerp(2.6, .3, k)))
    PAINT.scale = (.52, .52, .52)
    f.cam((-.4, -6.8, 2.4), (.3, -5.2, 1.9), (0, 0, 1.6), (0, -.1, 1.5), 46)
@shot('party')
def mui(f):
    u = f.u
    f.act('na', 1.25, .35, yaw=-.45, mood='happy', arms=('down', 'point'), tilt=.1)
    f.put(PAINT, -.45, -.3, 1.75, (0, .03*math.sin(f.t*2), .08)); PAINT.scale = (.95, .95, .95)
    f.cam((0, -7.2, 2.1), (-.3, -5.4, 2.0), (0, 0, 1.75), (-.15, 0, 1.8), 50, k=ease((u-.2)/.6))
@shot('party')
def hoi(f):
    u = f.u
    f.act('na', -.6, .1, yaw=.45, mood='worry', arms=('down', 'hold'), say=u > .35, tilt=.1, lean=.08)
    f.act('bap', 1.5, -.1, yaw=-.6, mood='shock')
    present(f)
    f.cam((.9, -4.4, 1.9), (.4, -3.5, 1.85), (-.5, 0, 1.6), (-.6, 0, 1.65), 52)
@shot('party')
def haiky(f):
    u = f.u
    z = .35+.18*math.sin(f.t*2.2)+.3*ease((u-.5)/.4)
    f.act('bap', .5, 0, z, yaw=-.2, mood='worry', arms=('cheer', 'shrug'), legs=('dangle', 'kick'), roll=.24*math.sin(f.t*1.7), lean=.15)
    f.act('na', -1.9, .5, yaw=.5, mood='worry', arms=('down', 'hold'))
    f.put(PAINT, -1.75, .05, 1.1, (0, 0, .35)); PAINT.scale = (.52, .52, .52)
    f.cam((2.2, -5.6, .5), (.8, -6.4, .9), (-.2, 0, 1.7), (-.2, 0, 2.1), 40)
@shot('party')
def nghi(f):
    u = f.u
    f.act('bap', 1.1, -.1, .3+.06*math.sin(f.t*2.4), yaw=-.55, mood='worry', turn=-.2+.3*math.sin(f.t*.9))
    f.act('na', -1.0, .1, yaw=.55, mood='worry', arms=('down', 'hold'))
    present(f)
    if u < .34: f.cam((-.15, -3.4, 1.3), (-.15, -2.9, 1.3), (-.15, -.5, 1.2), (-.15, -.5, 1.2), 50, k=ease(u/.34))
    elif u < .66: f.cam((-.6, -3.6, 2.0), (-.7, -3.2, 2.0), (-1.0, .1, 1.9), (-1.0, .1, 1.95), 55, k=ease((u-.34)/.32))
    else: f.cam((1.3, -3.2, 1.7), (.6, -2.7, 1.55), (-.8, .0, 1.3), (-.85, .0, 1.25), 52, k=ease((u-.66)/.34))
@shot('party')
def dep(f):
    u = f.u
    f.act('bap', 1.0, -.1, .25, yaw=-.55, mood='happy', arms=('down', 'wave') if u > .5 else ('down', 'down'), say=True, turn=-.1)
    f.act('na', -1.0, .1, yaw=.55, mood='worry' if u < .4 else 'happy', arms=('down', 'hold'))
    present(f)
    f.cam((-.2, -5.4, 2.0), (.3, -4.2, 1.9), (.1, 0, 1.7), (.4, 0, 1.8), 48)
@shot('party')
def yen(f):
    u = f.u
    f.act('bap', 1.0, -.1, .25*(1-ease(u*3)), yaw=-.3, mood='flat' if u < .5 else 'happy', turn=-.15)
    f.act('na', -1.0, .1, yaw=.5, mood='happy', arms=('down', 'hold'))
    present(f)
    f.cam((2.6, -6.0, .5), (2.1, -5.4, .5), (.7, -.1, 1.3), (.7, -.1, 1.4), 45)
@shot('party')
def yen2(f):
    u = f.u
    k = ease((u-.35)/.3)
    f.act('na', -.95, 0, hop(f.t, 2.0, .2)*k, yaw=.45, mood='happy', arms=('down', 'up') if k else ('down', 'hold'))
    f.act('bap', .95, -.05, yaw=-.45, mood='happy', arms=('up', 'down') if k else ('down', 'down'))
    f.put(PAINT, -2.0, .2, 1.1, (0, 0, .4)); PAINT.scale = (.52, .52, .52)
    f.cam((-1.8, -5.2, 1.8), (1.4, -5.6, 2.2), (0, 0, 1.6), (0, 0, 1.7), 46)

@shot('yard')
def nang(f):
    u = f.u
    z = lerp(2.6, 1.3, ease(u))
    f.act('bap', 0, 0, z+.08*math.sin(f.t*2), mood='happy', arms=('wide', 'wide'), legs=('step', 'stand'))
    f.act('me', -1.9, .5, yaw=.6, mood='happy', arms=('down', 'up'))
    f.act('na', 1.9, .2, yaw=-.6, mood='happy', arms=('wave', 'down'))
    f.cam((-2.6, -8.0, 1.2), (1.8, -7.6, 2.0), (0, 0, 2.3), (0, 0, 1.8), 38)
@shot('kitchen')
def nang2(f):
    u = f.u
    family(f, 'happy', me='flat' if u < .6 else 'happy', me_pose=('down', 'down') if u < .6 else ('wave', 'wave'), bap_say=u < .75, bap_pose=('hold', 'point'))
    f.cam((-1.6, -6.6, 3.0), (-1.2, -5.2, 2.6), (-.7, 1.4, 1.9), (-1.0, 1.5, 2.0), 46)
@shot('kitchen')
def nang3(f):
    u = f.u
    family(f, 'happy', bo='flat' if u < .5 else 'happy', me='happy', bo_pose=('down', 'down') if u < .5 else ('hips', 'wave'), bap_say=u < .7, bap_pose=('down', 'point'))
    f.cam((1.8, -6.4, 3.0), (1.4, -5.0, 2.6), (.8, 1.4, 1.9), (1.2, 1.6, 2.1), 46)
@shot('kitchen')
def nang4(f):
    u = f.u
    family(f, 'happy', me='happy', bo='happy', bap_pose=('wide', 'wide') if u > .55 else ('down', 'down'))
    f.put(CATS['a'], 1.0, -.1, 1.2, (0, 0, -.3))
    f.cam((0, -5.4, 2.8), (0, -9.2, 4.0), (0, 1.3, 1.9), (0, .6, 1.6), 42)
@shot('yard')
def dat(f):
    u = f.u
    k = ease((u-.15)/.6)
    f.act('bap', 0, 0, .9*(1-k), mood='flat' if u < .75 else 'happy', arms=('wide', 'wide') if u < .75 else ('up', 'up'), legs=('stand', 'stand'))
    f.act('me', -2.2, .8, yaw=.6, mood='happy'); f.act('na', 2.2, .6, yaw=-.6, mood='happy', arms=('down', 'up'))
    f.cam((1.0, -3.6, .25), (-1.6, -7.4, 1.8), (0, 0, .7), (0, .2, 1.4), 40, k=ease((u-.6)/.4))
@shot('bed')
def cuoi(f):
    u = f.u
    f.act('bap', 1.0, -.2, yaw=.35, mood='flat' if u < .5 else 'worry', arms=('down', 'down'))
    f.act('me', lerp(5.4, 3.4, ease(u*2)), 1.0, yaw=-.85, mood='happy', arms=('hips', 'point'), say=u > .4)
    f.put(BOOK, .0, -1.2, .06, (0, 0, .3))
    f.cam((-1.8, -6.6, 2.8), (-.6, -5.6, 2.4), (1.8, .4, 1.6), (1.6, .2, 1.6), 42)
@shot('bed')
def cuoi2(f):
    u = f.u
    look = ease(u/.2)*(1-ease((u-.55)/.15))
    f.act('bap', 1.6, .4, yaw=.25, mood='worry' if u < .7 else 'happy', arms=('down', 'down') if u < .7 else ('hold', 'hold'), lean=-.28*look+(.14 if u > .7 else 0), turn=0)
    f.act('me', 4.0, 1.6, yaw=-.8, mood='flat' if u < .75 else 'happy', arms=('hips', 'hips'))
    f.put(BOOK, 1.6 if u > .7 else .0, -.15 if u > .7 else -1.2, 1.3 if u > .7 else .06, (1.1, 0, 0) if u > .7 else (0, 0, .3))
    f.cam((1.6, -4.0, 1.0), (.2, -5.4, 2.2), (1.8, .4, 2.0), (2.2, .6, 1.5), 44, k=ease((u-.55)/.4))

# góc máy riêng cho một số cảnh: (nhân vật, lệch ngang, lệch sâu, lệch cao, tiêu cự, hạ điểm nhìn)
ANGLE = {'hoc2': ('bap', -.9, -3.3, -.1, 55, .25), 'mung': ('bap', 1.0, -4.2, -1.5, 34, .55), 'lop2': ('bap', -1.6, -4.0, -1.7, 30, .7),
         'thay': ('thay', 1.3, -3.1, .1, 55, .2), 'fan2': ('bap', -1.0, -3.0, -.9, 45, .25), 'gio3': ('co', -1.1, -3.6, .2, 52, .25),
         'da2': ('me', -2.2, -3.4, 1.0, 42, .55), 'canh': ('bap', .2, -3.2, 1.7, 42, .55), 'toc': ('bo', -1.2, -3.0, -.3, 55, .15),
         'phat2': ('bap', .3, -4.2, 3.6, 36, .6), 'hoi': ('na', 1.1, -2.9, .1, 58, .15), 'nghi': ('bap', -.8, -2.7, .1, 60, .1),
         'nang2': ('me', 1.1, -3.1, -.2, 55, .2), 'cuoi2': ('bap', .9, -3.4, 1.4, 45, .4), 'quat2': ('bap', 0, -4.6, -2.8, 28, .9),
         'me9': ('me', .2, -4.2, -.1, 58, .15)}
def angle(shot, f):
    if shot not in ANGLE: return
    who, dx, dy, dz, lens, down = ANGLE[shot]
    bpy.context.view_layer.update()
    h = P[who]['head'].matrix_world @ Vector((0, 0, .46))
    push = T.BIG*(1.06-.07*ease(f.u))            # đầu nhân vật to: góc cận lùi theo
    f.tgt = (h.x, h.y, h.z-down); f.eye = (h.x+dx*push, h.y+dy*push, h.z+dz*push); f.lens = lens

# ---------------------------------------------------------------- ánh sáng, máy quay
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3.4; sun.color = (1.0, .88, .7); sun.angle = .05
s = bpy.data.objects.new('s', sun); SC.collection.objects.link(s); s.rotation_euler = (math.radians(48), math.radians(-30), math.radians(16))
w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = C.lin('#fff0dc'); bg.inputs['Strength'].default_value = .65      # ánh hắt ấm
lp = w.node_tree.nodes.new('ShaderNodeLightPath'); mix = w.node_tree.nodes.new('ShaderNodeMixShader'); sky = w.node_tree.nodes.new('ShaderNodeBackground')
sky.inputs['Color'].default_value = C.lin('#8fd0ff')                                                                                      # trời xanh chỉ để nhìn
out = w.node_tree.nodes['World Output']
for a, b in ((lp.outputs['Is Camera Ray'], mix.inputs['Fac']), (bg.outputs['Background'], mix.inputs[1]), (sky.outputs['Background'], mix.inputs[2]), (mix.outputs['Shader'], out.inputs['Surface'])): w.node_tree.links.new(a, b)
rim = bpy.data.lights.new('r', 'SUN'); rim.energy = 1.0; rim.angle = .1; rim.use_shadow = False      # viền lạnh từ phía sau
ro_ = bpy.data.objects.new('r', rim); SC.collection.objects.link(ro_); ro_.rotation_euler = (math.radians(-55), math.radians(35), 0)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); SC.collection.objects.link(co); SC.camera = co
SC.render.engine = 'BLENDER_EEVEE_NEXT'; SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = 1920, 1080, PCT
SC.render.image_settings.file_format = 'JPEG'; SC.render.image_settings.quality = 93; SC.view_settings.view_transform = 'Standard'
ee = SC.eevee; ee.taa_render_samples = 32; ee.use_shadows = True
ee.use_raytracing = True; ee.ray_tracing_method = 'SCREEN'; ee.use_fast_gi = True; ee.fast_gi_method = 'AMBIENT_OCCLUSION_ONLY'; ee.fast_gi_distance = .9

LOOSE = [PAINT, ROCK, BAG, SLIPPER, BOOK, *CATS.values()]
def side_cut(who):
    h = P[who]['head']; c = h.matrix_world @ Vector((0, 0, .46))
    right = co.matrix_world.to_3x3() @ Vector((.56*h.matrix_world.to_scale().x, 0, 0))
    a, b, m = (world_to_camera_view(SC, co, v) for v in (c-right, c+right, c))
    if m.z <= 0 or not -.05 < m.y < 1.05: return False
    return (a.x < -.01 < b.x-.05) or (a.x+.05 < 1.01 < b.x)

def keep_sides(f):
    for step in range(7):
        bpy.context.view_layer.update()
        cut = [w for w in f.seen if side_cut(w)]
        if not cut: return
        if step == 6: break
        eye, tgt = co.location.copy(), Vector(f.tgt); eye = tgt+(eye-tgt)*1.055; eye.z = max(eye.z, .25)
        co.location = eye; cam.dof.focus_distance = (tgt-eye).length
    for w in cut:
        if w in EXTRA: tree_hide(P[w]['root'], True)

def keep_heads(f):
    """không cụt đầu: ai đứng trong bề ngang khung mà chỏm đầu lọt ra ngoài thì ngẩng máy, rồi lùi ra"""
    for step in range(14):
        bpy.context.view_layer.update()
        cut, low = False, False
        for who in f.seen:
            h = P[who]['head']; mid = world_to_camera_view(SC, co, h.matrix_world @ Vector((0, 0, .46)))
            top = world_to_camera_view(SC, co, h.matrix_world @ Vector((0, 0, 1.36)))
            if mid.z > 0 and .06 < mid.x < .94 and .2 < mid.y < 1.15 and max(top.y, mid.y) > .94:
                cut = True
                if mid.y-(top.y-mid.y)*.6 < .14: low = True          # cằm đã sát đáy: chỉ lùi, không ngẩng
        if not cut: return
        eye, tgt = co.location.copy(), Vector(f.tgt)
        if not low: tgt.z += .07
        eye = tgt+(eye-tgt)*1.05; eye.z = max(eye.z, .25); f.tgt = tuple(tgt)
        co.location = eye; co.rotation_euler = (tgt-eye).to_track_quat('-Z', 'Y').to_euler()
        cam.dof.focus_distance = (tgt-eye).length

# mỗi nơi một giờ trong ngày: (màu nắng, độ nắng, góc cao, ánh hắt, độ hắt, màu trời)
MOOD = {'yard': ('#ffdfa8', 4.4, 46, '#fff0dc', .6, '#6fbcff'), 'bed': ('#ffe0c0', 3.0, 40, '#d8c8f0', .65, '#24306a'),
        'bath': ('#fff0cc', 3.6, 50, '#fff4e6', .55, '#8fd0ff'), 'class': ('#ffe2ae', 4.0, 44, '#fff0dc', .55, '#8fd0ff'),
        'gym': ('#ffe9c4', 3.8, 52, '#f4ecff', .6, '#8fd0ff'), 'street': ('#ffb468', 4.6, 28, '#ffe4d0', .6, '#ffb37a'),
        'kitchen': ('#ffbe72', 3.8, 40, '#ffe6d0', .55, '#3a3f7a'), 'party': ('#ffd2c0', 3.6, 46, '#f4e4ff', .6, '#ffb37a')}
def light(place):
    col, e, el, fill, fe, skyc = MOOD[place]
    sun.color = C.lin(col)[:3]; sun.energy = e; s.rotation_euler = (math.radians(90-el), math.radians(-32), math.radians(16))
    bg.inputs['Color'].default_value = C.lin(fill); bg.inputs['Strength'].default_value = fe; sky.inputs['Color'].default_value = C.lin(skyc)
    rim.color = C.lin('#9fd0ff' if place != 'bed' else '#57e0ff')[:3]

exec(compile((HERE/'canh_moi.py').read_text('utf-8'), str(HERE/'canh_moi.py'), 'exec'))
FPS = TL['fps']
ROPE.hide_render = True
frames = range(TL['frames']) if len(ARGS) <= 3 else [int(v) for v in ARGS[3].split(',')]
for n in frames:
    path = OUT/f'{n:05d}.jpg'
    if path.exists(): continue
    t = n/FPS
    line = next((l for l in reversed(TL['lines']) if l['from'] <= t), TL['lines'][0])
    place, fn = SHOTS[line['shot']]
    f = Frame(place, clamp((t-line['from'])/(line['to']-line['from'])), t, TL['loud'][n])
    for o in LOOSE: o.location = (-900, 0, 0); o.scale = (1, 1, 1)
    ROPE.hide_render = True
    for p in P.values(): tree_hide(p['root'], False)            # hiện hết trước, rồi cảnh đặt nét mặt (mí ẩn/hiện)
    fn(f)
    angle(line['shot'], f)
    for who, p in P.items():
        if who not in f.seen: tree_hide(p['root'], True)
    if FAN: FAN.rotation_euler.z = t*9
    co.location = f.eye; co.rotation_euler = (Vector(f.tgt)-Vector(f.eye)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = f.lens
    cam.dof.use_dof = True; cam.dof.focus_distance = (Vector(f.tgt)-Vector(f.eye)).length; cam.dof.aperture_fstop = .9
    keep_sides(f)
    keep_heads(f)
    light(place)
    SC.render.filepath = str(path); bpy.ops.render.render(write_still=True)
print('XONG')
