"""Nhân vật hoạt hình khối (chạy trong Blender), lối tạo hình học từ kênh đối chiếu, nhân vật là của riêng series:
đầu rất to không mũi, mí nặng cắt ngang mắt, tô hai mảng sáng tối, viền dày màu chàm, tay chân ống mập có cổ tay áo, giày to đế trắng.
Cách gọi: person(tên, cỡ), pose(p, dáng, tay, chân, ...), face(p, nét mặt)."""
import math, bpy, bmesh
from mathutils import Vector
import chars3d as C

INK, SKIN, EYE, WHITE = '#1b1262', '#fbf7ff', '#1d1256', '#ffffff'
MEM = True                                             # tô khối mềm (False: hai mảng phẳng như tập 1)
BIG = 1.14                                             # đầu to hơn dáng gốc
_m = {}


def toon(col):
    """màu phẳng hai mảng: phần khuất sáng ngả tím than, không phụ thuộc cường độ đèn của cảnh"""
    if col not in _m:
        m = bpy.data.materials.new('toon'+col); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        d = nt.nodes.new('ShaderNodeBsdfDiffuse'); rgb = nt.nodes.new('ShaderNodeShaderToRGB'); ramp = nt.nodes.new('ShaderNodeValToRGB')
        e = nt.nodes.new('ShaderNodeEmission'); out = nt.nodes.new('ShaderNodeOutputMaterial')
        lit = C.lin(col); ramp.color_ramp.interpolation = 'CONSTANT' if not MEM else 'EASE'
        a, b = ramp.color_ramp.elements; a.position = 0.0; a.color = (lit[0]*.66, lit[1]*.63, lit[2]*.80, 1); b.position = .25; b.color = lit
        if col in (SKIN, WHITE): a.color = (lit[0]*.90, lit[1]*.87, lit[2]*.94, 1); b.position = .10     # mặt và tay luôn sáng, không xám
        for x, y in ((d.outputs[0], rgb.inputs[0]), (rgb.outputs[0], ramp.inputs[0]), (ramp.outputs[0], e.inputs[0]), (e.outputs[0], out.inputs[0])): nt.links.new(x, y)
        if MEM:                                        # chuyển sáng tối mềm để nhân vật nằm trong phòng, không như dán lên
            a.color = (lit[0]*.56, lit[1]*.52, lit[2]*.66, 1); a.position = 0.0; b.position = .72
            if col in (SKIN, WHITE): a.color = (lit[0]*.66, lit[1]*.62, lit[2]*.72, 1); b.position = .55
        _m[col] = m
    return _m[col]


def ink():
    if 'ink' not in _m:
        m = bpy.data.materials.new('vien_cham'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = C.lin(INK)
        nt.links.new(e.outputs[0], out.inputs[0]); m.use_backface_culling = True; _m['ink'] = m
    return _m['ink']


def _obj(name, me, parent, loc, line):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc
    if line:
        me.materials.append(ink())
        s = o.modifiers.new('vien', 'SOLIDIFY'); s.thickness = line; s.offset = 1.0; s.use_flip_normals = True; s.material_offset = 1; s.use_rim = False
    return o


def _finish(bm, col, parent, loc, line, smooth=True):
    me = bpy.data.meshes.new('khoi'); bm.to_mesh(me); bm.free(); me.materials.append(toon(col))
    for p in me.polygons: p.use_smooth = smooth
    return _obj('khoi', me, parent, loc, line)


def ball(col, size, parent, loc, line=.026, cut=None):
    """khối bầu; cut=(điểm, pháp tuyến): bỏ phần phía pháp tuyến rồi bịt lại (mắt nửa vầng, chân tóc)"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=24, radius=.5)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if cut:
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=cut[0], plane_no=cut[1], clear_outer=True)
        edges = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
        if edges: bmesh.ops.holes_fill(bm, edges=edges)
    return _finish(bm, col, parent, loc, line)


def lathe(col, profile, parent, loc, deep=.8, line=.03, seg=32):
    """khối tròn xoay quanh trục đứng theo [(cao, bán kính)...]: thân, hông, váy, cổ tay áo"""
    bm = bmesh.new()
    rings = [[bm.verts.new((r*math.cos(j/seg*math.tau), r*math.sin(j/seg*math.tau)*deep, z)) for j in range(seg)] for z, r in profile]
    for a, b in zip(rings, rings[1:]):
        for j in range(seg): bm.faces.new((a[j], a[(j+1) % seg], b[(j+1) % seg], b[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return _finish(bm, col, parent, loc, line)


SIDES, STEPS = 14, 12


def tube(col, r0, r1, parent, line=.028):
    """ống mập có viền, đổi dáng bằng set_tube (đường cong không nhận viền nên dựng bằng lưới)"""
    n = STEPS+1
    faces = [(i*SIDES+j, i*SIDES+(j+1) % SIDES, (i+1)*SIDES+(j+1) % SIDES, (i+1)*SIDES+j) for i in range(n-1) for j in range(SIDES)]
    s, e = n*SIDES, n*SIDES+1
    faces += [((j+1) % SIDES, j, s) for j in range(SIDES)]+[((n-1)*SIDES+j, (n-1)*SIDES+(j+1) % SIDES, e) for j in range(SIDES)]
    me = bpy.data.meshes.new('ong'); me.from_pydata([(0, 0, 0)]*(n*SIDES+2), [], faces); me.materials.append(toon(col))
    for p in me.polygons: p.use_smooth = True
    o = _obj('ong', me, parent, (0, 0, 0), line); o['r0'], o['r1'] = r0, r1
    return o


def set_tube(o, a, b, c):
    a, b, c = Vector(a), Vector(b), Vector(c); q = b*2-(a+c)/2; r0, r1 = o['r0'], o['r1']; co = []
    for i in range(STEPS+1):
        u = i/STEPS; p = a*(1-u)**2+q*(2*u*(1-u))+c*u*u
        t = ((q-a)*(1-u)+(c-q)*u).normalized()
        ref = Vector((0, 1, 0)) if abs(t.y) < .95 else Vector((1, 0, 0))
        n = t.cross(ref).normalized(); bn = t.cross(n); r = r0+(r1-r0)*u
        co += [p+(n*math.cos(j/SIDES*math.tau)+bn*math.sin(j/SIDES*math.tau))*r for j in range(SIDES)]
    co += [a+(a-q).normalized()*r0*.6, c+(c-q).normalized()*r1*.3]
    o.data.vertices.foreach_set('co', [x for v in co for x in v]); o.data.update()


def stroke(parent, pts, radius, col=INK, loc=(0, 0, 0)):
    """nét vẽ: mí, miệng, kính, dây rút"""
    cu = bpy.data.curves.new('net', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1); cu.materials.append(C.mat(col, 1.0, 1.0 if col == WHITE else 0.0))
    o = bpy.data.objects.new('net', cu); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc
    C.set_limb(o, *pts); return o


# ---------------------------------------------------------------- đầu
EYES = {'na': (.17, .23), 'ban1': (.15, .21), 'bo': (.12, .15), 'thay': (.12, .16), 'ban2': (.12, .14), 'khang': (.12, .17), 'co': (.14, .18)}


def _hair(head, who, col, style):
    def cap(c, size, loc, front, back):          # chỏm tóc: cắt phẳng từ trán (cao) ra gáy (thấp)
        d = size[1]/2
        no = Vector((0, back-front, -2*d)).normalized()
        return ball(c, size, head, loc, cut=(Vector((0, -d, front-loc[2])), no))
    if style == 'tuft':
        cap(col, (1.17, 1.08, 1.1), (0, .02, .48), .80, .30)
        for x, z, h, a in ((-.2, 1.03, .34, -.55), (.02, 1.11, .46, .1), (.26, 1.04, .36, .75)):
            o = lathe(col, ((-h/2, .12), (0, .09), (h/2, .012)), head, (x, -.1, z), deep=1.0, line=.024); o.rotation_euler.y = a
    elif style == 'bun':
        cap(col, (1.19, 1.1, 1.11), (0, .03, .48), .76, .22); ball(col, (.46, .46, .42), head, (0, .12, 1.12))
    elif style == 'flat':
        cap(col, (1.16, 1.07, 1.09), (0, .02, .48), .84, .38)
    elif style == 'side':
        for s in (-1, 1): ball(col, (.26, .62, .5), head, (s*.53, .08, .54))
    elif style == 'pig':
        cap(col, (1.18, 1.09, 1.1), (0, .03, .48), .78, .24)
        for s in (-1, 1):
            ball(col, (.42, .36, .54), head, (s*.76, .06, .62)); ball('#ff4f5e', (.15, .17, .17), head, (s*.58, .05, .8), line=.018)
    elif style == 'cap':
        cap(col, (1.16, 1.07, 1.08), (0, .03, .47), .76, .26)
        cap('#e8352b', (1.22, 1.13, 1.14), (0, .03, .5), .86, .66)
        o = ball('#c4241d', (.72, .56, .09), head, (0, -.52, .86)); o.rotation_euler.x = .16
    elif style == 'bob':
        cap(col, (1.24, 1.13, 1.14), (0, .05, .48), .77, .06)
        for s in (-1, 1): ball(col, (.3, .52, .78), head, (s*.53, .1, .36))


def head_build(head, who):
    hair, style = C.LOOK[who][3:]
    ball(SKIN, (1.12, 1.02, 1.04), head, (0, 0, .46), line=.038)
    ew, eh = EYES.get(who, (.14, .2))
    eyes, lids, brows = [], [], []
    for s in (-1, 1):
        e = C.empty('mat', head, (s*.2, -.497, .43))
        full = ball(EYE, (ew, .07, eh), e, (0, 0, 0), line=0)
        half = ball(EYE, (ew*1.06, .072, eh), e, (0, 0, 0), line=0, cut=((0, 0, eh*.08), (0, 0, 1)))
        shine = [ball(WHITE, (ew*.3, .02, eh*.24), e, (ew*.18, -.042, eh*z), line=0) for z in (.2, -.1)]
        e['ew'], e['eh'] = ew, eh; eyes.append(e); e_parts = (full, half, shine); _m.setdefault('parts', {})[e.name] = e_parts
        lids.append(stroke(head, ((-.115, .012, 0), (0, -.012, 0), (.115, .012, 0)), .021, loc=(s*.2, -.535, .45)))
        brows.append(ball(hair if style not in ('cap', 'side') else INK, (.22, .06, .052), head, (s*.21, -.478, .66), line=.012))
    giot = {'cry': [ball('#63c8ff', (.085, .05, .17), head, (s*.25, -.545, .27), line=.012) for s in (-1, 1)],
            'sweat': [ball('#63c8ff', (.11, .07, .18), head, (.43, -.43, .72), line=.014)]}
    giot['cuoi'] = [stroke(head, ((s*.2-.1, -.535, .41), (s*.2, -.548, .5), (s*.2+.1, -.535, .41)), .024) for s in (-1, 1)]
    for o in [o for v in giot.values() for o in v]: o.hide_render = True
    mouth = ball('#7a1f3a', (.13, .05, .05), head, (0, -.498, .19), line=.012)
    lip = stroke(head, ((-.08, -.51, .2), (0, -.522, .2), (.08, -.51, .2)), .016)
    _hair(head, who, hair, style)
    if who == 'bo':
        for s in (-1, 1):
            o = ball(hair, (.27, .1, .1), head, (s*.12, -.52, .27), line=.016); o.rotation_euler.y = s*.3
    elif who == 'thay':
        for s in (-1, 1):
            stroke(head, ((s*.05, -.565, .43), (s*.2, -.578, .57), (s*.35, -.535, .43)), .018); stroke(head, ((s*.05, -.565, .43), (s*.2, -.578, .29), (s*.35, -.535, .43)), .018)
        stroke(head, ((-.05, -.565, .44), (0, -.575, .47), (.05, -.565, .44)), .016)
    elif who == 'ban2':
        for s in (-1, 1): stroke(head, ((s*.06, -.57, .55), (s*.34, -.548, .55), (s*.34, -.548, .31)), .019); stroke(head, ((s*.06, -.57, .55), (s*.06, -.57, .31), (s*.34, -.548, .31)), .019)
    elif who == 'me':
        for s in (-1, 1): ball('#ffd23f', (.09, .09, .13), head, (s*.57, -.08, .25), line=.014)
    elif who == 'na':
        for s in (-1, 1): ball('#ffd23f', (.2, .14, .14), head, (s*.52, -.2, .84), line=.018)
    if who in ('na', 'me', 'ban1', 'co'):
        for s in (-1, 1): ball('#ffb3c4', (.13, .03, .06), head, (s*.34, -.424, .27), line=0)
    return eyes, lids, brows, mouth, lip, giot


# ---------------------------------------------------------------- thân
def _hand(parent, sleeve):
    h = C.empty('tay', parent, (0, 0, 0)); h.rotation_mode = 'QUATERNION'
    lathe(sleeve, ((.02, .12), (.08, .135), (.14, .118)), h, (0, 0, 0), deep=1.0, line=.022)     # cổ tay áo
    ball(SKIN, (.21, .17, .22), h, (0, 0, -.08), line=.022)
    for k in (-1, 0, 1): ball(SKIN, (.075, .09, .14), h, (k*.062, -.01, -.19), line=.018)
    ball(SKIN, (.08, .085, .13), h, (.11, -.04, -.08), line=.018)
    return h


def _shoe(parent, col):
    f = C.empty('chan', parent, (0, 0, .09))
    ball(col, (.29, .46, .25), f, (0, -.07, .01), line=.026)
    ball(WHITE, (.31, .49, .09), f, (0, -.07, -.065), line=.022)
    ball(WHITE, (.2, .14, .12), f, (0, -.265, -.005), line=.016)
    return f


def _dress(who, body, shirt, bs):
    w, h = bs
    def front(z, x=0.0, out=.02): return (x, -.232*w-out, z*h)
    if who == 'bap':                                                              # áo trùm đầu: mũ sau gáy, túi bụng, dây rút
        ball(shirt, (.62*w, .36, .28), body, (0, .2, .5*h))
        ball('#e07c08', (.36*w, .07, .19*h), body, front(.1), line=.018)
        for s in (-1, 1):
            stroke(body, ((s*.07, -.2*w, .5*h), (s*.085, -.245*w, .38*h), (s*.085, -.255*w, .24*h)), .014, WHITE)
            ball('#7ee0ff', (.04, .04, .07), body, (s*.085, -.26*w, .22*h), line=.012)
    elif who in ('me', 'ban1'):
        lathe(shirt, ((-.3, .4*w), (-.12, .31*w), (.04, .26*w)), body, (0, 0, 0))
        ball(WHITE, (.22, .08, .09), body, front(.47), line=.016)
    elif who == 'na':                                                             # yếm quần
        lathe('#31507a', ((-.28, .38*w), (-.08, .3*w), (.08, .27*w)), body, (0, 0, 0))
        ball('#31507a', (.3*w, .08, .24*h), body, front(.17), line=.016)
        for s in (-1, 1):
            stroke(body, ((s*.11, -.24*w, .26*h), (s*.14, -.23*w, .38*h), (s*.17, -.14*w, .48*h)), .028, '#31507a'); ball('#ffd23f', (.06, .04, .06), body, front(.26, s*.11, .045), line=.01)
    elif who == 'bo':
        for s in (-1, 1):
            o = ball(WHITE, (.19, .07, .09), body, (s*.1, -.19*w, .48*h), line=.014); o.rotation_euler.y = s*.6
        lathe('#2b2320', ((-.015, .268*w), (.045, .268*w)), body, (0, 0, 0), line=.01)
        for z in (.14, .25, .36): ball('#ffd23f', (.045, .03, .045), body, front(z, 0, .03), line=.008)
    elif who == 'thay':
        for s in (-1, 1):
            o = ball(WHITE, (.17, .07, .1), body, (s*.09, -.19*w, .48*h), line=.014); o.rotation_euler.y = s*.6
        ball('#e8352b', (.1, .06, .36*h), body, front(.25, 0, .025), line=.016)
    elif who == 'khang':                                                          # khăn đỏ, phù hiệu lớp trưởng
        for s in (-1, 1):
            o = ball('#e8352b', (.2, .07, .1), body, (s*.09, -.19*w, .48*h), line=.014); o.rotation_euler.y = s*.7
        ball('#e8352b', (.09, .06, .24*h), body, front(.33, 0, .025), line=.014)
        ball('#ffd23f', (.13, .05, .09), body, front(.27, .13, .03), line=.012)
    elif who == 'co':
        lathe(shirt, ((-.3, .38*w), (-.12, .3*w), (.04, .26*w)), body, (0, 0, 0))
        ball(WHITE, (.22, .08, .09), body, front(.47), line=.016)
    else:
        stroke(body, ((0, -.2*w, .46*h), (0, -.245*w, .24*h), (0, -.245*w, .02)), .012, WHITE)


def person(who, scale=1.0):
    shirt, pants, shoe = C.LOOK[who][:3]
    hs, bs, leg = C.BUILD[who]
    root = C.empty(who, None, (0, 0, 0))
    body = C.empty('than', root, (0, 0, .78))
    w, h = bs
    lathe(shirt, ((-.02, .25*w), (.1, .272*w), (.3*h, .262*w), (.45*h, .22*w), (.54*h, .13*w), (.57*h, .06)), body, (0, 0, 0))
    lathe(pants, ((-.14, .15*w), (-.08, .23*w), (.04, .255*w)), body, (0, 0, 0))
    head = C.empty('co', body, (0, 0, .6*h)); head.scale = tuple(v*BIG for v in hs)
    eyes, lids, brows, mouth, lip, giot = head_build(head, who)
    _dress(who, body, shirt, bs)
    arms = [tube(shirt, .12, .105, body) for _ in range(2)]
    hands = [_hand(body, shirt) for _ in range(2)]
    for h_, s in zip(hands, (-1, 1)): h_.scale.x = -s
    legs = [tube(pants, .115, .1, root) for _ in range(2)]
    feet = [_shoe(root, shoe) for _ in range(2)]
    root.scale = (scale, scale, scale*(1+(leg-1)*.5))
    p = dict(root=root, body=body, head=head, eyes=eyes, lids=lids, brows=brows, mouth=mouth, lip=lip, giot=giot, arms=arms, hands=hands, legs=legs, feet=feet,
             parts=[_m['parts'][e.name] for e in eyes])
    pose(p, 'idle'); face(p, 'flat'); return p


def pose(p, dang='idle', arms=('down', 'down'), legs=('stand', 'stand'), lean=0.0, tilt=0.0, turn=0.0):
    """arms/legs: tên trong C.ARMS/C.LEGS hoặc cặp điểm (khuỷu, tay) / (gối, chân)"""
    named = {'idle': (('down', 'down'), ('stand', 'stand')), 'jump': (('up', 'up'), ('splay', 'splay')), 'walk': (('down', 'hold'), ('step', 'back')),
             'point': (('hips', 'point'), ('stand', 'stand')), 'shock': (('wide', 'wide'), ('splay', 'stand')), 'proud': (('hips', 'hips'), ('stand', 'stand'))}
    if dang in named: arms, legs = named[dang]
    down = Vector((0, 0, -1))
    p['hands_at'] = []
    for i, s in enumerate((-1, 1)):
        elbow, hand = (Vector(v) for v in (C.ARMS[arms[i]] if isinstance(arms[i], str) else arms[i])); elbow.x *= s; hand.x *= s
        set_tube(p['arms'][i], (s*.22, 0, .4), elbow, hand)
        h = p['hands'][i]; h.location = hand; h.rotation_quaternion = down.rotation_difference((hand-elbow).normalized())
        knee, foot = (Vector(v) for v in (C.LEGS[legs[i]] if isinstance(legs[i], str) else legs[i])); knee.x *= s; foot.x *= s
        set_tube(p['legs'][i], (s*.13, 0, .74), knee, foot+Vector((0, 0, .04)))
        p['feet'][i].location = foot
        p['hands_at'].append(hand+Vector((0, 0, .78)))
    p['body'].rotation_euler = (lean, tilt, 0); p['head'].rotation_euler = (0, 0, turn)


def face(p, mood='flat'):
    """flat, happy, shock, angry, worry, smug, laugh, cry, sad, sweat"""
    them = mood
    mood = {'laugh': 'happy', 'cry': 'worry', 'sad': 'worry', 'sweat': 'worry'}.get(mood, mood)
    wide = mood in ('happy', 'shock')                                              # mở to thì bỏ mí, mắt tròn có đốm sáng
    lid_z, brow_z, tilt, mouth = {'flat': (.447, .66, 0.0, (.16, .05, .045)), 'happy': (.45, .71, -.12, (.30, .05, .17)), 'shock': (.45, .77, -.2, (.17, .05, .24)),
                                  'angry': (.438, .595, .44, (.26, .05, .09)), 'worry': (.45, .67, -.4, (.13, .05, .07)), 'smug': (.43, .65, .14, (.22, .05, .05))}[mood]
    for s, (full, half, shine), l, b in zip((-1, 1), p['parts'], p['lids'], p['brows']):
        full.hide_render = not wide; half.hide_render = wide
        for o in shine: o.hide_render = not wide
        l.hide_render = wide; l.location.z = lid_z; l.rotation_euler.y = -s*(tilt*.55 if mood in ('angry', 'worry') else 0)
        b.location.z = brow_z; b.rotation_euler.y = -s*tilt
    curve = {'flat': (0, 0), 'angry': (-.035, .08), 'worry': (-.03, .07), 'smug': (.01, .09)}.get(mood)
    p['lip'].hide_render = curve is None; p['mouth'].hide_render = curve is not None
    if curve:
        d, w = curve; corner = .04 if mood == 'smug' else 0
        C.set_limb(p['lip'], (-w, -.51, .2+d) if w else (-.07, -.51, .2), (0, -.524, .2-d), (w, -.51, .2+d+corner) if w else (.07, -.51, .2))
    p['mouth'].scale = (mouth[0]/.16, 1, mouth[2]/.05)
    for k, v in p['giot'].items():
        for o in v: o.hide_render = not (k == them or (k == 'cuoi' and them == 'laugh'))
    if them == 'laugh':                                                            # cười tít: mắt là hai nét cong
        for full, half, shine in p['parts']:
            full.hide_render = half.hide_render = True
            for o in shine: o.hide_render = True
