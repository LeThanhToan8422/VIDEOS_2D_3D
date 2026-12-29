"""Nhân vật riêng của series "Tại Sao Thế?": đầu hạt đậu màu mật (to ở má), mắt tròng trắng,
thân ngắn, chân tay mập đi giày. Vẽ bằng cairo, gốc ở hai bàn chân, cao 100 đơn vị rồi phóng theo màn hình."""
import math, cairo

INK = '#3b2417'
SKIN, SKIN_D = '#ffd9a8', '#f0b97f'
STYLE = {   # áo, quần, giày, mũ
    'binh':  ('#1479e8', '#1d3f86', '#6b3f22', 'hard'),
    'binh2': ('#1479e8', '#1d3f86', '#6b3f22', 'hard'),
    'blue0': ('#57a9e8', '#27466e', '#5a3a28', 'cap'),
    'blue1': ('#3d91d0', '#33507a', '#5a3a28', 'bandana'),
    'blue2': ('#6bb8ee', '#2d4668', '#5a3a28', 'straw'),
    'hung':  ('#2f9a3c', '#1f5a36', '#2b1d14', 'general'),
    'green0':('#6f9c46', '#40562f', '#3a2a1c', 'helmet'),
    'green1':('#5f8d40', '#40562f', '#3a2a1c', 'helmet'),
    'green2':('#7aa84e', '#40562f', '#3a2a1c', 'helmet'),
    'red0':  ('#c73d32', '#e9e0cc', '#2a1c14', 'shako'),
    'red1':  ('#b5332b', '#e2d8c2', '#2a1c14', 'shako'),
    'red2':  ('#d2493c', '#efe6d2', '#2a1c14', 'shako'),
    'kid':   ('#ff7d52', '#3b5b8c', '#7a3d2a', 'tuft'),
}

def col(cr, h, a=1.0): cr.set_source_rgba(int(h[1:3], 16)/255, int(h[3:5], 16)/255, int(h[5:], 16)/255, a)

def tone(h, k):
    """k>0 sáng lên (ngả ấm), k<0 tối đi (ngả tím đỏ) – cho bóng đậm màu, không xám"""
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    to = (1.0, .97, .82) if k > 0 else (.22, .02, .16)
    return tuple(v+(t-v)*abs(k) for v, t in zip(c, to))

def shade(cr, fill, x0, y0, x1, y1, hi=.34, lo=.40):
    """nắng từ trên-trái: sáng -> màu gốc -> bóng"""
    g = cairo.LinearGradient(x0, y0, x0+(x1-x0)*.75, y1)
    g.add_color_stop_rgb(0, *tone(fill, hi)); g.add_color_stop_rgb(.42, *tone(fill, 0.0)); g.add_color_stop_rgb(.68, *tone(fill, -.08)); g.add_color_stop_rgb(1, *tone(fill, -lo))
    cr.set_source(g)

def paint(cr, fill, lw=1.7):
    x0, y0, x1, y1 = cr.path_extents()
    shade(cr, fill, x0, y0, x1, y1); cr.fill_preserve(); col(cr, INK); cr.set_line_width(lw*1.2); cr.stroke()

def ell(cr, x, y, rx, ry, a0=0.0, a1=2*math.pi):
    cr.save(); cr.translate(x, y); cr.scale(rx, ry); cr.new_path(); cr.arc(0, 0, 1, a0, a1); cr.restore()

def limb(cr, pts, w, fill):
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    for width, c in ((w+4.0, INK), (w, fill), (w*.34, None)):
        cr.set_line_width(width); cr.new_path()
        if c is None:                                   # vệt sáng dọc tay chân
            cr.set_source_rgba(*tone(fill, .45), .75); cr.move_to(pts[0][0]-w*.22, pts[0][1]-w*.1)
            for p in pts[1:]: cr.line_to(p[0]-w*.22, p[1]-w*.1)
        else:
            if c == INK: col(cr, c)
            else: shade(cr, c, min(xs)-w, min(ys), max(xs)+w, max(ys), .15, .3)
            cr.move_to(*pts[0])
            for p in pts[1:]: cr.line_to(*p)
        cr.stroke()

def head_path(cr, x, y):
    """hạt đậu: trán hẹp, má phình"""
    cr.new_path(); cr.move_to(x, y-21)
    cr.curve_to(x+14, y-21, x+21, y-11, x+22, y-1)
    cr.curve_to(x+29, y+7, x+27, y+19, x+12, y+21)
    cr.curve_to(x+5, y+23, x-5, y+23, x-12, y+21)
    cr.curve_to(x-27, y+19, x-29, y+7, x-22, y-1)
    cr.curve_to(x-21, y-11, x-14, y-21, x, y-21)
    cr.close_path()

def hat(cr, kind, x, y):
    if kind == 'hard':
        cr.new_path(); cr.arc(x, y-13, 20, math.pi, 2*math.pi); cr.close_path(); paint(cr, '#ffc928')
        cr.new_path(); cr.rectangle(x-25, y-15, 50, 5); paint(cr, '#ffc928')
        cr.new_path(); cr.rectangle(x-4, y-33, 8, 17); paint(cr, '#ffdd6b')
    elif kind == 'general':
        cr.new_path(); cr.move_to(x-22, y-16); cr.curve_to(x-30, y-40, x+30, y-40, x+22, y-16); cr.close_path(); paint(cr, '#d23a34')
        cr.new_path(); cr.rectangle(x-21, y-20, 42, 7); paint(cr, '#ffce3a')
        ell(cr, x, y-12.5, 17, 4.5, 0, math.pi); cr.close_path(); paint(cr, '#2b1d14')
        ell(cr, x, y-27, 4, 4); paint(cr, '#ffce3a', 1.1)
    elif kind == 'helmet':
        ell(cr, x, y-12, 24, 19, math.pi, 2*math.pi); cr.close_path(); paint(cr, '#5c7d35')
        ell(cr, x, y-12, 26, 3.6); paint(cr, '#4a662a')
    elif kind == 'cap':
        ell(cr, x, y-13, 20, 14, math.pi, 2*math.pi); cr.close_path(); paint(cr, '#e8453c')
        ell(cr, x+17, y-13, 14, 3.4); paint(cr, '#c22f28')
    elif kind == 'bandana':
        ell(cr, x, y-11, 22, 12, math.pi, 2*math.pi); cr.close_path(); paint(cr, '#f08a2c')
        cr.new_path(); cr.move_to(x-20, y-13); cr.line_to(x-33, y-20); cr.line_to(x-30, y-8); cr.close_path(); paint(cr, '#f08a2c')
    elif kind == 'straw':
        ell(cr, x, y-14, 31, 6); paint(cr, '#e9c46a')
        ell(cr, x, y-16, 16, 13, math.pi, 2*math.pi); cr.close_path(); paint(cr, '#f1d385')
    elif kind == 'shako':
        cr.new_path(); cr.move_to(x-17, y-14); cr.line_to(x-15, y-38); cr.line_to(x+15, y-38); cr.line_to(x+17, y-14); cr.close_path(); paint(cr, '#2a2a33')
        cr.new_path(); cr.rectangle(x-18, y-18, 36, 5); paint(cr, '#d8b45a', 1.2)
        ell(cr, x, y-42, 4.5, 6); paint(cr, '#f4f1e8', 1.2)
    elif kind == 'tuft':
        cr.new_path(); cr.move_to(x-12, y-19); cr.curve_to(x-14, y-34, x+2, y-28, x+1, y-36); cr.curve_to(x+10, y-30, x+13, y-27, x+9, y-19); cr.close_path(); paint(cr, '#4a2c1a')

def face(cr, x, y, expr, mouth, blink, look=0.0):
    ey = y+1
    for s in (-1, 1):
        ex = x+s*9.5
        if expr == 'happy' or blink:
            col(cr, INK); cr.set_line_width(2.4); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.new_path()
            if expr == 'happy': cr.arc(ex, ey+2, 4.2, math.pi*1.1, math.pi*1.9)
            else: cr.move_to(ex-4.2, ey); cr.line_to(ex+4.2, ey)
            cr.stroke()
        else:
            big = 1.25 if expr == 'shock' else 1.0
            ell(cr, ex, ey, 6.2*big, 7.2*big); paint(cr, '#ffffff', 1.3)
            pr = 1.9 if expr == 'shock' else 3.4
            ix, iy = ex+look*2.2, ey+.8
            if expr != 'shock':
                ell(cr, ix, iy, pr*1.3, pr*1.5); g = cairo.LinearGradient(0, iy-5, 0, iy+5); g.add_color_stop_rgb(0, .16, .06, .02); g.add_color_stop_rgb(1, .75, .38, .10); cr.set_source(g); cr.fill()
            ell(cr, ix, iy, pr*.72, pr*.86); col(cr, '#170a05'); cr.fill()
            if expr != 'shock':
                for dx, dy, r in ((1.5, -1.8, 1.7), (-1.4, 2.0, .8)): ell(cr, ix+dx, iy+dy, r, r); col(cr, '#ffffff'); cr.fill()
            if expr == 'smug':       # mí sụp
                cr.new_path(); cr.rectangle(ex-7.4, ey-9, 14.8, 7.4); col(cr, SKIN); cr.fill()
                col(cr, INK); cr.set_line_width(1.8); cr.move_to(ex-6.6, ey-1.6); cr.line_to(ex+6.6, ey-1.6); cr.stroke()
        tilt = {'angry': 3.4, 'worry': -3.2, 'smug': 1.0 if s > 0 else -2.0, 'shock': -1.0}.get(expr, 0.0)
        by = ey-10.5-(3 if expr == 'shock' else 0)
        col(cr, INK); cr.set_line_width(2.8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(ex-5.5, by-tilt*(.5 if s < 0 else -.5)); cr.line_to(ex+5.5, by+tilt*(.5 if s < 0 else -.5)); cr.stroke()
    ell(cr, x+look*1.5, y+8, 2.6, 2.1); col(cr, SKIN_D); cr.fill()
    for s in (-1, 1): ell(cr, x+s*17, y+10, 4.6, 2.8); col(cr, '#ff5a5f', .42); cr.fill()
    my = y+14
    if mouth == 'open':
        ell(cr, x, my, 6.5, 5.4); paint(cr, '#6d1f22', 1.5); ell(cr, x, my+2.6, 3.8, 2.0); col(cr, '#ff7d86'); cr.fill()
    elif mouth == 'half':
        ell(cr, x, my, 4.8, 2.8); paint(cr, '#6d1f22', 1.5)
    else:
        col(cr, INK); cr.set_line_width(2.2); cr.new_path()
        if expr in ('happy', 'smug'): cr.arc(x+(2 if expr == 'smug' else 0), my-5, 7, math.pi*.22, math.pi*.78)
        elif expr in ('angry', 'worry'): cr.arc(x, my+6, 6, math.pi*1.25, math.pi*1.75)
        elif expr == 'shock': ell(cr, x, my+1, 3.4, 4.2)
        else: cr.move_to(x-4.5, my); cr.line_to(x+4.5, my)
        cr.stroke()

def draw(cr, who, t, act='idle', expr='flat', phase=0.0, mouth='flat'):
    """gốc (0,0) = giữa hai bàn chân, trục y hướng xuống, người cao ~100"""
    shirt, pants, shoe, hk = STYLE[who]
    bob, tilt = math.sin(t*3.1+phase*6)*.7, 0.0
    legs = [[(-7, -24), (-8, -12), (-9, -2)], [(7, -24), (8, -12), (9, -2)]]
    arms = [[(-12, -42), (-19, -33), (-20, -23)], [(12, -42), (19, -33), (20, -23)]]
    if act in ('walk', 'march', 'hop'):
        rate = {'walk': 2.0, 'march': P_RUNG, 'hop': 1.7}[act]
        ph = 2*math.pi*(rate*t+(phase if act != 'march' else 0.0))
        s = math.sin(ph); amp = 14 if act == 'march' else 8
        for i, sg in enumerate((1, -1)):
            lift = max(0.0, sg*s)*amp
            legs[i] = [(sg*-7, -24), (sg*-9-(4 if act == 'march' else 1)*(lift > 0), -13-lift*.6), (sg*-10, -2-lift)]
            sw = -sg*s*(12 if act == 'march' else 7)
            x = -sg*1
            arms[i] = [(sg*-12, -42), (sg*-18+sw*.25, -34-abs(sw)*.2), (sg*-18+sw*.8, -25-abs(sw)*.7)]
        bob = -abs(math.cos(ph))*(2.6 if act == 'march' else 1.8)
        if act == 'hop':
            bob = -abs(math.sin(ph*.5+phase*3))*13; tilt = .13*math.sin(ph*.5+phase*9)
    elif act == 'point':
        arms[1] = [(12, -42), (24, -44), (37, -47+math.sin(t*9)*2)]; arms[0] = [(-12, -42), (-22, -34), (-13, -27)]
    elif act == 'jump':
        bob = -abs(math.sin(t*7+phase*4))*12
        arms = [[(-12, -42), (-23, -52), (-27, -68)], [(12, -42), (23, -52), (27, -68)]]
    elif act == 'sit':
        legs = [[(-7, -22), (-4, -14), (-12, -3)], [(7, -22), (12, -14), (6, -3)]]
        arms = [[(-12, -42), (-21, -40), (-19, -52)], [(12, -42), (21, -40), (19, -52)]]
    if expr == 'shock' and act == 'idle':
        arms = [[(-12, -42), (-24, -46), (-29, -60+math.sin(t*20)*3)], [(12, -42), (24, -46), (29, -60-math.sin(t*20)*3)]]
    cr.save(); cr.rotate(tilt); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for leg in legs:
        limb(cr, leg, 6.4, pants); fx, fy = leg[-1]
        ell(cr, fx+(2.5 if fx > 0 else -2.5), fy, 7.4, 4.2); paint(cr, shoe)
    cr.translate(0, bob)
    limb(cr, arms[0], 6.0, shirt); ell(cr, *arms[0][-1], 4.6, 4.6); paint(cr, SKIN, 1.4)
    cr.new_path(); cr.move_to(-12, -47); cr.curve_to(-17, -38, -18, -28, -14, -21); cr.line_to(14, -21)
    cr.curve_to(18, -28, 17, -38, 12, -47); cr.close_path(); paint(cr, shirt)
    cr.new_path(); cr.rectangle(-14.6, -27, 29.2, 4.6); paint(cr, '#4a2c1a', 1.1)
    cr.new_path(); cr.rectangle(-3.4, -27.4, 6.8, 5.4); paint(cr, '#ffce3a', 1.0)
    if who.startswith('red'):
        for a, b in ((-12, 12), (12, -12)): col(cr, '#f4f1e8'); cr.set_line_width(3.4); cr.move_to(a, -45); cr.line_to(b, -27); cr.stroke()
    limb(cr, arms[1], 6.0, shirt); ell(cr, *arms[1][-1], 4.6, 4.6); paint(cr, SKIN, 1.4)
    hy = -66
    head_path(cr, 0, hy); g = cairo.RadialGradient(-9, hy-9, 3, -2, hy, 36)
    g.add_color_stop_rgb(0, 1.0, .95, .84); g.add_color_stop_rgb(.55, *tone(SKIN, 0.0)); g.add_color_stop_rgb(.85, *tone('#f3ac72', 0.0)); g.add_color_stop_rgb(1, *tone('#d9775a', 0.0))
    cr.set_source(g); cr.fill()
    cr.save(); head_path(cr, 0, hy); cr.clip(); ell(cr, 0, hy-15, 30, 7.5); cr.set_source_rgba(.55, .18, .12, .33); cr.fill(); cr.restore()   # bóng vành mũ
    head_path(cr, 0, hy); col(cr, INK); cr.set_line_width(2.5); cr.stroke()
    blink = (t*.9+phase*3.7) % 3.1 < .12
    face(cr, 0, hy, expr, mouth, blink, look=math.sin(t*.8+phase*5)*.4)
    if who == 'hung':
        cr.new_path(); cr.move_to(0, hy+9.5); cr.curve_to(-6, hy+6, -14, hy+10, -18, hy+5); cr.curve_to(-15, hy+15, -6, hy+14, 0, hy+11)
        cr.curve_to(6, hy+14, 15, hy+15, 18, hy+5); cr.curve_to(14, hy+10, 6, hy+6, 0, hy+9.5); cr.close_path(); col(cr, '#3b2417'); cr.fill()
    hat(cr, hk, 0, hy)
    cr.restore()

P_RUNG = 1.5    # đội đi đều bước đúng nhịp rung của cầu
