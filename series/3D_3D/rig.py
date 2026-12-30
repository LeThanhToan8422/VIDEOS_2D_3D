"""Nhân vật có xương (chạy trong Blender): thân, quần áo từ bộ CC0 của Quaternius (poly.pizza), đầu và mặt riêng của series.
Cùng cách gọi với chars3d: person(tên, cỡ) trả dict khớp; pose(p, dáng, tay, chân, nghiêng...) lái xương theo ARMS/LEGS."""
import os, pathlib
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import chars3d as C

ASSETS = pathlib.Path(os.environ.get('ASSETS_3D', pathlib.Path.home()/'tdk_work'/'assets_3d'))/'nhan_vat'
WHITE = '#fff6ea'
# tên -> (file mô hình, màu theo tên vật liệu)
MODEL = {
    'bap':  ('Hoodie_Character_gKLBoRsyKe', {'Purple': '#ff9a1f', 'White': '#f4f1e8', 'LightBlue': '#2f4a7a'}),
    'me':   ('Animated_Woman_nIItLV9nxS', {'LimeGreen': '#2fb59a', 'Brown': '#5a3a6a', 'Red': '#d8605a', 'Gold': '#ffd23f'}),
    'na':   ('Animated_Woman_qJ2gsTUBHL', {'White': '#e84a6f', 'Orange': '#31507a', 'Grey': '#ffffff', 'Brown': '#ffffff'}),
    'bo':   ('Adventurer_5EGWBMpuXq', {'Green': '#6a8f3a', 'LightGreen': '#8fb04a', 'Brown': '#3a3a44', 'Brown2': '#4a4a58', 'Black': '#3a2a20', 'Grey': '#5a5a66', 'Gold': '#ffd23f'}),
    'thay': ('Punk_BTALZymknF', {'Black': '#8a5ac8', 'White': '#fdf6e8', 'LightBlue': '#2d2d38', 'Red': '#e8352b', 'Red_Dark': '#8a5ac8'}),
    'ban1': ('Animated_Woman_qJ2gsTUBHL', {'White': '#ffd23f', 'Orange': '#2fb59a', 'Grey': '#f4f1e8', 'Brown': '#f4f1e8'}),
    'ban2': ('Beach_Character_DojKLcO34E', {'White': '#4a9fe0', 'Red_Dark': '#2b7a3f', 'LightBrown': '#c8603d'}),
}
DROP = ('_Head', 'Icosphere', 'Backpack', 'Sword')          # đầu gốc nhỏ và không biểu cảm: thay bằng đầu của series
WIDE = 1.16                                                 # thân mảnh quá so với đầu to


def _dress(o, color_of, shrink):
    """tô màu phẳng đậm, gộp đỉnh rời để viền không nứt, thêm viền mực"""
    me = o.data
    for i, m in enumerate(me.materials):
        name = m.name.split('.')[0]
        col = WHITE if name == 'Skin' else color_of(name)
        if col is None:
            b = m.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = 0; b.inputs['Roughness'].default_value = .75
            continue
        me.materials[i] = C.mat(col, .75, .35 if name == 'Skin' else .12)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=max(o.dimensions)/shrink*2e-4 if o.dimensions.length else 1e-6)
    bm.to_mesh(me); bm.free()
    if me.has_custom_normals:
        bpy.context.view_layer.objects.active = o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
    for p in me.polygons: p.use_smooth = True
    C.outline(o, .016/shrink)


def body(model, key, color_of, wide_by=WIDE):
    """nhập một thân: color_of(tên lưới, tên vật liệu) -> màu hoặc None (giữ màu gốc)"""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ASSETS/(model+'.glb')))
    new = [o for o in bpy.data.objects if o not in before]
    for o in [o for o in new if o.type == 'MESH' and any(k in o.name for k in DROP)]:
        new.remove(o); bpy.data.objects.remove(o)
    arm = next(o for o in new if o.type == 'ARMATURE')
    arm.animation_data_clear()
    for b in arm.pose.bones: b.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    for o in new:
        if o.type == 'MESH': _dress(o, lambda m, part=o.name: color_of(part, m), o.matrix_world.to_scale().x)
    root = C.empty(key, None, (0, 0, 0))
    wide = C.empty('be', root, (0, 0, 0))
    for o in new:
        if o.parent is None: o.parent = wide
    bpy.context.view_layer.update()
    to_char = wide.matrix_world.inverted() @ arm.matrix_world                        # khung xương -> không gian nhân vật
    wide.scale = (wide_by, wide_by, 1)
    head = C.empty('co', root, (0, 0, 1.5))
    return dict(root=root, head=head, arm=arm, wide=wide, to_char=to_char.copy(), wide_by=wide_by)


def person(who, scale=1.0):
    name, colors = MODEL[who]
    p = body(name, who, lambda part, m: colors.get(m))
    hs, _, leg = C.BUILD[who]
    p['head'].scale = hs
    p['eyes'], p['lids'], p['brows'], p['mouth'], p['lip'] = C.head_build(p['head'], who)
    p['root'].scale = (scale, scale, scale*(1+(leg-1)*.5))
    pose(p, 'idle'); C.face(p, 'flat'); return p


def pose(p, dang='idle', arms=('down', 'down'), legs=('stand', 'stand'), lean=0.0, tilt=0.0, turn=0.0):
    """arms/legs: tên trong ARMS/LEGS hoặc cặp điểm (khuỷu, tay) / (gối, chân). Tính tay toàn bộ, không gọi cập nhật cảnh."""
    named = {'idle': (('down', 'down'), ('stand', 'stand')), 'jump': (('up', 'up'), ('splay', 'splay')), 'walk': (('down', 'hold'), ('step', 'back')),
             'point': (('hips', 'point'), ('stand', 'stand')), 'shock': (('wide', 'wide'), ('splay', 'stand')), 'proud': (('hips', 'hips'), ('stand', 'stand'))}
    if dang in named: arms, legs = named[dang]
    arm, wide = p['arm'], p['wide_by']
    bones, basis = arm.data.bones, {}
    rot = p['to_char'].to_3x3().normalized(); inv = rot.inverted()
    A = lambda v: (inv @ Vector((v[0]/wide, v[1]/wide, v[2]))).normalized()           # hướng trong nhân vật -> trong khung xương
    Q = lambda e: (inv @ Euler(e).to_matrix() @ rot).to_quaternion()

    def base(n):
        b = bones[n]
        return M(b.parent.name) @ b.parent.matrix_local.inverted() @ b.matrix_local if b.parent else b.matrix_local.copy()
    def M(n): return base(n) @ basis.get(n, Matrix())
    def head(n): return M(n).translation
    def turn_bone(n, q):
        m = M(n); h = m.translation
        basis[n] = base(n).inverted() @ Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ m
    def aim(n, child, want): turn_bone(n, (head(child)-head(n)).rotation_difference(A(want)))

    turn_bone('Abdomen', Q((lean, tilt, 0)))
    for i, s in enumerate((-1, 1)):
        side = 'R' if s < 0 else 'L'                                                  # nhìn về -Y: xương .R nằm phía -X
        pa = C.ARMS[arms[i]] if isinstance(arms[i], str) else arms[i]
        elbow, hand = (Vector(v) for v in pa); elbow.x *= s; hand.x *= s
        aim('UpperArm.'+side, 'LowerArm.'+side, elbow-Vector((s*.24, 0, .44)))
        aim('LowerArm.'+side, 'Wrist.'+side, hand-elbow)
        pl = C.LEGS[legs[i]] if isinstance(legs[i], str) else legs[i]
        knee, foot = (Vector(v) for v in pl); knee.x *= s; foot.x *= s
        up, low, ft = 'UpperLeg.'+side, 'LowerLeg.'+side, 'Foot.'+side
        aim(up, low, knee-Vector((s*.14, 0, .76)))
        rest_low = bones[ft].head_local-bones[low].head_local                         # ống chân lúc nghỉ
        now = M(low).to_3x3() @ bones[low].matrix_local.to_3x3().inverted() @ rest_low
        d = A(foot-knee)
        turn_bone(low, now.rotation_difference(d))
        pos = head(low)+d*rest_low.length
        swing = rest_low.normalized().rotation_difference(d)
        basis[ft] = base(ft).inverted() @ Matrix.Translation(pos) @ swing.to_matrix().to_4x4() @ bones[ft].matrix_local.to_3x3().to_4x4()
    for b in arm.pose.bones: b.matrix_basis = basis.get(b.name, Matrix())
    p['hands_at'] = [p['to_char'] @ head('Wrist.'+side) for side in ('R', 'L')]        # toạ độ nhân vật, để cầm đạo cụ
    for v in p['hands_at']: v.x *= wide; v.y *= wide
    neck = p['to_char'] @ head('Neck')
    p['head'].location = (neck.x*wide, neck.y*wide, neck.z-.02)
    p['head'].rotation_euler = (lean*.6, tilt*1.5, turn)
