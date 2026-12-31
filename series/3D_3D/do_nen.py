"""Đồ dựng nền 3D kiểu hoạt hình bóng bẩy (chạy trong Blender): vật liệu, hộp bo tròn, khối tiện, ống cong, lá, trời, nắng và vòng dựng từng góc máy.

Nền chỉ dựng MỘT ẢNH cho mỗi góc máy nên được phép nhiều mẫu; lớp đồ che chân nhân vật (bàn) xuất riêng nền trong suốt."""
import os, sys, json, math, time, random, pathlib
import bpy, bmesh
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
rnd = random.Random(7)


def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in c)+(1.0,)


MATS = {}


def mat(col, rough=.55, metal=0.0, emit=0.0, noise=0.0, scale=2.0, stretch=(1, 1, 1), coat=0.0):
    """noise > 0: loang màu nhẹ; stretch kéo dài vân (gỗ)"""
    key = (col, rough, metal, emit, noise, scale, stretch, coat)
    if key not in MATS:
        m = bpy.data.materials.new(col); m.use_nodes = True; nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        b.inputs['Coat Weight'].default_value = coat
        if emit:
            b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = emit
        if noise:
            geo = nt.nodes.new('ShaderNodeNewGeometry')
            mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
            nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 3
            nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
            ramp = nt.nodes.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
            base = lin(col)
            e[0].position = .35; e[0].color = tuple(v*(1-noise) for v in base[:3])+(1,)
            e[1].position = .65; e[1].color = tuple(min(1, v*(1+noise*.6)) for v in base[:3])+(1,)
            nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
        MATS[key] = m
    return MATS[key]


def obj(name, me, m, smooth=True):
    me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(40))
    o = bpy.data.objects.new(name, me); SC.collection.objects.link(o); return o


def mesh(verts, faces, col, smooth=False, **kw):
    me = bpy.data.meshes.new('m'); me.from_pydata(verts, [], faces); me.update()
    return obj('m', me, mat(col, **kw), smooth)


def box(x0, x1, y0, y1, z0, z1, col, r=.025, **kw):
    """hộp bo tròn cạnh"""
    size = (x1-x0, y1-y0, z1-z0)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    r = min(r, min(size)*.48)
    if r > .001: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=3, affect='EDGES', profile=.5)
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    o = obj('b', me, mat(col, **kw)); o.location = ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2); return o


def lathe(x, y, z, prof, col, n=40, **kw):
    """khối tròn xoay: prof = [(bán kính, cao)] từ đáy lên — bát, nồi, lọ, chân bàn, chụp đèn"""
    v = [(r*math.cos(i/n*math.tau), r*math.sin(i/n*math.tau), h) for r, h in prof for i in range(n)]
    f = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(prof)-1) for i in range(n)]
    o = mesh(v, f, col, smooth=True, **kw); o.location = (x, y, z); return o


def ball(x, y, z, sx, sy, sz, col, **kw):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.5)
    me = bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free()
    o = obj('s', me, mat(col, **kw)); o.location = (x, y, z); o.scale = (sx, sy, sz); return o


def tube(pts, r, col, smooth=True, **kw):
    """ống cong đi qua các điểm"""
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 5; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER' if smooth else 'POLY')
    if smooth:
        sp.bezier_points.add(len(pts)-1)
        for p, co in zip(sp.bezier_points, pts):
            p.co = co; p.handle_left_type = p.handle_right_type = 'AUTO'
    else:
        sp.points.add(len(pts)-1)
        for p, co in zip(sp.points, pts): p.co = (*co, 1)
    cu.materials.append(mat(col, **kw))
    o = bpy.data.objects.new('t', cu); SC.collection.objects.link(o); return o


def leaf(base, direction, length, width, col, droop=.3, **kw):
    """lá nhọn, gập dọc gân, đầu rũ"""
    d = Vector(direction).normalized(); side = d.cross((0, 0, 1))
    if side.length < .01: side = Vector((1, 0, 0))
    side.normalize(); up = side.cross(d).normalized()
    v, n = [], 8
    for i in range(n+1):
        t = i/n; c = Vector(base)+d*length*t+Vector((0, 0, -droop*length*t*t)); w = width*math.sin(math.pi*(t*.92+.04))**.8
        v += [c-side*w/2+up*w*.18, c, c+side*w/2+up*w*.18]
    f = [(i*3+k, i*3+k+1, i*3+k+4, i*3+k+3) for i in range(n) for k in (0, 1)]
    return mesh(v, f, col, smooth=True, **kw)


def sky(sun_energy=4.6, sun_rot=(46, -34, 0), strength=.95):
    wd = bpy.data.worlds.new('w'); SC.world = wd; wd.use_nodes = True; nt = wd.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
    e[0].position = 0; e[0].color = lin('#cfeeff'); e[1].position = .05; e[1].color = lin('#43aaff')
    ramp.color_ramp.elements.new(.45).color = lin('#0a48c8')
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.2, 2.2, 6.0); nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = .62
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .51; cr.color_ramp.elements[1].position = .6
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    mix = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(cr.outputs['Color'], mix.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], mix.inputs['Color1']); mix.inputs['Color2'].default_value = (1, 1, 1, 1)
    bg = nt.nodes.new('ShaderNodeBackground'); nt.links.new(mix.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength
    ow = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs['Background'], ow.inputs['Surface'])
    light('SUN', (0, 0, 10), sun_energy, '#fff0d6', rot=sun_rot, size=math.radians(1.2))


def light(kind, loc, power, col, rot=(0, 0, 0), size=None):
    l = bpy.data.lights.new('l', kind); l.energy = power; l.color = lin(col)[:3]
    if size is not None:
        if kind == 'SUN': l.angle = size
        elif kind == 'AREA': l.size = size
        else: l.shadow_soft_size = size
    if hasattr(l, 'use_shadow_jitter'): l.use_shadow_jitter = True
    o = bpy.data.objects.new('l', l); SC.collection.objects.link(o); o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot); return o


def haze(near, far, col='#a9d4ff', top=.55):
    """sương xa: càng xa máy càng nhạt và ngả xanh (trộn vào mọi vật liệu, trừ trời)"""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt = m.node_tree; out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if not out or not out.inputs['Surface'].is_linked: continue
        src = out.inputs['Surface'].links[0].from_socket
        cd = nt.nodes.new('ShaderNodeCameraData'); mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = near; mr.inputs['From Max'].default_value = far; mr.inputs['To Max'].default_value = top
        nt.links.new(cd.outputs['View Z Depth'], mr.inputs['Value'])
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = lin(col)
        mix = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(mr.outputs['Result'], mix.inputs['Fac']); nt.links.new(src, mix.inputs[1]); nt.links.new(em.outputs['Emission'], mix.inputs[2])
        nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])


def run(front, samples=96):
    """đối số sau "--": <thư mục ra> <goc.json: {tên: [mắt, điểm nhìn, tiêu cự, khẩu]}> [tên1,tên2]
    front = tập vật thể của lớp che phía trước. Ra: <tên>.png và <tên>_ban.png"""
    args = sys.argv[sys.argv.index('--')+1:]
    out = pathlib.Path(args[0]); out.mkdir(parents=True, exist_ok=True)
    shots = json.loads(pathlib.Path(args[1]).read_text())
    if len(args) > 2: shots = {k: shots[k] for k in args[2].split(',')}
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); SC.collection.objects.link(co); SC.camera = co
    SC.render.engine = 'BLENDER_EEVEE_NEXT'; to = float(os.environ.get('NEN_TO', 1))                       # nền to hơn khung hình để máy quay phóng vào vẫn nét
    SC.render.resolution_x, SC.render.resolution_y = int(1920*to)//2*2, int(1080*to)//2*2
    SC.view_settings.view_transform = 'Standard'; SC.view_settings.exposure = -.22
    ee = SC.eevee; ee.taa_render_samples = samples; ee.use_shadows = True; ee.use_raytracing = True
    ee.ray_tracing_options.resolution_scale = '1'
    ee.use_fast_gi = True; ee.fast_gi_method = 'GLOBAL_ILLUMINATION'; ee.fast_gi_distance = 2.5
    ee.shadow_ray_count = 3; ee.shadow_step_count = 8
    SC.render.image_settings.file_format = 'PNG'
    meshes = [o for o in SC.objects if o.type in ('MESH', 'CURVE', 'FONT')]
    for name, (eye, tgt, lens, f) in shots.items():
        eye, tgt = Vector(eye), Vector(tgt); co.location = eye; co.rotation_euler = (tgt-eye).to_track_quat('-Z', 'Y').to_euler(); cam.lens = lens
        cam.dof.use_dof = True; cam.dof.focus_distance = (tgt-eye).length; cam.dof.aperture_fstop = f
        t0 = time.time()
        for o in meshes: o.is_holdout = False
        SC.render.film_transparent = False; SC.render.image_settings.color_mode = 'RGB'
        SC.render.filepath = str(out/(name+'.png')); bpy.ops.render.render(write_still=True)
        for o in meshes: o.is_holdout = o not in front
        SC.render.film_transparent = True; SC.render.image_settings.color_mode = 'RGBA'
        SC.render.filepath = str(out/(name+'_ban.png')); bpy.ops.render.render(write_still=True)
        print('GIAY', name, round(time.time()-t0, 1))
    print('XONG')
