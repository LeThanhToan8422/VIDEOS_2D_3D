import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import math, random, cairo, os, sys
from bg import *
from legacy_props import monitor, mug, can, bronze_mirror, hall, talisman, sky_morning

# ============================================================ LAB v2
def lab():
    LY = Layers(); cr = LY.begin('far')
    # wall: gradient + panels + baseboard
    vgrad(cr, 0, 0, W, 860, [(0, '#0B1230'), (.5, '#18265A'), (1, '#1E2E66')])
    for x in range(0, W, 240):
        cr.new_path(); cr.move_to(x, 0); cr.line_to(x, 840); cr.set_source_rgba(1, 1, 1, .035); cr.set_line_width(3); cr.stroke()
    rrect(cr, 0, 820, W, 28, 0); cr.set_source_rgb(.07, .09, .22); cr.fill()
    # neon LED strip behind desk (magenta -> cyan) + wall wash
    for k, a in ((260, .10), (170, .16), (90, .22)):
        rrect(cr, 430-k*.2, 575-k*.35, 1280+k*.4, 30+k*.7, 40); cr.set_source_rgba(.8, .25, .9, a*.8); cr.fill()
    g = cairo.LinearGradient(430, 0, 1710, 0); g.add_color_stop_rgb(0, 1, .3, .8); g.add_color_stop_rgb(.5, .5, .4, 1); g.add_color_stop_rgb(1, .2, .9, 1)
    rrect(cr, 440, 585, 1260, 10, 5); cr.set_source(g); cr.fill()
    # window (right) with city + bokeh
    wx, wy, ww, wh = 1240, 90, 600, 480
    rrect(cr, wx, wy, ww, wh, 8); cr.save(); cr.clip()
    vgrad(cr, wx, wy, ww, wh, [(0, '#080D2A'), (.55, '#2A2A72'), (1, '#8A4A9A')])
    rnd = random.Random(1)
    for i in range(60): ell(cr, wx+rnd.uniform(0, ww), wy+rnd.uniform(0, wh*.55), 1.8, 1.8); cr.set_source_rgba(1, 1, 1, rnd.uniform(.4, 1)); cr.fill()
    rgrad(cr, wx+470, wy+110, 170, (1, .95, .8), .55, 0); ell(cr, wx+470, wy+110, 52, 52); cr.set_source_rgb(1, .97, .86); cr.fill()
    ell(cr, wx+490, wy+100, 44, 44); cr.set_source_rgb(.19, .17, .44); cr.fill()
    for lay, (cols, sc, base_a) in enumerate((((.10, .12, .34), 1.0, .6), ((.06, .07, .22), 1.35, 1.0))):
        x = wx-20; rr = random.Random(5+lay)
        while x < wx+ww:
            bw = rr.uniform(50, 110)*sc; bh = rr.uniform(110, 300)*sc*(1.2 if lay else .9)
            rrect(cr, x, wy+wh-bh, bw, bh, 2); cr.set_source_rgb(*cols); cr.fill()
            for wy2 in range(int(wy+wh-bh+14), int(wy+wh-8), 24):
                for wx2 in range(int(x+8), int(x+bw-10), 19):
                    if rr.random() < .4: rrect(cr, wx2, wy2, 9, 12, 1); cr.set_source_rgba(1, rr.choice([.85, .7, .95]), rr.choice([.45, .6]), .9); cr.fill()
            x += bw+rr.uniform(0, 14)
    # glass reflection streaks
    apoly(cr, [(wx+60, wy), (wx+150, wy), (wx+40, wy+wh), (wx-50, wy+wh)], (1, 1, 1, .05))
    apoly(cr, [(wx+220, wy), (wx+250, wy), (wx+140, wy+wh), (wx+110, wy+wh)], (1, 1, 1, .04))
    cr.restore()
    rrect(cr, wx, wy, ww, wh, 8); cr.set_source_rgb(*INK); cr.set_line_width(9); cr.stroke()
    cr.new_path(); cr.move_to(wx+ww/2, wy); cr.line_to(wx+ww/2, wy+wh); cr.move_to(wx, wy+wh*.56); cr.line_to(wx+ww, wy+wh*.56); cr.set_source_rgb(*INK); cr.set_line_width(8); cr.stroke()
    rrect(cr, wx-18, wy+wh, ww+36, 24, 6); fs(cr, H('#33447F'), 5)
    # sill cactus + curtain edge
    shadow(cr, wx+120, wy+wh+4, 50, 8, .4)
    rrect(cr, wx+95, wy+wh-34, 50, 34, 6); fs(cr, H('#D9693C'), 4)
    rrect(cr, wx+108, wy+wh-90, 24, 60, 11); fs(cr, H('#3FA860'), 4); rrect(cr, wx+86, wy+wh-72, 20, 14, 7); fs(cr, H('#3FA860'), 3.5)
    poly(cr, [(wx-60, wy-30), (wx+60, wy-30), (wx+30, wy+wh+10), (wx-60, wy+wh+10)], H('#5A2E6B'), 5)
    for i in range(1, 4): cr.new_path(); cr.move_to(wx-60+i*28, wy-30); cr.line_to(wx-60+i*20, wy+wh+10); cr.set_source_rgba(0, 0, 0, .25); cr.set_line_width(4); cr.stroke()
    # poster (monkey king) + stickies + shelf
    shadow(cr, 790, 545, 150, 14, .35)
    rrect(cr, 640, 140, 280, 390, 6); fs(cr, H('#F0B648'), 6)
    rrect(cr, 662, 162, 236, 290, 4); vgrad(cr, 662, 162, 236, 290, [(0, '#8E1F2A'), (1, '#E0502E')])
    rrect(cr, 662, 162, 236, 290, 4); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    rgrad(cr, 780, 320, 130, (1, .85, .3), .95, 0); ell(cr, 780, 320, 66, 66); cr.set_source_rgb(1, .8, .3); cr.fill()
    ell(cr, 780, 338, 28, 28); cr.set_source_rgb(.1, .04, .05); cr.fill()
    poly(cr, [(758, 340), (802, 340), (818, 430), (742, 430)], (.1, .04, .05), 0)
    cr.new_path(); cr.move_to(840, 235); cr.line_to(818, 440); cr.set_source_rgb(.1, .04, .05); cr.set_line_width(8); cr.stroke()
    for sx in (-1, 1): feather_p = [(780+sx*14, 308), (780+sx*50, 258), (780+sx*10, 272)]; apoly(cr, feather_p, (.1, .04, .05, 1))
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(30); cr.set_source_rgb(.1, .05, .05); cr.move_to(676, 500); cr.show_text('TÂY DU KÝ')
    for i, (c, a) in enumerate((('#FFE66B', -.08), ('#7FE6A8', .06), ('#FF8FB1', -.04), ('#8FD3FF', .1))):
        cr.save(); cr.translate(960+i*52, 150+(i % 2)*84); cr.rotate(a); shadow(cr, 26, 54, 28, 6, .3); rrect(cr, 0, 0, 48, 48, 3); fs(cr, H(c), 3); cr.restore()
    rrect(cr, 50, 300, 340, 14, 4); fs(cr, H('#5A3B22'), 4); shadow(cr, 220, 318, 170, 8, .35)
    for i, c in enumerate(('#E8B63A', '#27A79F', '#C8232C', '#7A5FD0')):
        ell(cr, 90+i*68, 268, 21, 26); fs(cr, H(c), 4); ell(cr, 90+i*68, 233, 16, 16); fs(cr, H('#FFE0B8'), 4)
    for i, c in enumerate(('#C8232C', '#2B6CB0', '#E8B63A')): rrect(cr, 330+i*14-60, 242, 12, 56, 2); fs(cr, H(c), 3)
    # server rack (left) with glow
    rgrad(cr, 165, 620, 260, (.2, .9, .7), .12, 0, 1, 1.4)
    shadow(cr, 165, 884, 150, 16, .5)
    rrect(cr, 40, 340, 250, 540, 8); fs(cr, H('#151A2C'), 6)
    rr = random.Random(2)
    for i in range(9):
        y = 358+i*58; rrect(cr, 56, y, 218, 46, 4); fs(cr, H('#222940'), 3)
        for j in range(6):
            c = rr.choice([(1, .3, .3), (.3, 1, .5), (.3, .8, 1), (1, .8, .2)]); rgrad(cr, 76+j*18, y+14, 11, c, .45, 0); ell(cr, 76+j*18, y+14, 4.5, 4.5); cr.set_source_rgb(*c); cr.fill()
        for j in range(4): rrect(cr, 180, y+8+j*8, 78, 4, 2); cr.set_source_rgba(.4, .6, .9, .5); cr.fill()
    cr = LY.begin('mid')
    # floor: planks + grain + gloss reflections
    vgrad(cr, 0, 848, W, 232, [(0, '#2D2140'), (1, '#120D20')])
    wood(cr, 0, 848, W, 232, H('#3A2B52'), 9, 90, .2)
    cr.set_source_rgba(0, 0, 0, .35); cr.set_line_width(3)
    for i in range(-12, 32): cr.new_path(); cr.move_to(i*125, 848); cr.line_to(960+(i*125-960)*3.0, 1080); cr.stroke()
    for y in (905, 985): cr.new_path(); cr.move_to(0, y); cr.line_to(W, y); cr.stroke()
    # reflections of monitors / neon on the glossy floor
    rgrad(cr, 1000, 900, 560, (.25, .85, 1), .22, 0, 1.3, .35)
    rgrad(cr, 700, 930, 300, (1, .4, .85), .18, 0, 1.4, .3)
    rgrad(cr, 520, 880, 380, (1, .65, .25), .22, 0, 1.3, .3)
    # round rug under chair area
    cr.save(); cr.translate(1030, 950); cr.scale(1, .22)
    for r, c in ((420, '#4A2040'), (360, '#5E2650'), (300, '#4A2040'), (230, '#7A3560')):
        cr.new_path(); cr.arc(0, 0, r, 0, 2*math.pi); cr.set_source_rgb(*H(c)); cr.fill_preserve(); cr.set_source_rgba(0, 0, 0, .5); cr.set_line_width(8); cr.stroke()
    cr.restore()
    # desk (wood grain), shadow, legs
    rgrad(cr, 520, 700, 520, (1, .65, .25), .32, 0, 1.4, .65)
    shadow(cr, 1070, 888, 700, 34, .55)
    for x in (470, 1620):
        rrect(cr, x, 690, 30, 195, 4); fs(cr, H('#5E3B1E'), 5); wood(cr, x, 690, 30, 195, H('#5E3B1E'), x, 14, .25)
    rrect(cr, 440, 672, 1260, 20, 0); cr.set_source_rgb(.26, .15, .08); cr.fill()
    rrect(cr, 420, 640, 1300, 34, 8); fs(cr, H('#97633A'), 6); wood(cr, 420, 640, 1300, 34, H('#97633A'), 3, 40, .3)
    cr.new_path(); cr.move_to(430, 646); cr.line_to(1710, 646); cr.set_source_rgba(1, .9, .6, .55); cr.set_line_width(3); cr.stroke()
    # monitors
    monitor(cr, 520, 380, 330, 220, 11)
    monitor(cr, 1160, 360, 330, 230, 12, tint=(1, .4, .6))
    monitor(cr, 840, 300, 330, 260, 13, title=('WESTWARD – AI', 'SIMULATION  ONLINE', 'Character sim:  99.8%', 'World physics:  98.2%'))
    for (x, y, c) in ((520, 600, (.3, .9, 1)), (1160, 590, (1, .4, .6)), (840, 560, (.3, .9, 1))): rgrad(cr, x+165, y+30, 190, c, .22, 0, 1.4, .3)
    # desk items with contact shadows
    shadow(cr, 855, 640, 230, 10, .45); rrect(cr, 640, 610, 430, 28, 8); fs(cr, H('#2A3148'), 4)
    for i in range(14): rrect(cr, 652+i*29, 616, 24, 9, 2); cr.set_source_rgba(.5, .8, 1, .6); cr.fill()
    shadow(cr, 1125, 642, 40, 6, .45); rrect(cr, 1100, 616, 52, 24, 10); fs(cr, H('#2A3148'), 4)
    for x, sc, c, st in ((590, 1.2, '#F2EBDD', True), (1400, 1.0, '#E8553D', False), (1472, .9, '#27A79F', False)): shadow(cr, x, 642, 32*sc, 6, .45); mug(cr, x, 640, sc, c, st)
    for i, c in enumerate(('#2BD36B', '#FFB020', '#2BD36B')): shadow(cr, 1550+i*30, 642, 16, 5, .45); can(cr, 1550+i*30, 640, 1.0, c)
    # rubber duck + plant
    shadow(cr, 1660, 642, 30, 6, .45); ell(cr, 1660, 618, 22, 18); fs(cr, H('#FFD93B'), 3.5); ell(cr, 1670, 592, 14, 14); fs(cr, H('#FFD93B'), 3.5)
    poly(cr, [(1682, 592), (1698, 596), (1682, 602)], H('#FF8A2B'), 3); ell(cr, 1672, 589, 2.5, 2.5); cr.set_source_rgb(*INK); cr.fill()
    # desk lamp
    stroke_curve(cr, [(470, 640), (460, 560), (500, 500), (560, 500)], 10, INK); stroke_curve(cr, [(470, 640), (460, 560), (500, 500), (560, 500)], 5, H('#E8B63A'))
    rgrad(cr, 565, 560, 190, (1, .75, .3), .5, 0, 1, 1.3); poly(cr, [(530, 490), (600, 490), (635, 545), (495, 545)], H('#F6C25A'), 5)
    apoly(cr, [(500, 545), (630, 545), (760, 650), (370, 650)], (1, .8, .4, .12))
    # chair with highlights
    shadow(cr, 1030, 925, 140, 18, .55)
    rrect(cr, 925, 770, 210, 40, 16); fs(cr, H('#2E3552'), 5); rrect(cr, 955, 560, 150, 220, 40); fs(cr, H('#2E3552'), 5)
    rrect(cr, 972, 578, 22, 160, 10); cr.set_source_rgba(1, 1, 1, .12); cr.fill()
    rrect(cr, 1022, 810, 16, 85, 4); fs(cr, H('#555B70'), 3)
    for dx in (-90, -45, 0, 45, 90):
        cr.new_path(); cr.move_to(1030, 892); cr.line_to(1030+dx, 918); cr.set_source_rgb(*INK); cr.set_line_width(9); cr.stroke(); ell(cr, 1030+dx, 924, 9, 9); fs(cr, H('#555B70'), 3)
    # floor clutter with shadows
    shadow(cr, 1560, 1012, 150, 14, .5)
    poly(cr, [(1450, 965), (1680, 965), (1720, 1022), (1410, 1022)], H('#E4C28C'), 5); poly(cr, [(1450, 965), (1680, 965), (1690, 944), (1470, 942)], H('#C99B5A'), 5)
    for i in range(4): cr.save(); cr.translate(300+i*55, 995+(i % 2)*20); cr.rotate(-.3+i*.25); shadow(cr, 40, 58, 44, 6, .4); rrect(cr, 0, 0, 80, 56, 2); fs(cr, H('#F4F1E8'), 3); cr.restore()
    shadow(cr, 1400, 1002, 20, 5, .5); can(cr, 1400, 1000, 1.1, '#FFB020'); shadow(cr, 360, 1042, 20, 5, .5); can(cr, 360, 1040, 1.1)
    stroke_curve(cr, [(600, 850), (700, 960), (900, 930), (1100, 1010)], 8, INK); stroke_curve(cr, [(600, 850), (700, 960), (900, 930), (1100, 1010)], 4.5, H('#3A4468'))
    # ambient cool rim light over everything + dust motes
    rgrad(cr, 1000, 520, 760, (.2, .8, 1), .10, 0, 1.6, 1)
    cr = LY.begin('fg')
    # foreground framing: blurred monstera leaves + bokeh orbs
    fl, fc = layer()
    for x, y, L, a in ((-30, 1010, 470, -.55), (60, 1100, 540, -1.0), (-60, 880, 380, -.2), (1950, 1000, 480, math.pi+.55), (1880, 1110, 520, math.pi+1.0), (1960, 880, 360, math.pi+.15)):
        leaf(fc, x, y, L, a, H('#0D3B33'), False)
    paste(cr, fl, 9, .95)
    bl, bc = layer(); bokeh(bc, 22, 5, (0, 100, W, 950), (14, 46), [(.3, .85, 1), (1, .45, .85), (1, .75, .35)], .28); paste(cr, bl, 5, 1)
    sparkle_dust(cr, 70, 4, 100, 900, .4, (1.5, 3.5), (.7, .9, 1))
    return LY.finish('lab', vig=.55, grain=.018, shadow_tint=(.05, .03, .14), hi_tint=(1.05, 1.0, .93), bloom=.38, thr=.66, sat=1.1)


# ============================================================ shared: hanging blossom branch (blurred foreground)
def branch(cr, x0, y0, dx, dy, col_leaf, blossom=True, seed=1, n=26):
    rnd = random.Random(seed)
    cr.new_path(); cr.move_to(x0, y0); cr.curve_to(x0+dx*.3, y0+dy*.1, x0+dx*.6, y0+dy*.5, x0+dx, y0+dy)
    cr.set_source_rgb(.16, .09, .06); cr.set_line_width(26); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    for i in range(n):
        t = rnd.uniform(.15, 1); x = x0+dx*t+rnd.uniform(-60, 60); y = y0+dy*t+rnd.uniform(-60, 90)
        leaf(cr, x, y, rnd.uniform(70, 120), rnd.uniform(0, 6.28), col_leaf, False)
    if blossom:
        for i in range(18):
            t = rnd.uniform(.2, 1); x = x0+dx*t+rnd.uniform(-70, 70); y = y0+dy*t+rnd.uniform(-40, 100)
            for k in range(5):
                a = k*math.pi*2/5; ell(cr, x+math.cos(a)*11, y+math.sin(a)*11, 11, 11); cr.set_source_rgb(1, .75, .82); cr.fill()
            ell(cr, x, y, 6, 6); cr.set_source_rgb(1, .85, .4); cr.fill()

def petals(cr, n, seed, y0, y1, col=(1, .78, .86)):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(0, W), rnd.uniform(y0, y1); a = rnd.uniform(0, 6.28)
        cr.save(); cr.translate(x, y); cr.rotate(a); ell(cr, 0, 0, rnd.uniform(5, 9), rnd.uniform(3, 5)); cr.set_source_rgba(*col, rnd.uniform(.6, 1)); cr.fill(); cr.restore()

def stones_varied(cr, y0, y1, vp, base, seed, rows=7):
    rnd = random.Random(seed)
    vgrad(cr, 0, y0, W, y1-y0, [(0, sh(base, 1.08)), (1, sh(base, .72))])
    ys = [y0+(y1-y0)*((i/rows)**1.65) for i in range(rows+1)]
    for r in range(rows):
        ya, yb = ys[r], ys[r+1]; n = 7+r*2; sc_a = (ya-vp[1])/(y1-vp[1]); sc_b = (yb-vp[1])/(y1-vp[1])
        for i in range(-n, n):
            xa0, xa1 = vp[0]+i*W*.15*sc_a, vp[0]+(i+1)*W*.15*sc_a; xb0, xb1 = vp[0]+i*W*.15*sc_b, vp[0]+(i+1)*W*.15*sc_b
            k = rnd.uniform(.78, 1.14); c = (base[0]*k, base[1]*k*rnd.uniform(.97, 1.03), base[2]*k*rnd.uniform(.95, 1.05))
            c = tuple(min(1, v*(1.04-.3*((ya-y0)/(y1-y0))**1.2)) for v in c)
            poly(cr, [(xa0+2, ya+2), (xa1-2, ya+2), (xb1-2, yb-1), (xb0+2, yb-1)], c, 0)
            cr.new_path(); cr.move_to(xa0+2, ya+2); cr.line_to(xa1-2, ya+2); cr.set_source_rgba(1, 1, 1, .3); cr.set_line_width(3); cr.stroke()   # lit top edge
            cr.new_path(); cr.move_to(xb0+2, yb-1); cr.line_to(xb1-2, yb-1); cr.set_source_rgba(0, 0, 0, .28); cr.set_line_width(3); cr.stroke()
        if r > 3:
            for _ in range(5): ell(cr, rnd.uniform(0, W), rnd.uniform(ya, yb), rnd.uniform(8, 20), rnd.uniform(2, 5)); cr.set_source_rgba(.3, .5, .22, .3); cr.fill()

# ============================================================ TEMPLE MORNING v2
def temple_morning():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 780, [(0, '#5FB4EA'), (.5, '#B7E2F5'), (.85, '#FFE5BA'), (1, '#FFD7A0')])
    # sun + flare + rays
    sx, sy = 1480, 300
    for i in range(16):
        a = i*math.pi/8+.1; apoly(cr, [(sx, sy), (sx+math.cos(a-.05)*1500, sy+math.sin(a-.05)*1500), (sx+math.cos(a+.05)*1500, sy+math.sin(a+.05)*1500)], (1, .95, .75, .05))
    rgrad(cr, sx, sy, 650, (1, .93, .7), .85, 0); ell(cr, sx, sy, 72, 72); cr.set_source_rgb(1, .98, .86); cr.fill()
    for i, (dx, r, a) in enumerate(((-260, 40, .18), (-420, 24, .14), (-600, 60, .1))): ell(cr, sx+dx, sy-dx*.5*.0+dx*.3, r, r); cr.set_source_rgba(1, .9, .6, a); cr.fill()
    cloud2(cr, 140, 150, 1.3, (1, 1, 1), (.8, .92, 1)); cloud2(cr, 800, 90, .9, (1, 1, 1), (.82, .92, 1)); cloud2(cr, 1000, 220, 1.0, (1, .97, .92), (.95, .88, .85))
    for bx, by in ((620, 200), (680, 170), (745, 215), (710, 250)):
        stroke_curve(cr, [(bx-22, by), (bx-11, by-13), (bx, by), (bx, by)], 4, INK); stroke_curve(cr, [(bx, by), (bx+11, by-13), (bx+22, by), (bx+22, by)], 4, INK)
    # far mountains (DOF-blurred, hazy)
    l1, c1 = layer(); peak_range(c1, 650, 340, (.60, .76, .86), 1); fog(c1, 470, 220, (1, .96, .86), .7); peak_range(c1, 705, 275, (.46, .67, .66), 2); paste(cr, l1, 2.5)
    fog(cr, 560, 200, (1, .95, .85), .55)
    cr = LY.begin('mid')
    hills(cr, 745, 38, H('#5C9D6C'), 7); fog(cr, 700, 110, (1, .95, .85), .35)
    for x in (80, 220, 360, 1640, 1760, 1880): pine(cr, x, 802+(x % 40), 170+(x % 90), H('#2F6B4A'))
    # building + shadows
    shadow(cr, 1040, 815, 520, 20, .35)
    hall(cr, 1040, 810, .9)
    for x in (610, 1470): lantern(cr, x, 440+(x % 3)*10, .9)
    # lions flanking the steps
    cr = LY.begin('ground')
    stones_varied(cr, 810, HH, (960, 600), (.66, .60, .50), 3)
    for x in (880, 1200): shadow(cr, x, 850, 280, 22, .18)
    # central lighter path
    apoly(cr, [(900, 812), (1180, 812), (1500, HH), (620, HH)], (1, .93, .75, .16))
    cr = LY.begin('props')
    stone_lion(cr, 700, 840, .75, 1); stone_lion(cr, 1380, 840, .75, -1)
    # tree (left) with blossoms
    shadow(cr, 150, 905, 130, 18, .4)
    cr.new_path(); cr.move_to(150, 905); cr.curve_to(130, 700, 190, 500, 140, 330); cr.set_source_rgb(*INK); cr.set_line_width(70); cr.stroke()
    cr.new_path(); cr.move_to(150, 905); cr.curve_to(130, 700, 190, 500, 140, 330); cr.set_source_rgb(*H('#6B4528')); cr.set_line_width(58); cr.stroke()
    cr.new_path(); cr.move_to(128, 905); cr.curve_to(110, 700, 170, 500, 120, 330); cr.set_source_rgba(1, .8, .5, .22); cr.set_line_width(12); cr.stroke()
    rnd = random.Random(8)
    for dx, dy, r in ((140, 250, 150), (30, 300, 110), (270, 300, 110), (140, 140, 110), (60, 180, 90), (230, 190, 90)):
        ell(cr, dx, dy, r, r*.82); cr.set_source_rgb(*H('#6FB04F')); cr.fill_preserve(); cr.set_source_rgb(*H('#2F5E2A')); cr.set_line_width(5); cr.stroke()
        ell(cr, dx-r*.25, dy-r*.25, r*.6, r*.45); cr.set_source_rgba(.85, 1, .55, .3); cr.fill()
    for _ in range(46): x, y = rnd.uniform(0, 300), rnd.uniform(100, 400); ell(cr, x, y, 7, 7); cr.set_source_rgb(1, .72, .82); cr.fill(); ell(cr, x, y, 2.5, 2.5); cr.set_source_rgb(1, .9, .4); cr.fill()
    # bell tower
    shadow(cr, 531, 835, 120, 12, .35)
    rrect(cr, 440, 500, 22, 335, 3); fs(cr, H('#C8232C'), 4); rrect(cr, 600, 500, 22, 335, 3); fs(cr, H('#C8232C'), 4)
    roof(cr, 531, 420, 300, 100, H('#3F6B62'), eave=40)
    cr.new_path(); cr.move_to(531, 520); cr.line_to(531, 560); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
    rrect(cr, 480, 556, 102, 100, 40); vgrad(cr, 480, 556, 102, 100, [(0, '#E0AE4A'), (1, '#8E6420')]); rrect(cr, 480, 556, 102, 100, 40); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
    poly(cr, [(490, 640), (572, 640), (590, 700), (472, 700)], H('#B9822E'), 5); rrect(cr, 460, 700, 142, 14, 5); fs(cr, H('#8A6A2A'), 4)
    # bronze mirror with soft glow
    mc = bronze_mirror(cr, 1580, 640, 1.0); shadow(cr, 1580, 915, 170, 20, .45)
    rgrad(cr, mc[0], mc[1], 220, (1, .95, .7), .22, 0)
    cr = LY.begin('fg')
    # god rays + ground fog + petals
    for x0 in (640, 940, 1260): apoly(cr, [(x0, 0), (x0+100, 0), (x0+380, HH), (x0+120, HH)], (1, .95, .7, .06))
    fog(cr, 860, 160, (1, .95, .85), .35)
    petals(cr, 60, 9, 100, 1000)
    # foreground blurred branch + grass
    fl, fc = layer(); branch(fc, -40, -30, 700, 260, H('#3F8A3A'), True, 3); branch(fc, 1960, -20, -420, 180, H('#3F8A3A'), True, 5, 16); paste(cr, fl, 8)
    bl, bc = layer(); bokeh(bc, 14, 3, (0, 0, W, 800), (20, 50), [(1, .95, .7), (1, .8, .85)], .25); paste(cr, bl, 5)
    sparkle_dust(cr, 90, 11, 0, 900, .6, (1.5, 4), (1, .95, .7))
    return LY.finish('temple_morning', dict(mirror=list(mc)), vig=.42, grain=.018, shadow_tint=(.05, .03, .10), hi_tint=(1.03, 1.0, .94), bloom=.2, thr=.82, sat=1.32, exposure=.9), mc

# ============================================================ COURTYARD v2
def courtyard():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 800, [(0, '#4FA6E3'), (.55, '#B5E0F5'), (1, '#FFE6BE')])
    rgrad(cr, 1700, 160, 600, (1, .93, .72), .7, 0)
    for x, y, sc in ((200, 150, 1.3), (1200, 100, 1.0), (1650, 250, .8)): cloud2(cr, x, y, sc, (1, 1, 1), (.8, .91, .98))
    l1, c1 = layer(); peak_range(c1, 610, 260, (.6, .76, .84), 4); fog(c1, 470, 170, (1, .96, .85), .6); paste(cr, l1, 3)
    hills(cr, 705, 28, H('#5C9D6C'), 9)
    cr = LY.begin('mid')
    # back wall with brick texture + moss + cap
    vgrad(cr, 0, 520, W, 340, [(0, '#F0DDB0'), (1, '#D9C397')])
    rr = random.Random(5)
    for r in range(11):
        y = 540+r*30
        for x in range(-40+(r % 2)*35, W, 70):
            cr.rectangle(x, y, 68, 28); cr.set_source_rgba(*sh(H('#E3CFA2'), rr.uniform(.88, 1.06)), 1); cr.fill_preserve(); cr.set_source_rgba(.45, .32, .15, .35); cr.set_line_width(2); cr.stroke()
    for _ in range(36): ell(cr, rr.uniform(0, W), rr.uniform(780, 855), rr.uniform(20, 70), rr.uniform(5, 14)); cr.set_source_rgba(.3, .5, .2, .3); cr.fill()
    rrect(cr, 0, 500, W, 40, 0); fs(cr, H('#3F6B62'), 5)
    for i in range(0, W, 30): cr.new_path(); cr.move_to(i, 500); cr.line_to(i, 540); cr.set_source_rgba(0, 0, 0, .3); cr.set_line_width(2); cr.stroke()
    cr.new_path(); cr.move_to(0, 504); cr.line_to(W, 504); cr.set_source_rgba(1, 1, 1, .35); cr.set_line_width(3); cr.stroke()
    for x in (120, 330, 1530, 1740): shadow(cr, x, 520, 100, 14, .3); roundtree(cr, x, 520, 330, H('#5FA84A'))
    gx = 960
    shadow(cr, gx, 860, 520, 26, .4)
    for dx in (-290, 290): pillar(cr, gx+dx, 300, 850, 62)
    rrect(cr, gx-340, 280, 680, 56, 6); fs(cr, H('#C8232C'), 5)
    for i in range(12): ell(cr, gx-300+i*55, 308, 8, 8); fs(cr, H('#E8B63A'), 2.5)
    rrect(cr, gx-250, 330, 500, 520, 0); fs(cr, H('#6A1A16'), 5)
    for dx in (-125, 125):
        rrect(cr, gx+dx-120, 350, 240, 500, 4); vgrad(cr, gx+dx-120, 350, 240, 500, [(0, '#B52E26'), (1, '#8A1F1B')]); rrect(cr, gx+dx-120, 350, 240, 500, 4); cr.set_source_rgb(*INK); cr.set_line_width(5); cr.stroke()
        for r in range(5):
            for c in range(5):
                kx = gx+dx+(-60 if dx > 0 else 60)
                if abs(gx+dx-90+c*45-kx) < 40 and abs(395+r*80-640) < 40: continue
                shadow(cr, gx+dx-90+c*45+3, 398+r*80, 8, 4, .3); ell(cr, gx+dx-90+c*45, 395+r*80, 8, 8); fs(cr, H('#F0C040'), 2.5)
        ell(cr, gx+dx+(-60 if dx > 0 else 60), 640, 26, 26); fs(cr, H('#E8B63A'), 4); ell(cr, gx+dx+(-60 if dx > 0 else 60), 640, 12, 12); fs(cr, H('#B8862A'), 3)
    roof(cr, gx, 120, 880, 200, H('#3F6B62'), eave=90)
    rrect(cr, gx-120, 205, 240, 62, 6); fs(cr, H('#1F2A44'), 5)
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(30); cr.set_source_rgb(.95, .78, .3); cr.move_to(gx-98, 247); cr.show_text('SƠN MÔN')
    lantern(cr, gx-390, 400, 1.1); lantern(cr, gx+390, 400, 1.1)
    cr = LY.begin('ground')
    stones_varied(cr, 850, HH, (960, 600), (.68, .62, .52), 6, 6)
    rk = random.Random(21)
    for _ in range(34):   # cracks, chips, moss on the flagstones
        x0 = rk.uniform(0, W); y0 = rk.uniform(900, 1075); t = (y0-850)/230
        stroke_curve(cr, [(x0, y0), (x0+rk.uniform(10, 40)*t, y0+rk.uniform(4, 14)*t), (x0+rk.uniform(30, 80)*t, y0-rk.uniform(0, 10)*t)], 2.5+2*t, (.22, .17, .1))
    for _ in range(26):
        x0 = rk.uniform(0, W); y0 = rk.uniform(880, 1075); ell(cr, x0, y0, rk.uniform(14, 40), rk.uniform(3, 8)); cr.set_source_rgba(.32, .5, .2, .35); cr.fill()
    for _ in range(20):
        x0 = rk.uniform(0, W); y0 = rk.uniform(880, 1075); ell(cr, x0, y0, rk.uniform(10, 30), rk.uniform(3, 7)); cr.set_source_rgba(1, .95, .8, .22); cr.fill()
    for i in range(3):
        w = 560+i*70; y = 842+i*24; shadow(cr, gx, y+26, w/2+20, 8, .3); rrect(cr, gx-w/2, y, w, 26, 4); fs(cr, H('#E2D5B6') if i % 2 == 0 else H('#D0C3A4'), 4)
        cr.new_path(); cr.move_to(gx-w/2+6, y+3); cr.line_to(gx+w/2-6, y+3); cr.set_source_rgba(1, 1, 1, .5); cr.set_line_width(3); cr.stroke()
    cr = LY.begin('props')
    stone_lion(cr, 520, 905, 1.0, 1); stone_lion(cr, 1400, 905, 1.0, -1)
    # incense burner
    bx, by = 1640, 915; shadow(cr, bx, by+40, 120, 16, .45)
    for dx in (-60, 60): rrect(cr, bx+dx-9, by-20, 18, 60, 4); fs(cr, H('#6B4A22'), 4)
    ell(cr, bx, by-70, 100, 70); fs(cr, H('#B8862C'), 6); ell(cr, bx-30, by-90, 40, 28); cr.set_source_rgba(1, .9, .5, .35); cr.fill()
    rrect(cr, bx-105, by-120, 210, 32, 12); fs(cr, H('#D9A93C'), 5)
    for dx in (-130, 130): ell(cr, bx+dx, by-104, 16, 22); fs(cr, None, 5)
    for i, dx in enumerate((-30, 0, 30)):
        cr.new_path(); cr.move_to(bx+dx, by-120); cr.line_to(bx+dx+(i-1)*6, by-190); cr.set_source_rgb(.7, .1, .05); cr.set_line_width(5); cr.stroke()
        ell(cr, bx+dx+(i-1)*6, by-192, 5, 5); cr.set_source_rgb(1, .6, .2); cr.fill()
        stroke_curve(cr, [(bx+dx, by-195), (bx+dx-40, by-260), (bx+dx+40, by-330), (bx+dx-10, by-420)], 12, (.93, .93, .97))
    cr = LY.begin('fg')
    lantern(cr, 260, 120, 1.3); lantern(cr, 1680, 100, 1.2)
    for x0 in (360, 760, 1160): apoly(cr, [(x0, 0), (x0+110, 0), (x0+430, HH), (x0+150, HH)], (1, .95, .7, .07))
    fog(cr, 880, 140, (1, .95, .85), .25); petals(cr, 40, 4, 200, 1000)
    fl, fc = layer(); branch(fc, 1960, -30, -640, 270, H('#3F8A3A'), False, 7); branch(fc, -40, -20, 420, 150, H('#3F8A3A'), False, 2, 14); paste(cr, fl, 8)
    bl, bc = layer(); bokeh(bc, 14, 9, (0, 0, W, 800), (20, 48), [(1, .95, .7), (1, .6, .4)], .22); paste(cr, bl, 5)
    sparkle_dust(cr, 80, 21, 0, 900, .55, (1.5, 4), (1, .95, .7))
    return LY.finish('courtyard', vig=.45, grain=.018, shadow_tint=(.05, .03, .10), hi_tint=(1.03, 1.0, .94), bloom=.2, thr=.82, sat=1.32, exposure=.9)

# ============================================================ MOUNTAIN ROAD v2
def mountain_road():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 830, [(0, '#3FA0E4'), (.45, '#A9DDF2'), (.85, '#FFEBC6'), (1, '#FFE0A8')])
    sx, sy = 540, 290
    for i in range(18):
        a = i*math.pi/9; apoly(cr, [(sx, sy), (sx+math.cos(a-.04)*1700, sy+math.sin(a-.04)*1700), (sx+math.cos(a+.04)*1700, sy+math.sin(a+.04)*1700)], (1, .97, .78, .05))
    rgrad(cr, sx, sy, 700, (1, .95, .72), .85, 0); ell(cr, sx, sy, 80, 80); cr.set_source_rgb(1, .99, .88); cr.fill()
    for x, y, sc in ((1000, 150, 1.4), (1500, 260, 1.0), (180, 110, .9), (1700, 100, .8), (900, 330, .7)): cloud2(cr, x, y, sc, (1, 1, 1), (.78, .9, .98))
    L = [(620, 340, (.56, .73, .86), 21), (700, 300, (.44, .64, .68), 22)]
    l1, c1 = layer()
    peak_range(c1, 620, 340, L[0][2], 21); fog(c1, 430, 190, (1, .97, .88), .65); peak_range(c1, 700, 300, L[1][2], 22); fog(c1, 560, 170, (1, .97, .88), .55); paste(cr, l1, 2.2)
    px = 1430
    for i in range(4):
        w = 90-i*14; y = 560-i*46; rrect(cr, px-w/2+6, y, w-12, 30, 2); fs(cr, H('#EBDDB5'), 3); poly(cr, [(px-w/2-18, y+2), (px+w/2+18, y+2), (px+w/2-6, y-22), (px-w/2+6, y-22)], H('#3F6B62'), 3)
    cr.new_path(); cr.move_to(px, 380); cr.line_to(px, 340); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    cr = LY.begin('mid')
    hills(cr, 745, 40, H('#5FA05A'), 31); fog(cr, 690, 120, (1, .97, .88), .35)
    for x in (60, 190, 340, 520, 1180, 1320, 1700, 1820): shadow(cr, x, 778+(x % 30), 70, 10, .3); pine(cr, x, 772+(x % 30), 150+(x % 70), H('#2F6B4A'))
    cr = LY.begin('ground')
    hills(cr, 830, 30, H('#7CBA5E'), 33, 160)
    # stream on the right with highlights
    poly(cr, [(1250, 850), (1920, 870), (1920, 1000), (1500, 960)], H('#7FD3F0'), 4)
    for i in range(10): stroke_curve(cr, [(1300+i*60, 880+i*6), (1330+i*60, 872+i*6), (1350+i*60, 890+i*6), (1380+i*60, 880+i*6)], 3, (1, 1, 1))
    road = [(840, 760), (990, 760), (1200, 830), (1500, 900), (1920, 1020), (1920, 1080), (0, 1080), (0, 980), (500, 940), (800, 880), (870, 830)]
    shape(cr, road, H('#E0BF82'), 5, smooth=True)
    cr.save(); cr.new_path(); cr.move_to(*road[0])
    for p in road[1:]: cr.line_to(*p)
    cr.close_path(); cr.clip()
    wood(cr, 0, 760, W, 320, H('#B88F52'), 4, 60, .18)
    for i in range(34):
        t = i/33; y = 780+t*300; x = 920+math.sin(t*3)*(120+t*400)+t*60; ell(cr, x, y, 18+t*40, 4+t*8); cr.set_source_rgba(.45, .3, .15, .22); cr.fill()
    cr.restore()
    # signpost
    shadow(cr, 560, 960, 70, 10, .4); rrect(cr, 548, 760, 24, 200, 4); fs(cr, H('#7A4A22'), 4)
    poly(cr, [(430, 790), (640, 790), (672, 815), (640, 842), (430, 842)], H('#B8864A'), 4); poly(cr, [(660, 850), (460, 850), (428, 874), (460, 900), (660, 900)], H('#B8864A'), 4)
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(25); cr.set_source_rgb(.15, .07, .03); cr.move_to(446, 826); cr.show_text('TÂY THIÊN'); cr.move_to(520, 886); cr.show_text('CHÙA')
    poly(cr, [(640, 805), (660, 816), (640, 827)] , (.15, .07, .03), 0); cr.new_path(); cr.move_to(622, 816); cr.line_to(644, 816); cr.set_source_rgb(.15, .07, .03); cr.set_line_width(5); cr.stroke()
    poly(cr, [(492, 868), (470, 878), (492, 888)], (.15, .07, .03), 0); cr.new_path(); cr.move_to(480, 878); cr.line_to(506, 878); cr.set_source_rgb(.15, .07, .03); cr.set_line_width(5); cr.stroke()
    rnd = random.Random(5)
    for _ in range(140):
        x = rnd.uniform(0, W); y = rnd.uniform(850, 1070)
        if abs(x-960) < 520 and y < 1000 and 520 < x < 1500: continue
        for k in (-1, 0, 1): cr.new_path(); cr.move_to(x, y); cr.line_to(x+k*8, y-26-rnd.random()*14); cr.set_source_rgb(*H('#3E8A3A')); cr.set_line_width(5); cr.stroke()
    for _ in range(46):
        x = rnd.uniform(0, W); y = rnd.uniform(900, 1070)
        for k in range(5): a = k*math.pi*2/5; ell(cr, x+math.cos(a)*5, y+math.sin(a)*5, 5, 5); cr.set_source_rgb(*rnd.choice([(1, .9, .3), (1, .6, .75), (1, 1, 1)])); cr.fill()
        ell(cr, x, y, 3, 3); cr.set_source_rgb(1, .7, .1); cr.fill()
    for bx, by in ((700, 210), (760, 180), (830, 230)):
        stroke_curve(cr, [(bx-24, by), (bx-12, by-14), (bx, by), (bx, by)], 4, INK); stroke_curve(cr, [(bx, by), (bx+12, by-14), (bx+24, by), (bx+24, by)], 4, INK)
    for bx, by, c in ((1180, 930, (1, .6, .2)), (1230, 900, (.5, .7, 1)), (320, 900, (1, .8, .3))):
        for sx_ in (-1, 1): ell(cr, bx+sx_*9, by, 9, 12); cr.set_source_rgb(*c); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(2.5); cr.stroke()
    fog(cr, 900, 140, (1, .97, .88), .22)
    cr = LY.begin('fg')
    fl, fc = layer()
    rr2 = random.Random(9)
    for _ in range(30):
        x = rr2.choice([rr2.uniform(-60, 380), rr2.uniform(1560, 1980)]); y = rr2.uniform(1040, 1130); leaf(fc, x, y, rr2.uniform(140, 240), -math.pi/2+rr2.uniform(-.5, .5), H('#2E7A38'), False)
    paste(cr, fl, 3.5)
    bl, bc = layer(); bokeh(bc, 12, 5, (0, 0, W, 900), (18, 44), [(1, .97, .7), (.8, 1, .8)], .22); paste(cr, bl, 5)
    sparkle_dust(cr, 70, 41, 0, 900, .55, (1.5, 3.5), (1, .97, .8))
    return LY.finish('mountain_road', vig=.42, grain=.018, shadow_tint=(.04, .04, .10), hi_tint=(1.03, 1.0, .95), bloom=.2, thr=.82, sat=1.34, exposure=.9)


# ============================================================ VILLAGE (ep03) - lang nho duoi chan nui, gan trua
def thatch_roof(cr, cx, y, w, h, col, seed=1):
    r = random.Random(seed); poly(cr, [(cx-w/2-30, y+h), (cx-w*.18, y), (cx+w*.18, y), (cx+w/2+30, y+h)], col, 5)
    cr.save(); cr.new_path(); cr.move_to(cx-w/2-30, y+h); cr.line_to(cx-w*.18, y); cr.line_to(cx+w*.18, y); cr.line_to(cx+w/2+30, y+h); cr.close_path(); cr.clip()
    for i in range(int(w/9)):
        x0 = cx-w/2-30+i*9.5+r.uniform(-2, 2); cr.new_path(); cr.move_to(x0, y+h); cr.line_to(x0+(cx-x0)*.32+r.uniform(-6, 6), y+r.uniform(0, h*.25))
        cr.set_source_rgba(*sh(col, .62), .5); cr.set_line_width(2.5); cr.stroke()
    rrect(cr, cx-w/2-30, y+h-18, w+60, 18, 4); cr.set_source_rgba(0, 0, 0, .16); cr.fill(); cr.restore()
    for i in range(9): x0 = cx-w/2-24+i*(w+48)/8; stroke_curve(cr, [(x0, y+h), (x0+r.uniform(-4, 4), y+h+14)], 5, sh(col, .85))

def hut(cr, cx, gy, s, seed=1, wall='#E9D6A6', roof_c='#B9893C', door=True):
    w = 330*s; h = 170*s; rh = 150*s
    shadow(cr, cx, gy+4, w*.62, 14*s, .3)
    rrect(cr, cx-w/2, gy-h, w, h, 6*s); fs(cr, H(wall), 4)
    cr.save(); rrect(cr, cx-w/2, gy-h, w, h, 6*s); cr.clip(); wood(cr, cx-w/2, gy-h, w, h, H(wall), seed, 36, .2); cr.restore()
    for k in range(5): xx = cx-w/2+k*w/4; rrect(cr, xx-5*s, gy-h, 10*s, h, 2); fs(cr, H('#7A4A22'), 3)
    if door: rrect(cr, cx-34*s, gy-110*s, 68*s, 110*s, 8*s); fs(cr, H('#5A3A1E'), 4)
    rrect(cr, cx+w*.22, gy-h*.78, 62*s, 52*s, 5*s); fs(cr, H('#3E2A18'), 4); cr.new_path(); cr.move_to(cx+w*.22+31*s, gy-h*.78); cr.line_to(cx+w*.22+31*s, gy-h*.78+52*s); cr.set_source_rgb(*H('#7A4A22')); cr.set_line_width(4); cr.stroke()
    thatch_roof(cr, cx, gy-h-rh, w, rh, H(roof_c), seed)

def sack(cr, x, y, s=1.0, col='#EAD9B0', lab=True):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.new_path(); cr.move_to(-34, 0); cr.curve_to(-46, -34, -34, -64, -18, -72); cr.line_to(18, -72); cr.curve_to(34, -64, 46, -34, 34, 0); cr.close_path(); fs(cr, H(col), 4)
    stroke_curve(cr, [(-20, -70), (0, -62), (20, -70)], 4, (.5, .35, .2))
    if lab: cr.select_font_face('Verdana', 0, 1); cr.set_font_size(15); cr.set_source_rgb(.55, .15, .1); cr.move_to(-17, -28); cr.show_text('GẠO')
    cr.restore()

def granary(cr, cx, gy, s=1.0):
    w = 440*s; stl = 90*s; bh = 210*s
    shadow(cr, cx, gy+4, w*.6, 16*s, .32)
    for k in range(5):
        xx = cx-w*.42+k*w*.21; rrect(cr, xx-9*s, gy-stl, 18*s, stl, 3); fs(cr, H('#6A4220'), 3)
    rrect(cr, cx-w/2, gy-stl-bh, w, bh, 8*s); fs(cr, H('#C79A5A'), 5)
    cr.save(); rrect(cr, cx-w/2, gy-stl-bh, w, bh, 8*s); cr.clip(); wood(cr, cx-w/2, gy-stl-bh, w, bh, H('#C79A5A'), 7, 90, .26)
    for k in range(1, 9): cr.new_path(); cr.move_to(cx-w/2+k*w/9, gy-stl-bh); cr.line_to(cx-w/2+k*w/9, gy-stl); cr.set_source_rgba(.35, .2, .08, .55); cr.set_line_width(3); cr.stroke()
    cr.restore()
    rrect(cr, cx-60*s, gy-stl-150*s, 120*s, 150*s, 10*s); fs(cr, H('#4A2E16'), 5)
    for k in (-1, 1): cr.new_path(); cr.move_to(cx+k*30*s, gy-stl-150*s); cr.line_to(cx+k*30*s, gy-stl); cr.set_source_rgb(*H('#8A5A2A')); cr.set_line_width(4); cr.stroke()
    thatch_roof(cr, cx, gy-stl-bh-130*s, w, 130*s, H('#B07F36'), 9)
    rrect(cr, cx-110*s, gy-stl-bh-24*s, 220*s, 40*s, 6); fs(cr, H('#8E2B1F'), 4)
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(30*s); cr.set_source_rgb(1, .92, .6); cr.move_to(cx-96*s, gy-stl-bh+5*s); cr.show_text('KHO LƯƠNG')
    for i, (dx, dy) in enumerate(((-200, 0), (-150, 0), (-175, -62), (200, 0), (150, 0), (175, -62))): sack(cr, cx+dx*s, gy+dy*s+(18*s), s*.95, ['#EAD9B0', '#E3CFA0'][i % 2])
    ell(cr, cx+w*.5+60*s, gy-30*s, 60*s, 18*s); fs(cr, H('#D8B676'), 3)
    rr_ = random.Random(3)
    for _ in range(40): ex = cx+w*.5+60*s+rr_.uniform(-50, 50)*s; ey = gy-30*s+rr_.uniform(-12, 12)*s; ell(cr, ex, ey, 3, 2); cr.set_source_rgb(1, .96, .8); cr.fill()
    for k in range(5): xx = cx-w*.4+k*w*.2; cr.new_path(); cr.move_to(xx, gy-stl-bh+8*s); cr.curve_to(xx-8, gy-stl-bh+36*s, xx+8, gy-stl-bh+50*s, xx, gy-stl-bh+70*s); cr.set_source_rgb(*H('#D9261C')); cr.set_line_width(7); cr.stroke()

def vtree(cr, x, y, h, trunk_w, seed, canopy='#3E9B4A'):
    r = random.Random(seed); shadow(cr, x+20, y+5, h*.35, 16, .32)
    poly(cr, [(x-trunk_w/2, y), (x-trunk_w*.34, y-h*.55), (x-trunk_w*.2, y-h*.85), (x+trunk_w*.2, y-h*.85), (x+trunk_w*.34, y-h*.55), (x+trunk_w/2, y)], H('#7A4A22'), 5, smooth=True)
    for i in range(6): stroke_curve(cr, [(x-trunk_w*.3+i*trunk_w*.12, y-4), (x-trunk_w*.25+i*trunk_w*.1, y-h*.4)], 3, (.4, .24, .1))
    for dx, dy, rr in ((-.55, -1.0, .3), (.0, -1.25, .38), (.55, -1.0, .3), (-.28, -.88, .27), (.3, -.9, .27)):
        bx, by, rx, ry = x+dx*h*.62, y+dy*h*.62, rr*h*.62, rr*h*.5
        ell(cr, bx+rx*.08, by+ry*.1, rx, ry); cr.set_source_rgb(*sh(H(canopy), .72)); cr.fill()
        ell(cr, bx-rx*.04, by-ry*.04, rx*.93, ry*.92); fs(cr, H(canopy), 5)
        ell(cr, bx-rx*.3, by-ry*.4, rx*.42, ry*.28); cr.set_source_rgba(.8, 1, .6, .4); cr.fill()
    for i in range(5): stroke_curve(cr, [(x-h*.3+i*h*.15, y-h*.78), (x-h*.3+i*h*.15+4, y-h*.66)], 4, sh(H(canopy), .6))
    ell(cr, x+h*.25, y+6, h*.45, 14); cr.set_source_rgba(.1, .3, .1, .22); cr.fill()

def hammock(cr, x0, y0, x1, y1, sag=70):
    pts = [(x0, y0), ((x0+x1)/2, (y0+y1)/2+sag*1.7), (x1, y1)]
    cr.new_path(); cr.move_to(*pts[0]); cr.curve_to(x0+(x1-x0)*.2, y0+sag*1.5, x1-(x1-x0)*.2, y1+sag*1.5, x1, y1)
    cr.set_source_rgb(*INK); cr.set_line_width(40); cr.stroke_preserve(); cr.set_source_rgb(*H('#E5604A')); cr.set_line_width(32); cr.stroke_preserve()
    cr.set_source_rgb(*H('#FFE9B8')); cr.set_line_width(32); cr.set_dash([12, 22]); cr.stroke_preserve(); cr.set_dash([])
    cr.set_source_rgba(0, 0, 0, .18); cr.set_line_width(10); cr.save(); cr.translate(0, 9); cr.stroke(); cr.restore()
    for (xx, yy) in ((x0, y0), (x1, y1)): ell(cr, xx, yy, 10, 10); fs(cr, H('#5A3A1E'), 3)

def village():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 830, [(0, '#4FA9EA'), (.5, '#B4E1F4'), (.88, '#FFF0CC'), (1, '#FFE8B8')])
    sx, sy = 1480, 190
    for i in range(16):
        a = i*math.pi/8; apoly(cr, [(sx, sy), (sx+math.cos(a-.04)*1700, sy+math.sin(a-.04)*1700), (sx+math.cos(a+.04)*1700, sy+math.sin(a+.04)*1700)], (1, .98, .8, .05))
    rgrad(cr, sx, sy, 650, (1, .97, .78), .8, 0); ell(cr, sx, sy, 70, 70); cr.set_source_rgb(1, .99, .9); cr.fill()
    for x, y, sc in ((380, 130, 1.3), (900, 210, 1.0), (1180, 90, .8), (1750, 280, 1.0), (120, 300, .8)): cloud2(cr, x, y, sc, (1, 1, 1), (.8, .91, .98))
    l1, c1 = layer()
    peak_range(c1, 640, 330, (.58, .74, .86), 51); fog(c1, 460, 180, (1, .97, .88), .6); peak_range(c1, 700, 280, (.46, .66, .7), 52); fog(c1, 600, 150, (1, .97, .88), .5); paste(cr, l1, 2.2)
    cr = LY.begin('mid')
    hills(cr, 735, 34, H('#6BAE5A'), 61); fog(cr, 690, 110, (1, .97, .88), .3)
    for x in (80, 250, 470, 1060, 1180, 1540, 1700, 1850): shadow(cr, x, 770, 62, 9, .28); (pine if x % 3 else roundtree)(cr, x, 768+(x % 20), 150+(x % 60), H('#2F7A4A'))
    for i, (hx, hs) in enumerate(((660, .42), (820, .5), (1000, .4), (1310, .46))):
        hut(cr, hx, 778, hs, 20+i, ['#E9D6A6', '#F0E0B8'][i % 2], ['#B9893C', '#A87A32'][i % 2], door=(i != 1))
        for k in range(3): ell(cr, hx+60*hs*3+k*6, 560+k*-20-i*8, 14+k*6, 10+k*4); cr.set_source_rgba(.95, .95, .95, .28-k*.06); cr.fill()
    cr = LY.begin('ground')
    hills(cr, 830, 26, H('#80BE5E'), 63, 170)
    yard = [(0, 860), (380, 835), (900, 822), (1500, 836), (1920, 858), (1920, 1080), (0, 1080)]
    shape(cr, yard, H('#E2C386'), 5, smooth=True)
    cr.save(); cr.new_path(); cr.move_to(*yard[0])
    for p in yard[1:]: cr.line_to(*p)
    cr.close_path(); cr.clip(); wood(cr, 0, 820, W, 260, H('#B88F52'), 6, 60, .2)
    for i in range(26):
        t = i/25; y = 845+t*215; x = 300+t*1300+math.sin(t*5)*80; ell(cr, x, y, 22+t*60, 4+t*9); cr.set_source_rgba(.45, .3, .15, .2); cr.fill()
    for xx in (0, 1):
        for i in range(30): t = i/29; ell(cr, 120+xx*560+t*1100+math.sin(t*4+xx)*50, 880+t*170, 8+t*14, 3+t*5); cr.set_source_rgba(.5, .33, .18, .25); cr.fill()
    cr.restore()
    rnd = random.Random(8)
    for _ in range(120):
        x = rnd.uniform(0, W); y = rnd.uniform(855, 1075)
        if 160 < x < 1760 and y < 1040: continue
        for k in (-1, 0, 1): cr.new_path(); cr.move_to(x, y); cr.line_to(x+k*8, y-24-rnd.random()*12); cr.set_source_rgb(*H('#3E8A3A')); cr.set_line_width(5); cr.stroke()
    for _ in range(26):
        x = rnd.uniform(0, W); y = rnd.uniform(930, 1070)
        for k in range(5): a = k*math.pi*2/5; ell(cr, x+math.cos(a)*5, y+math.sin(a)*5, 5, 5); cr.set_source_rgb(*rnd.choice([(1, .9, .3), (1, .6, .75), (1, 1, 1)])); cr.fill()
        ell(cr, x, y, 3, 3); cr.set_source_rgb(1, .7, .1); cr.fill()
    cr = LY.begin('props')
    granary(cr, 330, 838, 1.0)
    for fx in range(1020, 1180, 46): rrect(cr, fx, 790, 12, 66, 3); fs(cr, H('#7A4A22'), 3)
    cr.new_path(); cr.move_to(1010, 812); cr.line_to(1180, 812); cr.move_to(1010, 834); cr.line_to(1180, 834); cr.set_source_rgb(*H('#8A5A2A')); cr.set_line_width(7); cr.stroke()
    vtree(cr, 1290, 850, 470, 74, 71); vtree(cr, 1790, 856, 440, 68, 72, '#47A653')
    hammock(cr, 1300, 690, 1782, 700, 60)
    for k in range(7): sx_ = 1380+k*60; cr.new_path(); cr.move_to(sx_, 640); cr.curve_to(sx_-6, 610, sx_+6, 590, sx_, 570); cr.set_source_rgba(1, .95, .6, .5); cr.set_line_width(2); cr.stroke()
    for bx, by in ((1060, 780), (1100, 770)): ell(cr, bx, by, 10, 8); cr.set_source_rgb(*H('#F7F0E0')); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(2.5); cr.stroke(); ell(cr, bx+9, by-9, 5, 5); cr.set_source_rgb(*H('#F7F0E0')); cr.fill_preserve(); cr.stroke(); poly(cr, [(bx+14, by-9), (bx+22, by-7), (bx+14, by-5)], H('#E8A020'), 1)
    cr = LY.begin('fg')
    fl, fc = layer(); rr2 = random.Random(10)
    for _ in range(26):
        x = rr2.choice([rr2.uniform(-60, 300), rr2.uniform(1620, 1980)]); y = rr2.uniform(1040, 1130); leaf(fc, x, y, rr2.uniform(140, 230), -math.pi/2+rr2.uniform(-.5, .5), H('#2E7A38'), False)
    paste(cr, fl, 3.5)
    bl, bc = layer(); bokeh(bc, 12, 6, (0, 0, W, 900), (18, 44), [(1, .97, .7), (.8, 1, .8)], .22); paste(cr, bl, 5)
    sparkle_dust(cr, 60, 43, 0, 900, .5, (1.5, 3.5), (1, .97, .8))
    return LY.finish('village', vig=.42, grain=.018, shadow_tint=(.04, .04, .10), hi_tint=(1.03, 1.0, .95), bloom=.2, thr=.82, sat=1.34, exposure=.9)


# ============================================================ CAVE (hang cua Hac Phong, ep03 cuoi)
def cave():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, '#120A1E'), (.5, '#26143A'), (1, '#3A2150')])
    rnd = random.Random(4)
    for i in range(14):
        x = i*150+rnd.uniform(-30, 30); h = rnd.uniform(120, 300); poly(cr, [(x-50, -10), (x+50, -10), (x+rnd.uniform(-12, 12), h)], H('#3B2A52'), 3)
    cr = LY.begin('mid')
    poly(cr, [(0, 620), (180, 470), (360, 560), (560, 440), (800, 580), (1100, 450), (1380, 560), (1600, 430), (1920, 540), (1920, 800), (0, 800)], H('#31214A'), 4)
    for tx in (260, 1560):
        rrect(cr, tx-8, 470, 16, 120, 3); fs(cr, H('#5A3A22'), 3)
        rgrad(cr, tx, 450, 300, (1, .6, .25), .55, 0)
        for k in range(3): ell(cr, tx+k*2-2, 450-k*10, 20-k*5, 30-k*7); cr.set_source_rgb(*[(1, .5, .1), (1, .8, .2), (1, .98, .7)][k]); cr.fill()
    cr = LY.begin('ground')
    poly(cr, [(0, 800), (1920, 800), (1920, 1080), (0, 1080)], H('#3C2A52'), 0)
    for i in range(40): ell(cr, rnd.uniform(0, W), rnd.uniform(830, 1070), rnd.uniform(30, 110), rnd.uniform(6, 16)); cr.set_source_rgba(.1, .05, .18, .35); cr.fill()
    for i in range(60): ell(cr, rnd.uniform(0, W), rnd.uniform(820, 1075), rnd.uniform(6, 16), rnd.uniform(3, 8)); cr.set_source_rgb(*H('#5B4770')); cr.fill()
    cr = LY.begin('props')
    for x, y in ((140, 860), (260, 880), (1560, 870), (1700, 862), (1810, 880)):
        shadow(cr, x, y+6, 90, 12, .4); sack(cr, x, y, 1.5, '#CDB98A')
    for x, y in ((1500, 830), (1650, 820)):
        shadow(cr, x, y+4, 100, 12, .4); rrect(cr, x-80, y-70, 160, 70, 8); fs(cr, H('#6A4426'), 4); rrect(cr, x-80, y-100, 160, 36, 16); fs(cr, H('#8A5A2E'), 4)
        for k in (-50, 0, 50): rrect(cr, x+k-4, y-100, 8, 100, 2); cr.set_source_rgb(*H('#C9962E')); cr.fill()
        for k in range(5): ell(cr, x-30+k*15, y-104, 7, 4); cr.set_source_rgb(1, .85, .25); cr.fill()
    for x, y in ((620, 900), (740, 910)): shadow(cr, x, y, 50, 8, .4); rrect(cr, x-40, y-60, 80, 60, 6); fs(cr, H('#7A5A8A'), 4); ell(cr, x, y-60, 40, 10); cr.set_source_rgb(*H('#C9B0D8')); cr.fill()
    cr = LY.begin('fg')
    fl, fc = layer()
    for x in (-40, 1700, 1850): poly(fc, [(x, 1080), (x+60, 940), (x+130, 1080)], H('#1C1030'), 0)
    paste(cr, fl, 3)
    sparkle_dust(cr, 40, 7, 0, 900, .45, (1.2, 2.8), (1, .8, .6))
    return LY.finish('cave', vig=.6, grain=.02, shadow_tint=(.06, .03, .12), hi_tint=(1.0, .96, .98), bloom=.25, thr=.8, sat=1.15, exposure=.95)

# ============================================================ NGU HANH SON v2
def ngu_hanh_son():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 900, [(0, '#1D1250'), (.3, '#7A2A70'), (.58, '#E8573A'), (.82, '#FFA640'), (1, '#FFDB8A')])
    sx, sy = 1470, 610
    for i in range(20):
        a = -math.pi+i*math.pi/19; apoly(cr, [(sx, sy), (sx+math.cos(a-.03)*1800, sy+math.sin(a-.03)*1800), (sx+math.cos(a+.03)*1800, sy+math.sin(a+.03)*1800)], (1, .8, .4, .055))
    rgrad(cr, sx, sy, 800, (1, .72, .28), .8, 0, 1.2, .85)
    ell(cr, sx, sy, 150, 150); cr.set_source_rgb(1, .92, .6); cr.fill(); ell(cr, sx, sy, 150, 150); cr.set_source_rgba(1, .6, .2, .8); cr.set_line_width(10); cr.stroke()
    rnd = random.Random(3)
    for i in range(70): ell(cr, rnd.uniform(0, W), rnd.uniform(0, 300), 2, 2); cr.set_source_rgba(1, 1, 1, rnd.uniform(.3, .9)); cr.fill()
    for x, y, sc, c, d in ((300, 360, 1.5, (1, .6, .45), (.7, .28, .5)), (1100, 230, 1.2, (1, .68, .5), (.74, .32, .5)), (1650, 400, 1.0, (1, .78, .5), (.8, .4, .45)), (760, 540, 1.0, (1, .7, .4), (.8, .38, .4))): cloud2(cr, x, y, sc, c, d)
    for bx, by in ((1180, 170), (1250, 140), (1320, 190), (1260, 230)):
        stroke_curve(cr, [(bx-26, by), (bx-13, by-14), (bx, by), (bx, by)], 5, (.15, .05, .12)); stroke_curve(cr, [(bx, by), (bx+13, by-14), (bx+26, by)], 5, (.15, .05, .12))
    l1, c1 = layer(); peak_range(c1, 720, 250, (.56, .2, .43), 51); fog(c1, 560, 200, (1, .6, .3), .5); peak_range(c1, 790, 190, (.4, .13, .34), 52); paste(cr, l1, 2.2)
    cr = LY.begin('mid')
    mx = 640
    pts = [(mx-520, 900), (mx-470, 640), (mx-380, 520), (mx-330, 380), (mx-230, 300), (mx-150, 150), (mx-40, 70), (mx+60, 130), (mx+110, 40), (mx+210, 170), (mx+270, 300), (mx+350, 420), (mx+430, 560), (mx+520, 700), (mx+560, 900)]
    shadow(cr, mx+20, 900, 620, 40, .5)
    shape(cr, pts, H('#8A4F38'), 7, ol=H('#2A1010'))
    cr.save(); cr.new_path(); cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.close_path(); cr.clip()
    # light gradient across the rock: warm on the sun side (right), cold purple in shade (left)
    g = cairo.LinearGradient(mx-520, 0, mx+560, 0); g.add_color_stop_rgba(0, .1, .03, .18, .62); g.add_color_stop_rgba(.5, .3, .1, .2, .18); g.add_color_stop_rgba(1, 1, .62, .22, .55)
    cr.rectangle(0, 0, W, 900); cr.set_source(g); cr.fill()
    rn = random.Random(77)
    # faceted rock: ridge lines from the crest down, facets shaded by facing (left cold/dark, right warm/lit)
    tops = [(mx-440, 600), (mx-370, 500), (mx-330, 380), (mx-230, 300), (mx-150, 150), (mx-40, 70), (mx+60, 130), (mx+110, 40), (mx+210, 170), (mx+270, 300), (mx+350, 420), (mx+430, 560), (mx+520, 700)]
    n = len(tops); bots = [(mx-520+i*(1090/(n-1))+rn.uniform(-30, 30), 900) for i in range(n)]
    mids = []
    for i in range(n):
        t = rn.uniform(.38, .62); mids.append((tops[i][0]*(1-t)+bots[i][0]*t+rn.uniform(-45, 45), tops[i][1]*(1-t)+bots[i][1]*t+rn.uniform(-30, 30)))
    for i in range(n-1):
        lit = i/(n-2); lit = max(0, min(1, lit+rn.uniform(-.18, .18)))
        # upper facet and lower facet get different tones -> chunky stepped blocks
        for (p, q, r_, t_, tone) in ((tops[i], tops[i+1], mids[i+1], mids[i], 1.0), (mids[i], mids[i+1], bots[i+1], bots[i], .78)):
            k = (.26+1.1*lit)*tone
            col = (.26+.62*k, .09+.34*k, .09+.22*k+.10*(1-lit))
            poly(cr, [p, q, r_, t_], col, 0)
            apoly(cr, [p, q, r_, t_], (1, .8, .45, .18*lit) if lit > .5 else (.2, .05, .3, .25*(1-lit)))
            cr.new_path(); cr.move_to(*p); cr.line_to(*t_); cr.set_source_rgba(.08, .02, .05, .75); cr.set_line_width(4); cr.stroke()
            cr.new_path(); cr.move_to(p[0]+4, p[1]+3); cr.line_to(q[0]-3, q[1]+3); cr.set_source_rgba(1, .85, .55, .45*lit+.08); cr.set_line_width(3); cr.stroke()
    # ledges / chips on the faces
    for _ in range(0):
        x0, y0 = rn.uniform(mx-420, mx+480), rn.uniform(250, 850); w_ = rn.uniform(50, 130); lit = (x0-(mx-420))/900
        poly(cr, [(x0, y0), (x0+w_, y0-8), (x0+w_*.9, y0+14), (x0+4, y0+18)], (.35+.5*lit, .14+.3*lit, .12+.15*lit), 0)
        cr.new_path(); cr.move_to(x0, y0+18); cr.line_to(x0+w_*.9, y0+14); cr.set_source_rgba(.08, .02, .05, .6); cr.set_line_width(3); cr.stroke()
    for x0, y0 in ((mx-120, 420), (mx+150, 480), (mx-300, 620), (mx+260, 640)):
        stroke_curve(cr, [(x0, y0), (x0-16, y0+40), (x0+10, y0+85), (x0-8, y0+140)], 5, (.08, .02, .05))
    # rock grain: speckles + short hatch chips, lit on right / dark on left
    for _ in range(900):
        x0, y0 = rn.uniform(mx-520, mx+560), rn.uniform(60, 880); lit = (x0-(mx-520))/1080
        if rn.random() < .5: ell(cr, x0, y0, rn.uniform(1.5, 4), rn.uniform(1, 2.5)); cr.set_source_rgba(1, .8, .5, .22*lit+.04) if rn.random() < .5 else cr.set_source_rgba(.08, .02, .06, .25); cr.fill()
        else:
            cr.new_path(); cr.move_to(x0, y0); cr.line_to(x0+rn.uniform(8, 26), y0+rn.uniform(-3, 5)); cr.set_source_rgba(.1, .03, .06, .28); cr.set_line_width(2); cr.stroke()
    # narrow crevice where Wukong is sealed: dark slit, lit lip, faint gold glint inside
    gx, gy = mx+175, 560
    gap = [(gx-4, gy), (gx+22, gy+60), (gx+34, gy+170), (gx+26, gy+300), (gx-16, gy+300), (gx-24, gy+170), (gx-18, gy+60)]
    poly(cr, gap, (.04, .01, .04), 5)
    rgrad(cr, gx, gy+170, 60, (1, .75, .25), .35, 0, .5, 1.6)
    for ex in (-6, 10): ell(cr, gx+ex, gy+150, 4, 3); cr.set_source_rgb(1, .85, .3); cr.fill()
    cr.new_path(); cr.move_to(gx+22, gy+60); cr.line_to(gx+34, gy+170); cr.line_to(gx+26, gy+300); cr.set_source_rgba(1, .8, .45, .7); cr.set_line_width(3); cr.stroke()
    for _ in range(10): ell(cr, rn.uniform(mx-400, mx+450), rn.uniform(520, 860), rn.uniform(30, 90), rn.uniform(6, 14)); cr.set_source_rgba(.55, .75, .35, .2); cr.fill()
    cr.restore()
    # rim light along the right ridge
    cr.new_path(); cr.move_to(*pts[8])
    for p in pts[9:]: cr.line_to(*p)
    cr.set_source_rgba(1, .85, .5, .85); cr.set_line_width(4); cr.stroke()
    for x, y, h in ((mx-420, 700, 110), (mx-330, 600, 90), (mx+420, 640, 100), (mx+500, 760, 120), (mx-380, 800, 80)): shadow(cr, x, y+4, 40, 6, .4); pine(cr, x, y, h, H('#2B5236'))
    # vines
    for x in (mx-60, mx+20, mx+80): stroke_curve(cr, [(x, 150), (x+10, 200), (x-14, 250), (x+4, 310)], 4, (.2, .45, .2))
    # sealing talisman with golden glow
    rgrad(cr, mx-40, 190, 250, (1, .85, .3), .55, 0, 1, 1.2)
    talisman(cr, mx-40, 90, 1.25)
    for i in range(16): a = i*math.pi/8; cr.new_path(); cr.move_to(mx-40+math.cos(a)*105, 205+math.sin(a)*130); cr.line_to(mx-40+math.cos(a)*150, 205+math.sin(a)*190); cr.set_source_rgba(1, .9, .4, .35); cr.set_line_width(5); cr.stroke()
    cr = LY.begin('ground')
    # ground
    vgrad(cr, 0, 858, W, 222, [(0, '#9A6532'), (1, '#40251A')])
    cr.new_path(); cr.move_to(0, 862); cr.line_to(W, 862); cr.set_source_rgba(1, .8, .45, .7); cr.set_line_width(5); cr.stroke()
    for i in range(40): ell(cr, rnd.uniform(0, W), rnd.uniform(890, 1070), rnd.uniform(40, 130), rnd.uniform(4, 12)); cr.set_source_rgba(.15, .07, .04, .25); cr.fill()
    for dx, dy, rx, ry in ((-260, 860, 150, 90), (-140, 890, 120, 70), (230, 870, 170, 100), (350, 900, 120, 70), (-10, 905, 90, 50)):
        shadow(cr, mx+dx+20, dy+ry*.75, rx*1.1, ry*.35, .5)
        ell(cr, mx+dx, dy, rx, ry); g = cairo.RadialGradient(mx+dx+rx*.3, dy-ry*.4, 5, mx+dx, dy, rx); g.add_color_stop_rgb(0, .85, .55, .38); g.add_color_stop_rgb(1, .33, .17, .13)
        cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
        ell(cr, mx+dx+rx*.35, dy-ry*.35, rx*.3, ry*.2); cr.set_source_rgba(1, .85, .55, .45); cr.fill()
    for _ in range(100):
        x = rnd.uniform(0, W); y = rnd.uniform(930, 1075)
        for k in (-1, 0, 1): cr.new_path(); cr.move_to(x, y); cr.line_to(x+k*10+6, y-32-rnd.random()*20); cr.set_source_rgb(*H('#E2AE55')); cr.set_line_width(5); cr.stroke()
    for fx in (1550, 1700, 1820):
        for k in range(5): a = k*math.pi*2/5; ell(cr, fx+math.cos(a)*10, 1010+math.sin(a)*10, 7, 7); cr.set_source_rgb(1, .85, .9); cr.fill()
        ell(cr, fx, 1010, 5, 5); cr.set_source_rgb(1, .8, .2); cr.fill()
    fog(cr, 880, 150, (1, .65, .35), .3)
    cr = LY.begin('fg')
    fl, fc = layer()
    for _ in range(60):
        x = rnd.uniform(-40, 1960); y = rnd.uniform(1050, 1130); h = rnd.uniform(160, 300)
        for k in (-1, 0, 1): fc.new_path(); fc.move_to(x, y); fc.curve_to(x+k*20, y-h*.5, x+k*40, y-h*.8, x+k*70, y-h); fc.set_source_rgb(.18, .08, .06); fc.set_line_width(7); fc.stroke()
    paste(cr, fl, 6)
    bl, bc = layer(); bokeh(bc, 14, 7, (0, 100, W, 900), (16, 46), [(1, .8, .4), (1, .55, .5)], .24); paste(cr, bl, 5)
    sparkle_dust(cr, 100, 61, 200, 1000, .8, (1.5, 4), (1, .8, .4))
    return LY.finish('ngu_hanh_son', vig=.5, grain=.018, shadow_tint=(.07, .03, .14), hi_tint=(1.04, 1.0, .9), bloom=.28, thr=.78, sat=1.15, exposure=.78)


# ============================================================ RIVERBANK (Luu Sa, ep04)
def reeds(cr, x, y, n, seed, h=120):
    r = random.Random(seed)
    for _ in range(n):
        xx = x+r.uniform(-50, 50); hh = h*r.uniform(.6, 1.2); lean = r.uniform(-.25, .25)
        cr.new_path(); cr.move_to(xx, y); cr.curve_to(xx+lean*hh*.3, y-hh*.5, xx+lean*hh, y-hh*.8, xx+lean*hh*1.4, y-hh); cr.set_source_rgb(*H('#2F6E3C')); cr.set_line_width(7); cr.stroke()
        if r.random() < .45:
            ell(cr, xx+lean*hh*1.4, y-hh-14, 7, 20); cr.set_source_rgb(*H('#8A5A2E')); cr.fill()

def stele(cr, cx, gy, s=1.0, cracked=False):
    cr.save(); cr.translate(cx, gy); cr.scale(s, s)
    shadow(cr, 0, 4, 120, 14, .35)
    poly(cr, [(-80, 0), (-90, -40), (-70, -48), (70, -48), (90, -40), (80, 0)], H('#6F7479'), 4)
    cr.new_path(); cr.move_to(-62, -48); cr.line_to(-62, -300); cr.curve_to(-62, -350, 62, -350, 62, -300); cr.line_to(62, -48); cr.close_path(); fs(cr, H('#9AA0A5'), 5)
    for k in range(5): stroke_curve(cr, [(-34, -90-k*38), (34, -90-k*38)], 4, (.25, .28, .3))
    cr.new_path(); cr.move_to(-62, -250); cr.curve_to(-30, -290, 20, -250, 62, -290); cr.set_source_rgba(.2, .22, .24, .0); cr.stroke()
    if cracked:
        stroke_curve(cr, [(4, -345), (-12, -290), (14, -240), (-8, -180), (10, -120), (0, -48)], 6, (.12, .13, .15))
    cr.restore()

def riverbank():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 760, [(0, '#4BA6E8'), (.5, '#B2DFF3'), (.9, '#FFF0CE'), (1, '#FFEBC0')])
    sx, sy = 420, 200
    for i in range(16):
        a = i*math.pi/8; apoly(cr, [(sx, sy), (sx+math.cos(a-.04)*1700, sy+math.sin(a-.04)*1700), (sx+math.cos(a+.04)*1700, sy+math.sin(a+.04)*1700)], (1, .98, .8, .05))
    rgrad(cr, sx, sy, 650, (1, .97, .78), .8, 0); ell(cr, sx, sy, 70, 70); cr.set_source_rgb(1, .99, .9); cr.fill()
    for x, y, sc in ((900, 150, 1.3), (1500, 240, 1.0), (1760, 100, .8), (200, 330, .8)): cloud2(cr, x, y, sc, (1, 1, 1), (.8, .91, .98))
    l1, c1 = layer()
    peak_range(c1, 620, 320, (.58, .74, .86), 81); fog(c1, 450, 180, (1, .97, .88), .6); peak_range(c1, 690, 260, (.46, .66, .72), 82); fog(c1, 590, 150, (1, .97, .88), .5); paste(cr, l1, 2.2)
    cr = LY.begin('mid')
    hills(cr, 700, 30, H('#6AA95E'), 83); fog(cr, 680, 100, (1, .97, .88), .3)
    for x in (120, 330, 1500, 1640, 1830): shadow(cr, x, 700, 56, 8, .25); (pine if x % 3 else roundtree)(cr, x, 698, 120+(x % 50), H('#2F7A4A'))
    # wide river
    poly(cr, [(0, 705), (1920, 705), (1920, 850), (0, 850)], H('#58BFE0'), 0)
    g = cairo.LinearGradient(0, 705, 0, 850); g.add_color_stop_rgba(0, .78, .95, 1, .8); g.add_color_stop_rgba(1, .12, .5, .75, .35); cr.rectangle(0, 705, W, 145); cr.set_source(g); cr.fill()
    rnd = random.Random(6)
    for i in range(46):
        x = rnd.uniform(0, W); y = rnd.uniform(715, 840); wd = rnd.uniform(40, 120)
        stroke_curve(cr, [(x, y), (x+wd*.3, y-5), (x+wd*.6, y+3), (x+wd, y)], 3, (1, 1, 1))
    ell(cr, 440, 740, 160, 10); cr.set_source_rgba(1, .97, .8, .5); cr.fill()
    cr = LY.begin('ground')
    bank = [(0, 850), (400, 838), (900, 842), (1500, 836), (1920, 846), (1920, 1080), (0, 1080)]
    shape(cr, bank, H('#E2CB98'), 5, smooth=True)
    cr.save(); cr.new_path(); cr.move_to(*bank[0])
    for p_ in bank[1:]: cr.line_to(*p_)
    cr.close_path(); cr.clip(); wood(cr, 0, 840, W, 240, H('#BFA06A'), 6, 60, .2)
    for i in range(40): ell(cr, rnd.uniform(0, W), rnd.uniform(870, 1070), rnd.uniform(14, 50), rnd.uniform(3, 9)); cr.set_source_rgba(.5, .38, .2, .22); cr.fill()
    for i in range(70): ell(cr, rnd.uniform(0, W), rnd.uniform(860, 1075), rnd.uniform(4, 11), rnd.uniform(3, 7)); cr.set_source_rgb(*H(rnd.choice(['#9A9088', '#B8AEA0', '#8A8078']))); cr.fill_preserve(); cr.set_source_rgba(.15, .1, .08, .6); cr.set_line_width(1.5); cr.stroke()
    cr.restore()
    # foam line along the water edge
    stroke_curve(cr, [(0, 852), (400, 842), (900, 846), (1500, 840), (1920, 850)], 8, (1, 1, 1))
    cr = LY.begin('props')
    stele(cr, 1560, 868, 1.0, cracked=True)
    reeds(cr, 120, 860, 14, 2, 130); reeds(cr, 300, 855, 9, 3, 100); reeds(cr, 1820, 860, 14, 4, 140); reeds(cr, 940, 846, 8, 5, 90)
    for bx, by, sc_ in ((700, 900, 1.0), (1250, 930, .8)): ell(cr, bx, by, 40*sc_, 20*sc_); cr.set_source_rgb(*H('#8F8880')); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    cr = LY.begin('fg')
    fl, fc = layer(); rr2 = random.Random(11)
    for _ in range(22):
        x = rr2.choice([rr2.uniform(-60, 260), rr2.uniform(1680, 1980)]); y = rr2.uniform(1040, 1130); leaf(fc, x, y, rr2.uniform(140, 220), -math.pi/2+rr2.uniform(-.5, .5), H('#2E7A38'), False)
    paste(cr, fl, 3.5)
    bl, bc = layer(); bokeh(bc, 12, 8, (0, 0, W, 900), (18, 44), [(1, .97, .7), (.8, 1, .9)], .22); paste(cr, bl, 5)
    sparkle_dust(cr, 60, 47, 0, 900, .5, (1.5, 3.5), (1, .97, .8))
    return LY.finish('riverbank', vig=.42, grain=.018, shadow_tint=(.04, .05, .11), hi_tint=(1.03, 1.0, .95), bloom=.2, thr=.82, sat=1.34, exposure=.9)


# ============================================================ LAKE BACH LONG (ep05)
def boulder(cr, x, y, s=1.0, seed=1):
    r = random.Random(seed); cr.save(); cr.translate(x, y); cr.scale(s, s)
    shadow(cr, 0, 4, 130, 14, .35)
    pts = [(-120, 0), (-130, -50), (-80, -110), (-10, -135), (70, -118), (125, -60), (130, 0)]
    shape(cr, pts, H('#8E959C'), 5, smooth=True)
    for i in range(3): ell(cr, -50+i*45, -80+r.uniform(-12, 12), 36, 12); cr.set_source_rgba(1, 1, 1, .18); cr.fill()
    stroke_curve(cr, [(-30, -125), (-10, -90), (-20, -60)], 4, (.3, .32, .36)); cr.restore()

def lake():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 760, [(0, '#3E9BE6'), (.5, '#A8DCF3'), (.9, '#FFF4D6'), (1, '#FFEFC8')])
    sx, sy = 1500, 170
    for i in range(16):
        a = i*math.pi/8; apoly(cr, [(sx, sy), (sx+math.cos(a-.04)*1700, sy+math.sin(a-.04)*1700), (sx+math.cos(a+.04)*1700, sy+math.sin(a+.04)*1700)], (1, .98, .8, .05))
    rgrad(cr, sx, sy, 650, (1, .97, .78), .8, 0); ell(cr, sx, sy, 70, 70); cr.set_source_rgb(1, .99, .9); cr.fill()
    for x, y, sc in ((300, 140, 1.3), (900, 230, 1.0), (1200, 100, .8), (1780, 300, .9)): cloud2(cr, x, y, sc, (1, 1, 1), (.8, .91, .98))
    l1, c1 = layer(); peak_range(c1, 620, 330, (.58, .72, .88), 91); fog(c1, 450, 180, (1, .97, .9), .6); peak_range(c1, 690, 270, (.42, .62, .74), 92); fog(c1, 590, 150, (1, .97, .9), .5); paste(cr, l1, 2.2)
    cr = LY.begin('mid')
    hills(cr, 710, 30, H('#6AA95E'), 93)
    for x in (90, 260, 1560, 1730, 1850): shadow(cr, x, 712, 56, 8, .25); (pine if x % 3 else roundtree)(cr, x, 710, 120+(x % 50), H('#2F7A4A'))
    # big jade-green lake with a faint dragon-scale ripple pattern
    poly(cr, [(0, 715), (1920, 715), (1920, 860), (0, 860)], H('#3FB8C8'), 0)
    g = cairo.LinearGradient(0, 715, 0, 860); g.add_color_stop_rgba(0, .75, 1, .95, .85); g.add_color_stop_rgba(1, .05, .45, .6, .4); cr.rectangle(0, 715, W, 145); cr.set_source(g); cr.fill()
    rnd = random.Random(12)
    for i in range(34):
        x = rnd.uniform(0, W); y = rnd.uniform(730, 845)
        for k in range(3): cr.new_path(); cr.arc(x+k*16, y, 14, math.pi, 2*math.pi); cr.set_source_rgba(1, 1, 1, .55); cr.set_line_width(3); cr.stroke()
    for (rx, ry, rr) in ((1280, 770, 90), (520, 800, 70)):
        for k in range(3): ell(cr, rx, ry, rr-k*22, (rr-k*22)*.22); cr.set_source_rgba(1, 1, 1, .7-k*.15); cr.set_line_width(4); cr.stroke()
    cr = LY.begin('ground')
    bank = [(0, 862), (500, 850), (1000, 856), (1500, 848), (1920, 860), (1920, 1080), (0, 1080)]
    shape(cr, bank, H('#CDBE94'), 5, smooth=True)
    cr.save(); cr.new_path(); cr.move_to(*bank[0])
    for p_ in bank[1:]: cr.line_to(*p_)
    cr.close_path(); cr.clip(); wood(cr, 0, 850, W, 230, H('#B7A47A'), 6, 60, .2)
    for i in range(70): ell(cr, rnd.uniform(0, W), rnd.uniform(870, 1075), rnd.uniform(4, 12), rnd.uniform(3, 7)); cr.set_source_rgb(*H(rnd.choice(['#9A9088', '#B8AEA0', '#8A8078']))); cr.fill_preserve(); cr.set_source_rgba(.15, .1, .08, .6); cr.set_line_width(1.5); cr.stroke()
    cr.restore()
    stroke_curve(cr, [(0, 864), (500, 852), (1000, 858), (1500, 850), (1920, 862)], 8, (1, 1, 1))
    cr = LY.begin('props')
    boulder(cr, 140, 900, 1.5, 1); boulder(cr, 1790, 890, 1.7, 2); boulder(cr, 1500, 860, .7, 3); boulder(cr, 380, 868, .6, 4)
    reeds(cr, 640, 862, 12, 5, 110); reeds(cr, 1130, 858, 10, 6, 100)
    cr = LY.begin('fg')
    fl, fc = layer(); rr2 = random.Random(13)
    for _ in range(18):
        x = rr2.choice([rr2.uniform(-60, 220), rr2.uniform(1760, 1980)]); y = rr2.uniform(1040, 1130); leaf(fc, x, y, rr2.uniform(140, 210), -math.pi/2+rr2.uniform(-.5, .5), H('#2E7A38'), False)
    paste(cr, fl, 3.5)
    bl, bc = layer(); bokeh(bc, 12, 14, (0, 0, W, 900), (18, 44), [(1, .97, .7), (.8, 1, .95)], .22); paste(cr, bl, 5)
    sparkle_dust(cr, 60, 53, 0, 900, .5, (1.5, 3.5), (1, .97, .8))
    return LY.finish('lake', vig=.42, grain=.018, shadow_tint=(.04, .05, .11), hi_tint=(1.03, 1.0, .95), bloom=.2, thr=.82, sat=1.34, exposure=.9)


# ============================================================ HEAVEN MONITORING ROOM (ep05)
def heaven_room():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, '#150F44'), (.5, '#2E2370'), (1, '#5A4AB0')])
    rnd = random.Random(21)
    for i in range(90): ell(cr, rnd.uniform(0, W), rnd.uniform(0, 600), rnd.uniform(1, 3), rnd.uniform(1, 3)); cr.set_source_rgba(1, 1, 1, rnd.uniform(.3, .9)); cr.fill()
    for x, y, sc in ((300, 600, 1.6), (950, 650, 1.9), (1550, 620, 1.7)): cloud2(cr, x, y, sc, (.7, .68, .95), (.4, .36, .75))
    cr = LY.begin('mid')
    for x in (150, 720, 1200, 1770):
        rrect(cr, x-46, 120, 92, 700, 6); fs(cr, H('#D9D1F0'), 5)
        for yy in (120, 800): rrect(cr, x-64, yy-18, 128, 36, 8); fs(cr, H('#C9A34A'), 5)
        for yy in range(210, 760, 110): rrect(cr, x-30, yy, 60, 8, 3); cr.set_source_rgb(.6, .56, .8); cr.fill()
    scr = ((290, 190, 380, 250, (.35, .85, 1)), (770, 130, 380, 270, (.5, .9, 1)), (1250, 180, 400, 250, (.4, .8, 1)))
    for x, y, w_, h_, hue in scr:
        rrect(cr, x, y, w_, h_, 16); cr.set_source_rgba(hue[0], hue[1], hue[2], .2); cr.fill_preserve(); cr.set_source_rgba(hue[0], hue[1], hue[2], .95); cr.set_line_width(6); cr.stroke()
        # waveform + bars + gauge so the screen reads as a data monitor
        cr.new_path(); cr.move_to(x+24, y+h_*.45)
        for i in range(1, 24): cr.line_to(x+24+i*(w_-48)/23, y+h_*.45+math.sin(i*.9+x)*h_*.12)
        cr.set_source_rgba(hue[0], hue[1], hue[2], .95); cr.set_line_width(5); cr.stroke()
        for k in range(7): hh = 20+((k*37+int(x)) % 60); rrect(cr, x+28+k*30, y+h_-26-hh, 20, hh, 3); cr.set_source_rgba(hue[0], hue[1], hue[2], .6); cr.fill()
        ell(cr, x+w_-70, y+70, 38, 38); cr.set_source_rgba(hue[0], hue[1], hue[2], .9); cr.set_line_width(6); cr.stroke(); cr.new_path(); cr.arc(x+w_-70, y+70, 38, -1.57, 1.0); cr.set_line_width(12); cr.stroke()
    cr = LY.begin('ground')
    g = cairo.LinearGradient(0, 820, 0, 1080); g.add_color_stop_rgb(0, *H('#7D70C8')); g.add_color_stop_rgb(1, *H('#CFC6F0')); cr.rectangle(0, 820, W, 260); cr.set_source(g); cr.fill()
    for i in range(16): stroke_curve(cr, [(i*130-120+ (i-8)*0, 820), (i*130-(i-8)*90-120, 1080)], 3, (.45, .4, .75))
    for y in (850, 895, 955, 1030): stroke_curve(cr, [(0, y), (1920, y)], 3, (.45, .4, .75))
    for x in (150, 720, 1200, 1770): ell(cr, x, 868, 70, 14); cr.set_source_rgba(.85, .8, 1, .35); cr.fill()
    cr = LY.begin('props')
    for x in (60, 1860):
        rrect(cr, x-55, 790, 110, 95, 8); fs(cr, H('#3F3290'), 5); ell(cr, x, 785, 62, 16); cr.set_source_rgba(.5, .9, 1, .85); cr.fill()
    cr = LY.begin('fg')
    bl, bc = layer(); bokeh(bc, 14, 17, (0, 0, W, 900), (18, 50), [(.6, .9, 1), (.8, .7, 1)], .25); paste(cr, bl, 5)
    sparkle_dust(cr, 90, 61, 0, 900, .6, (1.5, 3.5), (.8, .95, 1))
    return LY.finish('heaven_room', vig=.5, grain=.02, shadow_tint=(.06, .04, .16), hi_tint=(1.0, .98, 1.04), bloom=.3, thr=.78, sat=1.2, exposure=.95)


# ============================================================ FOOTHILL (chan nui, suoi nho, ep06)
def foothill():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 760, [(0, '#5AAEE6'), (.5, '#BFE2F2'), (.9, '#FFF1CF'), (1, '#FFEBC0')])
    sx, sy = 380, 190
    for i in range(16):
        a = i*math.pi/8; apoly(cr, [(sx, sy), (sx+math.cos(a-.04)*1700, sy+math.sin(a-.04)*1700), (sx+math.cos(a+.04)*1700, sy+math.sin(a+.04)*1700)], (1, .98, .8, .05))
    rgrad(cr, sx, sy, 650, (1, .97, .78), .8, 0); ell(cr, sx, sy, 70, 70); cr.set_source_rgb(1, .99, .9); cr.fill()
    for x, y, sc in ((820, 150, 1.3), (1250, 250, 1.0), (1700, 120, .8), (160, 320, .8)): cloud2(cr, x, y, sc, (1, 1, 1), (.8, .91, .98))
    l1, c1 = layer(); peak_range(c1, 640, 320, (.6, .76, .88), 101); fog(c1, 460, 180, (1, .97, .88), .6); paste(cr, l1, 2.2)
    # ominous dark mountain on the right (Hac Phong) wrapped in black mist
    pts = [(1060, 700), (1200, 520), (1290, 560), (1420, 330), (1520, 430), (1640, 300), (1760, 450), (1920, 400), (1920, 700)]
    shape(cr, pts, H('#46405A'), 4, smooth=False)
    for k in range(6): rgrad(cr, 1230+k*130, 480+(k % 3)*55, 190, (.08, .06, .14), .5, 0)
    cr = LY.begin('mid')
    hills(cr, 700, 30, H('#6AA95E'), 102); fog(cr, 680, 100, (1, .97, .88), .3)
    for x in (110, 330, 560, 1480, 1700, 1860): shadow(cr, x, 710, 56, 8, .25); (pine if x % 3 else roundtree)(cr, x, 708, 120+(x % 50), H('#2F7A4A'))
    # small stream
    poly(cr, [(0, 735), (1920, 735), (1920, 800), (0, 800)], H('#58BFE0'), 0)
    g = cairo.LinearGradient(0, 735, 0, 800); g.add_color_stop_rgba(0, .78, .95, 1, .8); g.add_color_stop_rgba(1, .12, .5, .75, .35); cr.rectangle(0, 735, W, 65); cr.set_source(g); cr.fill()
    rnd = random.Random(8)
    for i in range(26):
        x = rnd.uniform(0, W); y = rnd.uniform(742, 792); wd = rnd.uniform(40, 110)
        stroke_curve(cr, [(x, y), (x+wd*.3, y-4), (x+wd*.6, y+3), (x+wd, y)], 3, (1, 1, 1))
    cr = LY.begin('ground')
    bank = [(0, 800), (420, 792), (900, 798), (1500, 790), (1920, 800), (1920, 1080), (0, 1080)]
    shape(cr, bank, H('#D9C896'), 5, smooth=True)
    cr.save(); cr.new_path(); cr.move_to(*bank[0])
    for p_ in bank[1:]: cr.line_to(*p_)
    cr.close_path(); cr.clip(); wood(cr, 0, 790, W, 290, H('#B7A47A'), 6, 60, .2)
    for i in range(40): ell(cr, rnd.uniform(0, W), rnd.uniform(830, 1070), rnd.uniform(14, 50), rnd.uniform(3, 9)); cr.set_source_rgba(.5, .38, .2, .22); cr.fill()
    for i in range(60): ell(cr, rnd.uniform(0, W), rnd.uniform(820, 1075), rnd.uniform(4, 11), rnd.uniform(3, 7)); cr.set_source_rgb(*H(rnd.choice(['#9A9088', '#B8AEA0', '#8A8078']))); cr.fill_preserve(); cr.set_source_rgba(.15, .1, .08, .6); cr.set_line_width(1.5); cr.stroke()
    cr.restore()
    stroke_curve(cr, [(0, 802), (420, 794), (900, 800), (1500, 792), (1920, 802)], 7, (1, 1, 1))
    cr = LY.begin('props')
    reeds(cr, 120, 810, 12, 2, 120); reeds(cr, 1820, 812, 12, 4, 130); reeds(cr, 960, 800, 8, 5, 90)
    boulder(cr, 1650, 860, .9, 7); boulder(cr, 80, 900, 1.2, 8)
    cr = LY.begin('fg')
    fl, fc = layer(); rr2 = random.Random(15)
    for _ in range(18):
        x = rr2.choice([rr2.uniform(-60, 230), rr2.uniform(1700, 1980)]); y = rr2.uniform(1040, 1130); leaf(fc, x, y, rr2.uniform(140, 210), -math.pi/2+rr2.uniform(-.5, .5), H('#2E7A38'), False)
    paste(cr, fl, 3.5)
    bl, bc = layer(); bokeh(bc, 12, 18, (0, 0, W, 900), (18, 44), [(1, .97, .7), (.8, 1, .9)], .22); paste(cr, bl, 5)
    sparkle_dust(cr, 60, 59, 0, 900, .5, (1.5, 3.5), (1, .97, .8))
    return LY.finish('foothill', vig=.42, grain=.018, shadow_tint=(.04, .05, .11), hi_tint=(1.03, 1.0, .95), bloom=.2, thr=.82, sat=1.34, exposure=.9)


# ============================================================ HAC PHONG FRONT (tien tuyen nui Hac Phong, ep06)
def stone_house(cr, cx, gy, w, h, seed=1):
    shadow(cr, cx, gy+4, w*.6, 12, .4)
    rrect(cr, cx-w/2, gy-h, w, h, 6); fs(cr, H('#6B6478'), 5)
    for i in range(4): stroke_curve(cr, [(cx-w/2+8, gy-h+14+i*h/4.4), (cx+w/2-8, gy-h+14+i*h/4.4)], 2.5, (.3, .27, .38))
    poly(cr, [(cx-w/2-16, gy-h+6), (cx, gy-h-h*.42), (cx+w/2+16, gy-h+6)], H('#3A3548'), 5)
    rrect(cr, cx-w*.14, gy-h*.5, w*.28, h*.5, 6); fs(cr, H('#241E30'), 4)
    ell(cr, cx+w*.28, gy-h*.62, 9, 12); cr.set_source_rgba(1, .7, .25, .95); cr.fill()

def watchtower(cr, cx, gy, s=1.0):
    cr.save(); cr.translate(cx, gy); cr.scale(s, s); shadow(cr, 0, 4, 90, 12, .4)
    for sx_ in (-46, 46): poly(cr, [(sx_-10, 0), (sx_*.7-10, -260), (sx_*.7+10, -260), (sx_+10, 0)], H('#5A3A28'), 4)
    for yy in (-60, -130, -200): stroke_curve(cr, [(-44, yy), (44, yy-24)], 6, H('#6A4630')); stroke_curve(cr, [(44, yy), (-44, yy-24)], 6, H('#6A4630'))
    rrect(cr, -72, -330, 144, 80, 6); fs(cr, H('#6A4630'), 5)
    for k in (-1, 0, 1): rrect(cr, k*40-9, -325, 18, 70, 3); cr.set_source_rgb(*H('#3A2418')); cr.fill()
    poly(cr, [(-92, -328), (0, -410), (92, -328)], H('#2E2A3C'), 5)
    ell(cr, 0, -292, 20, 20); cr.set_source_rgba(1, .6, .2, .85); cr.fill()
    cr.restore()

def crow_gate(cr, cx, gy, s=1.0):
    cr.save(); cr.translate(cx, gy); cr.scale(s, s); shadow(cr, 0, 6, 260, 18, .45)
    for sx_ in (-180, 180):
        rrect(cr, sx_-52, -430, 104, 430, 8); fs(cr, H('#4A4458'), 6)
        for i in range(6): stroke_curve(cr, [(sx_-44, -40-i*66), (sx_+44, -40-i*66)], 3, (.22, .2, .3))
    rrect(cr, -240, -470, 480, 90, 10); fs(cr, H('#3A3548'), 6)
    rrect(cr, -128, -380, 256, 380, 6); fs(cr, H('#1E1A28'), 5)
    for k in range(5): stroke_curve(cr, [(-110+k*55, -370), (-110+k*55, -8)], 5, (.35, .3, .45))
    # crow head carving
    ell(cr, 0, -428, 52, 44); fs(cr, H('#15121E'), 5)
    poly(cr, [(32, -436), (96, -422), (36, -410)], H('#E0A82E'), 4)
    ell(cr, 14, -438, 9, 9); cr.set_source_rgb(1, .95, .4); cr.fill()
    for sx_ in (-180, 180): ell(cr, sx_, -452, 15, 22); cr.set_source_rgba(1, .45, .15, .95); cr.fill()
    cr.restore()

def heifeng():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 760, [(0, '#2A2748'), (.45, '#5C4A78'), (.85, '#B58A8A'), (1, '#E0A88A')])
    rnd = random.Random(31)
    ell(cr, 1480, 210, 120, 120); cr.set_source_rgba(1, .85, .6, .4); cr.fill(); ell(cr, 1480, 210, 62, 62); cr.set_source_rgb(1, .92, .78); cr.fill()
    for x, y, sc in ((300, 170, 1.4), (900, 110, 1.1), (1700, 330, 1.2)): cloud2(cr, x, y, sc, (.6, .5, .7), (.35, .3, .5))
    l1, c1 = layer(); peak_range(c1, 620, 360, (.34, .3, .46), 111); fog(c1, 450, 220, (.55, .45, .6), .5); peak_range(c1, 690, 290, (.22, .19, .32), 112); paste(cr, l1, 2.2)
    for i in range(4): ell(cr, 300+i*480, 560+(i % 2)*40, 360, 60); cr.set_source_rgba(.08, .06, .14, .4); cr.fill()
    cr = LY.begin('mid')
    pts = [(0, 740), (160, 560), (300, 640), (520, 470), (700, 600), (900, 520), (1160, 620), (1380, 500), (1620, 610), (1920, 520), (1920, 760), (0, 760)]
    shape(cr, pts, H('#2F2A40'), 5, smooth=False)
    stone_house(cr, 330, 760, 150, 100); stone_house(cr, 1010, 750, 170, 112); stone_house(cr, 1580, 760, 140, 96)
    watchtower(cr, 190, 770, .85); watchtower(cr, 1780, 770, .75)
    crow_gate(cr, 1000, 780, .72)
    for tx in (700, 1300):
        rrect(cr, tx-6, 700, 12, 84, 3); fs(cr, H('#4A3020'), 3); rgrad(cr, tx, 690, 160, (1, .55, .2), .6, 0)
        for k in range(3): ell(cr, tx, 688-k*8, 14-k*3, 22-k*5); cr.set_source_rgb(*[(1, .45, .1), (1, .75, .2), (1, .97, .7)][k]); cr.fill()
    cr = LY.begin('ground')
    bank = [(0, 790), (1920, 790), (1920, 1080), (0, 1080)]
    poly(cr, bank, H('#6A5C72'), 0)
    wood(cr, 0, 790, W, 290, H('#5A4D64'), 6, 60, .2)
    for i in range(40): ell(cr, rnd.uniform(0, W), rnd.uniform(830, 1070), rnd.uniform(14, 60), rnd.uniform(3, 9)); cr.set_source_rgba(.1, .06, .16, .3); cr.fill()
    for i in range(80): ell(cr, rnd.uniform(0, W), rnd.uniform(810, 1075), rnd.uniform(4, 12), rnd.uniform(3, 7)); cr.set_source_rgb(*H(rnd.choice(['#8A7F96', '#A095AA', '#7A7086']))); cr.fill_preserve(); cr.set_source_rgba(.1, .06, .14, .6); cr.set_line_width(1.5); cr.stroke()
    cr = LY.begin('props')
    boulder(cr, 90, 930, 1.3, 21); boulder(cr, 1830, 920, 1.4, 22)
    for x in (560, 1450):
        rrect(cr, x-5, 830, 10, 70, 3); fs(cr, H('#3A2A22'), 3); poly(cr, [(x+5, 836), (x+70, 850), (x+5, 868)], H('#B02A2A'), 3)
    cr = LY.begin('fg')
    bl, bc = layer(); bokeh(bc, 10, 19, (0, 0, W, 900), (16, 38), [(1, .6, .3), (.8, .5, .9)], .18); paste(cr, bl, 5)
    sparkle_dust(cr, 50, 63, 0, 900, .45, (1.2, 2.8), (1, .8, .6))
    return LY.finish('heifeng', vig=.55, grain=.02, shadow_tint=(.07, .04, .13), hi_tint=(1.02, .97, .96), bloom=.22, thr=.8, sat=1.2, exposure=.92)


# ============================================================ BONE DEMON CAVE (hang Bach Cot Tinh, ep06)
def bone_cave():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, '#0B1420'), (.5, '#14263A'), (1, '#1E3A4C')])
    rnd = random.Random(41)
    for i in range(16):
        x = i*130+rnd.uniform(-30, 30); h = rnd.uniform(100, 280); poly(cr, [(x-48, -10), (x+48, -10), (x+rnd.uniform(-12, 12), h)], H('#22394C'), 3)
    cr = LY.begin('mid')
    poly(cr, [(0, 640), (200, 480), (420, 580), (640, 450), (900, 590), (1150, 470), (1400, 580), (1640, 450), (1920, 560), (1920, 820), (0, 820)], H('#1E3345'), 4)
    # wall maps & hanging mirrors
    for x, y, w_, h_ in ((250, 230, 260, 180), (1450, 200, 300, 200)):
        rrect(cr, x, y, w_, h_, 6); fs(cr, H('#CDBB94'), 4)
        for k in range(5): stroke_curve(cr, [(x+16, y+24+k*30), (x+w_-16, y+16+k*30+(k % 2)*8)], 3, (.4, .3, .2))
        ell(cr, x+w_*.35, y+h_*.5, 9, 9); cr.set_source_rgb(*H('#B02A2A')); cr.fill(); ell(cr, x+w_*.7, y+h_*.38, 9, 9); cr.set_source_rgb(*H('#B02A2A')); cr.fill()
    for mx, my, mr in ((690, 330, 72), (1250, 380, 54)):
        rgrad(cr, mx, my, mr*3, (.5, 1, .9), .4, 0)
        ell(cr, mx, my, mr, mr*1.2); fs(cr, H('#9FE8D8'), 8); ell(cr, mx, my, mr*.82, mr*1.0); cr.set_source_rgb(*H('#0E1C28')); cr.fill()
        ell(cr, mx-mr*.25, my-mr*.3, mr*.2, mr*.3, -.5); cr.set_source_rgba(.7, 1, .95, .55); cr.fill()
    for tx in (130, 1780):
        rrect(cr, tx-8, 470, 16, 140, 3); fs(cr, H('#3A4A52'), 3)
        rgrad(cr, tx, 450, 330, (.4, 1, .8), .6, 0)
        for k in range(3): ell(cr, tx, 450-k*10, 22-k*5, 34-k*8); cr.set_source_rgb(*[(.2, .9, .7), (.6, 1, .85), (.95, 1, .95)][k]); cr.fill()
    cr = LY.begin('ground')
    poly(cr, [(0, 800), (1920, 800), (1920, 1080), (0, 1080)], H('#25405A'), 0)
    for i in range(40): ell(cr, rnd.uniform(0, W), rnd.uniform(830, 1070), rnd.uniform(30, 110), rnd.uniform(6, 16)); cr.set_source_rgba(.04, .1, .16, .35); cr.fill()
    for i in range(60): ell(cr, rnd.uniform(0, W), rnd.uniform(820, 1075), rnd.uniform(6, 16), rnd.uniform(3, 8)); cr.set_source_rgb(*H('#46637A')); cr.fill()
    cr = LY.begin('props')
    # stone table with teacup + scattered bones
    shadow(cr, 960, 905, 190, 16, .45); rrect(cr, 780, 820, 360, 28, 8); fs(cr, H('#6C8296'), 5)
    for sx_ in (810, 1080): rrect(cr, sx_, 846, 50, 60, 5); fs(cr, H('#586E82'), 5)
    ell(cr, 960, 810, 20, 8); fs(cr, H('#EDE6D6'), 3); rrect(cr, 952, 790, 16, 18, 3); fs(cr, H('#EDE6D6'), 3)
    for bx, by in ((380, 930), (1560, 950), (240, 980)):
        stroke_curve(cr, [(bx-40, by), (bx+40, by-10)], 10, INK); stroke_curve(cr, [(bx-40, by), (bx+40, by-10)], 5, H('#EFE6CC'))
        ell(cr, bx-44, by, 9, 9); cr.set_source_rgb(*H('#EFE6CC')); cr.fill(); ell(cr, bx+44, by-10, 9, 9); cr.set_source_rgb(*H('#EFE6CC')); cr.fill()
    for sx_, sy_ in ((1650, 900), (200, 920)):
        ell(cr, sx_, sy_, 34, 30); fs(cr, H('#EFE6CC'), 4); ell(cr, sx_-12, sy_-2, 8, 9); cr.set_source_rgb(*H('#16222E')); cr.fill(); ell(cr, sx_+12, sy_-2, 8, 9); cr.set_source_rgb(*H('#16222E')); cr.fill()
    cr = LY.begin('fg')
    fl, fc = layer()
    for x in (-40, 1700, 1850): poly(fc, [(x, 1080), (x+60, 950), (x+130, 1080)], H('#0A1420'), 0)
    paste(cr, fl, 3)
    sparkle_dust(cr, 50, 9, 0, 900, .5, (1.2, 2.8), (.6, 1, .85))
    return LY.finish('bone_cave', vig=.62, grain=.02, shadow_tint=(.03, .06, .1), hi_tint=(.96, 1.0, 1.0), bloom=.28, thr=.78, sat=1.15, exposure=.95)


# ============================================================ FOREST (ep07): morning forest and deep haunted forest
def _tree_big(cr, x, gy, h, w, col, bark, seed, canopy):
    r = random.Random(seed)
    shadow(cr, x, gy+4, w*1.1, 12, .35)
    poly(cr, [(x-w/2, gy), (x-w*.32, gy-h*.5), (x-w*.26, gy-h), (x+w*.26, gy-h), (x+w*.32, gy-h*.5), (x+w/2, gy)], bark, 5)
    for k in range(3): stroke_curve(cr, [(x-w*.2+k*w*.2, gy-8), (x-w*.15+k*w*.16, gy-h*.5), (x-w*.1+k*w*.1, gy-h*.9)], 3, (.2, .13, .08))
    for dx, dy, rr in ((0, 0, 1.0), (-.55, .18, .8), (.55, .2, .8), (-.2, -.2, .75), (.3, -.25, .7)):
        ell(cr, x+dx*w*2.1, gy-h+dy*w*1.2, rr*w*1.15, rr*w*.95); fs(cr, canopy, 5)

def forest(deep=False):
    LY = Layers(); cr = LY.begin('far')
    if not deep: vgrad(cr, 0, 0, W, 800, [(0, '#8CC8A0'), (.5, '#CBE8B8'), (1, '#F4F0C8')])
    else: vgrad(cr, 0, 0, W, 800, [(0, '#1B2A33'), (.5, '#2C4A4A'), (1, '#4E6A5E')])
    for i in range(7):
        x0 = 250+i*230; apoly(cr, [(x0, -40), (x0+90, -40), (x0+430, 820), (x0+170, 820)], (1, .98, .8, .09 if not deep else .06))
    cols = ('#4E9A62', '#2F7A4A') if not deep else ('#2A4A44', '#1C3634')
    rnd = random.Random(51)
    for layer_i, (n, h0, hh, c, a) in enumerate(((9, 560, 220, cols[0], 0), (8, 600, 260, cols[1], 0))):
        for i in range(n):
            x = (i+.5)*W/n+rnd.uniform(-60, 60); hh_ = h0+rnd.uniform(0, hh)
            ell(cr, x, 560-hh_*.3, 150+rnd.uniform(0, 60), 190+rnd.uniform(0, 70)); cr.set_source_rgb(*H(c)); cr.fill()
    fog(cr, 560, 200, (.95, 1, .9) if not deep else (.5, .65, .6), .5 if not deep else .55)
    cr = LY.begin('mid')
    bark = H('#7A5A3A') if not deep else H('#3A3030'); can = H('#4CA860') if not deep else H('#294A44')
    for i, x in enumerate((70, 330, 620, 1000, 1320, 1620, 1860)):
        _tree_big(cr, x, 800+(i % 3)*8, 520+(i*37) % 180, 110+(i*13) % 40, can, bark, bark, i if False else can) if False else _tree_big(cr, x, 800+(i % 3)*8, 520+(i*37) % 180, 110+(i*13) % 40, can, bark, i, can)
    for bx in (200, 480, 760, 1160, 1440, 1740):
        for dx, dy, rr in ((0, 0, 1), (-60, 14, .8), (62, 12, .85), (0, -26, .8)):
            ell(cr, bx+dx, 810+dy, 70*rr, 50*rr); fs(cr, H('#3E9A52') if not deep else H('#254A40'), 4)
    fog(cr, 800, 140, (.95, 1, .9) if not deep else (.5, .65, .6), .35 if not deep else .45)
    cr = LY.begin('ground')
    g = cairo.LinearGradient(0, 800, 0, 1080); (g.add_color_stop_rgb(0, *H('#7CBA5E')), g.add_color_stop_rgb(1, *H('#5A9A4C'))) if not deep else (g.add_color_stop_rgb(0, *H('#34503E')), g.add_color_stop_rgb(1, *H('#24382F')))
    cr.rectangle(0, 800, W, 280); cr.set_source(g); cr.fill()
    path = [(900, 800), (1080, 800), (1300, 880), (1700, 990), (1920, 1050), (1920, 1080), (0, 1080), (0, 1040), (500, 960), (800, 870)]
    shape(cr, path, H('#D8BE86') if not deep else H('#5A4E44'), 5, smooth=True)
    cr.save(); cr.new_path(); cr.move_to(*path[0])
    for p_ in path[1:]: cr.line_to(*p_)
    cr.close_path(); cr.clip(); wood(cr, 0, 800, W, 280, H('#B79C68') if not deep else H('#4A3E36'), 4, 60, .18)
    for i in range(50): ell(cr, rnd.uniform(0, W), rnd.uniform(850, 1070), rnd.uniform(14, 50), rnd.uniform(3, 9)); cr.set_source_rgba(.3, .2, .1, .2); cr.fill()
    cr.restore()
    for _ in range(120):
        x = rnd.uniform(0, W); y = rnd.uniform(830, 1070)
        for k in (-1, 0, 1): cr.new_path(); cr.move_to(x, y); cr.line_to(x+k*8, y-24-rnd.random()*14); cr.set_source_rgb(*(H('#3E8A3A') if not deep else H('#2A4A3A'))); cr.set_line_width(5); cr.stroke()
    cr = LY.begin('props')
    for fx in (380, 1500, 1720, 150):
        for k in range(7): a_ = -2.4+k*.4; stroke_curve(cr, [(fx, 975), (fx+math.cos(a_)*60, 975+math.sin(a_)*50), (fx+math.cos(a_)*110, 975+math.sin(a_)*70+30), (fx+math.cos(a_)*150, 975+math.sin(a_)*40+60)], 7, H('#2F7A3A') if not deep else H('#1F4A3A'))
    if not deep:
        for mx, my in ((620, 940), (1340, 1000), (1650, 930)):
            rrect(cr, mx-5, my, 10, 26, 3); fs(cr, H('#F3EAD0'), 3); ell(cr, mx, my, 22, 15); fs(cr, H('#D6453A'), 4); ell(cr, mx-6, my-4, 4, 3); cr.set_source_rgb(1, 1, 1); cr.fill()
    if deep:
        for ex, ey in ((470, 520), (1180, 470), (1440, 560), (770, 430)):
            rgrad(cr, ex, ey, 60, (1, .9, .3), .35, 0)
            for sx_ in (-1, 1): ell(cr, ex+sx_*16, ey, 8, 5); cr.set_source_rgb(1, .92, .35); cr.fill()
        for wx_, wy_ in ((330, 740), (1580, 700), (940, 760)):
            rgrad(cr, wx_, wy_, 90, (.5, 1, .8), .5, 0); ell(cr, wx_, wy_, 9, 14); cr.set_source_rgb(.8, 1, .9); cr.fill()
        for bx, by in ((260, 960), (1550, 990), (880, 1040)):
            stroke_curve(cr, [(bx-38, by), (bx+38, by-8)], 9, INK); stroke_curve(cr, [(bx-38, by), (bx+38, by-8)], 5, H('#EFE6CC'))
        ell(cr, 1760, 940, 30, 27); fs(cr, H('#EFE6CC'), 4); ell(cr, 1750, 938, 7, 8); cr.set_source_rgb(.1, .12, .15); cr.fill(); ell(cr, 1772, 938, 7, 8); cr.set_source_rgb(.1, .12, .15); cr.fill()
    else:
        boulder(cr, 140, 930, 1.1, 31); boulder(cr, 1800, 960, .9, 32)
    cr = LY.begin('fg')
    fl, fc = layer(); rr2 = random.Random(17)
    for _ in range(20):
        x = rr2.choice([rr2.uniform(-60, 260), rr2.uniform(1700, 1980)]); y = rr2.uniform(1040, 1130); leaf(fc, x, y, rr2.uniform(140, 220), -math.pi/2+rr2.uniform(-.5, .5), H('#2E7A38') if not deep else H('#1E4A3A'), False)
    paste(cr, fl, 3.5)
    bl, bc = layer(); bokeh(bc, 12, 23, (0, 0, W, 900), (18, 44), [(1, .97, .7), (.8, 1, .8)] if not deep else [(.6, 1, .85), (.7, .9, 1)], .2); paste(cr, bl, 5)
    sparkle_dust(cr, 60, 67, 0, 900, .5, (1.5, 3.5), (1, .97, .8) if not deep else (.7, 1, .9))
    nm = 'forest_deep' if deep else 'forest'
    return LY.finish(nm, vig=.42 if not deep else .62, grain=.018, shadow_tint=(.04, .05, .11), hi_tint=(1.03, 1.0, .95), bloom=.2, thr=.82, sat=1.3 if not deep else 1.1, exposure=.9 if not deep else .95)

def forest_deep(): return forest(True)


# ============================================================ ANCIENT TECH CAVE (ep08 ending)
def ancient_cave():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, '#070B14'), (.5, '#101A28'), (1, '#1A2A3A')])
    rnd = random.Random(61)
    for i in range(16):
        x = i*130+rnd.uniform(-30, 30); h = rnd.uniform(90, 260); poly(cr, [(x-46, -10), (x+46, -10), (x+rnd.uniform(-12, 12), h)], H('#1A2838'), 3)
    cr = LY.begin('mid')
    poly(cr, [(0, 660), (220, 520), (460, 600), (700, 500), (980, 610), (1240, 510), (1500, 600), (1720, 500), (1920, 580), (1920, 820), (0, 820)], H('#16222F'), 4)
    # rusty pipes + glowing runes on the back wall
    for y in (300, 380):
        rrect(cr, 0, y, W, 34, 10); fs(cr, H('#5A3A2A'), 4)
        for x in range(60, 1920, 220): rrect(cr, x, y-6, 24, 46, 4); fs(cr, H('#3A2A22'), 3)
    for x, y, w_ in ((250, 120, 190), (700, 110, 150), (1250, 130, 170), (1650, 110, 150)):
        rgrad(cr, x+w_/2, y+60, w_*1.6, (.3, .8, 1), .35, 0)
        for k in range(3): stroke_curve(cr, [(x, y+k*34), (x+w_*.3, y+k*34+12), (x+w_*.7, y+k*34-12), (x+w_, y+k*34)], 6, (.45, .9, 1)); ell(cr, x+w_*(.2+.3*k), y+k*34, 8, 8); cr.set_source_rgb(.6, 1, 1); cr.fill()
    cr = LY.begin('ground')
    poly(cr, [(0, 800), (1920, 800), (1920, 1080), (0, 1080)], H('#1E2E3E'), 0)
    for i in range(40): ell(cr, rnd.uniform(0, W), rnd.uniform(830, 1070), rnd.uniform(30, 110), rnd.uniform(6, 16)); cr.set_source_rgba(.02, .06, .1, .4); cr.fill()
    for i in range(10): ell(cr, rnd.uniform(0, W), rnd.uniform(850, 1060), rnd.uniform(40, 100), rnd.uniform(8, 16)); cr.set_source_rgba(.3, .8, 1, .18); cr.fill()
    cr = LY.begin('props')
    # junk piles: gears and plates
    for gx, gy, gr in ((220, 900, 60), (360, 940, 38), (1560, 930, 52), (1700, 900, 70)):
        ell(cr, gx, gy, gr, gr*.35); cr.set_source_rgba(0, 0, 0, .3); cr.fill()
        for k in range(8):
            a = k*math.pi/4; rrect(cr, gx+math.cos(a)*gr-8, gy-gr*.35+math.sin(a)*gr*.35-10, 16, 20, 3); fs(cr, H('#6A4A32'), 3)
        ell(cr, gx, gy-gr*.35, gr*.8, gr*.5); fs(cr, H('#7A5A3E'), 4); ell(cr, gx, gy-gr*.35, gr*.3, gr*.2); cr.set_source_rgb(*H('#16222F')); cr.fill()
    # the ancient mechanical arm lying across the floor, one eye lit
    cr.save(); cr.translate(960, 900)
    ell(cr, 0, 30, 420, 26); cr.set_source_rgba(0, 0, 0, .4); cr.fill()
    rrect(cr, -380, -70, 520, 90, 30); fs(cr, H('#6F7C8A'), 6)
    for k in range(5): stroke_curve(cr, [(-340+k*100, -64), (-340+k*100, 14)], 4, (.3, .35, .4))
    ell(cr, 150, -26, 70, 62); fs(cr, H('#5A6674'), 6)
    for k in range(4):
        a = -.9+k*.55; stroke_curve(cr, [(190, -26), (240+math.cos(a)*30, -26+math.sin(a)*60), (290+math.cos(a)*40, -26+math.sin(a)*90), (330, -26+math.sin(a)*100)], 16, INK); stroke_curve(cr, [(190, -26), (240+math.cos(a)*30, -26+math.sin(a)*60), (290+math.cos(a)*40, -26+math.sin(a)*90), (330, -26+math.sin(a)*100)], 9, H('#8A98A8'))
    rrect(cr, -230, -150, 150, 90, 14); fs(cr, H('#7A8896'), 6)
    rgrad(cr, -155, -105, 160, (.4, 1, .9), .9, 0); ell(cr, -155, -105, 30, 30); fs(cr, H('#7FFFE8'), 4)
    ell(cr, -155, -105, 12, 12); cr.set_source_rgb(1, 1, 1); cr.fill()
    for k in range(3): stroke_curve(cr, [(-360+k*8, -40), (-420+k*8, -10+k*20)], 5, (.1, .1, .12))
    cr.restore()
    cr = LY.begin('fg')
    fl, fc = layer()
    for x in (-40, 1700, 1850): poly(fc, [(x, 1080), (x+60, 950), (x+130, 1080)], H('#060A12'), 0)
    paste(cr, fl, 3)
    sparkle_dust(cr, 50, 71, 0, 900, .5, (1.2, 2.8), (.5, .9, 1))
    return LY.finish('ancient_cave', vig=.65, grain=.02, shadow_tint=(.02, .05, .1), hi_tint=(.96, 1.0, 1.02), bloom=.3, thr=.78, sat=1.15, exposure=.95)

# ============================================================ EP09: market / shop / alley
def lantern(cr, x, y, s=1.0, col='#E5483A'):
    stroke_curve(cr, [(x, y-70*s), (x, y-34*s)], 3, INK)
    rgrad(cr, x, y, 110*s, (1, .75, .35), .45, 0)
    ell(cr, x, y, 26*s, 32*s); fs(cr, H(col), 4)
    for k in (-1, 0, 1): stroke_curve(cr, [(x+k*10*s, y-30*s), (x+k*14*s, y+30*s)], 2, H('#8A1A14'))
    rrect(cr, x-12*s, y-36*s, 24*s, 8*s, 3); fs(cr, H('#E8B84A'), 3); rrect(cr, x-12*s, y+28*s, 24*s, 8*s, 3); fs(cr, H('#E8B84A'), 3)

def stall(cr, cx, gy, w, col1, col2, goods, seed=1):
    shadow(cr, cx, gy+6, w*.6, 12, .3)
    rrect(cr, cx-w/2, gy-110, w, 110, 6); fs(cr, H('#8A5A2E'), 5); wood(cr, cx-w/2, gy-110, w, 110, H('#8A5A2E'), 4, 20, .2)
    for k in (-1, 1): rrect(cr, cx+k*(w/2-8)-6, gy-330, 12, 330-0, 3); fs(cr, H('#6A4426'), 3)
    n = 8; sw_ = (w+40)/n
    for i in range(n):
        x0 = cx-(w+40)/2+i*sw_
        poly(cr, [(x0, gy-330), (x0+sw_, gy-330), (x0+sw_+4, gy-250), (x0+sw_/2, gy-236), (x0-4, gy-250)], H(col1 if i % 2 == 0 else col2), 4)
    rnd = random.Random(seed)
    for i in range(int(w//46)):
        gx = cx-w/2+28+i*46
        if goods == 'orbs': ell(cr, gx, gy-124, 16, 16); fs(cr, H(rnd.choice(['#7FE8D0', '#FFD060', '#C08AF0', '#FF8AA0'])), 3); ell(cr, gx-5, gy-130, 5, 4); cr.set_source_rgba(1, 1, 1, .6); cr.fill()
        elif goods == 'gear': rrect(cr, gx-14, gy-146, 28, 36, 5); fs(cr, H(rnd.choice(['#8A98AA', '#B7C0CC', '#E2833A'])), 3); ell(cr, gx, gy-130, 5, 5); cr.set_source_rgb(.4, .85, 1); cr.fill()
        else: rrect(cr, gx-10, gy-150, 20, 40, 7); fs(cr, H(rnd.choice(['#9A5A3A', '#5A9A6A', '#C9A25A'])), 3)

def market():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 830, [(0, '#5AAAE8'), (.5, '#BEE3F2'), (.9, '#FFEAC4'), (1, '#FFE3B0')])
    sx, sy = 400, 200
    rgrad(cr, sx, sy, 600, (1, .96, .78), .75, 0); ell(cr, sx, sy, 62, 62); cr.set_source_rgb(1, .99, .9); cr.fill()
    for x, y, sc in ((700, 120, 1.2), (1250, 200, 1.0), (1650, 110, .9), (150, 290, .8)): cloud2(cr, x, y, sc, (1, 1, 1), (.8, .91, .98))
    l1, c1 = layer()
    peak_range(c1, 640, 320, (.58, .72, .86), 91); fog(c1, 460, 160, (1, .97, .88), .6); peak_range(c1, 700, 260, (.46, .64, .7), 92); paste(cr, l1, 2.2)
    cr = LY.begin('mid')
    hills(cr, 735, 30, H('#6BAE5A'), 93); fog(cr, 700, 100, (1, .97, .88), .3)
    for i, (hx, hs) in enumerate(((120, .5), (560, .55), (1050, .5), (1560, .55), (1860, .5))): hut(cr, hx, 790, hs, 30+i, ['#E9D6A6', '#F0E0B8'][i % 2], ['#B9893C', '#A87A32'][i % 2], door=True)
    for x in range(40, 1900, 120): lantern(cr, x, 560+(x % 3)*10, .55, '#E5483A' if (x//120) % 2 else '#F0A030')
    stroke_curve(cr, [(0, 520), (480, 560), (960, 530), (1440, 560), (1920, 520)], 3, INK)
    cr = LY.begin('ground')
    yard = [(0, 850), (400, 830), (960, 820), (1500, 832), (1920, 852), (1920, 1080), (0, 1080)]
    shape(cr, yard, H('#D8B880'), 5, smooth=True)
    rnd = random.Random(9)
    cr.save(); cr.new_path(); cr.move_to(*yard[0])
    for p in yard[1:]: cr.line_to(*p)
    cr.close_path(); cr.clip()
    for i in range(70): ell(cr, rnd.uniform(0, W), rnd.uniform(840, 1075), rnd.uniform(10, 60), rnd.uniform(3, 9)); cr.set_source_rgba(.45, .3, .15, .22); cr.fill()
    for i in range(50): ell(cr, rnd.uniform(0, W), rnd.uniform(850, 1075), rnd.uniform(5, 12), rnd.uniform(3, 6)); cr.set_source_rgb(*H('#B8986A')); cr.fill()
    cr.restore()
    cr = LY.begin('props')
    stall(cr, 300, 800, 300, '#E5483A', '#FFF0C8', 'orbs', 1); stall(cr, 960, 790, 340, '#3C8AD8', '#FFF0C8', 'gear', 2); stall(cr, 1620, 800, 300, '#F0A030', '#FFF0C8', 'jars', 3)
    for fx in (60, 1860):
        rrect(cr, fx-6, 360, 12, 480, 3); fs(cr, H('#6A4426'), 3); poly(cr, [(fx+6, 380), (fx+110, 400), (fx+6, 440)] if fx < 900 else [(fx-6, 380), (fx-110, 400), (fx-6, 440)], H('#E5483A'), 3)
    cr = LY.begin('fg')
    fl, fc = layer()
    for x in (-40, 1760): poly(fc, [(x, 1080), (x+50, 980), (x+120, 1080)], H('#3E8A3A'), 0)
    paste(cr, fl, 3)
    sparkle_dust(cr, 30, 33, 0, 900, .3, (1.2, 2.4), (1, .95, .7))
    return LY.finish('market', vig=.4, grain=.02, shadow_tint=(.05, .04, .1), hi_tint=(1.04, 1.0, .94), bloom=.3, thr=.8, sat=1.15, exposure=1.0)

def shop():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, '#8A5A36'), (1, '#6A4226')])
    wood(cr, 0, 0, W, 800, H('#8A5A36'), 7, 90, .22)
    for x in range(0, W, 240): stroke_curve(cr, [(x, 0), (x, 800)], 5, H('#5A361E'))
    stroke_curve(cr, [(0, 160), (W, 160)], 10, H('#5A361E'))
    # window with light
    rrect(cr, 1330, 150, 380, 330, 12); fs(cr, H('#8FD0F0'), 8)
    cr.save(); rrect(cr, 1334, 154, 372, 322, 10); cr.clip(); vgrad(cr, 1330, 150, 380, 330, [(0, '#6AB4EC'), (1, '#E4F4FA')])
    poly(cr, [(1330, 440), (1420, 330), (1500, 400), (1600, 300), (1720, 430), (1720, 480), (1330, 480)], H('#7FA8B8'), 3)
    poly(cr, [(1330, 470), (1450, 410), (1580, 450), (1720, 400), (1720, 480), (1330, 480)], H('#6BAE5A'), 3); ell(cr, 1420, 230, 40, 14); cr.set_source_rgb(1, 1, 1); cr.fill(); cr.restore()
    rrect(cr, 1330, 150, 380, 330, 12); cr.set_source_rgb(*H('#5A361E')); cr.set_line_width(10); cr.stroke()
    stroke_curve(cr, [(1520, 150), (1520, 480)], 8, H('#5A361E')); stroke_curve(cr, [(1330, 315), (1710, 315)], 8, H('#5A361E'))
    rgrad(cr, 1520, 320, 700, (1, .95, .75), .5, 0)
    cr = LY.begin('mid')
    for sx_ in (150, 560):
        for k in range(3):
            y = 280+k*150; rrect(cr, sx_-170, y, 340, 14, 4); fs(cr, H('#5A361E'), 4)
            for i in range(5):
                gx = sx_-140+i*68; c = ['#7FE8D0', '#FFD060', '#C08AF0', '#FF8AA0', '#8AB8F0'][(i+k) % 5]
                if (i+k) % 3 == 0: rrect(cr, gx-18, y-52, 36, 52, 6); fs(cr, H('#B7C0CC'), 3); ell(cr, gx, y-28, 7, 7); cr.set_source_rgb(*H(c)); cr.fill()
                else: ell(cr, gx, y-18, 18, 18); fs(cr, H(c), 3)
    for lx in (900, 1150): lantern(cr, lx, 190, 1.0, '#E5483A')
    # sign banner (blank scroll)
    rrect(cr, 760, 60, 420, 70, 8); fs(cr, H('#F3E2B0'), 5)
    for k in range(5): stroke_curve(cr, [(800+k*70, 85), (840+k*70, 108)], 4, H('#8A1A14'))
    cr = LY.begin('ground')
    poly(cr, [(0, 800), (W, 800), (W, HH), (0, HH)], H('#A47A44'), 0); wood(cr, 0, 800, W, 280, H('#A47A44'), 6, 40, .25)
    rrect(cr, -10, 770, W+20, 40, 4); fs(cr, H('#5A361E'), 5)
    for y in (860, 930, 1010): stroke_curve(cr, [(0, y), (W, y)], 4, H('#7A5A2E'))
    cr = LY.begin('props')
    # counter
    shadow(cr, 960, 880, 640, 16, .35)
    rrect(cr, 330, 760, 1260, 120, 10); fs(cr, H('#6A4426'), 6); rrect(cr, 310, 730, 1300, 40, 12); fs(cr, H('#8A5A2E'), 6)
    for k in range(6): rrect(cr, 380+k*200, 780, 150, 80, 6); fs(cr, H('#5A361E'), 3)
    for x, c in ((520, '#7FE8D0'), (700, '#FFD060')): ell(cr, x, 705, 22, 22); fs(cr, H(c), 3)
    cr = LY.begin('fg')
    fl, fc = layer()
    poly(fc, [(-40, 1080), (20, 980), (90, 1080)], H('#4A2A14'), 0)
    paste(cr, fl, 3)
    return LY.finish('shop', vig=.5, grain=.02, shadow_tint=(.08, .04, .02), hi_tint=(1.05, 1.0, .92), bloom=.3, thr=.8, sat=1.1, exposure=.98)

def alley():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, '#3A2A6A'), (.35, '#B8527A'), (.62, '#F29A5A'), (1, '#FFC878')])
    ell(cr, 1400, 400, 90, 90); cr.set_source_rgb(1, .93, .75); cr.fill(); rgrad(cr, 1400, 400, 500, (1, .8, .5), .6, 0)
    rnd = random.Random(5)
    for i in range(30): ell(cr, rnd.uniform(0, W), rnd.uniform(20, 260), 2, 2); cr.set_source_rgba(1, 1, 1, rnd.uniform(.3, .8)); cr.fill()
    cr = LY.begin('mid')
    for bx, bw, bh in ((560, 300, 420), (880, 340, 520), (1250, 320, 380), (1540, 260, 480)):
        rrect(cr, bx, 800-bh, bw, bh, 6); fs(cr, H('#4A3258'), 4)
        poly(cr, [(bx-30, 800-bh+4), (bx+bw/2, 800-bh-90), (bx+bw+30, 800-bh+4)], H('#2E1E44'), 5)
        for wy in range(800-bh+60, 780, 110):
            for wx in range(bx+40, bx+bw-60, 100): rrect(cr, wx, wy, 44, 56, 5); fs(cr, H('#FFC060') if (wx+wy) % 3 else H('#34244A'), 3)
    cr = LY.begin('ground')
    poly(cr, [(0, 800), (W, 800), (W, HH), (0, HH)], H('#5A4468'), 0)
    for y in range(820, 1080, 50):
        for x in range((y//50 % 2)*60-60, W, 120): rrect(cr, x, y, 112, 44, 5); fs(cr, H('#6A5278') if (x+y) % 3 else H('#5A4468'), 3)
    cr = LY.begin('props')
    # side walls
    rrect(cr, -60, 80, 520, 760, 8); fs(cr, H('#3A2650'), 6); poly(cr, [(-80, 90), (200, -30), (480, 90)], H('#241638'), 6)
    rrect(cr, 1500, 120, 520, 720, 8); fs(cr, H('#3A2650'), 6); poly(cr, [(1480, 130), (1760, 0), (2040, 130)], H('#241638'), 6)
    for wy in (260, 520): 
        rrect(cr, 120, wy, 80, 100, 6); fs(cr, H('#FFC060'), 4); rrect(cr, 1700, wy, 80, 100, 6); fs(cr, H('#FFC060'), 4)
    lantern(cr, 520, 420, .8); lantern(cr, 1440, 420, .8, '#F0A030')
    for x, y in ((1380, 850), (1460, 840)): shadow(cr, x, y+6, 60, 10, .4); rrect(cr, x-34, y-70, 68, 70, 6); fs(cr, H('#7A5A32'), 4)
    cr = LY.begin('fg')
    return LY.finish('alley', vig=.55, grain=.02, shadow_tint=(.08, .03, .14), hi_tint=(1.05, .96, .92), bloom=.35, thr=.78, sat=1.15, exposure=.97)

# ============================================================ EP10: heaven gate / throne hall
def pillar(cr, x, top, bot, w, col='#D8483A'):
    rrect(cr, x-w/2, top, w, bot-top, 6); fs(cr, H(col), 5)
    for yy in (top+30, bot-50): rrect(cr, x-w*.7, yy, w*1.4, 26, 6); fs(cr, H('#E8B84A'), 4)
    stroke_curve(cr, [(x-w*.15, top+60), (x-w*.15, bot-70)], 4, H('#F08070'))

def nam_thien_mon():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, '#3A78D8'), (.4, '#8CC4F0'), (.75, '#E4F0FA'), (1, '#F4F8FF')])
    for x, y, sc in ((300, 150, 1.6), (900, 90, 1.3), (1500, 190, 1.7), (1750, 60, 1.0), (80, 60, 1.0)): cloud2(cr, x, y, sc, (1, 1, 1), (.85, .92, 1))
    rgrad(cr, 1500, 160, 700, (1, .97, .8), .5, 0)
    l1, c1 = layer()
    peak_range(c1, 700, 330, (.62, .76, .92), 41); fog(c1, 560, 200, (1, 1, 1), .7); peak_range(c1, 760, 240, (.5, .68, .88), 42); fog(c1, 700, 160, (1, 1, 1), .6); paste(cr, l1, 2.0)
    cr = LY.begin('mid')
    for px in (520, 1400): pillar(cr, px, 200, 830, 130)
    rrect(cr, 380, 150, 1160, 70, 10); fs(cr, H('#E8B84A'), 6)
    poly(cr, [(300, 170), (960, 20), (1620, 170), (1560, 190), (960, 80), (360, 190)], H('#2E8A8A'), 6)
    for k in range(9): stroke_curve(cr, [(380+k*130, 190), (960+(k-4)*60, 60+abs(k-4)*10)], 2, H('#1E6A6A'))
    rrect(cr, 620, 215, 680, 90, 10); fs(cr, H('#8A1A14'), 6)
    for k in range(5): stroke_curve(cr, [(670+k*120, 245), (700+k*120, 275)], 6, H('#F5D060'))
    for dx in (-1, 1):
        x0 = 960 if dx > 0 else 960-300
        rrect(cr, x0, 320, 300, 510, 6); fs(cr, H('#B8321E'), 6)
        for r in range(6):
            for q in range(3): ell(cr, x0+50+q*100, 370+r*80, 12, 12); fs(cr, H('#F5D060'), 3)
        rrect(cr, x0+(30 if dx < 0 else 240), 520, 30, 90, 8); fs(cr, H('#F5D060'), 4)
    stroke_curve(cr, [(960, 320), (960, 830)], 8, INK)
    cr = LY.begin('ground')
    g = cairo.LinearGradient(0, 820, 0, 1080); g.add_color_stop_rgb(0, *H('#E4F0FF')); g.add_color_stop_rgb(1, *H('#A8C8F0')); cr.rectangle(0, 820, W, 260); cr.set_source(g); cr.fill()
    for i, (y, n) in enumerate(((850, 9), (920, 7), (1000, 6))):
        for k in range(n): cloud2(cr, (k+.5)*W/n+(i%2)*60, y, 1.0+i*.25, (1, 1, 1), (.8, .88, 1))
    for k in range(7): rrect(cr, 520+k*130, 820, 126, 26, 4); fs(cr, H('#F8F8FF'), 3)
    cr = LY.begin('fg')
    bl, bc = layer(); bokeh(bc, 10, 5, (0, 0, W, 800), (20, 60), [(1, 1, 1), (1, .95, .8)], .22); paste(cr, bl, 5)
    sparkle_dust(cr, 60, 32, 0, 900, .5, (1.5, 3.2), (1, .95, .7))
    return LY.finish('nam_thien_mon', vig=.4, grain=.02, shadow_tint=(.06, .08, .16), hi_tint=(1.02, 1.0, .98), bloom=.25, thr=.85, sat=1.15, exposure=.95)

def lang_tieu():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 830, [(0, '#5A1A24'), (.6, '#8A2A30'), (1, '#B44A3A')])
    rrect(cr, 0, 60, W, 740, 0); cr.set_source_rgba(.2, .05, .08, .35); cr.fill()
    for x in range(60, W, 150): stroke_curve(cr, [(x, 60), (x, 800)], 2, (.45, .15, .15))
    # incense glow + banners
    for bx in (330, 1590):
        rrect(cr, bx-60, 120, 120, 420, 10); fs(cr, H('#E8B84A'), 6); rrect(cr, bx-48, 138, 96, 384, 8); cr.set_source_rgb(*H('#8A1A14')); cr.fill()
        ell(cr, bx, 330, 32, 32); cr.set_source_rgb(*H('#F5D060')); cr.fill()
    cr = LY.begin('mid')
    for px in (110, 560, 1360, 1810): pillar(cr, px, 60, 830, 120)
    # throne dais
    for i, (w_, y) in enumerate(((880, 800), (720, 750), (560, 700))): rrect(cr, 960-w_/2, y, w_, 52, 8); fs(cr, H(['#8A5A2E', '#A87A3A', '#C9962E'][i]), 5)
    rrect(cr, 760, 340, 400, 360, 14); fs(cr, H('#C9962E'), 6); rrect(cr, 800, 380, 320, 280, 12); cr.set_source_rgb(*H('#8A1A14')); cr.fill()
    ell(cr, 960, 300, 130, 90); fs(cr, H('#E8B84A'), 6)
    for sx_ in (-1, 1): stroke_curve(cr, [(960+sx_*180, 360), (960+sx_*230, 300), (960+sx_*200, 250)], 14, INK); stroke_curve(cr, [(960+sx_*180, 360), (960+sx_*230, 300), (960+sx_*200, 250)], 8, H('#E8B84A'))
    rgrad(cr, 960, 500, 520, (1, .85, .5), .35, 0)
    cr = LY.begin('ground')
    poly(cr, [(0, 830), (W, 830), (W, HH), (0, HH)], H('#6A2A2A'), 0)
    for i in range(14):
        x1 = i*W/13
        stroke_curve(cr, [(960+(x1-960)*.25, 830), (x1-(960-x1)*.35, 1080)], 3, H('#8A3A3A'))
    for y in (850, 885, 930, 990, 1070): stroke_curve(cr, [(0, y), (W, y)], 3, H('#8A3A3A'))
    poly(cr, [(830, 830), (1090, 830), (1300, 1080), (620, 1080)], H('#B81E2A'), 5)
    poly(cr, [(850, 830), (870, 830), (700, 1080), (660, 1080)], H('#E8B84A'), 0); poly(cr, [(1050, 830), (1070, 830), (1260, 1080), (1220, 1080)], H('#E8B84A'), 0)
    cr = LY.begin('props')
    for x in (230, 1690):
        shadow(cr, x, 880, 70, 12, .35); rrect(cr, x-50, 790, 100, 90, 8); fs(cr, H('#C9962E'), 5); ell(cr, x, 780, 56, 14); cr.set_source_rgba(1, .8, .3, .9); cr.fill()
    cr = LY.begin('fg')
    return LY.finish('lang_tieu', vig=.55, grain=.02, shadow_tint=(.1, .02, .04), hi_tint=(1.06, .98, .9), bloom=.35, thr=.78, sat=1.15, exposure=.97)

# ============================================================ EP11: Hoa Van Son / mining pit
def lavacrack(cr, pts, w=8):
    for lw, col in ((w+6, (.35, .08, .04)), (w, (1, .45, .1)), (w*.4, (1, .9, .4))):
        cr.new_path(); cr.move_to(*pts[0])
        for p in pts[1:]: cr.line_to(*p)
        cr.set_source_rgb(*col); cr.set_line_width(lw); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()

def hoa_van():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 830, [(0, '#C8452A'), (.45, '#F28A3C'), (.8, '#FFD68A'), (1, '#FFE8B0')])
    rgrad(cr, 1300, 220, 700, (1, .95, .7), .75, 0); ell(cr, 1300, 220, 90, 90); cr.set_source_rgb(1, .98, .85); cr.fill()
    for x, y, sc in ((300, 150, 1.2), (800, 260, .9)): cloud2(cr, x, y, sc, (1, .8, .6), (.9, .5, .35))
    l1, c1 = layer()
    peak_range(c1, 680, 360, (.62, .28, .2), 51); fog(c1, 520, 160, (1, .8, .55), .5); peak_range(c1, 740, 280, (.5, .2, .15), 52); paste(cr, l1, 2.0)
    # volcano with smoke
    poly(cr, [(1100, 760), (1300, 330), (1500, 760)], H('#6A2418'), 5); poly(cr, [(1240, 400), (1300, 330), (1360, 400), (1300, 430)], H('#FF7A2A'), 3)
    for k in range(7): ell(cr, 1300+k*30+math.sin(k)*14, 310-k*46, 46+k*14, 40+k*10); cr.set_source_rgba(.28, .2, .2, .6-k*.07); cr.fill()
    cr = LY.begin('mid')
    hills(cr, 760, 26, H('#9A5A38'), 54)
    for x in (120, 500, 1650, 1830): poly(cr, [(x-60, 790), (x-20, 700), (x+30, 690), (x+70, 790)], H('#7A3A28'), 5)
    cr = LY.begin('ground')
    yard = [(0, 860), (400, 840), (960, 828), (1500, 840), (1920, 860), (1920, 1080), (0, 1080)]
    shape(cr, yard, H('#B8744A'), 5, smooth=True)
    rnd = random.Random(12)
    cr.save(); cr.new_path(); cr.move_to(*yard[0])
    for p in yard[1:]: cr.line_to(*p)
    cr.close_path(); cr.clip()
    for i in range(60): ell(cr, rnd.uniform(0, W), rnd.uniform(850, 1075), rnd.uniform(10, 60), rnd.uniform(3, 9)); cr.set_source_rgba(.3, .12, .06, .25); cr.fill()
    for k in range(6):
        x0 = rnd.uniform(0, W); y0 = rnd.uniform(880, 1060)
        lavacrack(cr, [(x0, y0), (x0+rnd.uniform(40, 90), y0+rnd.uniform(-14, 14)), (x0+rnd.uniform(110, 160), y0+rnd.uniform(-20, 20)), (x0+rnd.uniform(180, 260), y0+rnd.uniform(-20, 20))], 7)
    cr.restore()
    cr = LY.begin('props')
    for x, h_ in ((260, 220), (1020, 180), (1760, 240)):
        shadow(cr, x, 850, 70, 10, .35); poly(cr, [(x-8, 850), (x-4, 850-h_), (x+6, 850-h_*.8), (x+10, 850)], H('#3A2218'), 4)
        for k in range(3): stroke_curve(cr, [(x, 850-h_*(.4+k*.2)), (x+30-k*10, 850-h_*(.5+k*.2)-20)], 5, H('#3A2218'))
    cr = LY.begin('fg')
    fl, fc = layer()
    for x in (-40, 1740): poly(fc, [(x, 1080), (x+60, 980), (x+140, 1080)], H('#4A2418'), 0)
    paste(cr, fl, 3)
    sparkle_dust(cr, 90, 14, 0, 1000, .7, (1.5, 3.5), (1, .6, .2))
    return LY.finish('hoa_van', vig=.5, grain=.02, shadow_tint=(.12, .03, .02), hi_tint=(1.08, .98, .86), bloom=.4, thr=.74, sat=1.2, exposure=.98)

def mine_pit():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 830, [(0, '#6A2A4A'), (.5, '#D8603A'), (1, '#FFB060')])
    ell(cr, 400, 380, 80, 80); cr.set_source_rgb(1, .9, .6); cr.fill(); rgrad(cr, 400, 380, 500, (1, .7, .4), .6, 0)
    l1, c1 = layer(); peak_range(c1, 700, 340, (.36, .14, .2), 61); paste(cr, l1, 2.0)
    cr = LY.begin('mid')
    poly(cr, [(0, 520), (420, 400), (900, 470), (1500, 380), (1920, 500), (1920, 830), (0, 830)], H('#5A2A26'), 6)
    # rock wall with ancient metal door
    rrect(cr, 600, 330, 720, 500, 20); fs(cr, H('#3A2A34'), 7)
    rrect(cr, 700, 400, 520, 430, 14); fs(cr, H('#5A6676'), 7)
    stroke_curve(cr, [(960, 400), (960, 830)], 8, H('#2A323E'))
    for k in range(6):
        for dx in (-1, 1): rrect(cr, 960+dx*230-(40 if dx > 0 else 0), 450+k*58, 40, 14, 4); cr.set_source_rgb(*H('#8A98AA')); cr.fill()
    for k in range(3): lavacrack(cr, [(740, 520+k*100), (780, 545+k*100), (830, 525+k*100), (870, 545+k*100)], 5); lavacrack(cr, [(1050, 520+k*100), (1090, 545+k*100), (1140, 525+k*100), (1180, 545+k*100)], 5)
    ell(cr, 960, 560, 66, 66); fs(cr, H('#2A323E'), 6); ell(cr, 960, 560, 36, 36); cr.set_source_rgb(1, .3, .12); cr.fill(); rgrad(cr, 960, 560, 260, (1, .4, .15), .7, 0)
    cr = LY.begin('ground')
    yard = [(0, 850), (500, 836), (960, 830), (1500, 838), (1920, 852), (1920, 1080), (0, 1080)]
    shape(cr, yard, H('#8A4A34'), 5, smooth=True)
    rnd = random.Random(15)
    for k in range(7):
        x0 = rnd.uniform(0, W); y0 = rnd.uniform(890, 1060); lavacrack(cr, [(x0, y0), (x0+rnd.uniform(40, 90), y0+rnd.uniform(-14, 14)), (x0+rnd.uniform(110, 160), y0+rnd.uniform(-20, 20)), (x0+rnd.uniform(180, 260), y0+rnd.uniform(-20, 20))], 7)
    cr = LY.begin('props')
    for x, y in ((220, 870), (1700, 880)):
        shadow(cr, x, y+4, 90, 12, .4); rrect(cr, x-70, y-60, 140, 60, 8); fs(cr, H('#4A3A34'), 5)
        stroke_curve(cr, [(x-50, y-60), (x-90, y-170)], 10, H('#2A1A14')); stroke_curve(cr, [(x-130, y-150), (x-40, y-190)], 10, H('#7A8696'))
    cr = LY.begin('fg')
    sparkle_dust(cr, 80, 21, 0, 1000, .6, (1.5, 3.5), (1, .6, .2))
    return LY.finish('mine_pit', vig=.6, grain=.02, shadow_tint=(.12, .03, .05), hi_tint=(1.08, .96, .86), bloom=.4, thr=.74, sat=1.2, exposure=.96)

# ============================================================ EP12: Tich Loi mountain gate / ox hall
def ox_emblem(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    ell(cr, 0, 10, 60, 50); fs(cr, H('#B88A62'), 5)
    for k in (-1, 1): poly(cr, [(k*40, -30), (k*95, -50), (k*100, -105), (k*70, -60), (k*30, -40)], H('#F0E6C8'), 5)
    for k in (-1, 1): ell(cr, k*22, 4, 8, 8); cr.set_source_rgb(*INK); cr.fill()
    ell(cr, 0, 36, 30, 18); fs(cr, H('#D8A878'), 4)
    cr.restore()

def tich_loi():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 830, [(0, '#5A7AB8'), (.5, '#B8C8E0'), (1, '#F0E8D8')])
    for x, y, sc in ((400, 150, 1.3), (1200, 90, 1.0), (1650, 210, 1.2)): cloud2(cr, x, y, sc, (1, 1, 1), (.8, .86, .95))
    l1, c1 = layer()
    peak_range(c1, 660, 380, (.55, .52, .6), 71); fog(c1, 520, 170, (.95, .95, 1), .6); peak_range(c1, 720, 300, (.42, .38, .46), 72); paste(cr, l1, 2.0)
    cr = LY.begin('mid')
    hills(cr, 760, 24, H('#6A6A58'), 73)
    # stone gate
    for px in (560, 1360): rrect(cr, px-90, 300, 180, 540, 14); fs(cr, H('#7A7468'), 6)
    rrect(cr, 480, 230, 960, 120, 16); fs(cr, H('#8A8478'), 6)
    for k in range(8): stroke_curve(cr, [(520+k*120, 240), (520+k*120, 340)], 3, H('#5A5448'))
    rrect(cr, 650, 350, 620, 490, 10); fs(cr, H('#3A322C'), 6)
    ox_emblem(cr, 960, 290, 1.0)
    for k in range(6): rrect(cr, 700+k*90, 380, 8, 440, 3); cr.set_source_rgb(*H('#2A2420')); cr.fill()
    for bx in (330, 1590):
        rrect(cr, bx-6, 280, 12, 560, 3); fs(cr, H('#5A3A22'), 3); poly(cr, [(bx+6, 300), (bx+170 if bx < 900 else bx-170, 340), (bx+6, 420)] if bx < 900 else [(bx-6, 300), (bx-170, 340), (bx-6, 420)], H('#8A1A24'), 4)
    cr = LY.begin('ground')
    yard = [(0, 860), (400, 840), (960, 830), (1500, 842), (1920, 862), (1920, 1080), (0, 1080)]
    shape(cr, yard, H('#A89878'), 5, smooth=True)
    rnd = random.Random(19)
    cr.save(); cr.new_path(); cr.move_to(*yard[0])
    for p in yard[1:]: cr.line_to(*p)
    cr.close_path(); cr.clip()
    for i in range(50): ell(cr, rnd.uniform(0, W), rnd.uniform(850, 1075), rnd.uniform(10, 50), rnd.uniform(3, 8)); cr.set_source_rgba(.3, .25, .15, .22); cr.fill()
    for y in (900, 960, 1030):
        for x in range(((y//10) % 3)*40-100, W, 150): rrect(cr, x, y, 140, 44, 6); fs(cr, H('#B8A888') if (x+y) % 3 else H('#A89878'), 3)
    cr.restore()
    cr = LY.begin('fg')
    bl, bc = layer(); bokeh(bc, 8, 9, (0, 0, W, 800), (20, 50), [(1, 1, 1)], .15); paste(cr, bl, 5)
    return LY.finish('tich_loi', vig=.45, grain=.02, shadow_tint=(.06, .05, .1), hi_tint=(1.03, 1.0, .96), bloom=.25, thr=.82, sat=1.1, exposure=.97)

def ox_hall():
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, 830, [(0, '#2A2622'), (1, '#4A4038')])
    rnd = random.Random(23)
    for y in range(40, 800, 90):
        for x in range((y//90 % 2)*100-100, W, 200): rrect(cr, x, y, 194, 84, 6); fs(cr, H('#5A5048') if (x+y) % 3 else H('#4E453D'), 3)
    cr = LY.begin('mid')
    for px in (150, 700, 1220, 1770): rrect(cr, px-60, 60, 120, 770, 8); fs(cr, H('#6A5A48'), 6); rrect(cr, px-76, 40, 152, 30, 8); fs(cr, H('#8A7A60'), 5)
    for bx in (430, 960, 1490):
        rrect(cr, bx-70, 90, 140, 360, 10); fs(cr, H('#8A1A24'), 6); ox_emblem(cr, bx, 300, .85)
    for tx in (60, 1860, 930):
        stroke_curve(cr, [(tx, 420), (tx, 520)], 8, INK); stroke_curve(cr, [(tx, 420), (tx, 520)], 4, H('#5A3A22'))
        rgrad(cr, tx, 400, 330, (1, .6, .25), .55, 0)
        for k in range(3): ell(cr, tx+k*2-2, 400-k*10, 20-k*5, 30-k*7); cr.set_source_rgb(*[(1, .5, .1), (1, .8, .2), (1, .98, .7)][k]); cr.fill()
    cr = LY.begin('ground')
    poly(cr, [(0, 830), (W, 830), (W, HH), (0, HH)], H('#5A4A3A'), 0)
    for y in range(850, 1080, 45):
        for x in range((y//45 % 2)*90-90, W, 180): rrect(cr, x, y, 174, 40, 5); fs(cr, H('#6A5A48') if (x+y) % 3 else H('#5E4E3E'), 3)
    poly(cr, [(830, 830), (1090, 830), (1300, 1080), (620, 1080)], H('#8A1A24'), 5)
    cr = LY.begin('props')
    # table with ledger
    shadow(cr, 1500, 900, 220, 16, .4); rrect(cr, 1330, 760, 340, 130, 10); fs(cr, H('#6A4426'), 6); rrect(cr, 1310, 735, 380, 36, 10); fs(cr, H('#8A5A2E'), 5)
    rrect(cr, 1380, 700, 110, 40, 4); fs(cr, H('#F0E6C8'), 3); ell(cr, 1580, 720, 22, 22); fs(cr, H('#C8232C'), 3)
    cr = LY.begin('fg')
    return LY.finish('ox_hall', vig=.6, grain=.02, shadow_tint=(.08, .05, .04), hi_tint=(1.06, .98, .9), bloom=.3, thr=.8, sat=1.1, exposure=.95)

def data_space():
    """Không gian dữ liệu (ep16): vũ trụ tối, các đảo dữ liệu nổi, cỗ máy cổ đại ở trung tâm, sàn lưới sáng."""
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, '#04060F'), (.55, '#0B1030'), (1, '#1A1244')])
    rnd = random.Random(88)
    for i in range(140): ell(cr, rnd.uniform(0, W), rnd.uniform(0, 720), rnd.uniform(1, 3), rnd.uniform(1, 3)); cr.set_source_rgba(.7, .85, 1, rnd.uniform(.3, .9)); cr.fill()
    # central ancient machine (far silhouette) with glow
    rgrad(cr, 960, 420, 520, (.35, .8, 1), .35, 0)
    cr.set_source_rgb(*H('#11183A')); rrect(cr, 760, 230, 400, 420, 24); cr.fill(); cr.set_source_rgb(*H('#0A0F28')); cr.set_line_width(6); rrect(cr, 760, 230, 400, 420, 24); cr.stroke()
    for px in (700, 1220): rrect(cr, px-30, 150, 60, 500, 10); fs(cr, H('#161E48'), 5)
    for k, rr in enumerate((150, 110, 70)): cr.set_source_rgba(.4, .9, 1, .5); cr.set_line_width(7); cr.arc(960, 420, rr, k, k+4.4); cr.stroke()
    ell(cr, 960, 420, 36, 36); cr.set_source_rgba(.8, 1, 1, .95); cr.fill()
    cr = LY.begin('mid')
    # floating data islands
    for x, y, w_, h_, a in ((200, 330, 300, 60, .6), (1450, 280, 340, 64, .6), (60, 560, 220, 50, .45), (1700, 520, 240, 52, .5), (520, 690, 260, 50, .4), (1260, 700, 280, 50, .4)):
        rrect(cr, x, y, w_, h_, 14); fs(cr, H('#1A2456'), 4)
        for k in range(int(w_//40)):
            cr.set_source_rgba(.4, .9, 1, a*(.4+.6*((k*7) % 5)/5)); rrect(cr, x+14+k*40, y+14, 26, 10, 3); cr.fill()
        ell(cr, x+w_/2, y+h_+26, w_*.4, 10); cr.set_source_rgba(.4, .8, 1, .12); cr.fill()
    cr = LY.begin('ground')
    poly(cr, [(0, 800), (1920, 800), (1920, 1080), (0, 1080)], H('#0E1236'), 0)
    cr.set_source_rgba(.4, .85, 1, .32); cr.set_line_width(3)
    for i in range(-10, 30): cr.move_to(960+(i-10)*70, 800); cr.line_to(960+(i-10)*340, 1080)
    for k in range(7): y = 800+(k**1.7)*14; cr.move_to(0, y); cr.line_to(W, y)
    cr.stroke()
    return LY.finish('data_space', vig=.55, grain=.02, shadow_tint=(.02, .03, .1), hi_tint=(.9, 1.0, 1.1), bloom=.5, thr=.7, sat=1.1, exposure=.95)


def tea_house():
    """Quán trà trong làng (ep17): tường gỗ ấm, kệ ấm trà, cửa sổ sáng, bàn thấp phía sau, sàn gỗ."""
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, '#9A6A40'), (1, '#74492A')])
    wood(cr, 0, 0, W, 800, H('#9A6A40'), 7, 90, .22)
    for x in range(0, W, 240): stroke_curve(cr, [(x, 0), (x, 800)], 5, H('#5A361E'))
    stroke_curve(cr, [(0, 150), (W, 150)], 10, H('#5A361E'))
    rrect(cr, 780, 200, 360, 300, 12); fs(cr, H('#8FD0F0'), 8)
    cr.save(); rrect(cr, 784, 204, 352, 292, 10); cr.clip(); vgrad(cr, 780, 200, 360, 300, [(0, '#6AB4EC'), (1, '#E4F4FA')])
    poly(cr, [(780, 460), (860, 360), (950, 430), (1040, 340), (1140, 440), (1140, 500), (780, 500)], H('#7FA8B8'), 3)
    ell(cr, 880, 270, 40, 14); cr.set_source_rgb(1, 1, 1); cr.fill(); cr.restore()
    rrect(cr, 780, 200, 360, 300, 12); cr.set_source_rgb(*H('#5A361E')); cr.set_line_width(10); cr.stroke()
    stroke_curve(cr, [(960, 200), (960, 500)], 8, H('#5A361E')); stroke_curve(cr, [(780, 350), (1140, 350)], 8, H('#5A361E'))
    rgrad(cr, 960, 360, 700, (1, .95, .75), .5, 0)
    cr = LY.begin('mid')
    for sx_ in (260, 1660):
        for k in range(3):
            y = 300+k*150; rrect(cr, sx_-190, y, 380, 14, 4); fs(cr, H('#5A361E'), 4)
            for i in range(5):
                gx = sx_-150+i*75; c = ['#E8D0A0', '#C06A4A', '#7AA88A', '#D8B060', '#9AB0C8'][(i+k) % 5]
                rrect(cr, gx-20, y-38, 40, 38, 10); fs(cr, H(c), 3); poly(cr, [(gx+20, y-28), (gx+34, y-24), (gx+20, y-14)], H(c), 3); rrect(cr, gx-10, y-46, 20, 10, 4); fs(cr, H('#5A361E'), 2)
    for lx in (520, 1400): lantern(cr, lx, 170, 1.0, '#E5483A')
    rrect(cr, 700, 70, 520, 66, 8); fs(cr, H('#F3E2B0'), 5)
    for k in range(6): stroke_curve(cr, [(750+k*70, 90), (790+k*70, 116)], 4, H('#8A1A14'))
    for tx in (520, 1400):   # low tables behind
        shadow(cr, tx, 790, 190, 12, .3); rrect(cr, tx-170, 700, 340, 28, 8); fs(cr, H('#6A4426'), 5)
        for dx in (-130, 130): rrect(cr, tx+dx-10, 726, 20, 64, 4); fs(cr, H('#5A361E'), 3)
        ell(cr, tx-60, 690, 18, 10); fs(cr, H('#F4EEDC'), 3); ell(cr, tx+60, 690, 18, 10); fs(cr, H('#F4EEDC'), 3)
    cr = LY.begin('ground')
    poly(cr, [(0, 800), (W, 800), (W, HH), (0, HH)], H('#A47A44'), 0); wood(cr, 0, 800, W, 280, H('#A47A44'), 6, 40, .25)
    rrect(cr, -10, 770, W+20, 40, 4); fs(cr, H('#5A361E'), 5)
    for y in (860, 930, 1010): stroke_curve(cr, [(0, y), (W, y)], 4, H('#7A5A2E'))
    return LY.finish('tea_house', vig=.5, grain=.02, shadow_tint=(.08, .04, .02), hi_tint=(1.05, 1.0, .92), bloom=.3, thr=.8, sat=1.1, exposure=.98)


def inn_room():
    """Nhà trọ ban đêm (ep17): tường ván tối, cửa sổ ánh trăng, đèn dầu ấm, chiếu ngủ."""
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, '#2A2438'), (1, '#1A1626')])
    wood(cr, 0, 0, W, 800, H('#3A2E3E'), 7, 90, .18)
    for x in range(0, W, 240): stroke_curve(cr, [(x, 0), (x, 800)], 5, H('#1E1624'))
    stroke_curve(cr, [(0, 140), (W, 140)], 10, H('#1E1624'))
    rrect(cr, 1250, 160, 380, 360, 12); fs(cr, H('#0C1230'), 8)
    cr.save(); rrect(cr, 1254, 164, 372, 352, 10); cr.clip(); vgrad(cr, 1250, 160, 380, 360, [(0, '#0A1030'), (1, '#24366A')])
    rnd = random.Random(4)
    for i in range(30): ell(cr, rnd.uniform(1260, 1620), rnd.uniform(170, 440), 2, 2); cr.set_source_rgba(1, 1, 1, rnd.uniform(.4, .9)); cr.fill()
    ell(cr, 1500, 270, 60, 60); cr.set_source_rgb(*H('#F4F0D0')); cr.fill(); ell(cr, 1520, 258, 52, 52); cr.set_source_rgb(*H('#0F1838')); cr.fill()
    poly(cr, [(1250, 500), (1350, 420), (1450, 470), (1560, 400), (1630, 470), (1630, 520), (1250, 520)], H('#0F1A3A'), 0); cr.restore()
    rrect(cr, 1250, 160, 380, 360, 12); cr.set_source_rgb(*H('#1E1624')); cr.set_line_width(10); cr.stroke()
    stroke_curve(cr, [(1440, 160), (1440, 520)], 8, H('#1E1624')); stroke_curve(cr, [(1250, 340), (1630, 340)], 8, H('#1E1624'))
    rgrad(cr, 1440, 400, 650, (.55, .7, 1), .28, 0)
    cr = LY.begin('mid')
    # hanging cloth and shelf
    rrect(cr, 280, 150, 220, 300, 6); fs(cr, H('#4A3A5A'), 4)
    for k in range(4): stroke_curve(cr, [(300, 200+k*60), (480, 200+k*60)], 3, H('#6A5A7A'))
    for k in range(2):
        y = 560+k*0; rrect(cr, 620, y, 300, 14, 4); fs(cr, H('#1E1624'), 4)
    for i, c in enumerate(('#6A5A48', '#8A7A5A', '#5A6A58')): rrect(cr, 650+i*80, 510, 56, 50, 6); fs(cr, H(c), 3)
    # oil lamp table
    shadow(cr, 520, 800, 190, 12, .35)
    rrect(cr, 360, 700, 320, 24, 8); fs(cr, H('#4A3624'), 5)
    for dx in (-120, 120): rrect(cr, 520+dx-10, 722, 20, 74, 4); fs(cr, H('#3A2818'), 3)
    rrect(cr, 500, 660, 40, 40, 8); fs(cr, H('#8A6A3A'), 3); ell(cr, 520, 650, 12, 22); cr.set_source_rgb(1, .8, .35); cr.fill()
    rgrad(cr, 520, 650, 520, (1, .72, .3), .55, 0)
    cr = LY.begin('ground')
    poly(cr, [(0, 800), (W, 800), (W, HH), (0, HH)], H('#4A3A2E'), 0); wood(cr, 0, 800, W, 280, H('#4A3A2E'), 6, 40, .22)
    rrect(cr, -10, 770, W+20, 40, 4); fs(cr, H('#1E1624'), 5)
    for y in (860, 930, 1010): stroke_curve(cr, [(0, y), (W, y)], 4, H('#2A1E18'))
    # sleeping mats
    for mx in (160, 1700):
        rrect(cr, mx-120, 940, 240, 70, 10); fs(cr, H('#6A5A7A'), 4); rrect(cr, mx-110, 948, 80, 54, 8); fs(cr, H('#9A8AAA'), 3)
    return LY.finish('inn_room', vig=.6, grain=.025, shadow_tint=(.04, .03, .08), hi_tint=(1.0, .98, 1.05), bloom=.35, thr=.75, sat=1.05, exposure=.95)


def barrier():
    """Kết giới của Quan Âm (ep18): không gian xanh ngọc-vàng mềm, rừng mờ phía xa, vòng sáng sen, hạt sáng bay."""
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, '#6FA9B0'), (.55, '#BFD2B4'), (1, '#E2CC8E')])
    rgrad(cr, 960, 380, 800, (1, .97, .8), .45, 0)
    rnd = random.Random(21)
    for i in range(9):   # faded tree trunks far away
        x = 80+i*230+rnd.uniform(-40, 40); h = rnd.uniform(300, 520)
        rrect(cr, x-26, 800-h, 52, h, 14); cr.set_source_rgba(.35, .5, .45, .4); cr.fill()
        ell(cr, x, 800-h, 130, 100); cr.set_source_rgba(.45, .65, .55, .4); cr.fill()
    for k in range(3): cr.set_source_rgba(1, .97, .75, .5); cr.set_line_width(6); cr.arc(960, 440, 200+k*90, 0, 6.3); cr.stroke()
    cr = LY.begin('mid')
    for i in range(70): ell(cr, rnd.uniform(0, W), rnd.uniform(60, 780), rnd.uniform(2, 6), rnd.uniform(2, 6)); cr.set_source_rgba(1, .97, .7, rnd.uniform(.5, .95)); cr.fill()
    cr = LY.begin('ground')
    poly(cr, [(0, 800), (W, 800), (W, HH), (0, HH)], H('#D6C07E'), 0)
    cr.set_source_rgba(1, .97, .8, .6); cr.set_line_width(5)
    for k in range(6): ell(cr, 960, 900+k*18, 900-k*110, 70-k*6); cr.stroke()
    for px, py, sc in ((300, 960, 1.0), (1620, 970, 1.1), (960, 1030, .9)):   # lotus flowers on the ground
        for a in range(-3, 4):
            poly(cr, [(px, py), (px+a*30*sc, py-30*sc), (px+a*20*sc, py-64*sc+abs(a)*8*sc), (px+a*8*sc, py-34*sc)], H('#FFFFFF'), 3)
    return LY.finish('barrier', vig=.4, grain=.015, shadow_tint=(.1, .1, .08), hi_tint=(1.02, 1.0, .96), bloom=.25, thr=.82, sat=1.0, exposure=.97)


def white_void():
    """Không gian dữ liệu trắng vô tận bên trong WESTWARD (ep20): nền lavender-trắng, tấm kính dữ liệu lơ lửng."""
    LY = Layers(); cr = LY.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, '#9AA2D4'), (.6, '#C4CAEA'), (1, '#DDE1F4')])
    rgrad(cr, 960, 520, 900, (1, 1, 1), .3, 0)
    rnd = random.Random(31)
    for i in range(10):   # far glass panels
        x = rnd.uniform(40, 1700); y = rnd.uniform(60, 560); w_ = rnd.uniform(120, 260); h_ = w_*rnd.uniform(.6, 1.1)
        rrect(cr, x, y, w_, h_, 8); cr.set_source_rgba(.75, .9, 1, .22); cr.fill_preserve(); cr.set_source_rgba(.35, .7, .9, .45); cr.set_line_width(3); cr.stroke()
        for k in range(3): stroke_curve(cr, [(x+14, y+20+k*(h_-40)/3), (x+w_-14-rnd.uniform(0, w_*.4), y+20+k*(h_-40)/3)], 3, (.4, .75, .95))
    cr = LY.begin('mid')
    for i in range(6):   # near glass panels
        x = rnd.uniform(0, 1700); y = rnd.uniform(120, 480); w_ = rnd.uniform(200, 340); h_ = w_*.7
        rrect(cr, x, y, w_, h_, 10); cr.set_source_rgba(.8, .93, 1, .28); cr.fill_preserve(); cr.set_source_rgba(.3, .65, .9, .6); cr.set_line_width(4); cr.stroke()
        for k in range(4): stroke_curve(cr, [(x+18, y+26+k*(h_-52)/4), (x+w_-18-rnd.uniform(0, w_*.5), y+26+k*(h_-52)/4)], 4, (.3, .7, 1))
    for i in range(60): ell(cr, rnd.uniform(0, W), rnd.uniform(40, 800), rnd.uniform(2, 5), rnd.uniform(2, 5)); cr.set_source_rgba(.5, .8, 1, rnd.uniform(.4, .9)); cr.fill()
    cr = LY.begin('ground')
    poly(cr, [(0, 800), (W, 800), (W, HH), (0, HH)], H('#C9CEEC'), 0)
    cr.set_source_rgba(.35, .65, .95, .35); cr.set_line_width(3)
    for i in range(-10, 30): cr.move_to(960+(i-10)*70, 800); cr.line_to(960+(i-10)*340, 1080)
    for k in range(7): y = 800+(k**1.7)*14; cr.move_to(0, y); cr.line_to(W, y)
    cr.stroke()
    return LY.finish('white_void', vig=.25, grain=.01, shadow_tint=(.1, .1, .2), hi_tint=(1.0, 1.0, 1.04), bloom=.25, thr=.85, sat=1.0, exposure=.98)


if __name__ == '__main__':
    pass
    for n in (sys.argv[1:] or ['lab','temple_morning','courtyard','mountain_road','ngu_hanh_son','village','cave','riverbank','lake','heaven_room']):
        try: globals()[n](); print('ok', n)
        except Exception: import traceback; traceback.print_exc(); print('FAIL', n)
