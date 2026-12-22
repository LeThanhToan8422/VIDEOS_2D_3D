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

if __name__ == '__main__':
    pass
    for n in (sys.argv[1:] or ['lab','temple_morning','courtyard','mountain_road','ngu_hanh_son']):
        try: globals()[n](); print('ok', n)
        except Exception: import traceback; traceback.print_exc(); print('FAIL', n)
