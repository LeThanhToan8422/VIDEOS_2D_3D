import os
exec(compile((HERE/'boi_canh.py').read_text('utf-8'), str(HERE/'boi_canh.py'), 'exec'))
X['bepdep'] = 900
bep_dep(900)
MOOD['bepdep'] = ('#ffd9a0', 6.0, 35, '#c9d4ea', .7, '#bfe0f2')
ee.fast_gi_method = 'GLOBAL_ILLUMINATION'; ee.taa_render_samples = 64; ee.fast_gi_distance = 6.0
SC.view_settings.view_transform = 'Standard'; SC.view_settings.exposure = -.05; SC.view_settings.gamma = 1.0

DUA = [khoi(vat_lieu('dua', '#d9b27a', nham=.4), (1, .028, .028), (-900, 0, 0), bevel=.3) for _ in range(2)]
MIENG = cau(vat_lieu('mieng', '#8a4a2a', nham=.3), (.24, .18, .15), (-900, 0, 0))
def _canh(f, eye, tgt, lens):
    f.act('me', 1.25, 1.2, yaw=-.5, mood='laugh', arms=('point', 'hips'), lean=.16)
    f.act('bap', -1.2, 1.15, .3, yaw=.55, mood='smug', arms=('down', 'down'))
    bpy.context.view_layer.update()
    tay = P['me']['hands'][0].matrix_world @ Vector((0, 0, -.14))
    dich = Vector((f.x-.5, -.25, 1.68)); truc = dich-tay; dai = truc.length
    for k, o in enumerate(DUA):
        o.location = tay+truc*.5+Vector((0, 0, (k-.5)*.07*(1))); o.scale = (dai, 1, 1); o.rotation_euler = truc.to_track_quat('X', 'Z').to_euler()
    MIENG.location = dich
    P['me']['mouth'].scale = (1.25, 1, 1.9)
    f.cam(eye, eye, tgt, tgt, lens)

@shot('bepdep')
def rong(f): _canh(f, (2.5, -7.5, 3.1), (-.55, 1.3, 2.1), 33)
@shot('bepdep')
def vua(f): _canh(f, (2.6, -5.0, 2.75), (-.25, 1.0, 1.9), 42)
KIEU['rong'] = KIEU['vua'] = 'dung'
