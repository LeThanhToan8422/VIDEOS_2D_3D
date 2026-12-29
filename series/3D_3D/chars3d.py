"""Nhân vật 3D riêng của series (chạy trong Blender): đầu tròn to có chỏm tóc, mặt tối giản, áo màu riêng, tay chân mảnh, viền đậm.
person(tên, kiểu) trả về dict khớp; pose(p, dáng, ...) đổi dáng. Gốc ở giữa hai bàn chân, mặt nhìn về -Y."""
import math, bpy, bmesh
from mathutils import Vector

INK = '#1a1220'
LOOK = {   # áo, quần, giày, tóc, kiểu tóc
    'bap':  ('#ff9a1f', '#2f4a7a', '#f4f1e8', '#3a2316', 'tuft'),      # nhân vật chính (người xem)
    'me':   ('#2fb59a', '#5a3a6a', '#d8605a', '#4a2a18', 'bun'),
    'bo':   ('#6a8f3a', '#3a3a44', '#3a2a20', '#1d130c', 'flat'),
    'thay': ('#8a5ac8', '#2d2d38', '#2a1c14', '#8d8d93', 'side'),
    'na':   ('#e84a6f', '#31507a', '#ffffff', '#1d130c', 'bob'),
}
_m = {}

def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in c)+(1.0,)

def mat(col, rough=.7, emit=0.0):
    key = (col, rough, emit)
    if key not in _m:
        m = bpy.data.materials.new(col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough
        b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = emit
        _m[key] = m
    return _m[key]

def ink():
    """viền: vỏ lật mặt, chỉ thấy mép sau"""
    if 'ink' not in _m:
        m = bpy.data.materials.new('vien'); m.use_nodes = True; nt = m.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        out = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = lin(INK)
        nt.links.new(e.outputs['Emission'], out.inputs['Surface']); m.use_backface_culling = True; _m['ink'] = m
    return _m['ink']

def outline(o, width):
    o.data.materials.append(ink())
    s = o.modifiers.new('vien', 'SOLIDIFY'); s.thickness = width; s.offset = 1.0; s.use_flip_normals = True
    s.material_offset = len(o.data.materials)-1; s.use_rim = False

def _new(name, bm, col, parent, loc=(0, 0, 0), line=.022, rough=.7, emit=0.0):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat(col, rough, emit))
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc
    if line: outline(o, line)
    return o

def ball(col, size, parent, loc, **kw):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=.5)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts); return _new('cau', bm, col, parent, loc, **kw)

def limb(col, radius, parent, line=.018):
    """ống cong qua ba điểm (gốc, khớp, ngọn); đổi dáng bằng set_limb"""
    cu = bpy.data.curves.new('chi', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2); cu.materials.append(mat(col))
    o = bpy.data.objects.new('chi', cu); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o

def set_limb(o, a, b, c):
    for p, v in zip(o.data.splines[0].bezier_points, (a, b, c)):
        p.co = v; p.handle_left_type = p.handle_right_type = 'AUTO'

def empty(name, parent, loc):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; return o

def person(who, scale=1.0):
    shirt, pants, shoe, hair, style = LOOK[who]
    root = empty(who, None, (0, 0, 0)); root.scale = (scale,)*3
    body = empty('than', root, (0, 0, .78))
    ball(shirt, (.62, .46, .74), body, (0, 0, .26))
    ball(pants, (.54, .42, .34), body, (0, 0, -.04))
    head = empty('co', body, (0, 0, .62))
    ball('#fff6ea', (1.12, 1.02, 1.04), head, (0, 0, .46), line=.028, rough=.55, emit=.3)
    eyes, lids, brows = [], [], []
    for s in (-1, 1):
        eyes.append(ball(INK, (.11, .06, .16), head, (s*.19, -.505, .45), line=0))
        ball('#ffffff', (.035, .02, .045), head, (s*.19+.018, -.537, .49), line=0, emit=1)
        lids.append(ball('#fff6ea', (.17, .07, .07), head, (s*.19, -.515, .56), line=0, emit=.3))
        brows.append(ball(INK, (.2, .05, .04), head, (s*.2, -.485, .65), line=0))
    mouth = ball('#5a1620', (.16, .05, .05), head, (0, -.49, .22), line=0)
    for s in (-1, 1): ball('#ff9a9a', (.14, .03, .08), head, (s*.33, -.428, .29), line=0)
    if style == 'tuft':
        ball(hair, (1.0, .9, .42), head, (0, .08, .88))
        for dx, ang, h in ((-.06, -.5, .34), (.12, .35, .44), (.28, .9, .28)):
            o = ball(hair, (.16, .16, h), head, (dx, -.12, 1.12)); o.rotation_euler.y = ang
    elif style == 'bun':
        ball(hair, (1.14, 1.0, .6), head, (0, .1, .78)); ball(hair, (.4, .4, .38), head, (0, .1, 1.18))
    elif style == 'flat':
        ball(hair, (1.08, .98, .4), head, (0, .08, .86))
    elif style == 'side':
        for s in (-1, 1): ball(hair, (.26, .6, .5), head, (s*.52, .08, .56))
        brows.append(ball(hair, (.34, .1, .09), head, (0, -.5, .31)))
    elif style == 'bob':
        ball(hair, (1.2, .9, .72), head, (0, .18, .7))
        for s in (-1, 1): ball(hair, (.3, .5, .74), head, (s*.5, .08, .36))
    arms = [limb(shirt, .075, body) for _ in range(2)]
    hands = [ball('#fff6ea', (.19, .17, .19), body, (0, 0, 0)) for _ in range(2)]
    legs = [limb(pants, .07, root) for _ in range(2)]
    feet = [ball(shoe, (.24, .38, .16), root, (0, 0, .08)) for _ in range(2)]
    p = dict(root=root, body=body, head=head, eyes=eyes, lids=lids, brows=brows, mouth=mouth, arms=arms, hands=hands, legs=legs, feet=feet)
    pose(p, 'idle'); face(p, 'flat'); return p

# tay: (khuỷu, bàn tay) bên phải theo toạ độ thân; bên trái là ảnh gương. chân: (gối, bàn chân) theo toạ độ gốc
ARMS = {'down': ((.44, -.02, .16), (.46, -.06, -.16)), 'up': ((.52, -.02, .66), (.56, -.06, 1.12)), 'point': ((.46, -.26, .46), (.56, -.66, .62)),
        'hips': ((.56, .02, .22), (.30, -.14, .02)), 'hold': ((.42, -.24, .12), (.18, -.50, .28)), 'wave': ((.52, -.04, .52), (.66, -.12, .90)),
        'wide': ((.66, -.04, .52), (.98, -.08, .60))}
LEGS = {'stand': ((.17, 0, .42), (.19, -.04, .09)), 'step': ((.17, -.22, .46), (.19, -.36, .22)), 'back': ((.17, .14, .42), (.19, .34, .14)),
        'splay': ((.38, -.04, .46), (.52, -.08, .24))}

def pose(p, dang='idle', arms=('down', 'down'), legs=('stand', 'stand'), lean=0.0, tilt=0.0, turn=0.0):
    named = {'idle': (('down', 'down'), ('stand', 'stand')), 'jump': (('up', 'up'), ('splay', 'splay')), 'walk': (('down', 'hold'), ('step', 'back')),
             'point': (('hips', 'point'), ('stand', 'stand')), 'shock': (('wide', 'wide'), ('splay', 'stand')), 'proud': (('hips', 'hips'), ('stand', 'stand'))}
    if dang in named: arms, legs = named[dang]
    for i, s in enumerate((-1, 1)):
        elbow, hand = (Vector(v) for v in ARMS[arms[i]]); elbow.x *= s; hand.x *= s
        set_limb(p['arms'][i], (s*.24, 0, .44), elbow, hand); p['hands'][i].location = hand
        knee, foot = (Vector(v) for v in LEGS[legs[i]]); knee.x *= s; foot.x *= s
        set_limb(p['legs'][i], (s*.14, 0, .76), knee, foot); p['feet'][i].location = foot
    p['body'].rotation_euler = (lean, tilt, 0); p['head'].rotation_euler = (0, 0, turn)

def face(p, mood='flat'):
    """flat, happy, shock, angry, worry, smug"""
    lid, brow_z, tilt, mouth = {'flat': (.535, .65, 0.0, (.16, .05, .045)), 'happy': (.55, .68, -.1, (.30, .05, .17)), 'shock': (.585, .74, -.2, (.17, .05, .24)),
                                'angry': (.52, .60, .42, (.26, .05, .09)), 'worry': (.54, .66, -.38, (.13, .05, .07)), 'smug': (.515, .64, .12, (.22, .05, .05))}[mood]
    for s, l, b in zip((-1, 1), p['lids'], p['brows']):
        l.location.z = lid; l.hide_render = mood not in ('angry', 'smug', 'worry'); b.location.z = brow_z; b.rotation_euler.y = -s*tilt
    p['mouth'].scale = (mouth[0]/.16, 1, mouth[2]/.05)
