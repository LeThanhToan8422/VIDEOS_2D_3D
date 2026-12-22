import math, random, cairo
from bg import *

# =========================================================== 1. LAB (night)
def monitor(cr, x, y, w, h, lines_seed, title=None, tint=(.1, .8, 1.0)):
    rgrad(cr, x+w/2, y+h/2, w*.95, tint, .35, 0, 1, .8)
    rrect(cr, x, y, w, h, 12); fs(cr, H('#1B2030'), 5)
    sx, sy, sw, sh_ = x+12, y+12, w-24, h-24
    rrect(cr, sx, sy, sw, sh_, 6)
    g = cairo.LinearGradient(sx, sy, sx, sy+sh_); g.add_color_stop_rgb(0, .05, .16, .32); g.add_color_stop_rgb(1, .02, .08, .2)
    cr.set_source(g); cr.fill()
    rnd = random.Random(lines_seed)
    cols = [(.45, 1, .65), (.4, .85, 1), (1, .75, .35), (1, .5, .7), (.8, .8, 1)]
    ly = sy+16
    while ly < sy+sh_-14:
        ind = rnd.choice([0, 0, 22, 44, 44, 66]); ln = rnd.uniform(.15, .7)*sw
        rrect(cr, sx+14+ind, ly, min(ln, sw-30-ind), 6, 3); cr.set_source_rgba(*rnd.choice(cols), .9); cr.fill()
        ly += 16
    if title:
        cr.select_font_face('Verdana', 0, 1)
        rrect(cr, sx+sw*.08, sy+sh_*.12, sw*.84, sh_*.76, 8); cr.set_source_rgba(.02, .1, .2, .92); cr.fill_preserve()
        cr.set_source_rgb(.15, .85, 1); cr.set_line_width(3); cr.stroke()
        cr.set_font_size(sw*.062); cr.set_source_rgb(.3, .9, 1); cr.move_to(sx+sw*.12, sy+sh_*.3); cr.show_text(title[0])
        cr.set_font_size(sw*.04); cr.set_source_rgb(.85, 1, 1)
        for i, t in enumerate(title[1:]):
            cr.move_to(sx+sw*.12, sy+sh_*.44+i*sh_*.13); cr.show_text(t)
        rrect(cr, sx+sw*.12, sy+sh_*.78, sw*.76, 10, 5); cr.set_source_rgba(.2, .6, .8, .4); cr.fill()
        rrect(cr, sx+sw*.12, sy+sh_*.78, sw*.76*.998, 10, 5); cr.set_source_rgb(.3, 1, .7); cr.fill()
    # glare
    cr.save(); rrect(cr, sx, sy, sw, sh_, 6); cr.clip()
    cr.move_to(sx, sy); cr.line_to(sx+sw*.35, sy); cr.line_to(sx, sy+sh_*.5); cr.close_path(); cr.set_source_rgba(1, 1, 1, .07); cr.fill(); cr.restore()
    rrect(cr, x+w/2-18, y+h, 36, 40, 4); fs(cr, H('#232A3D'), 4)
    rrect(cr, x+w/2-70, y+h+36, 140, 16, 7); fs(cr, H('#232A3D'), 4)

def mug(cr, x, y, s=1, col='#F2EBDD', steam=False):
    rrect(cr, x-18*s, y-34*s, 36*s, 34*s, 6); fs(cr, H(col), 4)
    ell(cr, x+22*s, y-18*s, 11*s, 11*s); fs(cr, None, 4)
    ell(cr, x, y-33*s, 18*s, 5*s); cr.set_source_rgb(.3, .15, .08); cr.fill()
    if steam:
        for dx in (-6, 6): stroke_curve(cr, [(x+dx*s, y-40*s), (x+(dx-8)*s, y-58*s), (x+(dx+8)*s, y-74*s), (x+dx*s, y-92*s)], 3, (.8, .85, 1))

def can(cr, x, y, s=1, col='#2BD36B'):
    rrect(cr, x-11*s, y-40*s, 22*s, 40*s, 4); fs(cr, H(col), 3.5)
    rrect(cr, x-11*s, y-26*s, 22*s, 8*s, 0); cr.set_source_rgb(1, 1, 1); cr.fill()
    ell(cr, x, y-40*s, 11*s, 3*s); fs(cr, H('#C9CED8'), 3)

def lab():
    s, cr = surf()
    # wall + ambient
    vgrad(cr, 0, 0, W, HH, [(0, '#0E1534'), (.6, '#1B2A5C'), (1, '#121A3A')])
    # window (right) with city night
    wx, wy, ww, wh = 1230, 110, 600, 470
    rrect(cr, wx, wy, ww, wh, 10); cr.save(); cr.clip()
    vgrad(cr, wx, wy, ww, wh, [(0, '#0A0F2C'), (.7, '#2B2A6B'), (1, '#6B3F8F')])
    for i in range(40):
        ell(cr, wx+random.Random(i).uniform(0, ww), wy+random.Random(i+99).uniform(0, wh*.5), 1.8, 1.8); cr.set_source_rgba(1, 1, 1, .8); cr.fill()
    rgrad(cr, wx+470, wy+110, 120, (1, .95, .8), .5, 0); ell(cr, wx+470, wy+110, 52, 52); cr.set_source_rgb(1, .97, .86); cr.fill()
    ell(cr, wx+488, wy+100, 44, 44); cr.set_source_rgba(.17, .16, .42, 1); cr.fill()
    rnd = random.Random(5); x = wx-10
    while x < wx+ww:
        bw = rnd.uniform(50, 110); bh = rnd.uniform(110, 320)
        rrect(cr, x, wy+wh-bh, bw, bh, 2); cr.set_source_rgb(.07, .08, .24); cr.fill()
        for wy2 in range(int(wy+wh-bh+14), int(wy+wh-8), 22):
            for wx2 in range(int(x+8), int(x+bw-10), 18):
                if rnd.random() < .45:
                    rrect(cr, wx2, wy2, 9, 12, 1); cr.set_source_rgba(1, .85, .45, .9); cr.fill()
        x += bw+rnd.uniform(0, 10)
    cr.restore()
    rrect(cr, wx, wy, ww, wh, 10); cr.set_source_rgb(*INK); cr.set_line_width(8); cr.stroke()
    cr.new_path(); cr.move_to(wx+ww/2, wy); cr.line_to(wx+ww/2, wy+wh); cr.move_to(wx, wy+wh*.55); cr.line_to(wx+ww, wy+wh*.55)
    cr.set_source_rgb(*INK); cr.set_line_width(7); cr.stroke()
    rrect(cr, wx-16, wy+wh, ww+32, 22, 6); fs(cr, H('#2C3A6B'), 5)
    # poster (Tay Du Ky silhouette) + sticky notes + shelf
    rrect(cr, 640, 150, 280, 380, 6); fs(cr, H('#F0B648'), 6)
    rrect(cr, 662, 172, 236, 280, 4); fs(cr, H('#C8232C'), 4)
    rgrad(cr, 780, 310, 120, (1, .85, .3), .9, 0); ell(cr, 780, 310, 62, 62); cr.set_source_rgb(1, .8, .3); cr.fill()
    # little monkey silhouette w/ staff
    ell(cr, 780, 330, 26, 26); cr.set_source_rgb(.12, .05, .06); cr.fill()
    poly(cr, [(760, 330), (800, 330), (815, 420), (745, 420)], (.12, .05, .06), 0)
    cr.new_path(); cr.move_to(835, 240); cr.line_to(815, 430); cr.set_source_rgb(.12, .05, .06); cr.set_line_width(7); cr.stroke()
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(30); cr.set_source_rgb(.1, .05, .05)
    cr.move_to(676, 495); cr.show_text('TÂY DU KÝ')
    for i, (c, a) in enumerate((('#FFE66B', -.08), ('#7FE6A8', .06), ('#FF8FB1', -.04))):
        cr.save(); cr.translate(960+i*55, 170+(i%2)*90); cr.rotate(a); rrect(cr, 0, 0, 48, 48, 3); fs(cr, H(c), 3); cr.restore()
    rrect(cr, 60, 300, 330, 14, 4); fs(cr, H('#5A3B22'), 4)
    for i, c in enumerate(('#E8B63A', '#27A79F', '#C8232C')):
        ell(cr, 100+i*70, 270, 22, 26); fs(cr, H(c), 4)
        ell(cr, 100+i*70, 235, 17, 17); fs(cr, H('#FFE0B8'), 4)
    # server rack (left)
    rrect(cr, 40, 340, 250, 540, 8); fs(cr, H('#171C2E'), 6)
    rnd = random.Random(2)
    for i in range(9):
        y = 358+i*58
        rrect(cr, 56, y, 218, 46, 4); fs(cr, H('#232A40'), 3)
        for j in range(6):
            ell(cr, 76+j*18, y+14, 4.5, 4.5); cr.set_source_rgb(*rnd.choice([(1, .3, .3), (.3, 1, .5), (.3, .8, 1), (1, .8, .2)])); cr.fill()
        for j in range(4):
            rrect(cr, 180, y+8+j*8, 78, 4, 2); cr.set_source_rgba(.4, .6, .9, .5); cr.fill()
    # floor
    vgrad(cr, 0, 840, W, 240, [(0, '#2A2038'), (1, '#120E1E')])
    cr.set_source_rgba(1, 1, 1, .05); cr.set_line_width(3)
    for i in range(-10, 30):
        cr.new_path(); cr.move_to(i*130, 840); cr.line_to(960+(i*130-960)*3.2, 1080); cr.stroke()
    for y in (900, 975):
        cr.new_path(); cr.move_to(0, y); cr.line_to(W, y); cr.stroke()
    rrect(cr, 0, 828, W, 16, 0); cr.set_source_rgb(.09, .07, .16); cr.fill()
    # warm lamp pool (desk lamp, left) vs cool monitor glow
    rgrad(cr, 520, 700, 520, (1, .65, .25), .38, 0, 1.4, .7)
    # desk
    rrect(cr, 420, 640, 1300, 34, 8); fs(cr, H('#8B5A33'), 6)
    rrect(cr, 440, 672, 1260, 18, 0); cr.set_source_rgb(.3, .18, .1); cr.fill()
    for x in (470, 1620):
        rrect(cr, x, 690, 30, 190, 4); fs(cr, H('#6B4526'), 5)
    # monitors
    monitor(cr, 520, 380, 330, 220, 11)
    monitor(cr, 1160, 360, 330, 230, 12, tint=(1, .4, .6))
    monitor(cr, 840, 300, 330, 260, 13, title=('WESTWARD – AI', 'SIMULATION  ONLINE', 'Character sim:  99.8%', 'World physics:  98.2%', 'Unknown protocol: DETECTED'))
    # desk items
    rrect(cr, 640, 610, 430, 28, 8); fs(cr, H('#2A3148'), 4)            # keyboard
    for i in range(14):
        rrect(cr, 652+i*29, 616, 24, 9, 2); cr.set_source_rgba(.5, .8, 1, .55); cr.fill()
    rrect(cr, 1100, 616, 52, 24, 10); fs(cr, H('#2A3148'), 4)
    mug(cr, 470+60, 640, 1.2, steam=True); mug(cr, 1400, 640, 1.0, '#E8553D'); mug(cr, 1470, 640, .9, '#27A79F')
    for i, c in enumerate(('#2BD36B', '#FFB020', '#2BD36B')): can(cr, 1550+i*30, 640, 1.0, c)
    # desk lamp
    stroke_curve(cr, [(470, 640), (460, 560), (500, 500), (560, 500)], 9, INK); stroke_curve(cr, [(470, 640), (460, 560), (500, 500), (560, 500)], 5, H('#E8B63A'))
    poly(cr, [(530, 490), (600, 490), (630, 540), (500, 540)], H('#F0B648'), 5)
    # pizza box + papers on floor
    poly(cr, [(1450, 960), (1680, 960), (1720, 1020), (1410, 1020)], H('#E4C28C'), 5)
    poly(cr, [(1450, 960), (1680, 960), (1690, 940), (1470, 938)], H('#C99B5A'), 5)
    for i in range(4):
        cr.save(); cr.translate(300+i*55, 990+(i%2)*20); cr.rotate(-.3+i*.25); rrect(cr, 0, 0, 80, 56, 2); fs(cr, H('#F4F1E8'), 3); cr.restore()
    can(cr, 1400, 1000, 1.1, '#FFB020'); can(cr, 360, 1040, 1.1)
    # cables
    stroke_curve(cr, [(600, 850), (700, 960), (900, 930), (1100, 1010)], 7, INK); stroke_curve(cr, [(600, 850), (700, 960), (900, 930), (1100, 1010)], 4, H('#2A3148'))
    # chair (empty office chair, front)
    rrect(cr, 925, 770, 210, 40, 16); fs(cr, H('#2A3148'), 5)
    rrect(cr, 955, 560, 150, 220, 40); fs(cr, H('#2A3148'), 5)
    rrect(cr, 1022, 810, 16, 80, 4); fs(cr, H('#555B70'), 3)
    for dx in (-90, -45, 0, 45, 90):
        cr.new_path(); cr.move_to(1030, 890); cr.line_to(1030+dx, 915); cr.set_source_rgb(*INK); cr.set_line_width(9); cr.stroke()
        ell(cr, 1030+dx, 920, 9, 9); fs(cr, H('#555B70'), 3)
    # monitor rim light on room + dust
    rgrad(cr, 1000, 520, 700, (.2, .8, 1), .12, 0, 1.6, 1)
    sparkle_dust(cr, 60, 4, 100, 900, .35, (1.5, 3.5), (.7, .9, 1))
    return finish(s, .6, .02, name='legacy_unused/lab.png')

# =========================================================== 2. TEMPLE MORNING (with bronze mirror)
def sky_morning(cr):
    vgrad(cr, 0, 0, W, 760, [(0, '#7FC4EC'), (.55, '#BEE3F2'), (1, '#FFE2B8')])
    rgrad(cr, 1500, 330, 520, (1, .93, .7), .75, 0)
    ell(cr, 1500, 330, 70, 70); cr.set_source_rgb(1, .97, .82); cr.fill()
    for x, y, sc, c in ((150, 140, 1.3, 'FFFFFF'), (820, 100, .9, 'FFFFFF'), (1350, 170, 1.1, 'FFFFFF')):
        cloud2(cr, x, y, sc, (1, 1, 1), (.82, .92, .98))

def bronze_mirror(cr, x, y, s=1.0):
    """standing bronze mirror; returns centre and radius of reflective disc"""
    for sx in (-1, 1):
        cr.new_path(); cr.move_to(x+sx*60*s, y+60*s); cr.line_to(x+sx*95*s, y+260*s); cr.set_source_rgb(*INK); cr.set_line_width(16*s); cr.stroke()
        cr.new_path(); cr.move_to(x+sx*60*s, y+60*s); cr.line_to(x+sx*95*s, y+260*s); cr.set_source_rgb(*H('#7A4A22')); cr.set_line_width(9*s); cr.stroke()
    rrect(cr, x-125*s, y+250*s, 250*s, 26*s, 8); fs(cr, H('#6B3F1D'), 5)
    r = 150*s
    ell(cr, x, y-40*s, r+16*s, r+16*s); fs(cr, H('#9A6A2E'), 6)
    ell(cr, x, y-40*s, r+4*s, r+4*s); cr.set_source_rgb(*H('#E8B63A')); cr.set_line_width(7*s); cr.stroke()
    ell(cr, x, y-40*s, r-10*s, r-10*s)
    g = cairo.RadialGradient(x-40*s, y-90*s, 10, x, y-40*s, r); g.add_color_stop_rgb(0, .92, .95, .9); g.add_color_stop_rgb(1, .62, .72, .7)
    cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(5*s); cr.stroke()
    ell(cr, x, y-40*s, r-10*s, r-10*s); cr.set_source_rgb(*INK); cr.set_line_width(3); cr.stroke()
    for k in range(8):                                   # carved dots on the frame
        a = k*math.pi/4
        ell(cr, x+math.cos(a)*(r+10*s), y-40*s+math.sin(a)*(r+10*s), 6*s, 6*s); fs(cr, H('#C8232C'), 2.5)
    return (x, y-40*s, r-12*s)

def hall(cr, cx, base, scale=1.0, plaque=True):
    S = scale
    # platform
    rrect(cr, cx-430*S, base-70*S, 860*S, 70*S, 6); fs(cr, H('#B9AE9A'), 5)
    for i in range(7):
        cr.new_path(); cr.move_to(cx-430*S+i*125*S, base-70*S); cr.line_to(cx-430*S+i*125*S, base); cr.set_source_rgba(0, 0, 0, .15); cr.set_line_width(3); cr.stroke()
    # wall
    rrect(cr, cx-370*S, base-330*S, 740*S, 260*S, 0); fs(cr, H('#F3E3C0'), 5)
    # doors
    for dx in (-110, 110):
        rrect(cr, cx+dx*S-85*S, base-310*S, 170*S, 240*S, 4); fs(cr, H('#7A3A1E'), 5)
        for i in range(1, 5):
            cr.new_path(); cr.move_to(cx+dx*S-85*S+i*34*S, base-310*S); cr.line_to(cx+dx*S-85*S+i*34*S, base-70*S)
            cr.set_source_rgba(.95, .75, .3, .5); cr.set_line_width(3); cr.stroke()
        for i in range(1, 6):
            cr.new_path(); cr.move_to(cx+dx*S-85*S, base-310*S+i*40*S); cr.line_to(cx+dx*S+85*S, base-310*S+i*40*S)
            cr.set_source_rgba(.95, .75, .3, .5); cr.set_line_width(3); cr.stroke()
        ell(cr, cx+dx*S+(-18 if dx > 0 else 18)*S, base-190*S, 9*S, 9*S); fs(cr, H('#E8B63A'), 3)
    for i, px in enumerate((-340, -230, 0, 230, 340)):
        pillar(cr, cx+px*S, base-340*S, base-70*S, 34*S)
    # beam + double roof
    rrect(cr, cx-390*S, base-380*S, 780*S, 46*S, 4); fs(cr, H('#C8232C'), 5)
    for i in range(10): ell(cr, cx-350*S+i*78*S, base-358*S, 10*S, 10*S); fs(cr, H('#E8B63A'), 2.5)
    roof(cr, cx, base-610*S, 900*S, 250*S, H('#3F6B62'), eave=90*S)
    roof(cr, cx, base-760*S, 560*S, 170*S, H('#3F6B62'), eave=60*S)
    if plaque:
        rrect(cr, cx-140*S, base-730*S+70*S, 280*S, 56*S, 6); fs(cr, H('#1F2A44'), 5)
        cr.select_font_face('Verdana', 0, 1); cr.set_font_size(26*S); cr.set_source_rgb(.95, .78, .3)
        cr.move_to(cx-123*S, base-730*S+108*S); cr.show_text('BẢO ĐIỆN')

def temple_morning():
    s, cr = surf()
    sky_morning(cr)
    peak_range(cr, 640, 330, (.62, .78, .84), 1)
    fog(cr, 440, 220, (1, .96, .85), .65)
    peak_range(cr, 700, 270, (.45, .66, .6), 2)
    fog(cr, 560, 200, (1, .95, .85), .55)
    hills(cr, 740, 40, H('#4E8A62'), 7)
    for x in (80, 220, 360, 1600, 1740, 1860): pine(cr, x, 800+(x % 40), 170+(x % 90), H('#2F6B4A'))
    hall(cr, 1040, 810, 0.9)
    # ground
    flagstones(cr, 810, HH, (960, 600), H('#C9BC9F'), 3)
    # path in the middle
    # left big tree (bodhi) with blossoms
    cr.new_path(); cr.move_to(150, 900); cr.curve_to(130, 700, 190, 500, 140, 330); cr.set_source_rgb(*INK); cr.set_line_width(64); cr.stroke()
    cr.new_path(); cr.move_to(150, 900); cr.curve_to(130, 700, 190, 500, 140, 330); cr.set_source_rgb(*H('#6B4528')); cr.set_line_width(52); cr.stroke()
    for dx, dy, r in ((140, 250, 150), (30, 300, 110), (270, 300, 110), (140, 140, 110), (60, 180, 90), (230, 190, 90)):
        ell(cr, dx, dy, r, r*.82); cr.set_source_rgb(*H('#6FB04F')); cr.fill_preserve(); cr.set_source_rgb(*H('#2F5E2A')); cr.set_line_width(5); cr.stroke()
    rnd = random.Random(8)
    for _ in range(40):
        ell(cr, rnd.uniform(-10, 300), rnd.uniform(90, 400), 12, 8); cr.set_source_rgba(.85, 1, .6, .45); cr.fill()
    for _ in range(26):
        ell(cr, rnd.uniform(20, 300), rnd.uniform(120, 400), 6, 6); cr.set_source_rgb(1, .72, .8); cr.fill()
    # bell tower (left-mid)
    rrect(cr, 440, 500, 22, 330, 3); fs(cr, H('#C8232C'), 4); rrect(cr, 600, 500, 22, 330, 3); fs(cr, H('#C8232C'), 4)
    roof(cr, 531, 420, 300, 100, H('#3F6B62'), eave=40)
    cr.new_path(); cr.move_to(531, 520); cr.line_to(531, 560); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
    poly(cr, [(490, 640), (572, 640), (590, 700), (472, 700)], H('#B9822E'), 5); rrect(cr, 480, 556, 102, 100, 40); fs(cr, H('#C79A3C'), 5)
    rrect(cr, 460, 700, 142, 14, 5); fs(cr, H('#8A6A2A'), 4)
    # bronze mirror (right foreground)
    mc = bronze_mirror(cr, 1580, 640, 1.0)
    # soft light shafts + pollen
    for x0 in (700, 950, 1250):
        apoly(cr, [(x0, 0), (x0+90, 0), (x0+330, HH), (x0+110, HH)], (1, .95, .7, .07))
    sparkle_dust(cr, 90, 11, 0, 900, .5, (1.5, 4), (1, .95, .7))
    im = finish(s, .45, .02, name='legacy_unused/temple_morning.png')
    return im, mc

# =========================================================== 3. COURTYARD (gate, steps, incense)
def courtyard():
    s, cr = surf()
    vgrad(cr, 0, 0, W, 800, [(0, '#5FB1E3'), (.6, '#BFE3F4'), (1, '#FFE9C4')])
    cloud2(cr, 200, 160, 1.2, (1, 1, 1), (.82, .92, .98)); cloud2(cr, 1300, 110, 1.0, (1, 1, 1), (.82, .92, .98)); cloud2(cr, 1650, 260, .8, (1, 1, 1), (.82, .92, .98))
    peak_range(cr, 600, 260, (.6, .76, .82), 4); fog(cr, 480, 160, (1, .96, .85), .6)
    hills(cr, 700, 30, H('#4E8A62'), 9)
    # back wall with tiled cap
    rrect(cr, 0, 520, W, 330, 0); fs(cr, H('#E9D9B2'), 5)
    for i in range(0, W, 140):
        cr.new_path(); cr.move_to(i, 560); cr.line_to(i, 850); cr.set_source_rgba(0, 0, 0, .08); cr.set_line_width(3); cr.stroke()
    rrect(cr, 0, 500, W, 40, 0); fs(cr, H('#3F6B62'), 5)
    for i in range(0, W, 30): cr.new_path(); cr.move_to(i, 500); cr.line_to(i, 540); cr.set_source_rgba(0, 0, 0, .3); cr.set_line_width(2); cr.stroke()
    # trees behind wall
    for x in (120, 330, 1530, 1740): roundtree(cr, x, 520, 330, H('#5FA84A'))
    # gate (centre)
    gx = 960
    for dx in (-290, 290): pillar(cr, gx+dx, 300, 850, 62)
    rrect(cr, gx-340, 280, 680, 56, 6); fs(cr, H('#C8232C'), 5)
    rrect(cr, gx-250, 330, 500, 520, 0); fs(cr, H('#7A1E1A'), 5)
    for dx in (-125, 125):        # door leaves with studs
        rrect(cr, gx+dx-120, 350, 240, 500, 4); fs(cr, H('#A82A22'), 5)
        for r in range(5):
            for c in range(5): ell(cr, gx+dx-90+c*45, 395+r*80, 8, 8); fs(cr, H('#E8B63A'), 2.5)
        ell(cr, gx+dx+(-60 if dx > 0 else 60), 640, 24, 24); fs(cr, H('#E8B63A'), 4)
    roof(cr, gx, 120, 880, 200, H('#3F6B62'), eave=90)
    rrect(cr, gx-120, 205, 240, 62, 6); fs(cr, H('#1F2A44'), 5)
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(30); cr.set_source_rgb(.95, .78, .3); cr.move_to(gx-98, 247); cr.show_text('SƠN MÔN')
    lantern(cr, gx-390, 400, 1.1); lantern(cr, gx+390, 400, 1.1)
    # stone steps + floor
    flagstones(cr, 850, HH, (960, 600), H('#CDBFA2'), 6, 6)
    for i in range(3):
        rrect(cr, gx-300-i*40, 850+i*0, 600+i*80, 22, 0)
    for i in range(3):
        y = 850-i*0;
    # three steps in front of the gate
    for i in range(3):
        w = 560+i*70; y = 842+i*24
        rrect(cr, gx-w/2, y, w, 26, 4); fs(cr, H('#D8CBAE') if i % 2 == 0 else H('#C9BC9F'), 4)
    # incense burner (right)
    bx, by = 1560, 900
    for dx in (-60, 60):
        rrect(cr, bx+dx-9, by-20, 18, 60, 4); fs(cr, H('#6B4A22'), 4)
    ell(cr, bx, by-70, 100, 70); fs(cr, H('#A8782C'), 6)
    rrect(cr, bx-105, by-120, 210, 32, 12); fs(cr, H('#C79A3C'), 5)
    for dx in (-130, 130): ell(cr, bx+dx, by-104, 16, 22); fs(cr, None, 5)
    for i, dx in enumerate((-30, 0, 30)):
        cr.new_path(); cr.move_to(bx+dx, by-120); cr.line_to(bx+dx+(i-1)*6, by-190); cr.set_source_rgb(.7, .1, .05); cr.set_line_width(5); cr.stroke()
        stroke_curve(cr, [(bx+dx, by-195), (bx+dx-40, by-260), (bx+dx+40, by-330), (bx+dx-10, by-420)], 12, (.92, .92, .96))
    # lanterns hanging near foreground + dust
    lantern(cr, 260, 120, 1.3); lantern(cr, 1680, 100, 1.2)
    for x0 in (400, 800):
        apoly(cr, [(x0, 0), (x0+110, 0), (x0+420, HH), (x0+150, HH)], (1, .95, .7, .07))
    sparkle_dust(cr, 70, 21, 0, 900, .5, (1.5, 4), (1, .95, .7))
    return finish(s, .5, .02, name='legacy_unused/courtyard.png')

# =========================================================== 4. MOUNTAIN ROAD
def mountain_road():
    s, cr = surf()
    vgrad(cr, 0, 0, W, 820, [(0, '#53B4E6'), (.5, '#B6E3F0'), (1, '#FFEFC9')])
    rgrad(cr, 520, 300, 520, (1, .95, .7), .8, 0); ell(cr, 520, 300, 80, 80); cr.set_source_rgb(1, .98, .85); cr.fill()
    for i in range(14):
        a = i*math.pi/7; cr.new_path(); cr.move_to(520+math.cos(a)*100, 300+math.sin(a)*100); cr.line_to(520+math.cos(a)*190, 300+math.sin(a)*190)
        cr.set_source_rgba(1, .97, .8, .35); cr.set_line_width(14); cr.stroke()
    for x, y, sc in ((1000, 150, 1.4), (1500, 260, 1.0), (180, 120, .9), (1700, 100, .8)):
        cloud2(cr, x, y, sc, (1, 1, 1), (.8, .91, .98))
    peak_range(cr, 620, 340, (.58, .74, .84), 21); fog(cr, 440, 180, (1, .97, .88), .6)
    peak_range(cr, 700, 300, (.44, .63, .62), 22); fog(cr, 560, 170, (1, .97, .88), .5)
    # distant pagoda
    px = 1430
    for i in range(4):
        w = 90-i*14; y = 560-i*46
        rrect(cr, px-w/2+6, y, w-12, 30, 2); fs(cr, H('#E8D9B0'), 3)
        poly(cr, [(px-w/2-18, y+2), (px+w/2+18, y+2), (px+w/2-6, y-22), (px-w/2+6, y-22)], H('#3F6B62'), 3)
    cr.new_path(); cr.move_to(px, 380); cr.line_to(px, 340); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    hills(cr, 740, 40, H('#5FA05A'), 31)
    for x in (60, 190, 340, 520, 1180, 1320, 1700, 1820): pine(cr, x, 770+(x % 30), 150+(x % 70), H('#2F6B4A'))
    hills(cr, 820, 30, H('#79B85F'), 33, 160)
    # dirt road winding to the horizon
    road = [(840, 760), (990, 760), (1200, 830), (1500, 900), (1920, 960), (1920, 1080), (0, 1080), (0, 980), (500, 940), (800, 880), (870, 830)]
    shape(cr, road, H('#D9B879'), 5, smooth=True)
    cr.save(); cr.new_path()
    for p in road[:1]: cr.move_to(*p)
    cr.restore()
    for i in range(30):
        t = i/29; y = 780+t*300; x = 920+math.sin(t*3)*(120+t*400)+t*60
        ell(cr, x, y, 18+t*40, 4+t*8); cr.set_source_rgba(.45, .3, .15, .25); cr.fill()
    # grass tufts / flowers foreground
    rnd = random.Random(5)
    for _ in range(120):
        x = rnd.uniform(0, W); y = rnd.uniform(850, 1070)
        if 520 < x < 1500 and y < 1000 and abs(x-960) < 520: continue
        for k in (-1, 0, 1):
            cr.new_path(); cr.move_to(x, y); cr.line_to(x+k*8, y-26-rnd.random()*14); cr.set_source_rgb(*H('#3E8A3A')); cr.set_line_width(5); cr.stroke()
    for _ in range(40):
        x = rnd.uniform(0, W); y = rnd.uniform(900, 1070)
        ell(cr, x, y, 7, 7); cr.set_source_rgb(*rnd.choice([(1, .9, .3), (1, .6, .75), (1, 1, 1)])); cr.fill()
    # birds
    for bx, by in ((700, 210), (760, 180), (830, 230)):
        stroke_curve(cr, [(bx-24, by), (bx-12, by-14), (bx, by), (bx, by)], 4, INK); stroke_curve(cr, [(bx, by), (bx+12, by-14), (bx+24, by), (bx+24, by)], 4, INK)
    sparkle_dust(cr, 50, 41, 0, 900, .45, (1.5, 3.5), (1, .97, .8))
    return finish(s, .45, .02, name='legacy_unused/mountain_road.png')

# =========================================================== 5. NGU HANH SON (sunset)
def talisman(cr, x, y, s=1.0):
    rrect(cr, x-34*s, y, 68*s, 190*s, 4); fs(cr, H('#F4D35A'), 4)
    cr.select_font_face('Microsoft YaHei', 0, 1); cr.set_source_rgb(.75, .08, .06); cr.set_font_size(30*s)
    for i, ch in enumerate('唵嘛呢叭咪吽'[:5]):
        cr.move_to(x-15*s, y+34*s+i*30*s); cr.show_text(ch)
    for dx in (-20, 0, 20):
        cr.new_path(); cr.move_to(x+dx*s, y+190*s); cr.line_to(x+dx*s+3, y+222*s); cr.set_source_rgb(.75, .08, .06); cr.set_line_width(4); cr.stroke()

def ngu_hanh_son():
    s, cr = surf()
    vgrad(cr, 0, 0, W, 900, [(0, '#2B1B5C'), (.35, '#8E2F6B'), (.62, '#F06A3C'), (.85, '#FFB54A'), (1, '#FFE29A')])
    rgrad(cr, 1450, 600, 700, (1, .75, .3), .75, 0, 1.2, .8)
    ell(cr, 1450, 610, 150, 150); cr.set_source_rgb(1, .9, .55); cr.fill()
    cr.new_path(); ell(cr, 1450, 610, 150, 150); cr.set_source_rgba(1, .6, .2, .8); cr.set_line_width(10); cr.stroke()
    rnd = random.Random(3)
    for i in range(50): ell(cr, rnd.uniform(0, W), rnd.uniform(0, 260), 2, 2); cr.set_source_rgba(1, 1, 1, rnd.uniform(.3, .9)); cr.fill()
    for x, y, sc, c, d in ((300, 360, 1.5, (1, .62, .45), (.72, .3, .5)), (1100, 250, 1.2, (1, .7, .5), (.75, .33, .5)), (1600, 400, 1.0, (1, .78, .5), (.8, .4, .45)), (700, 520, 1.0, (1, .7, .4), (.8, .38, .4))):
        cloud2(cr, x, y, sc, c, d)
    peak_range(cr, 720, 250, (.55, .2, .42), 51)
    fog(cr, 560, 200, (1, .6, .3), .5)
    peak_range(cr, 790, 190, (.4, .13, .33), 52)
    # THE mountain (left-centre): big craggy rock mass with strata
    mx = 640
    pts = [(mx-520, 900), (mx-470, 640), (mx-380, 520), (mx-330, 380), (mx-230, 300), (mx-150, 150), (mx-40, 70), (mx+60, 130), (mx+110, 40), (mx+210, 170), (mx+270, 300), (mx+350, 420), (mx+430, 560), (mx+520, 700), (mx+560, 900)]
    shape(cr, pts, H('#9A5A3E'), 7, smooth=False, ol=H('#2D1410'))
    cr.save(); cr.new_path(); cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.close_path(); cr.clip()
    # faceted rock planes (light from the sunset on the right)
    rnd2 = random.Random(77)
    base = [(mx-520, 900), (mx-470, 640), (mx-380, 520), (mx-330, 380), (mx-230, 300), (mx-150, 150), (mx-40, 70), (mx+60, 130), (mx+110, 40), (mx+210, 170), (mx+270, 300), (mx+350, 420), (mx+430, 560), (mx+520, 700), (mx+560, 900)]
    for k in range(26):
        i = rnd2.randrange(1, len(base)-2); p = base[i]; q = base[i+1]
        cx_, cy_ = rnd2.uniform(mx-300, mx+380), rnd2.uniform(250, 880)
        lit = cx_ > mx+60
        apoly(cr, [p, q, (cx_, cy_)], ((1, .72, .38, .22) if lit else (.18, .06, .1, .22)))
    for i in range(18):
        x0 = rnd2.uniform(mx-380, mx+420); y0 = rnd2.uniform(220, 820); L = rnd2.uniform(60, 190)
        stroke_curve(cr, [(x0, y0), (x0-L*.15, y0+L*.3), (x0+L*.1, y0+L*.6), (x0-L*.05, y0+L)], 5, (.2, .08, .06))
    for j, c in enumerate(((1, .8, .5), (.55, .75, .4))):         # warm sunlit grass patches + moss
        for _ in range(6):
            ell(cr, rnd2.uniform(mx-400, mx+450), rnd2.uniform(520, 860), rnd2.uniform(30, 80), rnd2.uniform(6, 14)); cr.set_source_rgba(*c, .18+.1*j); cr.fill()
    cr.restore()
    # trees on the mountain flanks
    for x, y, h in ((mx-420, 700, 110), (mx-330, 600, 90), (mx+420, 640, 100), (mx+500, 760, 120)): pine(cr, x, y, h, H('#2F5A3A'))
    # sealing talisman on top
    talisman(cr, mx-40, 90, 1.2)
    # ground
    vgrad(cr, 0, 860, W, 220, [(0, '#8A5A2E'), (1, '#4A2B18')])
    poly(cr, [(0, 860), (W, 860), (W, 880), (0, 880)], H('#B07A3A'), 0)
    cr.set_source_rgba(.2, .1, .05, .25)
    for i in range(30): ell(cr, rnd.uniform(0, W), rnd.uniform(890, 1070), rnd.uniform(40, 120), rnd.uniform(4, 12)); cr.fill()
    # rock pile at the base where Wukong peeks out: gap centre (mx, 840)
    for dx, dy, rx, ry in ((-260, 860, 150, 90), (-140, 890, 120, 70), (230, 870, 170, 100), (350, 900, 120, 70), (-10, 905, 90, 50)):
        ell(cr, mx+dx, dy, rx, ry); fs(cr, H('#6F4430'), 6)
        ell(cr, mx+dx-rx*.25, dy-ry*.3, rx*.45, ry*.35); cr.set_source_rgba(1, .7, .4, .25); cr.fill()
    # dry grass + flowers foreground
    for _ in range(90):
        x = rnd.uniform(0, W); y = rnd.uniform(930, 1075)
        for k in (-1, 0, 1):
            cr.new_path(); cr.move_to(x, y); cr.line_to(x+k*10+6, y-32-rnd.random()*20); cr.set_source_rgb(*H('#D9A450')); cr.set_line_width(5); cr.stroke()
    for fx in (1550, 1700, 1820):
        for k in range(5):
            a = k*math.pi*2/5; ell(cr, fx+math.cos(a)*10, 1010+math.sin(a)*10, 7, 7); cr.set_source_rgb(1, .85, .9); cr.fill()
        ell(cr, fx, 1010, 5, 5); cr.set_source_rgb(1, .8, .2); cr.fill()
    # drifting embers/dust + god rays
    for x0 in (1000, 1300, 1600):
        apoly(cr, [(1450, 610), (1450, 610), (x0-300, HH), (x0+200, HH)], (1, .8, .4, .07))
    sparkle_dust(cr, 80, 61, 200, 1000, .7, (1.5, 4), (1, .8, .4))
    return finish(s, .5, .02, name='legacy_unused/ngu_hanh_son.png')

if __name__ == '__main__':
    import os, sys
    os.makedirs('build/bg', exist_ok=True)
    from PIL import Image
    names = sys.argv[1:] or ['lab', 'temple_morning', 'courtyard', 'mountain_road', 'ngu_hanh_son']
    for n in names:
        try:
            globals()[n]()
            print('ok', n)
        except Exception as e:
            import traceback; traceback.print_exc(); print('FAIL', n)
