"""Đồ dùng chung cho các phòng trong nhà (nen_phong_ngu.py, nen_phong_khach.py): đọc file bo/<tên>.json,
tường có ô cửa, cửa sổ, rèm, nhà và trời ngoài cửa, cây cảnh, chữ, gấu bông."""
import sys, json, math, pathlib, tempfile
import do_nen as D
import bpy

box, lathe, ball, tube, leaf, mesh, rnd = D.box, D.lathe, D.ball, D.tube, D.leaf, D.mesh, D.rnd
WHITE, GOLD, DARK = '#fffaf0', '#f2b530', '#2b2f3c'
FONT = bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')


def shine(col, **kw): return dict(col=col, rough=.2, coat=.4, **kw)


def run(front, samples=96):
    """như D.run nhưng nhận thẳng bo/<tên>.json: nếu có khoá "goc" thì chỉ dùng phần đó"""
    for l in bpy.data.lights:                                  # máy chỉ có 4 GB card: bóng của đèn phụ thô hơn để không đầy bộ đệm bóng ở cỡ 4K
        if l.type == 'POINT': l.use_shadow = False
        else: l.shadow_maximum_resolution = .003 if l.type == 'SUN' else .02
    i = sys.argv.index('--')+2
    data = json.loads(pathlib.Path(sys.argv[i]).read_text(encoding='utf-8'))
    if 'goc' not in data: return D.run(front, samples)
    with tempfile.TemporaryDirectory() as tmp:
        f = pathlib.Path(tmp)/'goc.json'; f.write_text(json.dumps(data['goc'])); sys.argv[i] = str(f)
        D.run(front, samples)


def text(s, x, y, z, size, col, emit=.3, turn=0.0):
    cu = bpy.data.curves.new('f', 'FONT'); cu.body = s; cu.font = FONT; cu.size = size
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .015
    cu.materials.append(D.mat(col, emit=emit))
    o = bpy.data.objects.new('f', cu); D.SC.collection.objects.link(o); o.location = (x, y, z)
    o.rotation_euler = (math.pi/2, 0, turn); return o


def wall(x0, x1, y, z1, col, holes=()):
    """tường sau (mặt quay -y) có các ô cửa (a, b, c, d) = x từ a đến b, z từ c đến d; holes xếp từ trái sang"""
    x = x0
    for a, b, c, d in holes:
        box(x, a, y, y+.3, 0, z1, col, r=0, rough=.8); box(a, b, y, y+.3, 0, c, col, r=0, rough=.8)
        box(a, b, y, y+.3, d, z1, col, r=0, rough=.8); x = b
    box(x, x1, y, y+.3, 0, z1, col, r=0, rough=.8)


def window(a, b, c, d, y, bars=2, frame=WHITE):
    for z in (c, d): box(a-.14, b+.14, y-.2, y+.14, z-.08, z+.08, frame, r=.035)
    for i in range(bars+1):
        x = a+(b-a)*i/bars
        box(x-.07, x+.07, y-.13, y+.13, c, d, frame, r=.03)
    box(a, b, y-.02, y+.07, d-.85, d-.78, frame, r=.02)


def curtain(a0, a1, y, top, bottom, col, col2):
    """rèm xếp nếp thắt eo, từ mép ngoài a0 vào a1"""
    n, m = 28, 16
    v = []
    for j in range(m+1):
        t = j/m; z = top+(bottom-top)*t; pinch = 1-.55*math.exp(-((t-.62)/.17)**2)
        for i in range(n+1):
            s = i/n; v.append((a0+(a1-a0)*s*pinch, y+math.sin(s*math.pi*9)*.075, z))
    for c, sel in ((col, 0), (col2, 1)):
        f = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n) if (i//4) % 2 == sel]
        mesh(v, f, c, smooth=True, rough=.7)


def rod(a, b, y, z):
    tube([(a, y, z), (b, y, z)], .035, GOLD, smooth=False, metal=.8, rough=.3)
    for x in (a, b): ball(x, y, z, .13, .13, .13, GOLD, metal=.8, rough=.3)


# ---------------------------------------------------------------- ngoài cửa (nhà trên lầu: đất ở z = base)
def house(x, y, w, h, wall_col, roof, base):
    box(x, x+w, y, y+2.0, base, h, wall_col, emit=.35)
    top = h+w*.3
    mesh([(x-.2, y-.2, h), (x+w+.2, y-.2, h), (x+w/2, y-.2, top), (x-.2, y+2.2, h), (x+w+.2, y+2.2, h), (x+w/2, y+2.2, top)],
         [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], roof, emit=.25)
    tube([(x-.25, y-.25, h), (x+w/2, y-.25, top+.03), (x+w+.25, y-.25, h)], .07, WHITE, smooth=False, emit=.4)
    n = max(1, int(w/1.2))
    for k in range(n):
        a = x+.25+k*(w-.5)/n
        for z in (h-1.15, h-2.6):
            box(a, a+(w-.5)/n-.25, y-.05, y, z, z+.8, WHITE, emit=.5)
            box(a+.07, a+(w-.5)/n-.32, y-.08, y-.05, z+.07, z+.73, '#3f8fe0', emit=.4)
    # bồn nước inox trên mái, đúng kiểu nhà Việt
    if rnd.random() < .7:
        lathe(x+w*.25, y+.6, top-.1, [(0, 0), (.32, 0), (.32, .7), (.2, .85), (0, .88)], '#dfe6ee', metal=.7, rough=.25)


def tree(x, y, h, s=1.0, base=-4.0):
    tube([(x, y, base), (x+.05, y, h)], .11*s, '#8a5628', emit=.15)
    c = rnd.choice(('#3fae2e', '#64c832', '#269440'))
    for k in range(9):
        ball(x+rnd.uniform(-.55, .55)*s, y+rnd.uniform(-.3, .3)*s, h+rnd.uniform(0, .9)*s, .85*s, .85*s, .8*s, c, emit=.2, rough=.9)


def outside(cx, base=-4.0):
    """dãy nhà mái ngói, cột điện, dây điện và cây, nhìn từ cửa sổ quanh hoành độ cx"""
    box(cx-45, cx+45, 4.4, 70, base-.4, base, '#8f96a8', emit=.2, noise=.2)
    walls_, roofs = ('#fff6e6', '#8fdcf2', '#ffe27a', '#ffc0b0', '#bfe8a8'), ('#e0483a', '#33608c', '#c2512f', '#2f8a78')
    x = cx-11
    k = 0
    while x < cx+10:
        w = rnd.uniform(2.0, 3.0)
        house(x, 13.5+(k % 2)*1.5, w, rnd.uniform(.2, 2.0), walls_[k % 5], roofs[k % 4], base)
        x += w+.45; k += 1
    for k in range(9): house(cx-22+k*5+rnd.uniform(-1, 1), 24, 3.4, rnd.uniform(2.2, 3.8), walls_[(k+2) % 5], roofs[(k+1) % 4], base)
    for dx, y, h, s in ((-6.5, 10.5, -.2, 1.0), (.6, 11, -.6, .9), (5.5, 10, .2, 1.1)): tree(cx+dx, y, h, s, base)
    for k in range(30): tree(cx-32+k*2.2+rnd.uniform(-.6, .6), rnd.uniform(34, 40), rnd.uniform(1.0, 2.6), 2.2, base)
    tube([(cx+2.9, 9.5, base), (cx+2.9, 9.5, 5.5)], .09, '#8f7a66', smooth=False, emit=.2)
    for z, sag in ((5.2, .5), (4.7, .7), (4.3, .4)):
        tube([(cx-14, 9.5, z+.3), (cx-5, 9.5, z-sag), (cx+2.9, 9.5, z), (cx+12, 9.5, z-sag*.6)], .018, DARK)


def plant(x, y, s, pot_col='#f07a45', z=0.0):
    lathe(x, y, z, [(0, 0), (.25*s, 0), (.36*s, .55*s), (.4*s, .58*s), (.4*s, .68*s), (.33*s, .68*s), (.3*s, .6*s)], **shine(pot_col))
    for k in range(9):
        g = k*2.4; h = (1.0+k*.17)*s
        top = (x+math.cos(g)*.3*s, y+math.sin(g)*.22*s, z+h)
        tube([(x, y, z+.6*s), (x+math.cos(g)*.08*s, y, z+h*.75), top], .018*s, '#3d7a2a')
        for i in range(3):
            a = g+i*2.1
            leaf(top, (math.cos(a), math.sin(a)*.7, .45), .62*s, .34*s, ('#2f9e34', '#4cbf2e', '#1f8440')[(k+i) % 3], droop=.55, rough=.3)


def bear(x, y, z, s, col='#c98a48', light='#f0cf98'):
    """gấu bông ngồi, mặt quay -y"""
    ball(x, y, z+.34*s, .6*s, .5*s, .66*s, col, rough=.95); ball(x, y-.2*s, z+.3*s, .36*s, .2*s, .42*s, light, rough=.95)
    ball(x, y-.03*s, z+.86*s, .54*s, .48*s, .5*s, col, rough=.95)
    for sg in (-1, 1):
        ball(x+sg*.22*s, y, z+1.09*s, .22*s, .13*s, .22*s, col, rough=.95); ball(x+sg*.22*s, y-.06*s, z+1.09*s, .11*s, .05*s, .11*s, light)
        ball(x+sg*.3*s, y-.14*s, z+.45*s, .2*s, .36*s, .2*s, col, rough=.95)
        ball(x+sg*.24*s, y-.3*s, z+.11*s, .24*s, .42*s, .22*s, col, rough=.95); ball(x+sg*.24*s, y-.5*s, z+.11*s, .16*s, .05*s, .15*s, light)
        ball(x+sg*.1*s, y-.26*s, z+.92*s, .065*s, .04*s, .075*s, '#1c1210', rough=.1)
    ball(x, y-.24*s, z+.8*s, .24*s, .16*s, .18*s, light, rough=.9); ball(x, y-.32*s, z+.84*s, .085*s, .06*s, .065*s, '#3a2018', rough=.2)
