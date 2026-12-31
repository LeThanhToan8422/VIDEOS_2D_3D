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
    'ban1': ('#ffd23f', '#2fb59a', '#f4f1e8', '#d8862a', 'pig'),
    'ban2': ('#4a9fe0', '#2b7a3f', '#c8603d', '#2b2b36', 'cap'),
    'khang': ('#3f57c8', '#24243a', '#e8352b', '#14100c', 'flat'),
    'co':    ('#e0a33a', '#5a3a6a', '#2a1c14', '#2a1a12', 'bob'),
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

# dáng riêng từng người: đầu (ngang, sâu, cao), thân (ngang, cao), chân cao
def _skirt(body, col, width):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=width, radius2=width*.56, depth=.42)
    _new('vay', bm, col, body, (0, 0, -.05), line=.02)

BUILD = {'bap': ((1.04, 1.0, .98), (.92, .94), .94), 'me': ((.9, .92, 1.04), (.96, 1.08), 1.06), 'bo': ((1.06, .98, .86), (1.34, 1.16), 1.1),
         'thay': ((.82, .9, 1.18), (.9, 1.2), 1.16), 'na': ((1.12, 1.0, .9), (.86, .9), .9),
         'ban1': ((.93, .95, 1.02), (.9, .95), .96), 'ban2': ((1.2, 1.02, .84), (1.2, .9), .86),
         'khang': ((.96, .96, 1.04), (1.0, 1.05), 1.02), 'co': ((.92, .94, 1.04), (.9, 1.14), 1.12)}

def line_(name, parent, pts, radius, col=INK):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1); cu.materials.append(mat(col))
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.parent = parent; set_limb(o, *pts); return o

def head_build(head, who):
    """đầu, mặt, tóc và đồ đội trên đầu; dùng chung cho mọi kiểu thân"""
    hair, style = LOOK[who][3:]
    ball('#fff6ea', (1.12, 1.02, 1.04), head, (0, 0, .46), line=.028, rough=.55, emit=.52)
    eyes, lids, brows = [], [], []
    for s in (-1, 1):
        ew, eh = {'na': (.14, .2), 'bo': (.09, .11), 'thay': (.09, .12), 'ban1': (.12, .17), 'ban2': (.09, .1)}.get(who, (.11, .16))
        eyes.append(ball(INK, (ew, .06, eh), head, (s*.19, -.505, .45), line=0))
        ball('#ffffff', (.035, .02, .045), head, (s*.19+.018, -.537, .49), line=0, emit=1)
        lids.append(ball(INK, (.17, .045, .032), head, (s*.19, -.535, .56), line=0))        # mí: một nét mực
        brows.append(ball(INK, (.2, .05, .04), head, (s*.2, -.485, .65), line=0))
    mouth = ball('#5a1620', (.16, .05, .05), head, (0, -.49, .22), line=0)
    lip = line_('moi', head, ((-.1, -.5, .22), (0, -.515, .22), (.1, -.5, .22)), .016)
    ball('#ffcfae', (.11, .1, .09), head, (0, -.52, .34), line=.012)                  # mũi
    if who == 'me':
        for s in (-1, 1): ball('#ffd23f', (.09, .09, .13), head, (s*.56, -.08, .28), line=.01, emit=.2)
    elif who == 'na':                                                                 # kẹp tóc, tàn nhang
        for s in (-1, 1): ball('#ffd23f', (.2, .14, .14), head, (s*.5+.02, -.18, .82), line=.014)
        for s in (-1, 1):
            for d in (0, 1): ball('#c9885a', (.025, .02, .025), head, (s*(.25+d*.08), -.47+d*.02, .34-d*.03), line=0)
    elif who == 'bo':                                                                 # ria rậm
        for s in (-1, 1): o = ball(hair, (.25, .09, .1), head, (s*.11, -.52, .27), line=.012); o.rotation_euler.y = s*.25
    elif who == 'thay':                                                               # kính tròn
        for s in (-1, 1): line_('kinh', head, ((s*.05, -.56, .45), (s*.19, -.57, .59), (s*.33, -.53, .45)), .015); line_('kinh', head, ((s*.05, -.56, .45), (s*.19, -.57, .31), (s*.33, -.53, .45)), .015)
    if who not in ('bo', 'thay', 'ban2'):
        for s in (-1, 1): ball('#ff9a9a', (.14, .03, .08), head, (s*.33, -.428, .29), line=0)
    if who == 'ban2':                                                                 # kính vuông, tàn nhang
        for s in (-1, 1): line_('kinh', head, ((s*.06, -.57, .55), (s*.3, -.555, .55), (s*.31, -.555, .36)), .017); line_('kinh', head, ((s*.06, -.57, .55), (s*.06, -.57, .36), (s*.31, -.555, .36)), .017)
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
    elif style == 'pig':                                                              # hai bím chĩa ngang
        ball(hair, (1.14, 1.0, .52), head, (0, .08, .82))
        for s in (-1, 1): ball('#e8352b', (.14, .14, .14), head, (s*.56, .05, .8)); ball(hair, (.4, .34, .5), head, (s*.74, .05, .66))
    elif style == 'cap':                                                              # mũ lưỡi trai
        ball('#e8352b', (1.16, 1.06, .56), head, (0, .04, .86)); ball('#e8352b', (.7, .5, .12), head, (0, -.46, .82))
    elif style == 'bob':
        ball(hair, (1.2, .9, .72), head, (0, .18, .7))
        for s in (-1, 1): ball(hair, (.3, .5, .74), head, (s*.5, .08, .36))
    return eyes, lids, brows, mouth, lip

def person(who, scale=1.0):
    shirt, pants, shoe = LOOK[who][:3]
    root = empty(who, None, (0, 0, 0)); root.scale = (scale,)*3
    body = empty('than', root, (0, 0, .78))
    hs, bs, leg = BUILD[who]
    ball(shirt, (.62*bs[0], .46*bs[0], .74*bs[1]), body, (0, 0, .26))
    ball(pants, (.54*bs[0], .42*bs[0], .34), body, (0, 0, -.04))
    head = empty('co', body, (0, 0, .62*bs[1]+.02)); head.scale = hs
    eyes, lids, brows, mouth, lip = head_build(head, who)
    if who == 'bap':                                                                  # áo có mũ trùm, túi bụng, dây rút
        ball(shirt, (.56, .3, .3), body, (0, .2, .56)); ball('#e07c08', (.34, .07, .17), body, (0, -.215, .12), line=.012)
        for s in (-1, 1): line_('day', body, ((s*.07, -.2, .52), (s*.09, -.245, .4), (s*.08, -.245, .28)), .012, '#fff6ea')
    elif who in ('me', 'na'): _skirt(body, shirt, .46 if who == 'me' else .42)
    elif who == 'bo':
        for s in (-1, 1): o = ball('#fdf6e8', (.2, .06, .09), body, (s*.11, -.28, .55), line=.012); o.rotation_euler.y = s*.6
    elif who == 'thay': ball('#e8352b', (.11, .05, .44), body, (0, -.225, .3), line=.012)
    arms = [limb(shirt, .082, body) for _ in range(2)]
    hands = [ball('#fff6ea', (.19, .15, .2), body, (0, 0, 0), emit=.35) for _ in range(2)]
    for s, h in zip((-1, 1), hands):                                                  # ngón cái và ba ngón
        ball('#fff6ea', (.085, .085, .13), h, (-s*.09, -.02, .03), line=.014)
        for k in (-1, 0, 1): ball('#fff6ea', (.062, .075, .12), h, (k*.055, -.01, -.1), line=.012)
    legs = [limb(pants, .07, root) for _ in range(2)]
    feet = [ball(shoe, (.24, .38, .16), root, (0, 0, .08)) for _ in range(2)]
    root.scale = (scale, scale, scale*leg)
    p = dict(lip=lip, root=root, body=body, head=head, eyes=eyes, lids=lids, brows=brows, mouth=mouth, arms=arms, hands=hands, legs=legs, feet=feet)
    pose(p, 'idle'); face(p, 'flat'); return p

# tay: (khuỷu, bàn tay) bên phải theo toạ độ thân; bên trái là ảnh gương. chân: (gối, bàn chân) theo toạ độ gốc
ARMS = {'down': ((.44, -.02, .16), (.46, -.06, -.16)), 'up': ((.52, -.02, .66), (.56, -.06, 1.12)), 'point': ((.46, -.26, .46), (.56, -.66, .62)),
        'hips': ((.56, .02, .22), (.30, -.14, .02)), 'hold': ((.42, -.24, .12), (.18, -.50, .28)), 'wave': ((.52, -.04, .52), (.66, -.12, .90)),
        'wide': ((.66, -.04, .52), (.98, -.08, .60)), 'think': ((.40, -.34, .22), (.10, -.60, .66)), 'cross': ((.46, -.26, .24), (-.14, -.36, .30)),
        'face': ((.52, -.30, .42), (.22, -.62, 1.00)), 'shrug': ((.48, -.08, .28), (.80, -.22, .52)), 'back': ((.46, .24, .20), (.16, .34, .02)),
        'cheer': ((.60, -.06, .80), (.44, -.16, 1.30))}
LEGS = {'stand': ((.17, 0, .42), (.19, -.04, .09)), 'step': ((.17, -.22, .46), (.19, -.36, .22)), 'back': ((.17, .14, .42), (.19, .34, .14)),
        'splay': ((.38, -.04, .46), (.52, -.08, .24)), 'bent': ((.30, -.30, .48), (.20, -.08, .16)), 'kick': ((.20, -.42, .60), (.22, -.80, .56)),
        'knock': ((.06, -.08, .44), (.26, -.04, .09)), 'dangle': ((.20, -.14, .40), (.30, .06, .16))}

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
    curve = {'flat': (0, 0), 'angry': (-.035, .09), 'worry': (-.03, .075), 'smug': (.01, .1)}.get(mood)
    p['lip'].hide_render = curve is None; p['mouth'].hide_render = curve is not None
    if curve:                                                                      # miệng khép: cong lên / mếu / nhếch
        d, w = curve; corner = .045 if mood == 'smug' else 0
        set_limb(p['lip'], (-w, -.5, .22-max(0, -d)*0+d), (0, -.518, .22-d), (w, -.5, .22+d+corner))
    lid, brow_z, tilt, mouth = {'flat': (.535, .65, 0.0, (.16, .05, .045)), 'happy': (.55, .68, -.1, (.30, .05, .17)), 'shock': (.585, .74, -.2, (.17, .05, .24)),
                                'angry': (.52, .60, .42, (.26, .05, .09)), 'worry': (.54, .66, -.38, (.13, .05, .07)), 'smug': (.515, .64, .12, (.22, .05, .05))}[mood]
    for s, l, b in zip((-1, 1), p['lids'], p['brows']):
        l.location.z = lid; l.hide_render = mood not in ('angry', 'smug', 'worry'); b.location.z = brow_z; b.rotation_euler.y = -s*tilt
    p['mouth'].scale = (mouth[0]/.16, 1, mouth[2]/.05)
