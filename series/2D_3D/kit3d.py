"""Đồ dựng 3D dùng chung cho các tập của series (chạy trong Blender): vật liệu, khối cơ bản, trời, nắng, vòng dựng khung."""
import sys, math, random, pathlib
import bpy, bmesh
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
rnd = random.Random(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene

def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in c)+(1.0,)

MATS = {}
def mat(col, rough=.8, metal=0.0, emit=0.0, noise=.12, scale=1.2):
    """màu phẳng, loang rất nhẹ: khối sạch, không thành vân nhiễu"""
    key = (col, rough, metal, emit, noise, scale)
    if key not in MATS:
        m = bpy.data.materials.new(col); m.use_nodes = True; nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        if emit: b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = emit
        elif noise:
            geo = nt.nodes.new('ShaderNodeNewGeometry')
            nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 2
            nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7
            mr.inputs['To Min'].default_value = 1-noise; mr.inputs['To Max'].default_value = 1+noise*.6
            nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
            mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'; mul.inputs[0].default_value = lin(col)[:3]
            nt.links.new(mr.outputs['Result'], mul.inputs['Scale']); nt.links.new(mul.outputs['Vector'], b.inputs['Base Color'])
        MATS[key] = m
    return MATS[key]

def mesh(name, verts, faces, m, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); SC.collection.objects.link(o); return o

_c = {}
def prim(kind, loc, size, col, rot=(0, 0, 0), bevel=0.0, **kw):
    """khối cơ bản; bevel > 0 bo cạnh (theo mét)"""
    o = None
    bm = bmesh.new()
    if kind == 'box':
        bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', profile=.5)
        scale = (1, 1, 1)
    elif kind == 'cyl':
        bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=.5, radius2=.5, depth=1); scale = size
    elif kind == 'cone':
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=.5, radius2=0, depth=1); scale = size
    else:
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.5); scale = size
    me = bpy.data.meshes.new(kind); bm.to_mesh(me); bm.free(); me.materials.append(mat(col, **kw))
    if kind == 'ball':
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(kind, me); SC.collection.objects.link(o)
    o.location = loc; o.scale = scale; o.rotation_euler = rot; return o

def box(x0, x1, y0, y1, z0, z1, col, **kw):
    return prim('box', ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0), col, **kw)

def beam(a, b, r, col, **kw):
    a, b = Vector(a), Vector(b); d = b-a
    o = prim('cyl', (a+b)/2, (r*2, r*2, d.length), col, **kw)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); return o

def ring(cx, cy, z, r0, r1, col, n=56, **kw):
    """vành phẳng"""
    v = [(cx+r*math.cos(i/n*6.28318), cy+r*math.sin(i/n*6.28318), z) for r in (r0, r1) for i in range(n)]
    return mesh('vanh', v, [(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], mat(col, **kw))

# ---------------------------------------------------------------- trời, mây, nắng
wd = bpy.data.worlds.new('w'); SC.world = wd; wd.use_nodes = True; nt = wd.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
ramp = nt.nodes.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
e[0].position = .0; e[0].color = lin('#ffe2b5'); e[1].position = .16; e[1].color = lin('#5bb6ff')
ramp.color_ramp.elements.new(.7).color = lin('#1552cf')
nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 4.0); nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 7
nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .53; cr.color_ramp.elements[1].position = .65
nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
mix = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(cr.outputs['Color'], mix.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], mix.inputs['Color1']); mix.inputs['Color2'].default_value = (1, 1, 1, 1)
bg = nt.nodes.new('ShaderNodeBackground'); nt.links.new(mix.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = .6
ow = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs['Background'], ow.inputs['Surface'])
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.2; sun.color = (1.0, .76, .48); sun.angle = math.radians(1.2)
so = bpy.data.objects.new('sun', sun); SC.collection.objects.link(so); so.rotation_euler = (math.radians(58), math.radians(-44), math.radians(8))


def run(P, update):
    """đối số sau "--": <thư mục ra> [tỉ lệ %] [k1,k2,...]"""
    ARGS = sys.argv[sys.argv.index('--')+1:]
    OUT = pathlib.Path(ARGS[0]); OUT.mkdir(parents=True, exist_ok=True)
    PCT = int(ARGS[1]) if len(ARGS) > 1 else 100
    cam = bpy.data.cameras.new('c'); cam.sensor_fit = 'VERTICAL'; cam.clip_end = 2000
    co = bpy.data.objects.new('c', cam); SC.collection.objects.link(co); SC.camera = co
    SC.render.engine = 'BLENDER_EEVEE_NEXT'
    SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = P.W, P.H, PCT
    SC.render.image_settings.file_format = 'JPEG'; SC.render.image_settings.quality = 93
    SC.view_settings.view_transform = 'Standard'
    ee = SC.eevee; ee.taa_render_samples = 16; ee.use_shadows = True
    if hasattr(ee, 'use_raytracing'): ee.use_raytracing = True

    n = int(P.TOTAL*P.FPS)
    frames = range(n) if len(ARGS) <= 2 else [int(v) for v in ARGS[2].split(',')]
    for f in frames:
        path = OUT/f'{f:05d}.jpg'
        if path.exists(): continue
        t = f/P.FPS
        update(t)
        eye, tgt, fov = P.camera(t)
        co.location = eye; co.rotation_euler = (Vector(tgt)-Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
        cam.angle = math.radians(fov)
        cam.dof.use_dof = True; cam.dof.focus_distance = P.focus(t, eye, tgt); cam.dof.aperture_fstop = .24   # cảnh tí hon: xa thì nhoè
        SC.render.filepath = str(path); bpy.ops.render.render(write_still=True)
    print('XONG')
