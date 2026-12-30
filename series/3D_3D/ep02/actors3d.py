"""Diễn viên 3D cho các vai trong plan.actors(t): màu áo, mũ, tóc lấy từ bảng của nhân vật 2D; dáng theo tên hành động."""
import ast, math, wave, pathlib
import bpy, bmesh
import numpy as np
from mathutils import Vector, Quaternion
import plan as P
import chars3d as C
import rig as R

SRC = (pathlib.Path(__file__).resolve().parents[2]/'2D_3D'/'chars.py').read_text('utf-8')
def _table(name):
    """đọc bảng STYLE / HAIR / SHAPE của series 2D (không nạp được module: Blender thiếu cairo)"""
    for n in ast.parse(SRC).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == name: return ast.literal_eval(n.value)
    raise KeyError(name)
STYLE, HAIR, SHAPE = _table('STYLE'), _table('HAIR'), _table('SHAPE')
STEP = 1.5                                   # nhịp bước đều, trùng nhịp rung của cầu

MODELS = {'binh': 'Hoodie_Character_gKLBoRsyKe', 'binh2': 'Hoodie_Character_gKLBoRsyKe', 'blue0': 'Beach_Character_DojKLcO34E',
          'blue1': 'Animated_Woman_qJ2gsTUBHL', 'blue2': 'Adventurer_5EGWBMpuXq', 'hung': 'Hoodie_Character_gKLBoRsyKe', 'green0': 'Beach_Character_DojKLcO34E',
          'green1': 'Hoodie_Character_gKLBoRsyKe', 'green2': 'Beach_Character_DojKLcO34E', 'red0': 'Adventurer_5EGWBMpuXq',
          'red1': 'Hoodie_Character_gKLBoRsyKe', 'red2': 'Hoodie_Character_gKLBoRsyKe', 'kid': 'Animated_Woman_qJ2gsTUBHL'}

def _cone(col, head, loc, r1, r2, h, line=.025):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=r1, radius2=r2, depth=h)
    o = C._new('mu', bm, col, head, loc, line=line, emit=.15)
    for f in o.data.polygons: f.use_smooth = len(f.vertices) == 4
    return o

def hat(head, kind):
    if kind == 'hard':
        C.ball('#ffc928', (1.14, 1.06, .72), head, (0, .03, .86), emit=.15); _cone('#ffc928', head, (0, -.02, .86), .66, .62, .07)
        C.ball('#ffdd6b', (.16, .8, .2), head, (0, .02, 1.2), emit=.15)
    elif kind == 'general':
        _cone('#d23a34', head, (0, .02, 1.1), .46, .62, .34); _cone('#ffce3a', head, (0, .02, .91), .54, .54, .12)
        C.ball('#2b1d14', (.8, .4, .09), head, (0, -.46, .86), emit=0); C.ball('#ffce3a', (.2, .1, .2), head, (0, -.56, 1.04), emit=.3)
    elif kind == 'helmet':
        C.ball('#5c7d35', (1.16, 1.1, .76), head, (0, .02, .86), emit=.1); _cone('#4a662a', head, (0, .02, .86), .65, .62, .07)
    elif kind == 'cap':
        C.ball('#e8453c', (1.12, 1.04, .6), head, (0, .03, .86), emit=.15); C.ball('#c22f28', (.64, .5, .09), head, (0, -.5, .84), emit=.1)
    elif kind == 'bandana':
        C.ball('#f08a2c', (1.14, 1.06, .46), head, (0, .02, .86), emit=.15); C.ball('#f08a2c', (.3, .2, .16), head, (-.56, .1, .84), emit=.1)
    elif kind == 'straw':
        _cone('#e9c46a', head, (0, 0, .87), .86, .82, .06); C.ball('#f1d385', (.84, .8, .5), head, (0, 0, .96), emit=.15)
    elif kind == 'shako':
        _cone('#2a2a33', head, (0, .02, 1.15), .46, .42, .56); _cone('#d8b45a', head, (0, .02, .93), .48, .48, .09)
        C.ball('#f4f1e8', (.18, .18, .26), head, (0, .02, 1.55), emit=.2)
    elif kind == 'tuft':
        for dx, a, h in ((-.1, -.6, .36), (.1, .25, .46), (.28, .9, .3)):
            o = C.ball('#4a2c1a', (.16, .16, h), head, (dx, -.1, 1.04)); o.rotation_euler.y = a

def _grin(head):
    """miệng cười há hình nửa vầng trăng, có lưỡi"""
    def half(col, rx, rz, y, z, line):
        bm = bmesh.new()
        pts = [(-rx, 0)]+[(rx*math.cos(math.pi+k*math.pi/16), rz*math.sin(math.pi+k*math.pi/16)) for k in range(1, 16)]+[(rx, 0)]
        vs = [bm.verts.new((x, 0, h)) for x, h in pts]; f = bm.faces.new(vs)
        ext = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, verts=[v for v in ext['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, .06, 0))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = C._new('cuoi', bm, col, head, (0, y, z), line=line)
        for q in o.data.polygons: q.use_smooth = False
        return o
    return [half('#5a1620', .2, .17, -.55, .27, .016), half('#ff7a86', .11, .07, -.562, .165, 0)]

def make(who, n):
    shirt, pants, shoe, kind = STYLE[who]
    wide = R.WIDE*1.2*(.55+.45*SHAPE.get(who, (1, 1, 1, 1))[2])
    def color(part, m):
        return pants if '_Legs' in part else shoe if '_Feet' in part else shirt
    p = R.body(MODELS[who], f'{who}{n}', color, wide)
    C.LOOK[who] = (shirt, pants, shoe, HAIR[who], 'none'); 
    sw, sh = SHAPE.get(who, (1, 1, 1, 1))[:2]
    p['head'].scale = (sw*1.14, sw*1.14, sh*1.14)
    p['eyes'], p['lids'], p['brows'], p['mouth'], p['lip'] = C.head_build(p['head'], who)
    C.ball(HAIR[who], (1.04, .96, .62), p['head'], (0, .14, .68))                    # tóc sau gáy
    for s in (-1, 1): C.ball(HAIR[who], (.18, .34, .44), p['head'], (s*.51, -.06, .56))        # tóc mai
    hat(p['head'], kind)
    for o in [o for o in p['head'].children if o.type == 'MESH' and o.data.materials[0].name.startswith('#ffcfae')]:
        o.hide_render = True; o['bo'] = True; o.scale = (0, 0, 0)
    p['lip'].data.bevel_depth = .027
    p['grin'] = _grin(p['head'])
    p['skin'] = next(o for o in p['head'].children if o.type == 'MESH')              # quả đầu: đổi màu khi giận
    p['joy'] = [C.line_('cuoi', p['head'], ((s*.19-.09, -.53, .43), (s*.19, -.545, .53), (s*.19+.09, -.53, .43)), .024) for s in (-1, 1)]
    p['teeth'] = C.ball('#ffffff', (.26, .05, .09), p['head'], (0, -.5, .22), line=.018, emit=.6)
    for b in p['brows']: b.scale = (.26, .065, .06)
    if who == 'hung':                                                                # ria to và cầu vai
        for s in (-1, 1):
            o = C.ball('#2b1d14', (.34, .12, .15), p['head'], (s*.15, -.53, .27), line=.012); o.rotation_euler.y = s*.3
            C.ball('#ffce3a', (.3, .26, .14), p['root'], (s*.36, 0, 1.42), line=.014, emit=.3)
    p['props'] = {}
    return p

def rod(parent, a, b, r, col):
    cu = bpy.data.curves.new('can', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co = (*a, 1); sp.points[1].co = (*b, 1); cu.materials.append(C.mat(col, .7, .1))
    o = bpy.data.objects.new('can', cu); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o

def prop_make(kind, root):
    """đạo cụ dựng quanh gốc (bàn tay cầm)"""
    e = C.empty('dao', root, (0, 0, 0))
    if kind == 'stop':                                      # biển cấm đi đều
        rod(e, (0, 0, -.35), (0, 0, .75), .04, '#8a5a30')
        _cone('#e8352b', e, (0, 0, 1.12), .44, .44, .08).rotation_euler.x = math.pi/2
        _cone('#ffffff', e, (0, -.06, 1.12), .33, .33, .03, line=0).rotation_euler.x = math.pi/2
        C.ball('#1d1410', (.3, .03, .22), e, (0, -.09, 1.12), line=0)
        rod(e, (-.22, -.12, 1.34), (.22, -.12, .9), .045, '#e8352b')
    elif kind == 'flag':
        rod(e, (0, 0, -.3), (0, 0, .9), .035, '#8a5a30')
        C.ball('#2f86ff', (.62, .06, .38), e, (.32, 0, .72), emit=.25)
    elif kind == 'drum':
        _cone('#d23a34', e, (0, 0, 0), .3, .3, .34); _cone('#f4ecd8', e, (0, 0, .19), .31, .31, .04, line=.012)
    elif kind == 'eat':
        C.ball('#e0a050', (.46, .2, .2), e, (0, -.08, .02), emit=.1)
    elif kind == 'map':
        C.ball('#f6ecd2', (.82, .05, .5), e, (0, 0, 0), emit=.25)
        for dz in (.08, -.05): rod(e, (-.28, -.05, dz), (.24, -.05, dz-.04), .014, '#c8553d')
    elif kind == 'baton':
        rod(e, (0, 0, -.22), (0, 0, .62), .035, '#f4ecd8'); C.ball('#ffce3a', (.2, .2, .2), e, (0, 0, .68), emit=.4)
    return e

def rings(key):
    out = []
    for j in range(3):
        cu = bpy.data.curves.new('gon', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .045
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(3); sp.use_cyclic_u = True
        for k, pt in enumerate(sp.bezier_points):
            a = k*math.pi/2; pt.co = (math.cos(a), math.sin(a), 0); pt.handle_left_type = pt.handle_right_type = 'AUTO'
        cu.materials.append(C.mat('#eaf8ff', .5, .6))
        o = bpy.data.objects.new('gon', cu); bpy.context.scene.collection.objects.link(o); out.append(o)
    return out
RINGS = {}

def tree_hide(o, hide):
    o.hide_render = hide; o.hide_viewport = hide
    for c in o.children: tree_hide(c, hide)

def pair(x, y, z): return ((x*.8+.08, y*.4, z*.5+.22), (x, y, z))

def moves(act, t, phase):
    """(tay, chân, nghiêng người, nhún) cho một hành động"""
    w = math.tau*STEP*t+phase*3
    def leg(a, lift, reach):
        y = -reach*math.sin(a); z = .09+lift*max(0.0, math.cos(a))
        return ((.17, y*.6-.12*max(0.0, math.cos(a)), .42+(z-.09)*.6), (.19, y, z))
    def swing(a, amp, up=0.0): return ((.44, amp*.5*math.sin(a), .14+up*.3), (.46, amp*math.sin(a), -.14+up))
    arms, legs, lean, hop = ('down', 'down'), ('stand', 'stand'), 0.0, 0.0
    if act == 'walk':
        arms, legs, hop = (swing(w, .34), swing(w+math.pi, .34)), (leg(w, .2, .26), leg(w+math.pi, .2, .26)), .05*abs(math.sin(w))
    elif act in ('march', 'drum', 'baton'):
        legs, hop = (leg(w, .42, .3), leg(w+math.pi, .42, .3)), .07*abs(math.sin(w))
        arms = (swing(w, .55, .2), swing(w+math.pi, .55, .2))
        if act == 'drum': arms = (((.5, -.2, .2), (.2, -.5, .2+.16*math.sin(w*2))), ((.5, -.2, .2), (.2, -.5, .2-.16*math.sin(w*2))))
        if act == 'baton': arms = (arms[0], ((.52, -.1, .66), (.5+.2*math.sin(w), -.2, 1.15+.15*math.cos(w))))
    elif act == 'stop': arms, lean = ('down', ((.34, -.4, .5), (.3, -.85, .72))), .08
    elif act == 'flag': arms = ('hips', ((.54, 0, .66), (.62+.2*math.sin(t*7), -.05, 1.15)))
    elif act == 'hop': arms, hop, legs = ('up', 'up'), .4*abs(math.sin(math.pi*2.2*t+phase)), ('bent', 'bent')
    elif act == 'map': arms, lean = ('hold', 'hold'), .12
    elif act == 'eat': arms, lean = ('down', 'face'), .04*math.sin(t*9)
    elif act == 'drag': arms, legs, lean = ('back', 'back'), ('knock', 'step'), .3
    elif act == 'cross': arms = ('cross', 'cross')
    elif act == 'recoil': arms, legs, lean = ('wide', 'wide'), ('back', 'step'), -.22
    elif act == 'point': arms, lean = ('hips', 'point'), .1
    elif act == 'jump': arms, legs, hop = ('cheer', 'cheer'), ('bent', 'kick'), .5*abs(math.sin(math.pi*2.0*t+phase*2))
    elif act == 'laugh': arms, lean, hop = ('hips', 'hips'), -.2+.05*math.sin(t*14), .04*abs(math.sin(t*11))
    elif act == 'rally': arms, lean = ('hips', ((.52, -.2, .66), (.5, -.3, 1.2+.18*math.sin(t*10)))), -.08
    elif act == 'sit': legs, arms = (((.2, -.42, .62), (.2, -.78, .42+.15*math.sin(t*4))),)*2, (((.46, -.1, .5), (.5, -.14, .8)),)*2
    elif act == 'push': arms, legs, lean = (((.34, -.42, .42), (.28, -.82, .42)),)*2, ('step', 'back'), .24
    elif act == 'swim': arms = (swing(t*8, .6, .55), swing(t*8+2, .6, .55))
    elif act == 'fall': arms, legs = ((pair(.9+.1*math.sin(t*12), -.1, .9+.2*math.sin(t*9)),)*2), ('splay', 'kick')
    else: hop = .012*math.sin(t*3+phase)
    return arms, legs, lean, hop

MOOD = {'flat': 'flat', 'happy': 'happy', 'joy': 'happy', 'shock': 'shock', 'angry': 'angry', 'strain': 'angry', 'worry': 'worry', 'doubt': 'worry', 'smug': 'smug'}

_loud = {}
def loud(t):
    for i in range(P.N):
        if P.START[i] <= t < P.START[i]+P.DUR[i]:
            if i not in _loud:
                w = wave.open(str(pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep01'/'voice'/f's{i:02d}.wav'))
                _loud[i] = (np.frombuffer(w.readframes(w.getnframes()), np.int16)/32768.0, w.getframerate())
            s, sr = _loud[i]; n = int((t-P.START[i])*sr); s = s[max(0, n-1000):n+1000]
            return float(np.sqrt((s**2).mean())) if len(s) else 0.0
    return 0.0

CAST = {}
def update(f, t, eye, tgt, fov):
    seen, count = set(), {}
    fwd = (Vector(tgt)-Vector(eye)).normalized()
    for a in P.actors(t):
        who = a['who']; n = count.get(who, 0); count[who] = n+1
        key = (who, n)
        if key not in CAST: CAST[key] = make(who, n)
        p = CAST[key]; seen.add(key)
        act, pos, h = a['act'], Vector(a['pos']), a['h']
        arms, legs, lean, hop = moves(act, t, a['phase'])
        expr = a['expr']
        C.face(p, MOOD.get(expr, 'flat'))
        arc = expr in ('happy', 'joy'); red = expr == 'angry'
        for o in p['eyes']: o.hide_render = arc
        for o in p['joy']: o.hide_render = not arc
        p['skin'].data.materials[0] = C.mat('#ff9a86', .55, .4) if red else C.mat('#fff6ea', .55, .52)
        blink = (t*.8+a['phase']*3+n) % 3.4 < .12
        big = 1.6 if expr == 'shock' else 1.38
        for e in p['eyes']: e.scale = (big, 1, .18 if blink else big)
        mouth = a['mouth'] or (('open' if loud(t) > .09 else 'half' if loud(t) > .035 else 'flat') if a['talk'] else 'flat')
        if mouth != 'flat':
            p['mouth'].hide_render = False; p['lip'].hide_render = True
            p['mouth'].scale = (1.3 if mouth == 'open' else 1.1, 1, 4.2 if mouth == 'open' else 2.0)
        # quay mặt: mặc định về máy quay; đang đi thì xoay theo hướng đi (bờ đông) như bản 2D
        to = Vector(eye)-pos; yaw = math.atan2(to.x, -to.y)
        turn = a['turn']
        if turn is None:
            turn = 0.0
            if act in ('march', 'walk', 'drum', 'baton'):
                q0, q1 = P.project(tuple(pos), eye, tgt, fov), P.project((pos.x+1, pos.y, pos.z), eye, tgt, fov)
                if q0 and q1: turn = max(-1.0, min(1.0, (q1[0]-q0[0])/(h*q0[3]*.25)))
        yaw += turn*math.radians(32)
        R.pose(p, '_', arms, legs, lean+a['lean']*0, 0.02*math.sin(t*2+a['phase']), 0.0)
        k = h/2.7
        base = pos+Vector((0, 0, hop*k))
        if a['wet']: base.z = -37.0-h*(.40+.02*math.sin(t*5+a['phase']*9))
        q = Quaternion((0, 0, 1), yaw)
        if a['lean']:                                                                 # ngã, nhào: xoay quanh giữa người, trong mặt phẳng màn hình
            q = Quaternion(fwd, a['lean']) @ q
            base = base+Vector((0, 0, h*.5))-q @ Vector((0, 0, h*.5))
        p['root'].rotation_mode = 'QUATERNION'; p['root'].rotation_quaternion = q
        p['root'].location = base; p['root'].scale = (k, k, k)
        for o in [p['root']]+list(p['root'].children_recursive): o.hide_viewport = False; o.hide_render = False if o.name.split('.')[0] not in ('cau', 'moi', 'cuoi') else o.hide_render
        C.face(p, MOOD.get(expr, 'flat'))
        for o in p['eyes']: o.hide_render = arc
        for o in p['joy']: o.hide_render = not arc
        p['teeth'].hide_render = not (red and mouth == 'flat')
        if p['teeth'].hide_render is False: p['lip'].hide_render = True; p['mouth'].hide_render = True
        smile = arc and act not in ('eat',) and mouth != 'half'
        for o in p['grin']: o.hide_render = not smile
        if smile: p['lip'].hide_render = True; p['mouth'].hide_render = True
        if mouth != 'flat' and not smile: p['mouth'].hide_render = False; p['lip'].hide_render = True; p['mouth'].scale = (1.5 if mouth == 'open' else 1.2, 1, 4.6 if mouth == 'open' else 2.2)
        # đạo cụ theo hành động
        h0, h1 = p['hands_at']
        where = {'stop': h1, 'flag': h1, 'baton': h1, 'eat': h1, 'drum': Vector((0, -.55, 1.05)), 'map': (h0+h1)/2}
        if act in where:
            if act not in p['props']: p['props'][act] = prop_make(act, p['root'])
            p['props'][act].location = where[act]
        for name, o in p['props'].items(): tree_hide(o, name != act)
        # gợn nước quanh người đang ở dưới sông
        if a['wet']:
            if key not in RINGS: RINGS[key] = rings(key)
            for j, o in enumerate(RINGS[key]):
                u = (t*.9+j/3) % 1; r = k*(.5+1.1*u)
                o.location = (pos.x, pos.y, -36.96); o.scale = (r, r, 1-.8*u); o.hide_render = o.hide_viewport = False
        elif key in RINGS:
            for o in RINGS[key]: o.hide_render = o.hide_viewport = True
    for key, p in CAST.items():
        if key not in seen:
            tree_hide(p['root'], True)
            for o in RINGS.get(key, ()): o.hide_render = o.hide_viewport = True
