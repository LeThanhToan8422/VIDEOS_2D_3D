"""Trước tiệm game đầu ngõ: blender -b -P nen_tiem.py -- <thư mục ra> <bo/tiem.json | goc.json> [góc,...]
Mốc dàn cảnh: vỉa hè z=0, mặt tiệm y=1.9 (x -2.9..7), tủ kính giữa x=1.05 nhô ra tới y=1.2, ngõ bên trái x -6.6..-2.9 chạy vào xa theo +y."""
import sys, math, json, pathlib, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import do_nen as D
import bpy
from mathutils import Matrix, Vector

box, lathe, ball, tube, leaf, mesh, rnd = D.box, D.lathe, D.ball, D.tube, D.leaf, D.mesh, D.rnd
WHITE, DARK, GOLD = '#fffaf0', '#2b2f3c', '#f2b530'
FONT = bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')
FLAG = ('#ff4f4f', '#ffd02a', '#2fbf6a', '#2f9ff0', '#ff7fc0', '#ffffff')
CX, F = 1.05, 1.9                                   # giữa tủ kính, mặt tiền


def text(s, x, y, z, size, col, emit=.3, extrude=.02):
    cu = bpy.data.curves.new('f', 'FONT'); cu.body = s; cu.font = FONT; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = extrude
    cu.materials.append(D.mat(col, emit=emit))
    o = bpy.data.objects.new('f', cu); D.SC.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (math.pi/2, 0, 0); return o


def disc(x, y, z, r, h, col, **kw):
    """đĩa quay mặt về máy quay"""
    o = lathe(x, y, z, [(0, 0), (r*.92, 0), (r, h*.3), (r, h), (0, h)], col, **kw); o.rotation_euler = (math.pi/2, 0, 0); return o


def glass_mat(alpha):
    m = bpy.data.materials.new('kinh'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = D.lin('#dff4ff')
    mix = nt.nodes.new('ShaderNodeMixShader'); mix.inputs['Fac'].default_value = alpha
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
    m.surface_render_method = 'BLENDED'; return m


def pane(pts, alpha):
    me = bpy.data.meshes.new('k'); me.from_pydata(pts, [], [tuple(range(len(pts)))]); me.materials.append(glass_mat(alpha))
    o = bpy.data.objects.new('k', me); D.SC.collection.objects.link(o); o.visible_shadow = False


# ---------------------------------------------------------------- máy chơi game
def console(x, y, z, s, body, pixels=True):
    """máy cầm tay nằm ngang, mặt quay -y, tâm (x,y,z), s = bề rộng"""
    k = s/1.8
    def b(x0, x1, z0, z1, y0, y1, col, r=.02, **kw): box(x+x0*k, x+x1*k, y+y0*k, y+y1*k, z+z0*k, z+z1*k, col, r=r*k, **kw)
    b(-.9, .9, -.5, .5, 0, .2, body, r=.2, rough=.18, coat=.6)
    for sg in (-1, 1): b(sg*.9-.14, sg*.9+.14, -.52, .28, .02, .18, body, r=.13, rough=.18, coat=.6)
    b(-.52, .52, -.36, .39, -.03, .02, '#141826', r=.05, rough=.1)
    b(-.46, .46, -.29, .33, -.045, -.02, '#59c8ff', r=0, emit=.75)
    if pixels:                                                        # cảnh trò chơi điểm ảnh
        def px(i, j, col, w=1, h=1, lop=0): b(-.46+i*.046, -.46+(i+w)*.046, -.29+j*.0477, -.29+(j+h)*.0477, -.052-lop*.006, -.045-lop*.006, col, r=0, emit=.9)
        px(0, 0, '#3fbf4a', 20, 3); px(0, 0, '#a8622a', 20, 2, 1)
        for i, j, w in ((2, 10, 4), (3, 11, 2), (13, 9, 5), (14, 10, 3)): px(i, j, '#ffffff', w)
        px(7, 6, '#c9762a', 5); px(8, 6, '#ffd23f', 1, 1, 1); px(10, 6, '#ffd23f', 1, 1, 1)
        px(3, 4, '#2a46c8', 2, 2); px(3, 6, '#ffcf9e', 2, 1); px(3, 7, '#e8362c', 3, 1); px(3, 3, '#5a3018', 1); px(5, 3, '#5a3018', 1)
        px(14, 3, '#8a3fd0', 3, 2); px(14, 5, '#8a3fd0', 1); px(16, 5, '#8a3fd0', 1)
        for i in (8, 9, 11): px(i, 8 if i != 11 else 9, '#ffd23f', lop=1)
        px(1, 11, '#ff4f4f', 1, 1, 1); px(2, 11, '#ff4f4f', 1, 1, 1); px(17, 11, '#ffd23f', 2, 1, 1)
    b(-.81, -.61, .03, .1, -.06, 0, '#20242f', r=.015); b(-.745, -.675, -.035, .165, -.062, 0, '#20242f', r=.015)
    for dx, dz, c in ((.66, .02, '#ff4f4f'), (.79, .13, '#ffd02a'), (.79, -.09, '#2fbf6a'), (.66, .24, '#2f9ff0')):
        disc(x+dx*k, y-.01*k, z+(dz-.02)*k, .055*k, .05*k, c, rough=.15, coat=.6)
    for sg in (-1, 1):
        disc(x+sg*.7*k, y-.0*k, z-.24*k, .1*k, .05*k, '#2b2f3c', rough=.35); disc(x+sg*.7*k, y-.05*k, z-.24*k, .06*k, .04*k, '#4a5064', rough=.3)
        b(sg*.68-.16, sg*.68+.16, .46, .57, .05, .15, '#c9ced6', r=.04, metal=.8, rough=.25)
    for i in range(5): disc(x+(-.12+i*.06)*k, y, z-.43*k, .012*k, .012*k, DARK)
    text('SIÊU PHẨM', x, y-.012*k, z+.445*k, .065*k, WHITE, emit=.5, extrude=.004)


def display():
    x0, x1 = CX-1.45, CX+1.45
    # bệ tủ
    box(x0, x1, 1.2, F+.1, 0, .92, '#c22f28', r=.06, rough=.25, coat=.4)
    box(x0-.07, x1+.07, 1.13, F+.1, .92, 1.04, GOLD, r=.04, metal=.8, rough=.25)
    box(x0-.05, x1+.05, 1.16, F+.1, 0, .12, '#7a1c1c', r=.03)
    for k in range(3):
        a = x0+.12+k*.91
        box(a, a+.84, 1.17, 1.22, .22, .8, '#e8453c', r=.05, rough=.25); disc(a+.42, 1.17, .51, .17, .03, GOLD, metal=.8, rough=.25)
        mesh([(a+.42+math.sin(i*math.pi/5)*(.13 if i % 2 == 0 else .055), 1.13, .51+math.cos(i*math.pi/5)*(.13 if i % 2 == 0 else .055)) for i in range(10)], [tuple(range(9, -1, -1))], WHITE, emit=.6)
    # lòng tủ: nền toả tia
    box(x0, x1, F-.035, F-.005, 1.04, 3.12, '#e8630c', r=0, emit=.4)
    c = Vector((CX, F-.04, 2.12))
    for i in range(20):
        a0, a1 = i*math.tau/20, (i+.5)*math.tau/20
        def edge(a):
            d = Vector((math.cos(a), 0, math.sin(a))); t = min(1.45/max(1e-3, abs(d.x)), .99/max(1e-3, abs(d.z))); return c+d*t
        mesh([tuple(c), tuple(edge(a0)), tuple(edge(a1))], [(0, 1, 2)], '#ffc928', emit=.6)
    disc(CX, F-.04, 2.18, .55, .02, '#ffe27a', emit=.65)
    # bục xoay
    lathe(CX, 1.55, 1.04, [(0, 0), (.46, 0), (.46, .1), (.4, .14), (.24, .2), (.2, .46), (.32, .52), (0, .54)], '#2b3a8c', rough=.18, coat=.5)
    for z, r in ((1.1, .465), (1.54, .325)): lathe(CX, 1.55, z, [(r, 0), (r+.012, .02), (r, .045)], GOLD, metal=.85, rough=.2)
    console(CX, 1.43, 2.18, 1.82, '#e8362c')
    # máy nhỏ, hộp game hai bên
    for sg, c1, c2 in ((-1, '#2f9ff0', '#2fbf6a'), (1, '#2fbf6a', '#8a5ad0')):
        x = CX+sg*1.18
        lathe(x, 1.6, 1.04, [(0, 0), (.2, 0), (.2, .06), (.06, .1), (.05, .2), (0, .2)], WHITE, rough=.2)
        console(x, 1.55, 1.42, .45, c1, False)
        box(x-.27, x+.27, 1.72, F, 2.12, 2.18, WHITE, r=.015)
        for i in range(3):
            box(x-.24+i*.16, x-.1+i*.16, 1.74, 1.86, 2.18, 2.56, (c2, '#e8453c', '#ff8a1f')[(i+(sg > 0)) % 3], r=.012, rough=.3)
            box(x-.215+i*.16, x-.125+i*.16, 1.73, 1.74, 2.3, 2.45, WHITE, r=0, emit=.3)
    # khung kính, nóc đèn
    for x in (x0, x1):
        box(x-.06, x+.06, 1.18, 1.32, 1.04, 3.12, GOLD, r=.025, metal=.85, rough=.22)
        box(x-.05, x+.05, 1.8, F, 1.04, 3.12, GOLD, r=.02, metal=.85, rough=.22)
        tube([(x, 1.25, 3.08), (x, F, 3.08)], .03, GOLD, metal=.85, rough=.22)
    box(x0-.1, x1+.1, 1.12, F+.1, 3.1, 3.36, '#22346a', r=.08, rough=.2)
    for i in range(17): ball(x0+.05+i*.175, 1.11, 3.23, .085, .07, .085, '#fff2b8', emit=2.6)
    pane([(x0+.12, 1.2, 1.9), (x0+.12, 1.2, 2.45), (x0+.72, 1.2, 3.08), (x0+.98, 1.2, 3.08)], .16)
    pane([(x0+.12, 1.2, 1.55), (x0+.12, 1.2, 1.68), (x0+.5, 1.2, 2.08), (x0+.44, 1.2, 1.9)], .12)
    pane([(x1-.62, 1.2, 1.06), (x1-.38, 1.2, 1.06), (x1-.1, 1.2, 1.36), (x1-.1, 1.2, 1.62)], .14)
    # thẻ giá
    box(CX-.72, CX+.72, 1.03, 1.1, 1.08, 1.5, '#fffdf2', r=.035, rough=.4)
    box(CX-.75, CX+.75, 1.07, 1.11, 1.05, 1.53, '#e8362c', r=.04)
    text('5.000.000', CX-.08, 1.018, 1.285, .29, '#d81f1f', emit=.25, extrude=.008)
    text('đ', CX+.63, 1.018, 1.29, .23, '#d81f1f', emit=.25, extrude=.008)
    for k in range(9):                                                 # lấp lánh
        x = CX+(-1 if k % 2 else 1)*rnd.uniform(1.02, 1.28); z = 1.85+k*.135; r = rnd.uniform(.05, .1)
        mesh([(x, 1.3, z+r), (x+r*.22, 1.3, z+r*.22), (x+r, 1.3, z), (x+r*.22, 1.3, z-r*.22), (x, 1.3, z-r), (x-r*.22, 1.3, z-r*.22), (x-r, 1.3, z), (x-r*.22, 1.3, z+r*.22)],
             [tuple(range(8))], WHITE, emit=2.0)
    D.light('AREA', (CX, 1.3, 3.0), 28, '#fff2d0', rot=(20, 0, 0), size=1.6)


# ---------------------------------------------------------------- tiệm
def window(x0, x1, goods):
    """cửa kính êm màu (sau lưng nhân vật): kệ hộp game mờ sau kính"""
    box(x0, x1, F-.02, F+.02, .7, 2.9, '#6f93b8', r=0, emit=.3)
    for z in (1.2, 1.95):
        box(x0, x1, F-.08, F, z, z+.05, '#55759c', r=.01)
        x = x0+.15
        while x < x1-.3:
            box(x, x+.22, F-.07, F-.02, z+.05, z+.05+rnd.uniform(.3, .5), rnd.choice(goods), r=.02, rough=.5); x += rnd.uniform(.27, .42)
    for x in (x0, (x0+x1)/2, x1): box(x-.045, x+.045, F-.12, F, .65, 2.95, WHITE, r=.015)
    for z in (.65, 2.9): box(x0-.06, x1+.06, F-.13, F, z-.05, z+.05, WHITE, r=.015)
    pane([(x0+.15, F-.11, 1.9), (x0+.15, F-.11, 2.3), (x0+.65, F-.11, 2.85), (x0+.9, F-.11, 2.85)], .14)


def shop():
    wall, trim = '#2f8fa0', '#1c5f74'
    box(-2.9, 7.6, F, F+2.5, 0, 6.6, wall, r=.04, rough=.85)
    for i in range(26):                                                # gạch chân tường
        for j in range(3):
            x = -2.9+i*.41+(j % 2)*.2
            if x+.39 < 7.6: box(x, x+.39, F-.05, F, .03+j*.2, .21+j*.2, rnd.choice(('#24768a', '#2a8296', '#1f6c80')), r=.02, rough=.3)
    box(-2.98, -2.62, F-.12, F+.1, 0, 3.55, trim, r=.05)
    window(-2.35, -.8, ('#d8857a', '#d6b56a', '#9a86bc', '#79ab8c', '#d499b0'))
    # cửa tiệm sáng đèn
    box(2.82, 4.2, F-.02, F+.02, 0, 2.85, '#f4cf8a', r=0, emit=.35)
    for z in (1.0, 1.7):
        box(3.0, 4.05, F-.06, F, z, z+.05, '#a8713a', r=.01)
        for i in range(4): box(3.08+i*.25, 3.26+i*.25, F-.06, F-.02, z+.05, z+.4, rnd.choice(('#7a86b0', '#b08a70', '#7f9f8a')), r=.02)
    for x in (2.82, 4.2): box(x-.08, x+.08, F-.14, F, 0, 2.95, '#9a5a2e', r=.03)
    box(2.74, 4.28, F-.14, F, 2.85, 3.02, '#9a5a2e', r=.03); box(2.7, 4.32, F-.3, F, 0, .1, '#b9b3a8', r=.02)
    window(4.65, 6.55, ('#d8857a', '#d6b56a', '#9a86bc'))
    # biển tiệm
    box(-2.25, 5.1, F-.3, F, 3.75, 4.85, '#e8453c', r=.14, rough=.25, coat=.4)
    box(-2.12, 4.97, F-.33, F-.28, 3.88, 4.72, '#22346a', r=.1, rough=.3)
    text('TIỆM GAME TUỔI THƠ', CX+.45, F-.36, 4.3, .54, '#ffe066', emit=1.1, extrude=.04)
    for i in range(28):
        for z in (3.815, 4.785): ball(-2.1+i*.261, F-.31, z, .08, .07, .08, ('#fff2b8', '#ff9ad0')[i % 2], emit=2.4)
    for x, c in ((-1.45, '#2fbf6a'),):                                   # tay cầm trang trí cạnh biển
        box(x-.45, x+.45, F-.42, F-.33, 4.08, 4.52, c, r=.2, rough=.2)
        box(x-.3, x-.08, F-.44, F-.4, 4.27, 4.34, WHITE, r=.01); box(x-.22, x-.16, F-.44, F-.4, 4.2, 4.42, WHITE, r=.01)
        for dx, dz in ((.14, 4.26), (.29, 4.36)): disc(x+dx, F-.42, dz, .055, .03, '#ffd02a', emit=.6)
    # mái hiên vải
    a0, n = -2.75, 22; step = .43
    for k in range(n):
        a, b = a0+k*step, a0+(k+1)*step; c = '#ff8a1f' if k % 2 else WHITE
        mesh([(a, F-.02, 3.68), (b, F-.02, 3.68), (b, F-.75, 3.42), (a, F-.75, 3.42)], [(0, 3, 2, 1)], c, rough=.55)
        pts = [(a, F-.75, 3.42)]+[(a+step*i/8, F-.75, 3.42-.1-.11*math.sin(math.pi*i/8)) for i in range(9)]+[(b, F-.75, 3.42)]
        mesh(pts, [tuple(range(len(pts)))], c, rough=.55)
    # tầng trên
    box(-3.0, 7.7, F-.2, F+.3, 4.95, 5.14, WHITE, r=.04)
    for k in range(5):
        x = -2.5+k*2.0
        box(x, x+1.2, F-.08, F, 5.2, 6.4, WHITE, r=.04); box(x+.1, x+1.1, F-.1, F-.07, 5.3, 6.3, '#4f9fe0', r=0, emit=.2, rough=.06)
        box(x+.57, x+.63, F-.12, F-.1, 5.3, 6.3, WHITE, r=0)
        for i in range(12): ball(x+.1+i*.09, F-.25, 5.24+rnd.uniform(-.04, .1), .2, .18, .17, rnd.choice(('#4cbb2f', '#7fd43a', '#2f9636')), rough=.7)
    # áp phích trên tường
    for x, z, c, s in ((-.72+.02, 2.35, '#ffd02a', 'MỚI!'),):
        box(x-.0, x+.0+.02, F-.04, F, z, z+.01, c)
    for x, z0, c in ((6.75, 1.3, '#ffd02a'),):
        box(x, x+.7, F-.04, F, z0, z0+1.0, c, r=.02); box(x+.08, x+.62, F-.06, F-.04, z0+.3, z0+.9, '#8a5ad0', r=0)


# ---------------------------------------------------------------- ngõ
def alley_house(y, w, h, wall, trim):
    """nhà bên trái ngõ, mặt quay +x tại x=-6.6"""
    X = -6.6
    box(X-2.5, X, y, y+w-.04, 0, h, wall, r=.04, rough=.85)
    box(X-.1, X+.18, y-.05, y+w, h, h+.18, trim, r=.04)
    box(X, X+.07, y+.4, y+1.3, 0, 2.2, trim, r=.03); ball(X+.1, y+1.17, 1.05, .08, .08, .08, GOLD, metal=.8)
    box(X, X+.5, y+.25, y+1.45, 2.35, 2.45, '#e8453c', r=.02)
    for z, a in ((1.0, y+1.75), (3.1, y+.5), (3.1, y+1.9)):
        if a+.9 > y+w: continue
        box(X, X+.06, a, a+.9, z, z+1.05, WHITE, r=.03); box(X+.05, X+.075, a+.08, a+.82, z+.08, z+.97, rnd.choice(('#4f9fe0', '#ffe7a8')), r=0, emit=.3)
        box(X+.07, X+.09, a+.43, a+.47, z+.08, z+.97, WHITE, r=0)
        box(X, X+.3, a-.08, a+.98, z-.16, z-.02, '#c97a2e', r=.04)
        for i in range(9): ball(X+.2, a+.05+i*.1, z+.05+rnd.uniform(-.03, .08), .17, .17, .15, rnd.choice(('#4cbb2f', '#7fd43a', '#2f9636')), rough=.7)


def foliage(x, y, z, s, n):
    for k in range(n):
        ball(x+rnd.uniform(-.5, .5)*s, y+rnd.uniform(-.4, .4)*s, z+rnd.uniform(-.3, .5)*s, .5*s, .5*s, .45*s, ('#3faa35', '#62c531', '#2c8f3c')[k % 3], rough=.75, noise=.2, scale=8.0)
    for k in range(n*14):
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
        p = Vector((x, y, z+.1*s))+Vector((d.x*.72*s, d.y*.6*s, d.z*.55*s))
        leaf(tuple(p), tuple(d+Vector((0, 0, -.3))), .22*s, .13*s, ('#4cbb2f', '#7fd43a', '#2f9636')[k % 3], droop=.3)


def pot(x, y, s, flower):
    lathe(x, y, 0, [(0, 0), (.24*s, 0), (.36*s, .45*s), (.4*s, .49*s), (.33*s, .52*s), (0, .46*s)], '#f07a45', rough=.2, coat=.4)
    foliage(x, y, .65*s, .55*s, 6)
    for k in range(9): ball(x+rnd.uniform(-.3, .3)*s, y-.27*s, (.65+rnd.uniform(0, .35))*s, .09*s, .09*s, .09*s, flower, rough=.5)


def motorbike(x, y):
    for dx in (-.62, .62):
        tube([(x+dx+.3*math.cos(a/18*math.tau), y, .34+.3*math.sin(a/18*math.tau)) for a in range(19)], .085, '#22242c', smooth=False)
        disc(x+dx, y, .34, .13, .06, '#dfe4ea', metal=.9, rough=.2)
    box(x-.7, x+.45, y-.17, y+.17, .42, .82, '#2f7fd0', r=.17, rough=.15, coat=.6)
    box(x-.68, x+.05, y-.15, y+.15, .8, .96, DARK, r=.07, rough=.5)
    tube([(x+.62, y, .34), (x+.42, y, 1.15)], .05, '#c9ced6', smooth=False, metal=.9, rough=.2)
    box(x+.3, x+.55, y-.14, y+.14, .75, 1.2, '#2f7fd0', r=.1, rough=.15, coat=.6)
    tube([(x+.42, y-.28, 1.2), (x+.42, y+.28, 1.2)], .03, DARK, smooth=False)
    ball(x+.57, y, 1.1, .14, .18, .16, '#fff4c0', emit=1.0)


def bunting(p0, p1, sag=.4, n=18):
    a, b = Vector(p0), Vector(p1)
    pts = [a.lerp(b, i/n)-Vector((0, 0, sag*math.sin(math.pi*i/n))) for i in range(n+1)]
    tube([tuple(p) for p in pts], .012, DARK, smooth=False)
    for i, p in enumerate(pts[1:-1]):
        mesh([(p.x-.13, p.y, p.z), (p.x+.13, p.y, p.z), (p.x, p.y-.02, p.z-.3)], [(0, 1, 2)], FLAG[i % len(FLAG)], emit=.2)


def alley():
    y = -3.0
    for i, (wall, trim) in enumerate((('#ffd45e', '#c97a2e'), ('#ff9478', '#1f8a4c'), ('#86c8ff', '#e2671a'), ('#b79cf0', '#4a2f86'), ('#a8dc78', '#c22f28'), ('#ffc9a0', '#b03560'), ('#7fd6c4', '#1f5fa8'))):
        w = rnd.uniform(3.0, 3.6); alley_house(y, w, rnd.uniform(5.0, 6.6), wall, trim); y += w
    x = -10.5                                                          # nhà chắn cuối ngõ
    for wall, trim in (('#ffc9a0', '#b03560'), ('#a8dc78', '#2f8a78'), ('#86c8ff', '#e2671a'), ('#ffe08a', '#c22f28')):
        h = rnd.uniform(4.2, 5.8); box(x, x+2.3, 22, 23, 0, h, wall, r=.05, rough=.85); box(x-.05, x+2.35, 21.85, 22.1, h, h+.2, trim)
        for z in (.9, 2.6):
            box(x+.45, x+1.75, 21.93, 22, z, z+1.1, WHITE); box(x+.55, x+1.65, 21.9, 21.93, z+.1, z+1.0, '#4f9fe0', r=0, emit=.25)
        x += 2.34
    for k in range(20): foliage(-14+k*.95, 26+rnd.uniform(-1, 2), rnd.uniform(5.0, 7.5), 2.2, 4)
    # cột điện, dây
    tube([(-6.2, 8.5, 0), (-6.2, 8.5, 6.8)], .13, '#9a938a', smooth=False, rough=.8)
    for z in (6.3, 6.65): box(-6.7, -5.7, 8.44, 8.56, z, z+.08, DARK, r=.02)
    for dz, x in ((0, -6.6), (.35, -5.8), (.1, -6.2)):
        tube([(x, 8.5, 6.3+dz), (-4.2, 4.5, 5.0+dz*.6), (-2.85, F, 4.9+dz)], .012, DARK)
        tube([(x, 8.5, 6.3+dz), (-7.0, 15, 5.4+dz), (-6.6, 21, 5.8+dz)], .012, DARK)
    for y, z in ((5.0, 4.6), (10.0, 4.9), (15.0, 5.0)): bunting((-6.55, y, z), (-2.9 if y < 6 else -2.6, y+.6, z-.1), .5)
    for y in (4.0, 9.5):                                              # đèn lồng
        tube([(-6.6, y, 3.1), (-6.0, y, 3.05), (-6.0, y, 2.85)], .018, DARK, smooth=False)
        ball(-6.0, y, 2.6, .42, .42, .52, '#e8362c', rough=.4, emit=.35)
        for z in (2.34, 2.84): lathe(-6.0, y, z, [(0, 0), (.1, 0), (.1, .06), (0, .06)], GOLD, metal=.7)
    pot(-6.15, 2.5, .9, '#ff5fa0'); pot(-6.15, 6.3, .9, '#ffd23f'); pot(-3.25, 4.5, .85, '#ffffff'); pot(-6.1, 11.5, 1.0, '#ff5040')
    motorbike(-5.15, 5.2)


def ground():
    for j in range(-20, 36):
        for i in range(-15, 16):
            x = i*.62+(j % 2)*.31; y = j*.62
            if x < -9 or x > 8 or (x > -2.9 and y > F): continue
            box(x, x+.605, y, y+.605, -.2, 0, rnd.choice(('#d9a06a', '#cf935f', '#e3ad76', '#c4855a')), r=.025, rough=.55, noise=.15, scale=5.0)
    box(-40, 40, -25, 80, -.6, -.21, '#b98560', r=0)
    for k in range(700):
        x, y = rnd.uniform(-6.4, 6), rnd.uniform(-6, 1.0)
        ball(x, y, .006, rnd.uniform(.02, .06), rnd.uniform(.02, .05), .016, rnd.choice(('#b98560', '#f0c9a0', '#8f6a52', '#d8d0c4')), rough=.7)
    for k in range(18):
        x, y = rnd.uniform(-5, 4), rnd.uniform(-6, .5); pts = [(x, y, .004)]
        for i in range(4): x += rnd.uniform(-.16, .22); y += rnd.uniform(-.14, .14); pts.append((x, y, .004))
        tube(pts, .006, '#8a5a40', smooth=False)
    for k in range(50):
        x = rnd.uniform(-2.8, 7); y = F-.1
        if CX-1.6 < x < CX+1.6: continue
        for i in range(4): leaf((x, y, 0), (rnd.uniform(-.5, .5), rnd.uniform(-.5, .2), 1), rnd.uniform(.1, .2), .035, rnd.choice(('#4cbb2f', '#7fd43a')), droop=.4)
    for k in range(60):
        x, y = rnd.uniform(-6, 5), rnd.uniform(-5, 1)
        leaf((x, y, .015), (rnd.uniform(-1, 1), rnd.uniform(-1, 1), .02), .15, .08, rnd.choice(('#e8a22b', '#b8c232', '#e0602a')), droop=.05)


def props():
    pot(-2.55, 1.45, .95, '#ff5fa0'); pot(4.62, 1.45, .9, '#ffd23f')
    pot(6.45, .6, 1.1, '#ff5040')
    # bảng đứng vỉa hè
    x, y = 4.95, .95
    box(x-.02, x+.78, y, y+.08, .12, 1.15, '#9a5a2e', r=.03); box(x+.05, x+.71, y-.02, y, .22, 1.07, '#2c6a5a', r=.01, emit=.15)
    text('CHƠI GAME', x+.38, y-.03, .82, .11, WHITE, emit=.8); text('2.000 đ/giờ', x+.38, y-.03, .55, .11, '#ffd23f', emit=1.0)
    for dx in (.05, .65): tube([(x+dx+.03, y+.04, .14), (x+dx+.03, y+.02, 0)], .025, '#9a5a2e', smooth=False)
    # ghế nhựa
    for x, y, c in ((-2.45, .9, '#e8362c'),):
        box(x-.24, x+.24, y-.24, y+.24, .4, .48, c, r=.04, rough=.3)
        for sx in (-.19, .19):
            for sy in (-.19, .19): tube([(x+sx*1.2, y+sy*1.2, 0), (x+sx, y+sy, .42)], .03, c, smooth=False, rough=.3)


ground(); shop(); display(); alley(); props()
D.sky(sun_energy=4.6, sun_rot=(52, 38, 0), strength=.62)
for o in D.SC.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.color = D.lin('#ffd9a0')[:3]
for n in D.SC.world.node_tree.nodes:
    if n.type == 'VALTORGB' and len(n.color_ramp.elements) == 3:
        e = n.color_ramp.elements; e[0].color = D.lin('#e2f4ff'); e[1].position = .08; e[1].color = D.lin('#7cc6ff'); e[2].position = .6; e[2].color = D.lin('#2f86e8')
D.light('AREA', (-1.0, -9.0, 4.5), 150, '#dfeaff', rot=(76, 0, -6), size=8.0)
D.haze(16, 45, '#a8d2ff', .55)

args = sys.argv[sys.argv.index('--')+1:]                       # nhận cả bo/<tên>.json (lấy phần "goc")
spec = json.loads(pathlib.Path(args[1]).read_text(encoding='utf-8'))
if 'goc' in spec:
    t = pathlib.Path(tempfile.mkdtemp())/'goc.json'; t.write_text(json.dumps(spec['goc']))
    sys.argv[sys.argv.index('--')+2] = str(t)
D.run(set(), samples=64)
