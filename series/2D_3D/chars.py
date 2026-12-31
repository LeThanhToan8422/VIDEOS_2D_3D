"""Nhân vật riêng của series: đầu tròn trắng to, mắt chấm, mày đậm, tóc mai, thân nhỏ, tay chân que đen, mũ và áo riêng từng vai. Vẽ bằng cairo, gốc ở hai bàn chân, cao 100 đơn vị rồi phóng theo màn hình."""
import math, cairo

INK = '#1d1410'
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
    'sep':   ('#6b3fa0', '#2e2347', '#1d1410', 'top'),
    'trang': ('#1f8a70', '#155c4b', '#1d1410', 'canhchuon'),
    'su':    ('#c8322b', '#7d1f1c', '#1d1410', 'su'),
    'quan1': ('#3f5fb5', '#2b3f7a', '#1d1410', 'canhchuon'),
    'quan2': ('#8a4aa8', '#5a2f70', '#1d1410', 'canhchuon'),
    'linh1': ('#c98a3c', '#5b3a22', '#3a2a1c', 'non'),
    'linh2': ('#b9723a', '#5b3a22', '#3a2a1c', 'non'),
    'thutuong': ('#c8322b', '#7d1f1c', '#2b1d14', 'giap'),
    'tuongdich': ('#4a4f66', '#2c3040', '#1d1410', 'da'),
    'dich1': ('#5a5f78', '#34384a', '#2b1d14', 'da'),
    'dich2': ('#6a5a52', '#3c322e', '#2b1d14', 'da'),
    'otis':  ('#2e2b3a', '#22202c', '#1d1410', 'top'),
    'nghi':  ('#8a5a2a', '#5a3a1e', '#1d1410', 'top'),
    'hama':  ('#2f4a7a', '#1f2f50', '#2b1d14', 'bandana'),
    'dido':  ('#8a3fb0', '#5a2670', '#2b1d14', 'tocdai'),
    'tudor': ('#1f6a5a', '#154a40', '#1d1410', 'top'),
    'co':    ('#d2496c', '#7d2f52', '#2b1d14', 'tocdai'),
    'mc':    ('#7a2fb0', '#2e2347', '#1d1410', 'tuft'),
    'ong':   ('#e08a2c', '#4a3a2a', '#1d1410', 'cap'),
    'dan1':  ('#3f7fc0', '#33507a', '#5a3a28', 'cap'),
    'dan2':  ('#2f9a6c', '#1f5a46', '#2b1d14', 'straw'),
    'dan3':  ('#b8443c', '#5b2a22', '#3a2a1c', 'bandana'),
    'vua':   ('#e0a51f', '#8a5a10', '#1d1410', 'vuong'),
    'tuong': ('#3a6fc4', '#24427a', '#2b1d14', 'giap'),
    'quansu':('#e9e4d8', '#9a927e', '#1d1410', 'khan'),
    'nai1':  ('#3a6fc4', '#24427a', '#3a2a1c', 'bandana'),
    'nai2':  ('#c73d32', '#7d1f1c', '#3a2a1c', 'cap'),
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
    elif kind == 'top':
        rrect(cr, x-15, y-46, 30, 31, '#2c2438'); rrect(cr, x-15, y-23, 30, 6, '#e0453c', 1.1)
        ell(cr, x, y-15, 25, 4.6); paint(cr, '#2c2438')
    elif kind == 'canhchuon':                                      # mũ cánh chuồn
        for sg in (-1, 1): ell(cr, x+sg*29, y-22, 12, 4.6); paint(cr, '#2b2730', 1.3)
        cr.new_path(); cr.move_to(x-18, y-13); cr.curve_to(x-20, y-38, x+20, y-38, x+18, y-13); cr.close_path(); paint(cr, '#2b2730')
        rrect(cr, x-18, y-18, 36, 5, '#ffce3a', 1.0)
    elif kind == 'su':                                             # mũ sứ: cao, đỏ, viền vàng
        rrect(cr, x-14, y-45, 28, 30, '#a8231f'); rrect(cr, x-22, y-19, 44, 6, '#ffce3a', 1.2)
        ell(cr, x, y-49, 5, 5); paint(cr, '#ffce3a', 1.1); ell(cr, x, y-31, 4, 5); paint(cr, '#4fd0a0', 1.0)
    elif kind == 'non':                                            # nón lính
        cr.new_path(); cr.move_to(x-31, y-12); cr.line_to(x, y-37); cr.line_to(x+31, y-12); cr.close_path(); paint(cr, '#e9c46a')
        ell(cr, x, y-37, 3.6, 3.6); paint(cr, '#c8322b', 1.0)
    elif kind == 'da':                                             # mũ da viền lông
        cr.new_path(); cr.move_to(x-20, y-15); cr.curve_to(x-20, y-36, x+20, y-36, x+20, y-15); cr.close_path(); paint(cr, '#4a3a34')
        ell(cr, x, y-15, 24, 5.5); paint(cr, '#b9a58c', 1.3); ell(cr, x, y-35, 3.4, 5); paint(cr, '#b9a58c', 1.0)
    elif kind == 'vuong':                                          # mũ vua: bản phẳng có tua
        rrect(cr, x-15, y-30, 30, 16, '#2b2730'); rrect(cr, x-30, y-37, 60, 7, '#2b2730', 1.3)
        for dx in (-26, -19, 19, 26):
            stroke_line(cr, [(x+dx, y-30), (x+dx, y-17)], 1.4, '#c8322b'); ell(cr, x+dx, y-16, 2.4, 2.4); col(cr, '#ffd23f'); cr.fill()
        ell(cr, x, y-22, 4.5, 4.5); paint(cr, '#ffd23f', 1.1)
    elif kind == 'giap':                                           # mũ trụ đồng, ngù đỏ
        cr.new_path(); cr.move_to(x-22, y-13); cr.curve_to(x-22, y-34, x-4, y-36, x, y-42); cr.curve_to(x+4, y-36, x+22, y-34, x+22, y-13); cr.close_path(); paint(cr, '#b9a15a')
        rrect(cr, x-24, y-17, 48, 6, '#8d7436', 1.2); ell(cr, x, y-47, 5, 7); paint(cr, '#d23a34', 1.2)
    elif kind == 'khan':                                           # khăn thư sinh
        cr.new_path(); cr.move_to(x-19, y-13); cr.curve_to(x-22, y-34, x+22, y-34, x+19, y-13); cr.close_path(); paint(cr, '#4a6a8a')
        cr.new_path(); cr.move_to(x+14, y-18); cr.line_to(x+31, y-8); cr.line_to(x+25, y+3); cr.line_to(x+13, y-12); cr.close_path(); paint(cr, '#3a5574', 1.2)
    elif kind == 'tocdai':                                         # tóc dài hai bên, mái lệch, kẹp nơ
        for sg in (-1, 1):
            cr.new_path(); cr.move_to(x+sg*14, y-23); cr.curve_to(x+sg*33, y-20, x+sg*27, y+8, x+sg*35, y+22)
            cr.curve_to(x+sg*26, y+27, x+sg*19, y+18, x+sg*21, y+4); cr.curve_to(x+sg*24, y-8, x+sg*19, y-15, x+sg*10, y-19); cr.close_path(); paint(cr, '#3a2416', 1.5)
        cr.new_path(); cr.move_to(x-25, y-9); cr.curve_to(x-28, y-36, x+28, y-36, x+25, y-9); cr.curve_to(x+10, y-22, x-4, y-12, x-25, y-9); cr.close_path(); paint(cr, '#3a2416', 1.6)
        ell(cr, x+17, y-24, 6, 4.5); paint(cr, '#ffd23f', 1.2)
    elif kind == 'tuft':
        cr.new_path(); cr.move_to(x-12, y-19); cr.curve_to(x-14, y-34, x+2, y-28, x+1, y-36); cr.curve_to(x+10, y-30, x+13, y-27, x+9, y-19); cr.close_path(); paint(cr, '#4a2c1a')

HAIR = {'binh': '#5a3320', 'binh2': '#5a3320', 'blue0': '#2a1a12', 'blue1': '#8a4a1e', 'blue2': '#3a2a20', 'hung': '#2b1d14',
        'green0': '#3a2416', 'green1': '#1d130c', 'green2': '#6a3c1c', 'red0': '#8a4a1e', 'red1': '#3a2416', 'red2': '#1d130c', 'kid': '#4a2c1a', 'sep': '#77706c',
        'trang': '#1d130c', 'su': '#3a2416', 'quan1': '#77706c', 'quan2': '#2b1d14', 'linh1': '#2a1a12', 'linh2': '#3a2416',
        'thutuong': '#1d130c', 'tuongdich': '#2b1d14', 'dich1': '#3a2416', 'dich2': '#1d130c', 'otis': '#5a3320', 'nghi': '#77706c', 'dan1': '#2a1a12', 'dan2': '#8a4a1e', 'dan3': '#3a2416', 'vua': '#3a2416', 'tuong': '#1d130c', 'quansu': '#9a928a', 'co': '#3a2416', 'tudor': '#8a4a1e', 'dido': '#3a2416', 'hama': '#77706c', 'mc': '#4a2c1a', 'ong': '#1d130c', 'nai1': '#2a1a12', 'nai2': '#3a2416'}
HX, HY, HR = 0, -70, 24                        # tâm và bán kính đầu

SHAPE = {   # (rộng đầu, cao đầu, rộng thân, cao người): mỗi người một dáng
    'binh': (1.0, 1.0, 1.0, 1.0), 'binh2': (1.0, 1.0, 1.0, 1.0), 'blue0': (.9, 1.08, .85, 1.08), 'blue1': (.92, .88, .9, .82), 'blue2': (1.14, .92, 1.35, .94),
    'hung': (1.1, .96, 1.3, 1.02), 'green0': (.86, 1.12, .8, 1.14), 'green1': (1.16, .9, 1.4, .86), 'green2': (.94, .94, .95, .95),
    'red0': (.9, 1.08, .9, 1.06), 'red1': (1.1, .94, 1.2, .94), 'red2': (.96, 1.0, 1.0, 1.0),
    'sep': (1.14, .94, 1.38, .96),
    'trang': (1.0, 1.0, 1.0, 1.0), 'su': (1.14, .94, 1.36, 1.0), 'quan1': (.92, 1.06, .9, 1.04), 'quan2': (1.08, .92, 1.2, .93), 'linh1': (.95, .95, 1.1, .94), 'linh2': (1.05, .95, 1.15, .9),
    'thutuong': (1.02, .98, 1.18, 1.02), 'tuongdich': (1.14, .94, 1.34, 1.04), 'dich1': (.94, 1.0, 1.05, .94), 'dich2': (1.06, .94, 1.15, .9),
    'otis': (.98, 1.02, 1.06, 1.04), 'nghi': (1.16, .92, 1.4, .95), 'dan1': (.92, 1.04, .9, .96), 'dan2': (1.08, .92, 1.2, .9), 'dan3': (.96, .98, 1.0, .94),
    'vua': (1.16, .93, 1.36, 1.0), 'tuong': (1.02, .98, 1.18, 1.02), 'quansu': (.94, 1.05, .92, 1.0), 'co': (.96, 1.0, .9, .98), 'tudor': (1.0, 1.02, 1.05, 1.04), 'dido': (.96, 1.02, .92, 1.04), 'hama': (1.0, 1.0, 1.05, 1.05), 'mc': (1.0, 1.02, 1.0, 1.06), 'ong': (1.14, .94, 1.36, .96), 'nai1': (.92, .92, .9, .86), 'nai2': (.96, .9, .95, .86)}

def stroke_line(cr, pts, w, c=INK):
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    col(cr, c); cr.set_line_width(w); cr.new_path(); cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.stroke()

def stick(cr, pts):
    """tay chân que: đen mảnh, gập ở khớp"""
    stroke_line(cr, pts, 4.0)

def hand(cr, p):
    ell(cr, p[0], p[1], 4.3, 4.0); col(cr, '#ffffff'); cr.fill_preserve(); col(cr, INK); cr.set_line_width(2.0); cr.stroke()

def head(cr, x, y, who, expr):
    base = {'angry': ((1.0, .86, .84), (.98, .55, .52), (.80, .30, .32))}.get(expr, ((1.0, 1.0, 1.0), (.95, .96, .99), (.70, .74, .86)))
    g = cairo.RadialGradient(x-9, y-9, 2, x-2, y, HR*1.45)
    for at, c in zip((0, .6, 1.0), base): g.add_color_stop_rgb(at, *c)
    ell(cr, x, y, HR+1, HR); cr.set_source(g); cr.fill()
    cr.save(); ell(cr, x, y, HR+1, HR); cr.clip()
    ell(cr, x, y-HR+4, HR*1.3, 9); cr.set_source_rgba(.25, .2, .4, .22); cr.fill()                 # bóng vành mũ
    for sg in (-1, 1):                                                                              # tóc mai
        cr.new_path(); cr.move_to(x+sg*8, y-HR); cr.curve_to(x+sg*17, y-12, x+sg*19, y-6, x+sg*(HR-3), y+4)
        cr.line_to(x+sg*(HR+8), y+4); cr.line_to(x+sg*(HR+8), y-HR-4); cr.close_path(); col(cr, HAIR[who]); cr.fill()
    cr.restore()
    ell(cr, x, y, HR+1, HR); col(cr, INK); cr.set_line_width(2.4); cr.stroke()

def face(cr, x, y, expr, mouth, blink, look=0.0):
    ey = y+1
    for s in (-1, 1):
        ex = x+s*8.6
        if expr == 'strain':
            stroke_line(cr, [(ex+s*4.4, ey-4.0), (ex-s*3.2, ey), (ex+s*4.4, ey+3.6)], 2.6)
        elif expr == 'happy' or blink:
            col(cr, INK); cr.set_line_width(2.6); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.new_path()
            if expr == 'happy': cr.arc(ex, ey+2.5, 4.0, math.pi*1.12, math.pi*1.88)
            else: cr.move_to(ex-3.6, ey); cr.line_to(ex+3.6, ey)
            cr.stroke()
        elif expr == 'shock':
            ell(cr, ex, ey, 6.6, 7.4); col(cr, '#ffffff'); cr.fill_preserve(); col(cr, INK); cr.set_line_width(2.0); cr.stroke()
            ell(cr, ex+look, ey+.5, 1.8, 1.8); col(cr, INK); cr.fill()
        else:
            ell(cr, ex+look*2.0, ey, 2.9, 3.9); col(cr, INK); cr.fill()
            ell(cr, ex+look*2.0+.9, ey-1.4, .9, .9); col(cr, '#ffffff'); cr.fill()
            if expr == 'smug': stroke_line(cr, [(ex-5.4, ey-3.4), (ex+5.4, ey-2.6)], 2.4)      # mí sụp
        tilt = {'strain': 5.2, 'doubt': 2.6 if s < 0 else -1.0, 'angry': 4.6, 'worry': -4.0, 'smug': 1.2 if s > 0 else -2.6, 'shock': -1.6}.get(expr, 0.0)
        by = ey-9.2-(4 if expr == 'shock' else 0)-(4.5 if expr == 'doubt' and s > 0 else 0)-(3 if expr == 'joy' else 0)
        stroke_line(cr, [(ex-s*5.2, by+tilt*.5), (ex+s*5.6, by-tilt*.5)], 3.4)                  # đầu mày trong thấp khi giận
    my = y+13
    if mouth == 'open' or expr == 'shock':
        rx, ry = (5.0, 7.0) if expr == 'shock' else (6.6, 5.6)
        ell(cr, x, my, rx, ry); col(cr, '#5a1418'); cr.fill_preserve(); col(cr, INK); cr.set_line_width(1.8); cr.stroke()
        ell(cr, x, my+ry*.5, rx*.6, ry*.32); col(cr, '#ff6f78'); cr.fill()
    elif mouth == 'half':
        ell(cr, x, my, 4.8, 2.8); col(cr, '#5a1418'); cr.fill_preserve(); col(cr, INK); cr.set_line_width(1.8); cr.stroke()
    elif expr in ('joy',):
        cr.new_path(); cr.move_to(x-9, my-4); cr.curve_to(x-7, my+11, x+7, my+11, x+9, my-4); cr.close_path(); col(cr, '#5a1418'); cr.fill_preserve(); col(cr, INK); cr.set_line_width(1.9); cr.stroke()
        ell(cr, x, my+4.2, 4.4, 2.4); col(cr, '#ff6f78'); cr.fill()
    elif expr == 'doubt':
        stroke_line(cr, [(x-5, my+1.5), (x-1, my-.5), (x+5, my-1.5)], 2.3)
    elif expr in ('angry', 'strain'):                                                            # nghiến răng
        cr.new_path(); cr.rectangle(x-7, my-3, 14, 6.4); col(cr, '#ffffff'); cr.fill_preserve(); col(cr, INK); cr.set_line_width(1.8); cr.stroke()
        for dx in (-3.4, 0, 3.4): stroke_line(cr, [(x+dx, my-3), (x+dx, my+3.4)], 1.1)
    elif expr == 'happy':
        cr.new_path(); cr.arc(x, my-3, 6.8, 0, math.pi); cr.close_path(); col(cr, '#ffffff'); cr.fill_preserve(); col(cr, INK); cr.set_line_width(1.9); cr.stroke()
    else:
        col(cr, INK); cr.set_line_width(2.3); cr.new_path()
        if expr == 'smug': cr.arc(x+2, my-5, 6.5, math.pi*.2, math.pi*.7)
        elif expr == 'worry': cr.arc(x, my+5, 5, math.pi*1.25, math.pi*1.75)
        else: cr.move_to(x-3.8, my); cr.line_to(x+3.8, my)
        cr.stroke()

ROBED = ('trang', 'su', 'quan1', 'quan2', 'vua', 'quansu', 'hama')

def robe(cr, who, shirt, pants):
    """áo quan dài quá gối, đai vàng, bổ tử trước ngực"""
    cr.new_path(); cr.move_to(-7, -50); cr.curve_to(-15, -44, -14, -28, -16, -10); cr.curve_to(-6, -6, 6, -6, 16, -10)
    cr.curve_to(14, -28, 15, -44, 7, -50); cr.close_path(); paint(cr, shirt, 1.8)
    for sg in (-1, 1): ell(cr, sg*10.2, -44.5, 4.6, 4.2); paint(cr, shirt, 1.3)
    stroke_line(cr, [(0, -49), (-4, -40)], 2.2, '#fff6e8')
    rrect(cr, -6.5, -41, 13, 11, '#ffce3a', 1.0); ell(cr, 0, -35.5, 3.4, 3.4); col(cr, '#c8322b' if who != 'su' else '#1f8a70'); cr.fill()
    rrect(cr, -13.5, -28, 27, 4.4, '#ffce3a', 1.1)
    stroke_line(cr, [(0, -23), (0, -9)], 1.4, pants)
    ell(cr, 6.5, -28, 6.5, 17); cr.set_source_rgba(.05, 0, .15, .18); cr.fill()

def torso(cr, who, shirt, pants):
    if who in ROBED: robe(cr, who, shirt, pants); return
    cr.new_path(); cr.move_to(-7, -50); cr.curve_to(-14, -44, -15, -30, -11, -23); cr.curve_to(-4, -20, 4, -20, 11, -23)
    cr.curve_to(15, -30, 14, -44, 7, -50); cr.close_path(); paint(cr, shirt, 1.8)
    for sg in (-1, 1): ell(cr, sg*10.2, -44.5, 4.6, 4.2); paint(cr, shirt, 1.3)                       # vai áo
    stroke_line(cr, [(0, -46), (0, -30)], 1.0)                                                       # nẹp áo
    cr.new_path(); cr.rectangle(-9.6, -39, 6.4, 6.0); paint(cr, shirt, .9)                           # túi ngực
    ell(cr, 5.5, -36, 6.5, 12); cr.set_source_rgba(.05, 0, .15, .18); cr.fill()                      # mảng tối tạo khối
    cr.new_path(); cr.move_to(-11.6, -29); cr.line_to(11.6, -29); cr.line_to(11, -23); cr.curve_to(4, -20, -4, -20, -11, -23); cr.close_path(); paint(cr, pants, 1.4)
    if who.startswith('red'):
        for a, b in ((-9, 9), (9, -9)): stroke_line(cr, [(a, -47), (b, -30)], 3.0, '#f4f1e8')
    elif who == 'hung':
        for yy in (-44, -38.5, -33): ell(cr, 0, yy, 1.9, 1.9); col(cr, '#ffd23f'); cr.fill()
        for sg in (-1, 1): ell(cr, sg*9, -47, 5.2, 3.0); paint(cr, '#ffce3a', 1.0)
    elif who in ('sep', 'otis', 'nghi', 'mc', 'tudor'):
        cr.new_path(); cr.move_to(-7, -50); cr.line_to(7, -50); cr.line_to(0, -36); cr.close_path(); paint(cr, '#fff6e8', 1.1)
        cr.new_path(); cr.move_to(-2.6, -48); cr.line_to(2.6, -48); cr.line_to(3.6, -34); cr.line_to(0, -29); cr.line_to(-3.6, -34); cr.close_path(); paint(cr, '#e0453c', 1.0)
    elif who.startswith('green'):
        stroke_line(cr, [(-9, -47), (8, -30)], 2.6, '#c9b06a')
    else:                                                                                        # khăn quàng cổ
        cr.new_path(); cr.move_to(-8, -50); cr.line_to(8, -50); cr.line_to(1, -40); cr.close_path()
        paint(cr, '#ff8a1f' if who.startswith('binh') else '#e8453c', 1.3)

def rrect(cr, x, y, w, h, fill, lw=1.6):
    cr.new_path(); cr.rectangle(x, y, w, h); paint(cr, fill, lw)

def prop(cr, kind, t, a, b):
    """đạo cụ; a, b = hai bàn tay (trái, phải)"""
    if kind == 'stop':                                          # biển cấm đi đều
        x, y = b[0]+11, b[1]; stroke_line(cr, [(b[0]-2, b[1]+9), (x, y-26)], 3.2, '#8a5a30')
        ell(cr, x, y-42, 17, 17); paint(cr, '#ffffff', 2.0); ell(cr, x, y-42, 14.5, 14.5); col(cr, '#e8332b'); cr.set_line_width(4.6); cr.stroke()
        for dx in (-5, 4): rrect(cr, x+dx-2, y-50, 5, 11, '#2b1d14', .8); rrect(cr, x+dx-2, y-41, 8, 4, '#2b1d14', .8)
        stroke_line(cr, [(x-10.5, y-52.5), (x+10.5, y-31.5)], 4.6, '#e8332b')
    elif kind == 'drum':
        ell(cr, 0, -27, 15, 6); paint(cr, '#f4ead2'); rrect(cr, -15, -27, 30, 15, '#d23a34'); ell(cr, 0, -12, 15, 5, 0, math.pi); paint(cr, '#d23a34')
        ell(cr, 0, -27, 15, 6); paint(cr, '#f4ead2')
        for sg, h in ((-1, a), (1, b)): stroke_line(cr, [h, (sg*5, -29+(4 if math.sin(2*math.pi*P_RUNG*t*2+sg) > 0 else -3))], 2.4, '#c98a4c')
    elif kind == 'flag':
        x, y = b; stroke_line(cr, [(x, y+6), (x, y-40)], 2.8, '#8a5a30')
        cr.new_path(); cr.move_to(x, y-40); cr.curve_to(x+9, y-44+4*math.sin(t*12), x+18, y-34+4*math.sin(t*12+2), x+28, y-37+3*math.sin(t*12+4))
        cr.line_to(x+27, y-22+3*math.sin(t*12+4)); cr.curve_to(x+17, y-19+4*math.sin(t*12+2), x+9, y-29+4*math.sin(t*12), x, y-25); cr.close_path(); paint(cr, '#ffd23f')
    elif kind == 'map':
        x0, x1, y = a[0], b[0], a[1]
        cr.new_path(); cr.move_to(x0, y-13); cr.line_to(x0+(x1-x0)/2, y-10); cr.line_to(x1, y-14); cr.line_to(x1, y+6); cr.line_to(x0+(x1-x0)/2, y+10); cr.line_to(x0, y+7); cr.close_path(); paint(cr, '#f2dfae')
        stroke_line(cr, [(x0+4, y-3), (x0+11, y+2), (x0+17, y-4), (x1-6, y-1)], 1.3, '#b5483a')
    elif kind == 'bread':
        x, y = b
        cr.save(); cr.translate(x, y); cr.rotate(-.5); ell(cr, 0, -3, 12, 5.5); paint(cr, '#e0a04a')
        for dx in (-5, 0, 5): stroke_line(cr, [(dx-1.5, -6), (dx+1.5, -2)], 1.2, '#9a5a20')
        cr.restore()
    elif kind == 'lift':                                        # nâng nắp vuông quá đầu, lắc xoay
        x, y = (a[0]+b[0])/2, min(a[1], b[1])-19
        cr.save(); cr.translate(x, y); cr.rotate(.55*math.sin(t*3.2)); lid2d(cr, 0, 0, 25); cr.restore()
    elif kind == 'sign':
        x, y = a[0]+6, a[1]-6
        rrect(cr, x-11, y-9, 23, 28, '#fff7de', 1.5)
        for k in range(3): stroke_line(cr, [(x-7, y-3+k*6), (x+7, y-3+k*6)], 1.3, '#8d836b')
        u = math.sin(t*16); stroke_line(cr, [(b[0]+1, b[1]+3), (x+4+3*u, y+13)], 3.0, '#1d5fbf')
    elif kind == 'baton':
        x, y = b; up = math.sin(2*math.pi*P_RUNG*t)
        stroke_line(cr, [(x, y+4), (x+12, y-18-6*up)], 3.4, '#8a1f1f'); ell(cr, x+12, y-18-6*up, 3.6, 3.6); paint(cr, '#ffd23f', 1.2)

def lid2d(cr, x, y, r):
    """nắp cống vuông vẽ tay, tâm (x, y), nửa cạnh r"""
    rrect(cr, x-r, y-r*.82, 2*r, 1.64*r, '#7d8796', 2.0); rrect(cr, x-r*.76, y-r*.6, 1.52*r, 1.2*r, '#5c6676', 1.2)
    for k in (-1, 0, 1): stroke_line(cr, [(x-r*.55, y+k*r*.3), (x+r*.55, y+k*r*.3)], 2.2, '#aeb8c6')

def lost_hat(cr, who, x, y, a):
    """mũ bay khỏi đầu"""
    cr.save(); cr.translate(x, y); cr.rotate(a); cr.scale(1.12, 1.12); hat(cr, STYLE[who][3], 0, 14); cr.restore()

def draw(cr, who, t, act='idle', expr='flat', phase=0.0, mouth='flat', turn=0.0, nohat=False, lump=0.0):
    """gốc (0,0) = giữa hai bàn chân, trục y hướng xuống, người cao ~100"""
    shirt, pants, shoe, hk = STYLE[who]
    hw, hh, bw, tall = SHAPE.get(who, (1.0, 1.0, 1.0, 1.0))
    bob, tilt, lean = math.sin(t*3.1+phase*6)*.8, 0.0, 0.0
    hunch = {'worry': .13, 'strain': .17, 'joy': -.12, 'doubt': -.08}.get(expr, 0.0)          # thân nói cùng nét mặt
    legs = [[(-5, -24), (-7, -13), (-8, -2)], [(5, -24), (7, -13), (8, -2)]]
    arms = [[(-9, -45), (-18, -37), (-20, -27)], [(9, -45), (18, -37), (20, -27)]]
    if act in ('walk', 'march', 'hop'):
        rate = {'walk': 2.0, 'march': P_RUNG, 'hop': 1.7}[act]
        ph = 2*math.pi*(rate*t+(phase if act != 'march' else 0.0))
        s = math.sin(ph); amp = 25 if act == 'march' else 9
        for i, sg in enumerate((1, -1)):
            lift = max(0.0, sg*s)*amp; up = lift > 0
            legs[i] = [(sg*-5, -24), (sg*-7-(8 if act == 'march' else 3)*up, -13-lift*.75), (sg*-8+(2 if act == 'march' else 0)*up, -2-lift)]
            sw = -sg*s*(1.45 if act == 'march' else .8)
            arms[i] = [(sg*-9, -45), (sg*-16+sw*5, -37-abs(sw)*3), (sg*-16+sw*14, -30-max(0, sw)*16)]
        bob = -abs(math.cos(ph))*(3.0 if act == 'march' else 2.0); lean = .05 if act == 'walk' else -.04
        if act == 'hop':
            bob = -abs(math.sin(ph*.5+phase*3))*13; tilt = .15*math.sin(ph*.5+phase*9)
    elif act == 'point':
        arms[1] = [(9, -45), (23, -46), (36, -50+math.sin(t*9)*2)]; arms[0] = [(-9, -45), (-21, -38), (-11, -30)]; lean = .09
    elif act == 'jump':
        bob = -abs(math.sin(t*7+phase*4))*12
        arms = [[(-9, -45), (-22, -55), (-27, -72)], [(9, -45), (22, -55), (27, -72)]]
    elif act == 'fall':                                        # rơi: tay quạt tròn, chân đạp
        a0 = t*17+phase*5
        arms = [[(sg*9, -45), (sg*(22+4*math.cos(a0+sg)), -52+9*math.sin(a0+sg)), (sg*(28+9*math.cos(a0*1.1+sg)), -58+22*math.sin(a0*1.1+sg))] for sg in (-1, 1)]
        legs = [[(sg*5, -24), (sg*(13+5*math.sin(a0+sg*2)), -16), (sg*(17+8*math.sin(a0*.9+sg*2)), -10+10*math.cos(a0+sg))] for sg in (-1, 1)]
    elif act == 'rally':                                       # hò reo: hai tay đấm lên theo nhịp, nhún người
        u = abs(math.sin(math.pi*P_RUNG*t*2))
        arms = [[(sg*9, -45), (sg*(33+3*u), -46-10*u), (sg*(38+4*u), -68-24*u)] for sg in (-1, 1)]
        legs = [[(sg*5, -24), (sg*(14-4*u), -12), (sg*12, -2)] for sg in (-1, 1)]; bob = 5-9*u
    elif act == 'recoil':                                      # giật lùi, một chân co
        arms = [[(-9, -45), (-30, -44), (-39, -62)], [(9, -45), (31, -50), (37, -72+math.sin(t*19)*3)]]
        legs = [[(-5, -24), (-9, -13), (-14, -2)], [(5, -24), (17, -19), (14, -9)]]; lean = -.24
    elif act == 'sit':
        legs = [[(-5, -23), (-2, -13), (-13, -5)], [(5, -23), (14, -15), (7, -4)]]
        arms = [[(-9, -45), (-20, -44), (-19, -58)], [(9, -45), (20, -44), (19, -58)]]
    elif act == 'swim':
        if who == 'hung':                                      # vẫn đếm nhịp: hai tay vung đều trên mặt nước
            for i, sg in enumerate((-1, 1)):
                up = max(0.0, sg*math.sin(2*math.pi*P_RUNG*t))
                arms[i] = [(sg*9, -45), (sg*23, -43-6*up), (sg*24, -50-20*up)]
        else:
            arms = [[(sg*9, -45), (sg*22, -52), (sg*(27+4*math.sin(t*14+sg)), -68+7*math.sin(t*11+sg*2+phase))] for sg in (-1, 1)]
    elif act == 'stop':                                        # giơ biển cấm
        arms = [[(-9, -45), (-22, -52), (-30, -46+math.sin(t*9)*2)], [(9, -45), (22, -44), (27, -52)]]; lean = .06
    elif act == 'drum':
        arms = [[(sg*9, -45), (sg*21, -36), (sg*15, -31+3*math.sin(2*math.pi*P_RUNG*t*2+sg))] for sg in (-1, 1)]; bob = -abs(math.sin(math.pi*P_RUNG*t*2))*2
    elif act == 'flag':
        arms = [[(-9, -45), (-19, -38), (-19, -29)], [(9, -45), (23, -52), (26+3*math.sin(t*8), -60)]]; bob = -abs(math.sin(t*6))*4
    elif act == 'map':
        arms = [[(sg*9, -45), (sg*19, -37), (sg*15, -40)] for sg in (-1, 1)]
    elif act == 'eat':
        u = max(0.0, math.sin(t*5)); arms = [[(-9, -45), (-21, -37), (-11, -29)], [(9, -45), (23, -42), (19-8*u, -46-9*u)]]
    elif act == 'laugh':                                       # ôm bụng cười ngửa
        arms = [[(-9, -45), (-20, -36), (-6, -31)], [(9, -45), (23, -46), (33, -52+math.sin(t*14)*3)]]; lean = -.16+.05*math.sin(t*17); bob = -abs(math.sin(t*17))*3
    elif act == 'cross':
        arms = [[(-9, -45), (-18, -35), (7, -37)], [(9, -45), (18, -33), (-7, -34)]]
    elif act == 'push':
        u = max(0.0, math.sin(t*5.0)); arms = [[(sg*9, -45), (18+8*u, -47+sg*3), (28+14*u, -46+sg*4)] for sg in (-1, 1)]; lean = .12+.1*u
    elif act == 'baton':
        arms = [[(-9, -45), (-20, -36), (-11, -29)], [(9, -45), (22, -46), (25, -54-5*math.sin(2*math.pi*P_RUNG*t))]]
    elif act == 'drag':                                        # lê dép, người chúi
        s = math.sin(t*7); legs = [[(-5, -24), (-4, -12), (-6+5*s, -2)], [(5, -24), (15, -13), (19, -2)]]
        arms = [[(-9, -45), (-15, -32), (-15+4*s, -20)], [(9, -45), (17, -34), (18-4*s, -21)]]; lean = .2
    elif act == 'idle':                                        # đứng cũng có việc: chống nạnh, lo, vẫy
        if expr == 'smug': arms = [[(sg*9, -45), (sg*23, -37), (sg*11, -29)] for sg in (-1, 1)]
        elif expr == 'worry': arms = [[(sg*9, -45), (sg*18, -36), (sg*5, -45+math.sin(t*8+sg)*1.5)] for sg in (-1, 1)]
        elif expr == 'happy': arms[1] = [(9, -45), (21, -50), (24+4*math.sin(t*10+phase*7), -66)]
        elif expr == 'shock': arms = [[(sg*9, -45), (sg*23, -52), (sg*28, -68+math.sin(t*20+sg)*3)] for sg in (-1, 1)]
    if act == 'carry':                                         # ôm tảng đá trước bụng, bước nặng
        ph = 2*math.pi*(1.5*t+phase); bob = 2.5-abs(math.cos(ph))*2.2
        arms = [[(sg*9, -45), (sg*21, -34), (sg*9, -27)] for sg in (-1, 1)]
        legs = [[(sg*5, -24), (sg*11, -13-max(0.0, sg*math.sin(ph))*4), (sg*11, -2-max(0.0, sg*math.sin(ph))*6)] for sg in (-1, 1)]
    elif act == 'lift':                                        # hai tay đội cái nắp nặng, chân trụ rộng, người run
        sh = math.sin(t*23)*.9
        arms = [[(sg*9, -45), (sg*27, -54+sh), (sg*19, -74+sh)] for sg in (-1, 1)]
        legs = [[(sg*5, -24), (sg*16, -14), (sg*15, -2)] for sg in (-1, 1)]; bob = 3+sh
    elif act == 'climb':                                       # bám thang tụt xuống: tay chân so le
        u = math.sin(t*9)
        arms = [[(sg*9, -45), (sg*21, -52-sg*u*7), (sg*11, -66-sg*u*10)] for sg in (-1, 1)]
        legs = [[(sg*5, -24), (sg*16, -16+sg*u*5), (sg*8, -5+sg*u*7)] for sg in (-1, 1)]
    elif act == 'kick':                                        # tung chân đạp, người ngả ra sau
        u = min(1.0, max(0.0, (t-.3)/.22))
        legs = [[(-5, -24), (-9, -13), (-10, -2)], [(5, -24), (14+8*u, -14-10*u), (18+22*u, -4-24*u)]]
        arms = [[(-9, -45), (-28, -47), (-35, -62)], [(9, -45), (17, -58), (8, -68)]]; lean = -.22*u
    elif act == 'present':                                     # xoè tay chào hàng, người ưỡn
        u = math.sin(t*5)
        arms = [[(-9, -45), (-27, -43), (-37, -54-4*u)], [(9, -45), (29, -47), (39, -60+5*u)]]; lean = -.07+.04*u
    elif act == 'sign':
        arms = [[(-9, -45), (-20, -36), (-13, -33)], [(9, -45), (18, -33), (2, -31+math.sin(t*16))]]; lean = .1
    elif act == 'quit':                                        # quay ngoắt, khoanh tay, hất cằm
        arms = [[(-9, -45), (-20, -36), (8, -38)], [(9, -45), (20, -34), (-8, -35)]]; lean = -.13
        legs = [[(-5, -24), (-10, -13), (-13, -2)], [(5, -24), (10, -13), (12, -2-max(0.0, math.sin(t*11))*4)]]
    if act in ('drum', 'baton', 'eat', 'map', 'flag') and who not in ('binh2',):
        ph = 2*math.pi*(P_RUNG if act in ('drum', 'baton') else 1.6)*t
        for i, sg in enumerate((1, -1)):
            lift = max(0.0, sg*math.sin(ph))*(13 if act in ('drum', 'baton') else 6)
            legs[i] = [(sg*-5, -24), (sg*-7-(4 if lift else 0), -13-lift*.7), (sg*-8, -2-lift)]
    cr.save(); cr.scale(1.0, tall); cr.rotate(tilt); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for leg in legs:
        stick(cr, leg); fx, fy = leg[-1]
        ell(cr, fx+(2.6 if fx > 0 else -2.6), fy, 6.2, 3.4); paint(cr, shoe, 1.4)
    cr.translate(0, bob)
    cr.translate(0, -24); cr.rotate(lean+hunch); cr.translate(0, 24)
    stick(cr, arms[0]); hand(cr, arms[0][-1])
    cr.save(); cr.scale(bw, 1.0); torso(cr, who, shirt, pants); cr.restore()
    cr.save(); cr.translate(0, -48)                              # đầu nghiêng riêng quanh cổ
    nod = .09*math.sin(t*2.3+phase*5)+{'smug': -.13, 'worry': .12, 'angry': .06, 'shock': -.05}.get(expr, 0.0)
    cr.rotate(nod+.08*turn); cr.scale(hw, hh/tall); cr.translate(0, 48)
    head(cr, HX, HY, who, expr)
    cr.save(); cr.translate(turn*7.5, 0)                        # quay mặt: ngũ quan dồn về phía đang nhìn
    face(cr, HX, HY, expr, mouth, (t*.9+phase*3.7) % 3.1 < .12, look=turn if turn else math.sin(t*.8+phase*5)*.5)
    if who in ('hung', 'tuongdich'):
        cr.new_path(); cr.move_to(0, HY+9); cr.curve_to(-7, HY+4, -15, HY+9, -21, HY+3); cr.curve_to(-17, HY+15, -6, HY+14, 0, HY+11)
        cr.curve_to(6, HY+14, 17, HY+15, 21, HY+3); cr.curve_to(15, HY+9, 7, HY+4, 0, HY+9); cr.close_path(); col(cr, HAIR[who]); cr.fill()
    cr.restore()
    if not nohat: cr.save(); cr.translate(0, HY-HR+21); cr.scale(1.12, 1.12); hat(cr, hk, 0, 0); cr.restore()
    if lump:                                                      # cục u đội lên đúng đỉnh đầu
        g = lump*(1+.08*math.sin(t*12))
        ell(cr, 6, HY-HR+3-9*g, 10*g, 12*g); paint(cr, '#ff6a5c', 1.6)
        stroke_line(cr, [(2, HY-HR-6-9*g), (9, HY-HR-2-9*g)], 2.0, '#fff1e8')
    if expr in ('worry', 'shock', 'strain'):                              # giọt mồ hôi
        cr.new_path(); dy = (t*9+phase*11) % 7
        cr.move_to(HR+4, HY-8+dy); cr.curve_to(HR+9, HY-1+dy, HR+9, HY+3+dy, HR+4, HY+3+dy); cr.curve_to(HR-1, HY+3+dy, HR-1, HY-1+dy, HR+4, HY-8+dy)
        col(cr, '#8fd6ff'); cr.fill_preserve(); col(cr, INK); cr.set_line_width(1.2); cr.stroke()
    if expr == 'angry':                                         # xì khói
        for sg in (-1, 1):
            u = (t*2.2+(sg > 0)*.5) % 1
            for dx, dy, r in ((0, 0, 5), (6, -4, 3.6), (2, -8, 3.0)):
                ell(cr, sg*(HR+5+10*u+dx*.6), HY-14-8*u+dy, r*(.6+u*.7), r*(.6+u*.7)); cr.set_source_rgba(1, 1, 1, .95*(1-u)); cr.fill()
    cr.restore()
    if act in ('drum', 'map'): stick(cr, arms[1])
    if act in ('stop', 'drum', 'flag', 'map', 'baton', 'lift', 'sign'): prop(cr, act, t, arms[0][-1], arms[1][-1])
    if act == 'drag': ell(cr, 27, -2, 7, 2.6); paint(cr, '#ff6fa0', 1.2)                       # chiếc dép tuột
    if act == 'map': hand(cr, arms[0][-1])
    if act not in ('drum', 'map'): stick(cr, arms[1])
    hand(cr, arms[1][-1])
    if act == 'eat': prop(cr, 'bread', t, arms[0][-1], arms[1][-1])
    if act == 'carry':
        cr.new_path(); cr.move_to(-16, -27+bob); cr.line_to(-12, -40+bob); cr.line_to(2, -43+bob); cr.line_to(15, -37+bob); cr.line_to(17, -24+bob); cr.line_to(3, -18+bob); cr.line_to(-10, -20+bob); cr.close_path(); paint(cr, '#97928c', 1.7)
        for sg in (-1, 1): hand(cr, (sg*11, -25+bob))
    cr.restore()

P_RUNG = 1.5    # đội đi đều bước đúng nhịp rung của cầu
