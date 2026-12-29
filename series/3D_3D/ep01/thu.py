"""Khung thử tập 1: sân trường, nhân vật 3D của series. blender -b -P thu.py -- <thư mục ra>"""
import sys, math, random, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import bpy, bmesh
from mathutils import Vector
import chars3d as C

OUT = pathlib.Path(sys.argv[sys.argv.index('--')+1]); OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
rnd = random.Random(3)

def box(col, size, loc, line=.02, rot=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(size)*.08, segments=2, affect='EDGES')
    o = C._new('hop', bm, col, None, loc, line=line); o.rotation_euler.z = rot; return o

# sân trường: nền, vạch, toà nhà, hàng rào, cây, cột đèn
box('#d9a066', (60, 60, .2), (0, 0, -.1), line=0)
box('#c8553d', (60, 5.0, .02), (0, .4, .01), line=0)
for y in (-1.6, 0.4, 2.4): box('#fdf6e8', (60, .09, .02), (0, y, .03), line=0)
box('#f2c879', (22, 3, 6.4), (-3, 17, 3.2), line=.08); box('#c8553d', (23, 3.6, .7), (-3, 17, 6.75), line=.08)
for i in range(9):
    for z in (1.6, 3.6, 5.3):
        box('#5fa8d8', (1.3, .1, 1.0), (-12.4+i*2.35, 15.45, z), line=.05)
for i in range(40): box('#fdf6e8', (.1, .1, .9), (-16+i*.8, 9.5, .45), line=.02)
box('#fdf6e8', (32, .08, .12), (0, 9.5, .72), line=.015)
for x, y in ((-10, 11), (-6.5, 12.5), (8, 11.5), (11.5, 9.8), (13, 14)):
    box('#8a5a30', (.45, .45, 2.4), (x, y, 1.2), line=.04)
    for _ in range(5): C.ball(rnd.choice(['#4f9a3a', '#66ad3e', '#3d8a3a']), (2.2, 2.2, 1.9), None, (x+rnd.uniform(-.9, .9), y+rnd.uniform(-.6, .6), rnd.uniform(2.6, 3.9)), line=.05)
box('#3c3a48', (.16, .16, 4.6), (4.6, 3.6, 2.3)); C.ball('#ffe27a', (.6, .6, .6), None, (4.6, 3.6, 4.8), emit=1.2)

sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3.6; sun.color = (1.0, .9, .74); sun.angle = .05
s = bpy.data.objects.new('s', sun); SC.collection.objects.link(s); s.rotation_euler = (math.radians(50), math.radians(-28), math.radians(18))
w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = C.lin('#8fd0ff'); bg.inputs['Strength'].default_value = .7
lp = w.node_tree.nodes.new('ShaderNodeLightPath'); mix = w.node_tree.nodes.new('ShaderNodeMixShader'); sky = w.node_tree.nodes.new('ShaderNodeBackground')
sky.inputs['Color'].default_value = C.lin('#8fd0ff'); bg.inputs['Color'].default_value = C.lin('#fff0dc')     # trời xanh chỉ để nhìn, ánh hắt thì ấm
out = w.node_tree.nodes['World Output']
for a, b in ((lp.outputs['Is Camera Ray'], mix.inputs['Fac']), (bg.outputs['Background'], mix.inputs[1]), (sky.outputs['Background'], mix.inputs[2]), (mix.outputs['Shader'], out.inputs['Surface'])): w.node_tree.links.new(a, b)

cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); SC.collection.objects.link(co); SC.camera = co
SC.render.engine = 'BLENDER_EEVEE_NEXT'; SC.render.resolution_x, SC.render.resolution_y = 1920, 1080
SC.render.image_settings.file_format = 'JPEG'; SC.render.image_settings.quality = 92; SC.view_settings.view_transform = 'Standard'
ee = SC.eevee; ee.taa_render_samples = 16; ee.use_shadows = True
if hasattr(ee, 'use_raytracing'): ee.use_raytracing = True

bap, me, na, thay = C.person('bap'), C.person('me', 1.14), C.person('na', .95), C.person('thay', 1.18)

def shot(name, eye, tgt, lens, focus=None):
    co.location = eye; co.rotation_euler = (Vector(tgt)-Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = lens
    cam.dof.use_dof = focus is not None
    if focus is not None: cam.dof.focus_distance = focus; cam.dof.aperture_fstop = 1.4
    SC.render.filepath = str(OUT/f'{name}.jpg'); bpy.ops.render.render(write_still=True)

def place(p, x, y, z=0.0, yaw=0.0): p['root'].location = (x, y, z); p['root'].rotation_euler = (0, 0, yaw)

# 1: treo trên cột đèn, mẹ kéo dép (mở đầu)
place(bap, 3.75, 3.3, 3.5); bap['root'].rotation_euler = (math.radians(152), 0, 0); C.pose(bap, arms=('hold', 'point'), legs=('splay', 'step')); C.face(bap, 'shock')
place(me, 2.6, 2.7, 0, -.35); C.pose(me, arms=('down', 'up'), legs=('step', 'back'), lean=.16); C.face(me, 'angry')
place(na, 6.3, 2.2, 0, .5); C.pose(na, 'shock'); C.face(na, 'shock')
place(thay, -30, 0)
place(me, 1.7, 2.2, 0, -.35)
shot('k1', (.6, -7.0, 1.3), (3.6, 3.0, 2.4), 40, focus=10.3)
# 2: cận mặt trên cân
place(bap, 0, 0, .22); C.pose(bap, 'jump'); C.face(bap, 'happy'); box('#e8e6ee', (1.3, 1.0, .2), (0, -.02, .1)); box('#3c3a48', (.5, .06, .12), (0, -.52, .12))
place(me, -30, 0); place(na, -30, 0)
shot('k2', (.8, -6.4, 2.2), (0, 0, 1.5), 50, focus=6.4)
# 3: thầy hỏi, bạn chống nạnh trả lời
place(thay, -1.15, 0, 0, .55); C.pose(thay, 'point', turn=.15); C.face(thay, 'worry')
place(bap, 1.05, -.1, 0, -.6); C.pose(bap, 'proud', tilt=-.08); C.face(bap, 'smug')
shot('k3', (0, -7.6, 2.1), (0, 0, 1.55), 52, focus=7.6)
# 4: nhảy qua cả sân
place(thay, -3.2, 1.0, 0, .9); C.pose(thay, 'shock'); C.face(thay, 'shock')
place(na, 3.4, 1.2, 0, -.9); C.pose(na, 'jump'); C.face(na, 'happy')
place(bap, 0, .5, 2.4, .1); C.pose(bap, arms=('wide', 'wide'), legs=('step', 'back'), lean=.25); C.face(bap, 'happy')
shot('k4', (-1.0, -9.5, .6), (0, .5, 2.6), 36)
print('XONG')
