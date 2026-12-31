"""Bep mau dam, nang gat, cua so lon thay troi (hoc Ricks Clips). Goc: bo khoi cua series 2D (kit3d), sang va thoang, 16 mau. Ra: nen.jpg va ban.png (chi ban va do tren ban)."""
import sys, math, pathlib
sys.path.insert(0, 'd:/Projects/VIDEOS_2D_3D/series/2D_3D')
import kit3d as K, bpy
from mathutils import Vector
OUT = pathlib.Path(sys.argv[sys.argv.index('--')+1]); OUT.mkdir(parents=True, exist_ok=True)
SC, box, prim, beam = K.SC, K.box, K.prim, K.beam
P = dict(noise=.05)
def b(*a, **kw): kw.setdefault('bevel', .025); kw.setdefault('noise', .05); return box(*a, **kw)
def tru(x, y, z, r, h, c, **kw): kw.setdefault('noise', 0); return prim('cyl', (x, y, z), (r*2, r*2, h), c, **kw)
def cau(x, y, z, sx, sy, sz, c, **kw): kw.setdefault('noise', 0); return prim('ball', (x, y, z), (sx, sy, sz), c, **kw)

# san gach o
for i in range(-10, 11):
    for j in range(-12, 8):
        b(i*.8, i*.8+.79, j*.8, j*.8+.79, -.1, 0, '#ffdc8a' if (i+j) % 2 else '#f0a53c', bevel=.006)
# tuong sau kem, op chan tuong; tuong trai co cua lon
Y = 3.8
for x0, x1, z0, z1 in ((-4.7, -3.3, 0, 7), (.35, 7.0, 0, 7), (-3.3, .35, 0, 1.55), (-3.3, .35, 4.75, 7)): b(x0, x1, Y, Y+.3, z0, z1, '#ffd25a', bevel=0)
for z in (1.55, 4.75): b(-3.42, .47, Y-.16, Y+.1, z-.08, z+.08, '#ffffff')
for x in (-3.3, -1.47, .35): b(x-.07, x+.07, Y-.12, Y+.1, 1.55, 4.75, '#ffffff')
def nha(x, y, w, h, c, m):
    b(x, x+w, y, y+2, -1, h, c, emit=.45); prim('cone', (x+w/2, y+1, h+.55), (w*1.5, 2.6, 1.3), m, emit=.35, noise=0)
    for k in (0, 1): b(x+.25+k*(w-1.0), x+.75+k*(w-1.0), y-.04, y, h-1.0, h-.35, '#2f6fc0', emit=.5); b(x+.2+k*(w-1.0), x+.8+k*(w-1.0), y-.03, y, h-1.07, h-.28, '#ffffff', emit=.5)
nha(-7.6, 14, 3.0, 2.1, '#ffffff', '#e8332a'); nha(-3.0, 17, 3.4, 2.7, '#7fd8f0', '#27426e'); nha(1.8, 15, 3.0, 2.0, '#ffe27a', '#c2482f')
b(-40, 40, 4.4, 60, -1.3, -.9, '#57c22c', emit=.3)
for k in range(16):
    x = -11+k*1.05+K.rnd.uniform(-.3, .3); y = K.rnd.uniform(8, 11); h = K.rnd.uniform(.6, 1.5)
    tru(x, y, h/2-.6, .09, h+.4, '#7a4a22', emit=.2); cau(x, y, h+.35, 1.2, 1.2, 1.35, ('#2f9e2a', '#53c22e', '#1e8236')[k % 3], emit=.3)
b(-4.7, -2.2, Y-.06, Y, 0, 1.3, '#19a7a0'); b(-4.7, -2.2, Y-.1, Y, 1.3, 1.42, '#fbf6ea')
for y0, y1, z0, z1 in ((-9, -.4, 0, 7), (3.0, 3.8, 0, 7), (-.4, 3.0, 0, .9), (-.4, 3.0, 5.2, 7)):
    b(-5.0, -4.7, y0, y1, z0, z1, '#ff9d4d', bevel=0)
for z in (.9, 3.6, 5.2): b(-4.85, -4.55, -.5, 3.1, z-.06, z+.06, '#fbf6ea')
for y in (-.4, .73, 1.86, 3.0): b(-4.85, -4.6, y-.06, y+.06, .9, 5.2, '#fbf6ea')
# ngoai cua: pho mai do, cay
for y, h, c in ((-2.5, 2.6, '#f4c98a'), (1.2, 3.4, '#e99a7c'), (4.8, 2.9, '#f2e0b4'), (8.4, 3.8, '#c9d8c0')):
    b(-13, -11, y, y+3.2, 0, h, c); b(-13.3, -10.7, y-.2, y+3.4, h, h+.45, '#b9533c', bevel=.15)
    for k in (0, 1): b(-11.02, -10.96, y+.5+k*1.6, y+1.3+k*1.6, h*.45, h*.45+.8, '#5f8fb0')
for k in range(9): cau(-8.6+K.rnd.uniform(-.4, .4), -1.5+k*.8, .8+K.rnd.uniform(0, .5), 1.2, 1.2, 1.5, ('#6f9f48', '#86b556', '#578a3c')[k % 3])
# tu bep duoi, mat da, gach op, voi
for i in range(20):
    for j in range(8): b(.58+i*.27, .58+i*.27+.255, Y-.05, Y, 1.45+j*.2, 1.45+j*.2+.185, '#ffffff' if (i*7+j*3) % 11 else '#38c3ee', bevel=.008, rough=.25)
for k in range(5):
    a = -.55+k*1.3
    b(a, a+1.27, 2.85, 3.75, .1, 1.3, '#0f8f9c'); b(a+.1, a+1.17, 2.8, 2.86, .22, .92, '#17aab6'); b(a+.1, a+1.17, 2.8, 2.86, 1.0, 1.2, '#17aab6')
    beam((a+.45, 2.75, 1.1), (a+.82, 2.75, 1.1), .03, '#d9a94e', rough=.3, metal=.8)
b(-.62, 6.0, 2.75, 3.8, 1.3, 1.42, '#f7f2e8', rough=.25)
beam((.6, 3.55, 1.42), (.6, 3.55, 1.95), .035, '#c9ccd2', rough=.2, metal=.9); beam((.6, 3.55, 1.95), (.6, 3.2, 1.92), .03, '#c9ccd2', rough=.2, metal=.9)
tru(2.0, 3.2, 1.62, .3, .4, '#f0261c', rough=.3); tru(2.0, 3.2, 1.86, .32, .07, '#f0261c', rough=.3); cau(2.0, 3.2, 1.93, .11, .11, .09, '#2c2830')
tru(3.0, 3.25, 1.6, .2, .36, '#e8b64a', rough=.3)
for k in range(3): tru(3.7+k*.36, 3.4, 1.63, .13, .4, ('#fbf6ea', '#c9775a', '#8fb07a')[k], rough=.3); tru(3.7+k*.36, 3.4, 1.86, .14, .07, '#8a5a30')
# ke go va chen dia
for z in (3.45, 4.45):
    b(.75, 5.15, 3.35, 3.8, z, z+.09, '#b9824c')
    for k in range(8):
        x = 1.05+k*.52
        if (k+int(z)) % 3 == 0: tru(x, 3.55, z+.31, .13, .44, '#fbf6ea', rough=.2); cau(x, 3.55, z+.72, .42, .3, .42, '#6fa052')
        else: tru(x, 3.55, z+.2, .2, .22, ('#fbf6ea', '#4f8a96', '#e8b64a')[k % 3], rough=.2)
# cay trong nha
def cay(x, y, s):
    tru(x, y, .32*s, .3*s, .64*s, '#c9714a'); tru(x, y, .66*s, .34*s, .1*s, '#d98258')
    for k in range(38):
        g = k*2.4; r = K.rnd.uniform(.05, .5)*s; h = K.rnd.uniform(.8, 2.1)*s
        o = cau(x+math.cos(g)*r, y+math.sin(g)*r*.8, h, .42*s, .2*s, .08*s, ('#2fa32c', '#58c430', '#1d8a35')[k % 3]); o.rotation_euler = (K.rnd.uniform(-.6, .6), K.rnd.uniform(-.6, .6), g)
cay(-4.0, 2.7, 1.3); cay(5.9, 2.2, 1.15)
# tham, den tha
tru(0, .1, .02, 2.7, .02, '#e8332a'); tru(0, .1, .032, 2.35, .02, '#fff0c4')
beam((-.1, .7, 8), (-.1, .7, 4.9), .015, '#2c2830'); prim('cone', (-.1, .7, 4.7), (1.3, 1.3, .55), '#e2a63c', noise=0); cau(-.1, .7, 4.45, .3, .3, .22, '#ffe9b8', emit=4.0)
# ghe
for x in (-1.2, 1.2):
    b(x-.45, x+.45, 1.35, 2.2, .78, .9, '#b9824c'); b(x-.45, x+.45, 2.08, 2.2, .9, 2.0, '#b9824c')
    for sx in (-.38, .38):
        for sy in (1.45, 2.1): beam((x+sx, sy, 0), (x+sx, sy, .8), .05, '#8a5a30')

# ---- ban va do tren ban: lop rieng de che chan nhan vat
truoc = set(bpy.data.objects)
b(-1.75, 1.75, -.68, .98, 1.04, 1.16, '#c9701f', bevel=.05, rough=.4)
for sx in (-1.55, 1.55):
    for sy in (-.5, .8): beam((sx, sy, 0), (sx, sy, 1.06), .085, '#9a6535')
for i in range(8):
    for j in range(10):
        b(-.6+i*.15, -.6+i*.15+.15, -.69+j*.168, -.69+j*.168+.168, 1.16, 1.175, '#e8141c' if i % 2 and j % 2 else ('#ff6b60' if (i+j) % 2 else '#ffffff'), bevel=0, noise=0)
    b(-.6+i*.15, -.6+i*.15+.15, -.71, -.69, .9, 1.175, '#ee9a86' if i % 2 else '#fbf1de', bevel=0, noise=0)
def bat(x, y, c):
    tru(x, y, 1.19, .34, .035, '#fbf8f0', rough=.15); prim('cyl', (x, y, 1.3), (.42, .42, .18), c, rough=.2, noise=0); cau(x, y, 1.39, .39, .39, .2, '#fffdf4')
bat(-1.15, -.3, '#0b77d8'); bat(1.15, -.3, '#0b77d8')
tru(0, .1, 1.3, .46, .24, '#0b77d8', rough=.2); tru(0, .1, 1.43, .41, .02, '#ee8a2a', rough=.1)
for k in range(12): cau(K.rnd.uniform(-.28, .28), .1+K.rnd.uniform(-.25, .25), 1.45, .1, .08, .035, '#6a9a38' if k % 3 else '#c73a2c')
tru(-.75, .6, 1.23, .34, .13, '#b9824c')
for dx, dy, c in ((-.13, 0, '#d5403a'), (.14, .04, '#ee8a2a'), (0, -.1, '#d5403a'), (.02, .1, '#f2c23c')): cau(-.75+dx, .6+dy, 1.37, .25, .25, .24, c, rough=.35)
tru(.85, .5, 1.19, .3, .05, '#fbf8f0', rough=.15)
for k in range(5): cau(.85+math.cos(k*1.3)*.12, .5+math.sin(k*1.3)*.11, 1.27+(k == 4)*.09, .19, .15, .11, '#8a4524', rough=.25)
for x in (-1.6, 1.6): tru(x, .45, 1.3, .11, .28, '#ffb400', rough=.1)
for x in (-.66, .66):
    for d in (-.05, .05): beam((x+d, -.62, 1.185), (x+d*.5, .05, 1.185), .014, '#8a5a30')
BAN = set(bpy.data.objects)-truoc

# ---- anh sang, may, dung
so = SC.objects['sun']; so.data.energy = 4.4; so.data.color = (1.0, .9, .72); so.data.angle = math.radians(1.0); so.rotation_euler = (math.radians(46), math.radians(-34), 0)
def den(loc, watt, col, size, rx):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = watt; l.size = size; l.color = col
    o = bpy.data.objects.new('a', l); SC.collection.objects.link(o); o.location = loc; o.rotation_euler = (math.radians(rx), 0, 0)
den((.5, -6.0, 5.0), 150, (1.0, .95, .9), 6.0, 70)
for n in SC.world.node_tree.nodes:
    if n.type == 'VALTORGB' and len(n.color_ramp.elements) == 3:
        e = n.color_ramp.elements; e[0].color = K.lin('#cfeeff'); e[1].position = .05; e[1].color = K.lin('#38a4ff'); e[2].position = .45; e[2].color = K.lin('#0a48c8')
for n in SC.world.node_tree.nodes:
    if n.type == 'BACKGROUND': n.inputs['Strength'].default_value = .9
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); SC.collection.objects.link(co); SC.camera = co
import json
CU = json.loads((pathlib.Path(__file__).parent/'goc.json').read_text())
SC.render.engine = 'BLENDER_EEVEE_NEXT'; SC.render.resolution_x, SC.render.resolution_y = 1920, 1080
SC.view_settings.view_transform = 'Standard'
ee = SC.eevee; ee.taa_render_samples = 16; ee.use_shadows = True; ee.use_raytracing = True
ee.use_fast_gi = True; ee.fast_gi_method = 'AMBIENT_OCCLUSION_ONLY'; ee.fast_gi_distance = .8
SC.view_settings.look = 'None'
SC.render.image_settings.file_format = 'JPEG'; SC.render.image_settings.quality = 93
import time
tat_ca = [o for o in SC.objects if o.type == 'MESH']
for ten, (eye, tgt, lens, f) in CU.items():
    eye, tgt = Vector(eye), Vector(tgt); co.location = eye; co.rotation_euler = (tgt-eye).to_track_quat('-Z', 'Y').to_euler(); cam.lens = lens
    cam.dof.use_dof = True; cam.dof.focus_distance = (tgt-eye).length; cam.dof.aperture_fstop = f
    for o in tat_ca: o.is_holdout = False
    SC.render.film_transparent = False; SC.render.image_settings.file_format = 'JPEG'; SC.render.image_settings.color_mode = 'RGB'; SC.render.image_settings.quality = 93
    t0 = time.time(); SC.render.filepath = str(OUT/(ten+'.jpg')); bpy.ops.render.render(write_still=True); print('GIAY', ten, round(time.time()-t0, 2))
    for o in tat_ca: o.is_holdout = o not in BAN
    SC.render.film_transparent = True; SC.render.image_settings.file_format = 'PNG'; SC.render.image_settings.color_mode = 'RGBA'
    SC.render.filepath = str(OUT/(ten+'_ban.png')); bpy.ops.render.render(write_still=True)
print('XONG')
