"""Bối cảnh chi tiết dùng chung (chạy trong xưởng `xuong.py`, được exec nên dùng sẵn box/cyl/ball/prop/C).
Khác bối cảnh cũ: đồ nền KHÔNG viền đậm (viền chỉ dành cho nhân vật), vật liệu có vân và hoạ tiết, kiến trúc thật
(tủ có cánh và tay nắm, gạch ốp, rèm, cửa sổ nhìn ra ngoài), có đèn trong phòng."""

_vl = {}


def _rgb(c): return C.lin(c)


def vat_lieu(ten, a, b=None, kieu='tron', ti=1.0, nham=.75, sang=0.0):
    """kieu: tron | van_go | gach | soc | caro | vua (tường trát)"""
    if ten in _vl: return _vl[ten]
    m = bpy.data.materials.new(ten); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; noi = nt.links.new
    bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = nham
    if 'Specular IOR Level' in bs.inputs: bs.inputs['Specular IOR Level'].default_value = .28
    mau = None
    geo = N('ShaderNodeNewGeometry')                                     # toạ độ thế giới: hoạ tiết không méo theo cỡ khối
    def doi(sc, xoay=(0, 0, 0)):
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; mp.inputs['Rotation'].default_value = xoay
        noi(geo.outputs['Position'], mp.inputs['Vector']); return mp.outputs['Vector']
    def tron_(fac, c1, c2):
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'
        noi(fac, x.inputs['Factor']); x.inputs['A'].default_value = _rgb(c1); x.inputs['B'].default_value = _rgb(c2); return x.outputs['Result']
    if kieu == 'van_go':
        n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2*ti; n.inputs['Detail'].default_value = 6; noi(doi((.6, 9, 9)), n.inputs['Vector'])
        r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .35; r.inputs['From Max'].default_value = .68; noi(n.outputs['Fac'], r.inputs['Value'])
        mau = tron_(r.outputs['Result'], a, b)
    elif kieu == 'gach':                                                  # gạch ốp tường: mặt đứng theo X-Z
        t = N('ShaderNodeTexBrick'); noi(doi((1, 1, 1), (math.pi/2, 0, 0)), t.inputs['Vector'])
        t.inputs['Color1'].default_value = _rgb(a); t.inputs['Color2'].default_value = _rgb(b); t.inputs['Mortar'].default_value = _rgb('#e9e2d4')
        t.inputs['Scale'].default_value = ti; t.inputs['Mortar Size'].default_value = .012; t.inputs['Brick Width'].default_value = .36; t.inputs['Row Height'].default_value = .18
        mau = t.outputs['Color']
    elif kieu in ('soc', 'caro'):
        sep = N('ShaderNodeSeparateXYZ'); noi(geo.outputs['Position'], sep.inputs[0])
        def vach(truc):
            mm = N('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = ti; noi(sep.outputs[truc], mm.inputs[0])
            fr = N('ShaderNodeMath'); fr.operation = 'FRACT'; noi(mm.outputs[0], fr.inputs[0])
            gt = N('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .5; noi(fr.outputs[0], gt.inputs[0]); return gt.outputs[0]
        if kieu == 'soc': mau = tron_(vach(0), a, b)
        else:
            cg = N('ShaderNodeMath'); cg.operation = 'ADD'; noi(vach(0), cg.inputs[0]); noi(vach(1), cg.inputs[1])
            nua = N('ShaderNodeMath'); nua.operation = 'MULTIPLY'; nua.inputs[1].default_value = .5; noi(cg.outputs[0], nua.inputs[0])
            mau = tron_(nua.outputs[0], a, b)
    elif kieu == 'vua':
        n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .9*ti; n.inputs['Detail'].default_value = 8; noi(geo.outputs['Position'], n.inputs['Vector'])
        mau = tron_(n.outputs['Fac'], a, b)
    if mau: noi(mau, bs.inputs['Base Color'])
    else: bs.inputs['Base Color'].default_value = _rgb(a)
    if sang:
        bs.inputs['Emission Color'].default_value = _rgb(a); bs.inputs['Emission Strength'].default_value = sang
    _vl[ten] = m
    return m


def khoi(vl, size, loc, bevel=.04, rot=(0, 0, 0)):
    o = box('#888888', size, loc, line=0, rot=rot, bevel=bevel); o.data.materials[0] = vl; return o


def tru(vl, r, h, loc, r2=None, rot=(0, 0, 0)):
    o = cyl('#888888', r, h, loc, line=0, r2=r2, rot=rot); o.data.materials[0] = vl; return o


def cau(vl, size, loc):
    o = ball('#888888', size, loc, line=0); o.data.materials[0] = vl; return o


def rem(vl, x, y, z0, z1, rong, song=5):
    """rèm buông có nếp"""
    bm = bmesh.new(); n = 48; hang = []
    for i in range(n+1):
        u = i/n; dx = (u-.5)*rong; dy = math.sin(u*song*math.tau)*.09
        hang.append((bm.verts.new((dx*.8, dy*.6, z1)), bm.verts.new((dx, dy, z0))))
    for p, q in zip(hang, hang[1:]): bm.faces.new((p[0], q[0], q[1], p[1]))
    me = bpy.data.meshes.new('rem'); bm.to_mesh(me); bm.free(); me.materials.append(vl)
    for f in me.polygons: f.use_smooth = True
    o = bpy.data.objects.new('rem', me); SC.collection.objects.link(o); o.location = (x, y, 0); return o


def den(x, y, z, watt, mau, kieu='POINT', co=.3, huong=None):
    l = bpy.data.lights.new('d', kieu); l.energy = watt; l.color = C.lin(mau)[:3]
    if kieu == 'AREA': l.size = co
    else: l.shadow_soft_size = co
    o = bpy.data.objects.new('d', l); SC.collection.objects.link(o); o.location = (x, y, z)
    if huong: o.rotation_euler = huong
    return o


PH = pathlib.Path(os.environ.get('ASSETS_3D', pathlib.Path.home()/'tdk_work'/'assets_3d'))/'polyhaven'


def pbr(ten, bo, ti=.5, nhuom=(1, 1, 1), nham=1.0, noi=.5):
    """vật liệu ảnh thật (Poly Haven, CC0): màu, độ nhám, gồ; chiếu theo toạ độ thế giới"""
    if ten in _vl: return _vl[ten]
    m = bpy.data.materials.new(ten); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    bs = nt.nodes['Principled BSDF']
    geo = N('ShaderNodeNewGeometry'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (ti,)*3
    L(geo.outputs['Position'], mp.inputs['Vector'])
    def anh(f, mau=True):
        n = N('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(PH/bo/f), check_existing=True); n.projection = 'BOX'; n.projection_blend = .2
        if not mau: n.image.colorspace_settings.name = 'Non-Color'
        L(mp.outputs['Vector'], n.inputs['Vector']); return n.outputs['Color']
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1
    L(anh('Diffuse.jpg'), x.inputs['A']); x.inputs['B'].default_value = (*nhuom, 1); L(x.outputs['Result'], bs.inputs['Base Color'])
    r = N('ShaderNodeMath'); r.operation = 'MULTIPLY'; r.inputs[1].default_value = nham; L(anh('Rough.jpg', False), r.inputs[0]); L(r.outputs[0], bs.inputs['Roughness'])
    nm = N('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = noi; L(anh('nor_gl.jpg', False), nm.inputs['Color']); L(nm.outputs['Normal'], bs.inputs['Normal'])
    _vl[ten] = m
    return m


def mo_hinh(ten, loc, s=1.6, yaw=0.0):
    """đặt một mô hình Poly Haven; s: đơn vị cảnh trên mỗi mét, có thể là (x, y, z)"""
    truoc = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(PH/ten/(ten+'.gltf')))
    moi = [o for o in bpy.data.objects if o not in truoc]
    e = bpy.data.objects.new(ten, None); SC.collection.objects.link(e)
    for o in moi:
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler.z = yaw; e.scale = (s,)*3 if isinstance(s, (int, float)) else s
    return e


def bep_dep(x):
    """phòng ăn nhìn vào góc: tường trái (x-4.7) có cửa sổ thật đón nắng, tường sau (y 3.8) có lối sang phòng bên"""
    san = pbr('san_go', 'wood_floor', .28, (.95, .86, .76), .8, .7)
    tuong = pbr('tuong_kem', 'painted_plaster_wall', .3, (.93, .80, .62), 1.0, .6)
    xanh_t = pbr('tuong_xanh', 'painted_plaster_wall', .3, (.46, .60, .55), 1.0, .6)
    trang_t = pbr('tran', 'painted_plaster_wall', .3, (.9, .87, .82), 1.0, .4)
    go = pbr('go_nau', 'wood_table_001', .55, (.78, .62, .48), .9, .5)
    gach = vat_lieu('gach_op2', '#b9c9bd', '#a5b9ad', 'gach', .8, .22)
    trang = vat_lieu('son_trang', '#e9e2d2', nham=.4); da = vat_lieu('mat_da', '#d8d2c6', nham=.22); toi = vat_lieu('toi', '#2b2627', nham=.4)
    khan = vat_lieu('khan2', '#efe3cc', '#a8493c', 'caro', 3.2, .95); vai = vat_lieu('rem2', '#d8cbb0', '#cdbd9c', 'soc', 7.0, .95)
    vai.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .95
    xanh_g = vat_lieu('gom2', '#3d6470', nham=.18); su = vat_lieu('su2', '#ece6da', nham=.15)

    khoi(san, (18, 16, .2), (x, -3.4, -.1), bevel=0)
    # tường trái, khoét cửa sổ y 0..2.6, z 1.6..4.5
    T_ = x-4.7
    khoi(xanh_t, (.3, 9.8, 7), (T_, -4.9, 3.5), bevel=0); khoi(xanh_t, (.3, 1.2, 7), (T_, 3.2, 3.5), bevel=0)
    khoi(xanh_t, (.3, 2.6, 1.6), (T_, 1.3, .8), bevel=0); khoi(xanh_t, (.3, 2.6, 2.5), (T_, 1.3, 5.75), bevel=0)
    for dz in (1.6, 4.5): khoi(trang, (.46, 2.8, .14), (T_, 1.3, dz), bevel=.15)
    for dy in (0, 1.3, 2.6): khoi(trang, (.16, .1, 2.9), (T_, dy, 3.05), bevel=.2)
    khoi(trang, (.14, 2.6, .08), (T_, 1.3, 3.45), bevel=.2); khoi(go, (.55, 2.9, .12), (T_+.3, 1.3, 1.55), bevel=.15)
    for dy in (-.45, 3.05): o = rem(vai, 0, 0, 1.0, 4.9, 1.0, 5); o.location = (T_+.38, dy, 0); o.rotation_euler.z = math.pi/2
    tru(toi, .035, 4.3, (T_+.42, 1.3, 4.95), rot=(math.pi/2, 0, 0))
    for k in range(14):
        o = cau(vat_lieu('tan'+str(k % 3), ('#6f9a4a', '#87ad55', '#557d3c')[k % 3], sang=.35), (1.2, 1.2, 1.1), (T_-4.5-rnd.uniform(0, .6), -1+k*.36, 1.3+rnd.uniform(0, .9))); o.visible_shadow = False
    for dy, cao, rong, mau in ((2.6, 2.6, 2.2, '#e8cfa6'), (5.6, 3.2, 2.0, '#d9a98a')):
        for o in (khoi(vat_lieu('ng'+mau, mau, sang=.35), (.6, rong, cao), (T_-8, dy, cao/2), bevel=.04), khoi(vat_lieu('mai', '#a8503c', sang=.25), (.8, rong+.3, .3), (T_-8, dy, cao+.1), bevel=.3),
                  khoi(vat_lieu('ocua', '#5d7f99', sang=.3), (.05, .5, .6), (T_-7.68, dy-.4, cao*.55), bevel=.1)): o.visible_shadow = False
    # tường sau, lối sang phòng bên x -3.7..-2.0
    Y = 3.8
    khoi(tuong, (1.1, .3, 7), (x-4.15, Y, 3.5), bevel=0); khoi(tuong, (1.7, .3, 2.6), (x-2.75, Y, 5.7), bevel=0); khoi(tuong, (8.4, .3, 7), (x+2.3, Y, 3.5), bevel=0)
    khoi(tuong, (.3, 14, 7), (x+6.5, -3.0, 3.5), bevel=0)
    for dx in (-3.66, -1.94): khoi(go, (.14, .4, 4.45), (x+dx, Y, 2.22), bevel=.15)
    khoi(go, (1.86, .4, .14), (x-2.8, Y, 4.45), bevel=.15)
    khoi(san, (2.4, 3.4, .2), (x-2.8, 5.6, -.1), bevel=0); khoi(pbr('hanh_lang', 'painted_plaster_wall', .3, (.95, .68, .45)), (2.6, .2, 7), (x-2.8, 7.3, 3.5), bevel=0)
    for s in (-1, 1): khoi(tuong, (.2, 3.4, 7), (x-2.8+s*1.2, 5.6, 3.5), bevel=0)
    mo_hinh('drawer_cabinet', (x-3.15, 6.9, 0), 1.45); mo_hinh('hanging_picture_frame_02', (x-2.5, 7.17, 3.7), 1.5)
    den(x-2.6, 5.6, 4.2, 90, '#ffbf78', co=.3)
    khoi(go, (8.4, .14, .24), (x+2.3, 3.6, .12), bevel=.2); khoi(go, (.16, 14, .24), (T_+.23, -3.2, .12), bevel=.2)
    # trần và dầm
    khoi(trang_t, (11.6, 12, .2), (x+.9, -1.9, 6.4), bevel=0)
    for yy in (2.6, .2, -2.2): khoi(go, (11.6, .28, .3), (x+.9, yy, 6.16), bevel=.12)
    # dãy bếp
    khoi(gach, (6.2, .06, 1.65), (x+1.9, 3.62, 2.2), bevel=0)
    go_tu = pbr('go_tu2', 'wood_table_001', .7, (1.9, 1.6, 1.2), .8, .4); dong = vat_lieu('dong2', '#c9984a', nham=.2)
    khoi(toi, (6.1, .8, .14), (x+1.75, 3.2, .07), bevel=.1)
    for k in range(5):
        a = x-.69+k*1.22
        khoi(go_tu, (1.2, .9, 1.18), (a, 3.14, .73), bevel=.03)
        khoi(go_tu, (1.04, .06, .26), (a, 2.67, 1.14), bevel=.2); khoi(dong, (.3, .05, .045), (a, 2.6, 1.14), bevel=.4)
        khoi(go_tu, (1.04, .06, .72), (a, 2.67, .58), bevel=.12); khoi(go_tu, (.82, .04, .5), (a, 2.63, .58), bevel=.2)
        khoi(dong, (.045, .05, .24), (a+(.36 if k % 2 == 0 else -.36), 2.59, .62), bevel=.4)
    khoi(da, (6.2, 1.1, .12), (x+1.75, 3.05, 1.38), bevel=.2)
    mo_hinh('vintage_electric_kettle', (x-.6, 3.05, 1.44), 1.7, .5); mo_hinh('pot_enamel_01', (x+1.35, 2.95, 1.44), 2.1, .3)
    mo_hinh('brass_pot_01', (x+2.25, 3.05, 1.44), 1.7); mo_hinh('wicker_basket_01', (x+3.2, 3.0, 1.44), 1.7, .2)
    for k in range(3): mo_hinh('food_apple_01', (x+3.0+k*.2, 2.98, 1.55), 2.0, k)
    mo_hinh('ceramic_vase_01', (x+4.0, 3.15, 1.44), 1.7)
    for zz in (3.35, 4.35):
        khoi(go, (3.6, .5, .09), (x+1.0, 3.42, zz), bevel=.2)
        for dx in (-.7, 2.7): khoi(toi, (.06, .4, .3), (x+dx, 3.48, zz-.18), bevel=.2)
    for k, ten in enumerate(('ceramic_vase_03', 'brass_pot_01', 'ceramic_vase_01', 'potted_plant_04', 'wooden_bowl_01', 'ceramic_vase_03')):
        mo_hinh(ten, (x-.45+k*.56, 3.4, 3.4), 1.5 if ten != 'potted_plant_04' else 2.3, k*.7)
    for k in range(7):
        tru(xanh_g if k % 3 else su, .17, .13, (x-.4+k*.47, 3.4, 4.47), r2=.22)
    mo_hinh('painted_wooden_cabinet_02', (x+5.45, 3.0, 0), 1.6, -.25)
    tru(go, .46, .1, (x-1.62, 3.6, 4.7), rot=(math.pi/2, 0, 0)); tru(su, .38, .04, (x-1.62, 3.53, 4.7), rot=(math.pi/2, 0, 0))
    khoi(toi, (.04, .02, .27), (x-1.62, 3.5, 4.81), bevel=0); khoi(toi, (.19, .02, .04), (x-1.54, 3.5, 4.7), bevel=0)
    for k in range(12): cau(toi, (.035, .02, .035), (x-1.62+math.sin(k*.5236)*.31, 3.5, 4.7+math.cos(k*.5236)*.31))
    for a, z, rong, cao in ((3.85, 3.95, 1.05, 1.3), (4.95, 4.6, .8, .65)):
        khoi(go, (rong, .09, cao), (x+a, 3.6, z), bevel=.12); khoi(su, (rong-.14, .03, cao-.14), (x+a, 3.54, z), bevel=0)
        khoi(vat_lieu('t_troi', '#a9cfdc'), (rong-.3, .02, cao-.3), (x+a, 3.52, z), bevel=0)
        khoi(vat_lieu('t_doi', '#7fa35c'), (rong-.3, .02, (cao-.3)*.34), (x+a, 3.5, z-(cao-.3)*.33), bevel=0)
        for k, c in enumerate(('#3d6470', '#a8493c', '#c9992f')):
            cx = x+a+(k-1)*(rong-.3)*.26; cz = z-cao*.1+(0, .05, -.06)[k]*cao
            cau(vat_lieu('t_ao'+str(k), c), (.15, .03, .28), (cx, 3.47, cz-.05)); cau(vat_lieu('t_mat', '#f0e2cc'), (.13, .03, .13), (cx, 3.46, cz+.14))
    mo_hinh('hanging_picture_frame_03', (x+3.2, 3.62, 5.0), 1.6)
    mo_hinh('brass_pan_01', (x+3.0, 3.56, 2.55), 1.7)
    # cây, tủ thấp dưới cửa sổ
    mo_hinh('potted_plant_02', (x-3.9, 2.9, 0), 2.0); mo_hinh('potted_plant_01', (x-3.75, -1.6, 0), 1.9, 1.0)
    mo_hinh('potted_plant_04', (T_+.3, .6, 1.62), 2.2); mo_hinh('ceramic_vase_03', (T_+.3, 2.1, 1.62), 1.3)
    mo_hinh('potted_plant_01', (x+5.6, -.2, 0), 1.7, 2.0)
    # đèn thả
    mo_hinh('modern_ceiling_lamp_01', (x-.1, .5, 3.75), 2.4)
    den(x-.1, .5, 4.3, 210, '#ffc88a', co=.3)
    den(x+1.0, -5.5, 4.8, 300, '#ffe9d2', 'AREA', 5.0, (math.radians(72), 0, 0))     # ánh hắt mềm từ phía máy
    den(x+2.0, 2.2, 5.3, 110, '#ffd9ad', co=.6)
    # bàn ăn, khăn, đồ ăn
    mo_hinh('wooden_table_02', (x, .15, 0), (3.0, 2.3, 1.42))
    khoi(khan, (1.15, 1.66, .02), (x, .15, 1.15), bevel=.2); khoi(khan, (1.15, .02, .26), (x, -.69, 1.03), bevel=.2)
    tru(xanh_g, .34, .24, (x, .1, 1.28), r2=.48); tru(vat_lieu('canh2', '#c9661f', nham=.08), .43, .02, (x, .1, 1.395))
    for k in range(10):
        cau(vat_lieu('hanh', '#5d8a35', nham=.4) if k % 3 else vat_lieu('ot', '#b0322a', nham=.3), (.1, .08, .035), (x+rnd.uniform(-.28, .28), .1+rnd.uniform(-.22, .22), 1.41))
    for a in (-1.12, 1.12):
        tru(su, .34, .03, (x+a, -.3, 1.17)); tru(xanh_g, .14, .19, (x+a, -.3, 1.28), r2=.23); cau(su, (.38, .38, .19), (x+a, -.3, 1.37))
        for dy in (-.06, .06): tru(go, .013, .76, (x+a+.45+dy*.5, -.3, 1.17), rot=(math.pi/2, 0, .08))
        tru(vat_lieu('coc2', '#d9b25a', nham=.06), .1, .27, (x+a*1.36, .42, 1.29), r2=.125)
    tru(su, .3, .05, (x+.82, .5, 1.18))
    for k in range(5): cau(vat_lieu('thit2', '#7a3d22', nham=.22), (.19, .15, .11), (x+.82+math.cos(k*1.3)*.12, .5+math.sin(k*1.3)*.11, 1.25+(k == 4)*.09))
    mo_hinh('wooden_bowl_01', (x-.72, .55, 1.15), 2.1)
    mo_hinh('food_pomegranate_01', (x-.85, .55, 1.23), 2.0); mo_hinh('food_apple_01', (x-.62, .5, 1.22), 2.2, 1); mo_hinh('food_apple_01', (x-.7, .7, 1.22), 2.2, 2)
    # ghế, thảm
    for ten, loc, co_, quay in (('painted_wooden_chair_01', (x-1.3, 1.75, 0), 1.7, 0), ('painted_wooden_chair_01', (x+1.3, 1.75, 0), 1.7, 0), ('painted_wooden_chair_02', (x+3.1, -.3, 0), 1.45, -1.9)):
        for o in mo_hinh(ten, loc, co_, quay).children_recursive:
            for khe in getattr(o, 'material_slots', []): khe.material = go_tu
    tru(vat_lieu('tham2', '#b9a488', '#a58f74', 'caro', 1.6, 1.0), 2.8, .025, (x, .1, .013))


_anh_sang = light
def light(place):
    """nắng rọi từ cửa sổ bên trái: hướng và độ mạnh riêng cho phòng ăn"""
    _anh_sang(place)
    if place != 'bepdep': return
    s.rotation_euler = (math.radians(0), math.radians(-50), math.radians(-15)); sun.energy = 8.0; sun.angle = .02
    bg.inputs['Strength'].default_value = .55; bg.inputs['Color'].default_value = C.lin('#f2e2d0'); rim.energy = .8
    SC.view_settings.exposure = 0.0
