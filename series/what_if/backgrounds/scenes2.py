"""What If - painted backgrounds for episodes 2-5 (same rules as scenes.py: rich edges, calm acting zone x 560..1360).
Usage: python series/what_if/backgrounds/scenes2.py [name ...]"""
import sys, math, random, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scenes import (C, box, line, curve, disc, text, lg, beam, foliage, pot_plant, books, plank_floor, curtain, fairy_lights, petals, photo, lerp,
                    H, sh, ell, rrect, poly, fs, Layers, vgrad, rgrad, shape, cloud2, hills, shadow, leaf, layer, paste, apoly, bokeh, W, HH, TAU, cairo)


def tile_floor(cr, y0, c1, c2, seed, vp=(960, 430), n=18):
    """checker / tile floor in one-point perspective"""
    rnd = random.Random(seed); k = lambda y: (y-vp[1])/(y0-vp[1])
    ys = [y0]; h = 22
    while ys[-1] < HH: ys.append(ys[-1]+h); h *= 1.28
    for r, (a, b) in enumerate(zip(ys, ys[1:])):
        for i in range(-4, n+4):
            x0 = vp[0]+(i-n/2)*140; x1 = x0+140
            q = [(vp[0]+(x0-vp[0])*k(a), a), (vp[0]+(x1-vp[0])*k(a), a), (vp[0]+(x1-vp[0])*k(b), b), (vp[0]+(x0-vp[0])*k(b), b)]
            apoly(cr, q, (*sh(C(c1 if (i+r) % 2 else c2), rnd.uniform(.95, 1.05)), 1))
            line(cr, q[0], q[1], sh(C(c2), .72), 1.5, .6); line(cr, q[0], q[3], sh(C(c2), .72), 1.5, .6)


def wall(cr, col, top=.9, seed=1):
    col = C(col); vgrad(cr, 0, 0, W, HH, [(0, sh(col, top)), (.65, col), (1, sh(col, .86))])
    rnd = random.Random(seed)
    for _ in range(900): disc(cr, rnd.uniform(0, W), rnd.uniform(0, 760), rnd.uniform(1, 3), rnd.uniform(1, 2), sh(col, rnd.choice((.9, 1.1))), .35)


def window(cr, x, y, w, h, sky, frame='#F4EBDD', night=False, seed=3, cols=2, rows=2):
    box(cr, x-18, y-16, w+36, h+34, sh(C(frame), .8), 8, 4)
    view, v = layer()
    vgrad(v, x, y, w, h, [(0, C(sky[0])), (1, C(sky[1]))])
    rnd = random.Random(seed)
    if night:
        for _ in range(int(w*h/2600)): disc(v, rnd.uniform(x, x+w), rnd.uniform(y, y+h*.6), 1.8, 1.8, '#FFF6D8', rnd.uniform(.3, 1))
    else: cloud2(v, x+w*.3, y+h*.28, w/900, C('#FFFFFF'), C('#D3E8F8'))
    foliage(v, x+w*.82, y+h*.92, w*.24, h*.24, seed+5, '#1E3A3A' if night else '#3F7F3C', '#2C5450' if night else '#63AA4C', '#3F7266' if night else '#A8DA72', 110, (12, 22), 8)
    foliage(v, x+w*.12, y+h*.98, w*.2, h*.18, seed+6, '#1E3A3A' if night else '#3F7F3C', '#2C5450' if night else '#63AA4C', '#3F7266' if night else '#A8DA72', 80, (12, 20), 6)
    cr.save(); cr.rectangle(x, y, w, h); cr.clip(); paste(cr, view, 1.8); cr.restore()
    for i in range(1, cols): box(cr, x+w*i/cols-6, y, 12, h, frame, 3, 2)
    for i in range(1, rows): box(cr, x, y+h*i/rows-6, w, 12, frame, 3, 2)
    line(cr, (x+24, y+h*.45), (x+w*.2, y+24), '#FFFFFF', 14, .15)
    box(cr, x-30, y+h+12, w+60, 20, frame, 6, 3)


def bed(cr, x, y, w, quilt, pillow, seed, flip=False):
    """side view; y = floor"""
    shadow(cr, x+w/2, y+4, w*.55, 30, .38)
    box(cr, x+(w-40 if flip else -26), y-330, 66, 330, '#8C5E44', 20, 4)
    box(cr, x, y-92, w, 80, '#9A6A4C', 10, 4)
    box(cr, x+8, y-164, w-16, 80, '#FFF7EE', 28, 3)
    px = x+w-200 if flip else x+30
    box(cr, px, y-228, 170, 78, pillow, 34, 3); box(cr, px+(-60 if flip else 70), y-204, 150, 66, '#FFFFFF', 30, 3)
    qx = x+14 if flip else x+w*.34
    shape(cr, [(qx, y-156), (qx+w*.3, y-176), (qx+w*.62, y-148), (qx+w*.64, y-20), (qx+w*.3, y-4), (qx, y-18)], C(quilt), 4, smooth=True)
    rnd = random.Random(seed)
    for i in range(12):
        fx, fy = qx+rnd.uniform(30, w*.58), y-rnd.uniform(40, 130)
        for k in range(5): disc(cr, fx+math.cos(k*TAU/5)*9, fy+math.sin(k*TAU/5)*9, 8, 8, '#FFFFFF', .55)
        disc(cr, fx, fy, 6, 6, '#FFD66B')


def plush(cr, x, y, s, col):
    disc(cr, x, y+38*s, 30*s, 28*s, col); disc(cr, x, y, 34*s, 32*s, col)
    for d in (-1, 1): disc(cr, x+d*26*s, y-26*s, 13*s, 13*s, sh(C(col), .9)); disc(cr, x+d*11*s, y-4*s, 4*s, 5*s, '#2A1A1A')
    disc(cr, x, y+10*s, 14*s, 10*s, '#FFF2E0'); disc(cr, x, y+5*s, 5*s, 4*s, '#2A1A1A')


def shelf_unit(cr, x, y, w, rows, seed, wood='#A8764F'):
    rnd = random.Random(seed)
    for r in range(rows):
        sy = y+r*140
        apoly(cr, [(x+12, sy+20), (x+w-12, sy+20), (x+w-24, sy+42), (x+24, sy+42)], (0, 0, 0, .14))
        box(cr, x, sy, w, 20, wood, 4, 3)
        cx = x+16
        while cx < x+w-110:
            k = rnd.randint(0, 3)
            if k == 0: cx = books(cr, cx, sy, rnd.randint(3, 6), seed+r+int(cx), 56, 92)+22
            elif k == 1: pot_plant(cr, cx+40, sy, .52, seed+int(cx), rnd.choice(('#E9E1D0', '#F2A0B5', '#7FB7C9'))); cx += 100
            elif k == 2: plush(cr, cx+40, sy-66, .8, rnd.choice(('#C99060', '#F2B8C6', '#B9B4E6'))); cx += 96
            else: box(cr, cx, sy-64, 72, 64, rnd.choice(('#E9837B', '#F2C36B', '#9FD6A8', '#C4A3E6')), 8, 3); box(cr, cx+16, sy-44, 40, 20, '#FFF6E2', 3, 1.5); cx += 92


def posters(cr, items):
    for x, y, w, h, c, label in items:
        apoly(cr, [(x+8, y+10), (x+w+8, y+10), (x+w+8, y+h+10), (x+8, y+h+10)], (0, 0, 0, .18))
        box(cr, x, y, w, h, '#FFF8EC', 4, 2.5); vgrad(cr, x+10, y+10, w-20, h-20, [(0, C(c)), (1, sh(C(c), 1.3))])
        disc(cr, x+w*.5, y+h*.42, w*.24, w*.24, '#FFF0C0', .85); apoly(cr, [(x+10, y+h*.72), (x+w*.45, y+h*.46), (x+w*.8, y+h*.72)], (*sh(C(c), .62), 1))
        text(cr, x+w/2, y+h-26, label, 24, '#2A1A34'); line(cr, (x+w*.5-24, y-2), (x+w*.5+24, y+3), '#FFF2B8', 14, .8)


def done(L, name, **kw):
    L.finish(name, **dict(dict(vig=.4, bloom=.09, thr=.82, sat=.98, exposure=.93), **kw))


# ================================================================== MIA'S ROOM (pink, morning / lamp light)
def mia_room():
    L = Layers()
    cr = L.begin('far')
    wall(cr, '#F6CDD8', .93, 4)
    for x in range(30, W, 120):
        for y in range(50+(x//120 % 2)*55, 640, 110):
            for k in range(5): disc(cr, x+math.cos(k*TAU/5)*9, y+math.sin(k*TAU/5)*9, 6, 6, '#FFFFFF', .28)
            disc(cr, x, y, 4, 4, '#F2A0B5', .6)
    box(cr, -10, 640, W+20, 130, '#E9AFC2', 4, 2, .06, .1); box(cr, -10, 632, W+20, 18, '#FFF0F2', 4, 2)
    cr = L.begin('mid')
    window(cr, 720, 130, 480, 390, ('#8CCBF5', '#FFF0E0'), seed=11)
    box(cr, 640, 80, 640, 22, '#FFF0E4', 10, 3)
    curtain(cr, 634, 770, 100, 636, '#FFB7CD', 420, -1); curtain(cr, 1150, 1286, 100, 636, '#FFB7CD', 420, 1)
    fairy_lights(cr, [(0, 30), (330, 56), (640, 34)], 3, .35); fairy_lights(cr, [(1280, 34), (1600, 58), (1920, 26)], 4, .35)
    shelf_unit(cr, 1420, 260, 470, 3, 21, '#C98F9E')
    for i, (x, y, a) in enumerate(((120, 150, -.12), (232, 138, .08), (342, 160, -.05), (170, 268, .1), (300, 282, -.09), (426, 260, .12))):
        photo(cr, x, y, 86, 104, a, i % 2, 90+i)
    line(cr, (100, 148), (540, 150), '#8A6A5A', 3, .7); line(cr, (150, 266), (540, 260), '#8A6A5A', 3, .7)
    cr = L.begin('ground')
    plank_floor(cr, 756, '#C99A7E', 21)
    box(cr, -10, 740, W+20, 26, '#FFF0F2', 2, 3)
    beam(cr, [(760, 760), (1160, 760), (1400, 1080), (640, 1080)], '#FFF2C8', .24, .03)
    disc(cr, 960, 962, 620, 94, '#E88FAE'); disc(cr, 960, 958, 540, 80, '#F7BCCD'); disc(cr, 960, 956, 380, 54, '#FFE1E8')
    cr = L.begin('props')
    bed(cr, -10, 930, 500, '#F490B4', '#FFC9DA', 3)
    plush(cr, 120, 690, 1.1, '#FFF2E0'); plush(cr, 230, 708, .9, '#B9B4E6')
    shadow(cr, 1720, 915, 230, 26, .38)
    box(cr, 1560, 706, 340, 30, '#F2E0D0', 8, 4); box(cr, 1578, 736, 24, 176, '#D9B8A8', 4, 3); box(cr, 1856, 736, 24, 176, '#D9B8A8', 4, 3); box(cr, 1700, 736, 150, 96, '#F2E0D0', 6, 3)
    disc(cr, 1775, 784, 9, 9, '#C98F9E')
    ell(cr, 1690, 560, 92, 118); cr.set_source_rgb(*C('#D9A86C')); cr.fill(); disc(cr, 1690, 560, 76, 102, '#D6F0F8'); line(cr, (1650, 540), (1700, 480), '#FFFFFF', 12, .7); box(cr, 1668, 672, 44, 36, '#D9A86C', 6, 3)
    for i, c in enumerate(('#E5484D', '#F27BA5', '#C85A8A', '#8E6AD8')): box(cr, 1590+i*26, 660, 18, 46, c, 6, 2.5)
    pot_plant(cr, 1855, 706, .7, 31, '#F2A0B5', 'flower')
    bokeh(cr, 26, 5, (500, 160, 1420, 700), (3, 8), [(1, .92, .95)], .22)
    done(L, 'mia_room', exposure=.92, vig=.38)


# ================================================================== LECTURE HALL
def classroom():
    L = Layers()
    cr = L.begin('far')
    wall(cr, '#E6DFC8', .9, 7)
    box(cr, -10, 620, W+20, 150, '#9C7A5C', 4, 3, .08, .12)
    for x in range(20, W, 150): box(cr, x, 646, 122, 98, '#8A6A4E', 6, 2)
    cr = L.begin('mid')
    for x in (60, 1600): window(cr, x, 130, 260, 400, ('#7FC0F0', '#F2F6E8'), seed=int(x), cols=2, rows=3)
    box(cr, 500, 116, 920, 420, '#8E5E40', 12, 5); box(cr, 520, 136, 880, 380, '#2F5242', 6, 2, .04, .06)
    rnd = random.Random(5)
    for _ in range(60): disc(cr, rnd.uniform(540, 1380), rnd.uniform(150, 500), rnd.uniform(20, 60), rnd.uniform(5, 14), '#FFFFFF', .03)
    text(cr, 700, 196, 'SINH HỌC THỰC VẬT', 36, '#EAF4E8')
    line(cr, (540, 214), (860, 214), '#EAF4E8', 3, .7)
    for k in range(6):                                           # root drawing, left part of the board
        x0, y0 = 640, 300; curve(cr, (x0, y0), (x0+(k-3)*10, y0+50), (x0+(k-2.5)*34, y0+90), (x0+(k-2.5)*46, y0+150), '#F0E8C8', 4, .75)
    line(cr, (640, 236), (640, 300), '#F0E8C8', 7, .8)
    for d in (-1, 1): curve(cr, (640, 270), (640+d*30, 250), (640+d*60, 250), (640+d*70, 232), '#A8E0A0', 6, .8)
    line(cr, (1190, 420), (1360, 420), '#EAF4E8', 3, .7); line(cr, (1190, 420), (1190, 250), '#EAF4E8', 3, .7)
    for i, h in enumerate((50, 80, 66, 130)): box(cr, 1210+i*36, 420-h, 24, h, ('#FFD97A', '#A7E6FF', '#FF9DBB', '#C8F0A0')[i], 3, 0)
    box(cr, 500, 532, 920, 20, '#C99A72', 4, 3)
    for x, c in ((560, '#FFFFFF'), (600, '#FFD97A'), (640, '#FF9DBB')): box(cr, x, 522, 30, 10, c, 4, 1.5)
    disc(cr, 960, 72, 44, 44, '#6E4C3C'); disc(cr, 960, 72, 36, 36, '#FFFDF6'); line(cr, (960, 72), (960, 48), '#2A2030', 4); line(cr, (960, 72), (980, 80), '#2A2030', 4)
    posters(cr, ((356, 170, 112, 170, '#4F7DB8', 'TẾ BÀO'), (1456, 180, 112, 170, '#6A9E6A', 'LÁ')))
    cr = L.begin('ground')
    tile_floor(cr, 768, '#C9B49A', '#B8A288', 9)
    box(cr, -10, 752, W+20, 24, '#6E4C3C', 2, 3)
    beam(cr, [(60, 540), (320, 540), (900, 1080), (300, 1080)], '#FFF3C8', .16, .02)
    beam(cr, [(1600, 540), (1860, 540), (1620, 1080), (1020, 1080)], '#FFF3C8', .12, .02)
    cr = L.begin('props')
    for x, y in ((-60, 830), (1560, 830)):                       # student desks at both sides
        for row, (dy, s) in enumerate(((0, .82), (120, 1.0))):
            shadow(cr, x+200, y+dy+108, 240, 22, .35)
            for lx in (40, 360): box(cr, x+lx, y+dy, 22, 110, '#4A5A6E', 4, 3)
            box(cr, x, y+dy-22, 420, 34, '#C48B58', 8, 4)
            box(cr, x+60+row*40, y+dy-44, 110, 24, ('#4F7DB8', '#C85A54')[row], 4, 2.5); line(cr, (x+230, y+dy-26), (x+320, y+dy-34), '#2A2A34', 7)
    box(cr, 1330, 628, 180, 200, '#9C6E4C', 10, 4); box(cr, 1316, 608, 208, 30, '#B9825A', 8, 4); box(cr, 1368, 566, 100, 42, '#2F3340', 6, 3)
    done(L, 'classroom', vig=.36)


# ================================================================== DORM HALLWAY
def hallway():
    L = Layers()
    cr = L.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, C('#7FBDEB')), (.45, C('#D9EEF8')), (.7, C('#F6E4C8'))])
    for x, y, s in ((300, 250, .6), (900, 200, .8), (1500, 270, .55)): cloud2(cr, x, y, s, C('#FFFFFF'), C('#CFE2F6'))
    hz, h = layer()
    hills(h, 560, 40, C('#9DBBD0'), 13, 180)
    for i, x in enumerate(range(0, W, 210)): foliage(h, x+80, 600, 120, 90, 60+i, n=110, size=(16, 28), clumps=8)
    paste(cr, hz, 2.6)
    cr = L.begin('mid')
    box(cr, -20, -20, W+40, 130, '#E9D3B0', 2, 3); box(cr, -20, 96, W+40, 30, '#C9A57E', 3, 3)
    for x in (60, 520, 1400, 1860):
        box(cr, x-32, 110, 64, 660, '#F2E2C4', 8, 4); box(cr, x-44, 110, 88, 30, '#C9A57E', 6, 3); box(cr, x-44, 736, 88, 34, '#C9A57E', 6, 3)
    box(cr, -20, 560, W+40, 26, '#C9A57E', 6, 3)                  # railing
    for x in range(20, W, 58): box(cr, x, 586, 16, 180, '#EBD8B8', 6, 2.5)
    for x, c in ((290, '#E9837B'), (1630, '#7FB7C9')):            # hanging laundry
        line(cr, (x-190, 190), (x+190, 206), '#6E5A4A', 3)
        for i, col in enumerate((c, '#FFF6EC', '#F2C36B', '#C4A3E6')):
            bx = x-170+i*92; shape(cr, [(bx, 196), (bx+62, 198), (bx+78, 232), (bx+60, 240), (bx+56, 300), (bx+6, 300), (bx+4, 240), (bx-14, 232)], C(col), 3)
    for x in (180, 700, 1240, 1760): pot_plant(cr, x, 560, .75, x, ('#C9704A', '#7FB7C9', '#E9E1D0', '#F2A0B5')[x % 4], 'flower')
    cr = L.begin('ground')
    tile_floor(cr, 764, '#E4C9A6', '#C98E6A', 15)
    box(cr, -10, 750, W+20, 22, '#B99068', 2, 3)
    for x in (140, 600, 1100, 1560):
        apoly(cr, [(x, 772), (x+170, 772), (x-90, 1080), (x-330, 1080)], (1, .95, .76, .17))
    cr = L.begin('props')
    shadow(cr, 150, 940, 170, 22, .38)
    box(cr, 30, 560, 220, 372, '#C9CDD6', 12, 5); box(cr, 48, 584, 184, 220, '#2F3A50', 6, 3)   # vending machine
    for r in range(3):
        for i in range(4): box(cr, 60+i*42, 596+r*70, 30, 52, ('#F2C36B', '#E9837B', '#9FD6A8', '#C4A3E6')[(i+r) % 4], 9, 2)
    box(cr, 70, 830, 140, 44, '#2F3340', 6, 3); text(cr, 140, 861, 'NƯỚC 10K', 24, '#FFF3C8')
    pot_plant(cr, 1780, 945, 1.9, 77, '#8E5E40'); pot_plant(cr, 1600, 925, 1.05, 78, '#7FB7C9', 'flower')
    box(cr, 1330, 156, 130, 56, '#4F7DB8', 8, 3); text(cr, 1395, 196, 'P. 302', 34, '#FFFFFF')
    petals(cr, 16, 8, (1500, 900, 1880, 1060), ('#F2657A', '#FFB4C8'), (12, 20))
    done(L, 'hallway', vig=.34, exposure=.92)


# ================================================================== ROOFTOP AT DUSK
def rooftop():
    L = Layers()
    cr = L.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, C('#2E2A66')), (.25, C('#7A4E96')), (.45, C('#E2708A')), (.62, C('#FFB077')), (.75, C('#FFD9A0'))])
    rnd = random.Random(2)
    for _ in range(90): disc(cr, rnd.uniform(0, W), rnd.uniform(0, 250), 1.8, 1.8, '#FFF6D8', rnd.uniform(.3, .9))
    rgrad(cr, 960, 700, 520, C('#FFD98A'), .7, 0); disc(cr, 960, 660, 92, 92, '#FFE6A8')
    for x, y, s in ((260, 330, .9), (760, 210, .55), (1440, 280, .8), (1820, 420, .6)): cloud2(cr, x, y, s, C('#F29AA0'), C('#9E5C94'))
    hz, h = layer()
    for base, col, seed, lit in ((650, '#8E5A8A', 3, .2), (720, '#54386C', 9, .45)):
        rnd = random.Random(seed); x = -20
        while x < W:
            bw, bh = rnd.uniform(70, 150), rnd.uniform(60, 240)*(.55 if 760 < x < 1100 else 1)
            box(h, x, base-bh, bw, bh+140, col, 3, 0)
            for yy in range(int(base-bh+16), base+30, 30):
                for xx in range(int(x+12), int(x+bw-14), 26):
                    if rnd.random() < lit: box(h, xx, yy, 11, 15, '#FFD97A', 2, 0, 0, 0)
            if rnd.random() < .3: line(h, (x+bw/2, base-bh), (x+bw/2, base-bh-60), col, 5)
            x += bw+rnd.uniform(6, 30)
    paste(cr, hz, 1.6)
    cr = L.begin('mid')
    box(cr, -20, 690, W+40, 24, '#6E5A78', 4, 3)                  # parapet railing
    for x in range(30, W, 90): line(cr, (x, 712), (x, 792), '#4E3E60', 10)
    fairy_lights(cr, [(0, 70), (480, 190), (960, 100)], 7, .7); fairy_lights(cr, [(960, 100), (1440, 200), (1920, 60)], 8, .7)
    for x in (24, 1896): line(cr, (x, 40), (x, 790), '#3E3050', 14)
    cr = L.begin('ground')
    vgrad(cr, 0, 782, W, HH-782, [(0, C('#8A6A86')), (1, C('#5E4666'))])
    tile_floor(cr, 782, '#86678A', '#775A7E', 4)
    box(cr, -10, 766, W+20, 24, '#4E3A5C', 2, 3)
    disc(cr, 960, 920, 700, 130, '#FFB077', .14)
    cr = L.begin('props')
    shadow(cr, 210, 950, 230, 28, .4)
    box(cr, 40, 560, 210, 200, '#7A8090', 30, 5); box(cr, 56, 548, 178, 26, '#9AA0AE', 10, 4)     # water tank
    for x in (64, 214): line(cr, (x, 756), (x-10, 940), '#4A4E5C', 14)
    for y in (610, 700): line(cr, (46, y), (244, y), '#5E6474', 6)
    pot_plant(cr, 330, 955, 1.3, 61, '#8E5E40'); pot_plant(cr, 130, 1010, 1.4, 62, '#3E5A66', 'flower', '#FF9DBB')
    shadow(cr, 1700, 955, 220, 24, .4)
    for y in (800, 836): box(cr, 1560, y, 300, 28, '#8E5E54', 8, 3)
    box(cr, 1550, 876, 320, 34, '#A87064', 8, 4)
    for x in (1584, 1824): line(cr, (x, 904), (x, 956), '#3A3048', 13)
    box(cr, 1780, 846, 30, 40, '#E5705C', 6, 3); box(cr, 1736, 856, 30, 30, '#7FB7C9', 6, 3)
    pot_plant(cr, 1890, 970, 1.5, 63, '#8E5E40')
    bokeh(cr, 44, 6, (40, 120, 1880, 820), (3, 10), [(1, .85, .6), (1, .7, .75)], .25)
    done(L, 'rooftop', bloom=.14, thr=.78, exposure=.96, sat=1.0)


# ================================================================== LAB AT NIGHT
def lab():
    L = Layers()
    cr = L.begin('far')
    wall(cr, '#3E5270', .8, 9)
    box(cr, -10, 620, W+20, 150, '#2E3E5A', 4, 3)
    cr = L.begin('mid')
    window(cr, 760, 120, 400, 330, ('#0B1233', '#3A4A86'), '#8FA0BC', True, 6)
    disc(cr, 1070, 196, 38, 38, '#FFF3C4'); rgrad(cr, 1070, 196, 190, C('#FFF3C4'), .35, 0)
    rnd = random.Random(4)
    for x0 in (90, 1390):
        box(cr, x0-20, 130, 470, 500, '#5A6E8C', 12, 5)
        for sy in (260, 400, 540):
            box(cr, x0, sy, 430, 16, '#8FA0BC', 3, 3)
            x = x0+16
            while x < x0+390:
                c = rnd.choice(('#7FE0C0', '#F28AB0', '#FFD97A', '#8AB8FF', '#C79BFF')); k = rnd.randint(0, 2)
                if k == 0: box(cr, x, sy-72, 30, 72, '#C9E4F0', 13, 2.5); box(cr, x+3, sy-42, 24, 40, c, 10, 0); x += 46
                elif k == 1:
                    shape(cr, [(x+18, sy-84), (x+34, sy-84), (x+34, sy-54), (x+54, sy), (x-2, sy), (x+18, sy-54)], C('#C9E4F0'), 2.5)
                    shape(cr, [(x+12, sy-30), (x+40, sy-30), (x+52, sy-3), (x, sy-3)], C(c), 0); x += 68
                else: disc(cr, x+28, sy-30, 28, 28, '#C9E4F0'); disc(cr, x+28, sy-24, 22, 20, c); box(cr, x+20, sy-78, 16, 24, '#C9E4F0', 3, 2); x += 70
                rgrad(cr, x-34, sy-28, 40, C(c), .28, 0)
    posters(cr, ((600, 190, 120, 180, '#2E6A7A', 'AN TOÀN'), (1200, 200, 120, 180, '#6A4E86', 'CẤM UỐNG')))
    for x in (500, 1420):
        line(cr, (x, 0), (x, 60), '#1A2438', 5); shape(cr, [(x-52, 104), (x+52, 104), (x+30, 58), (x-30, 58)], C('#8FA0BC'), 4)
        beam(cr, [(x-40, 108), (x+40, 108), (x+180, 700), (x-180, 700)], '#DCEBFF', .16)
    cr = L.begin('ground')
    tile_floor(cr, 768, '#56688A', '#48587A', 17)
    box(cr, -10, 752, W+20, 24, '#24324E', 2, 3)
    beam(cr, [(780, 776), (1140, 776), (1340, 1080), (640, 1080)], '#B0C4FF', .2, .02)
    cr = L.begin('props')
    for x0 in (-40, 1500):
        shadow(cr, x0+240, 955, 270, 28, .45)
        box(cr, x0+20, 780, 440, 170, '#46587A', 8, 4)
        for i in range(3): box(cr, x0+40+i*140, 800, 120, 130, '#526690', 6, 2.5); box(cr, x0+80+i*140, 816, 40, 8, '#C9D4EA', 3, 0)
        box(cr, x0, 752, 480, 34, '#C9D4EA', 8, 4)
    disc(cr, 190, 724, 34, 24, '#2F3340'); line(cr, (190, 720), (170, 640), '#8FA0BC', 16); line(cr, (170, 640), (220, 600), '#8FA0BC', 16); box(cr, 204, 574, 56, 40, '#2F3340', 8, 3)   # microscope
    box(cr, 1640, 640, 180, 112, '#1D2740', 8, 4); vgrad(cr, 1652, 652, 156, 86, [(0, C('#2FD0B0')), (1, C('#1A5A78'))])
    for i in range(5): line(cr, (1666, 668+i*14), (1666+random.Random(i).randint(50, 130), 668+i*14), '#DFFFF4', 4, .8)
    rgrad(cr, 1730, 690, 200, C('#4FF0C8'), .2, 0)
    disc(cr, 960, 946, 70, 18, '#000000', .25); box(cr, 948, 926, 24, 24, '#24324E', 4, 3)   # low stool in the middle
    box(cr, 896, 908, 128, 22, '#8FA0BC', 10, 3)
    bokeh(cr, 26, 9, (100, 150, 1820, 640), (3, 8), [(.6, .9, 1), (.9, .7, 1)], .2)
    done(L, 'lab', exposure=1.0, vig=.5, bloom=.14, thr=.76)


# ================================================================== CAMPUS INFIRMARY
def infirmary():
    L = Layers()
    cr = L.begin('far')
    wall(cr, '#D6EFE8', .93, 11)
    box(cr, -10, 620, W+20, 150, '#A8D6CA', 4, 3, .06, .1); box(cr, -10, 612, W+20, 18, '#F4FBF8', 4, 2)
    cr = L.begin('mid')
    window(cr, 740, 140, 440, 360, ('#8CCBF5', '#F4F8E4'), seed=23)
    curtain(cr, 660, 786, 116, 620, '#BFE4F4', 420, -1); curtain(cr, 1134, 1260, 116, 620, '#BFE4F4', 420, 1)
    box(cr, 660, 96, 600, 20, '#F4FBF8', 8, 3)
    box(cr, 120, 170, 300, 440, '#F7FBFA', 12, 5)                # medicine cabinet
    rnd = random.Random(31)
    for sy in (300, 440, 580):
        box(cr, 136, sy, 268, 12, '#C9E0DA', 3, 2)
        x = 150
        while x < 374:
            c = rnd.choice(('#E9837B', '#8FC7D8', '#F2C36B', '#C4A3E6', '#9FD6A8')); box(cr, x, sy-66, 36, 66, '#EAF3F4', 9, 2); box(cr, x+4, sy-42, 28, 30, c, 4, 0); box(cr, x+6, sy-78, 24, 14, '#7A8A90', 4, 2); x += 48
    line(cr, (270, 176), (270, 604), '#B9D4CE', 5)
    box(cr, 220, 100, 100, 60, '#FFFFFF', 10, 4); box(cr, 260, 110, 20, 40, '#E5484D', 3, 0); box(cr, 250, 120, 40, 20, '#E5484D', 3, 0)
    posters(cr, ((1420, 170, 150, 220, '#4F9E96', 'NGỦ ĐỦ'), (1610, 200, 150, 220, '#C86A80', 'UỐNG NƯỚC')))
    disc(cr, 1340, 180, 54, 54, '#6E8E88'); disc(cr, 1340, 180, 45, 45, '#FFFFFF'); line(cr, (1340, 180), (1340, 150), '#2A2030', 5); line(cr, (1340, 180), (1364, 190), '#2A2030', 4)
    fairy_lights(cr, [(1400, 440), (1600, 470), (1800, 440)], 2, .2)
    cr = L.begin('ground')
    tile_floor(cr, 768, '#E8F2EE', '#C4DED6', 25)
    box(cr, -10, 752, W+20, 24, '#7FAEA2', 2, 3)
    beam(cr, [(750, 776), (1170, 776), (1380, 1080), (640, 1080)], '#FFF6D0', .26, .03)
    cr = L.begin('props')
    bed(cr, 1470, 930, 470, '#8FC7E8', '#DCF0FF', 9, True)
    line(cr, (1462, 920), (1462, 430), '#8A9A9E', 10); line(cr, (1430, 430), (1496, 430), '#8A9A9E', 9)   # drip stand
    box(cr, 1412, 440, 40, 70, '#DDF2FF', 12, 3); line(cr, (1432, 510), (1452, 720), '#9AC8E0', 3)
    shadow(cr, 190, 945, 190, 22, .36)
    box(cr, 60, 740, 280, 26, '#F4FBF8', 8, 4); box(cr, 78, 766, 20, 178, '#C9E0DA', 4, 3); box(cr, 304, 766, 20, 178, '#C9E0DA', 4, 3); box(cr, 90, 850, 220, 16, '#C9E0DA', 4, 3)
    pot_plant(cr, 130, 740, .8, 91, '#7FB7C9', 'flower', '#FFFFFF'); box(cr, 200, 690, 44, 50, '#E86A6A', 8, 3); box(cr, 256, 716, 70, 24, '#4F7DB8', 4, 3)
    pot_plant(cr, 370, 950, 1.2, 92, '#E9E1D0')
    bokeh(cr, 24, 11, (500, 180, 1400, 700), (3, 8), [(1, 1, .92)], .22)
    done(L, 'infirmary', vig=.34, exposure=.9)


# ================================================================== CANTEEN
def canteen():
    L = Layers()
    cr = L.begin('far')
    wall(cr, '#F4D9A8', .92, 13)
    box(cr, -10, 600, W+20, 170, '#D9734E', 4, 3, .08, .12)
    for x in range(0, W, 60): line(cr, (x, 604), (x, 764), '#B55A3C', 3, .7)
    cr = L.begin('mid')
    box(cr, 560, 200, 800, 420, '#8E5E40', 12, 5); box(cr, 584, 224, 752, 260, '#4A2E2A', 6, 3)     # serving hatch
    rgrad(cr, 960, 300, 420, C('#FFD9A0'), .5, 0)
    for x in (680, 820, 1100, 1240):
        box(cr, x-52, 414, 104, 66, '#C9CDD6', 14, 4); box(cr, x-60, 402, 120, 18, '#E9ECF2', 8, 3)
        for dx in (-16, 14): curve(cr, (x+dx, 392), (x+dx-18, 362), (x+dx+18, 340), (x+dx, 308), '#FFFFFF', 7, .3)
    for x in (880, 960, 1040):
        line(cr, (x, 224), (x, 262), '#C9CDD6', 5); disc(cr, x, 292, 26, 30, '#C9CDD6' if x != 960 else '#E8B63A')
    box(cr, 560, 480, 800, 34, '#D9A46C', 8, 4)
    text(cr, 960, 180, 'CĂNG TIN  SINH VIÊN', 54, '#8E2F33')
    for x, rows in ((90, (('CƠM SƯỜN', '30k'), ('BÚN BÒ', '25k'), ('BÁNH BAO', '10k'), ('CHÈ', '12k'))), (1480, (('TRÀ ĐÀO', '15k'), ('SỮA ĐẬU', '8k'), ('BÁNH MÌ', '15k'), ('FLAN', '7k')))):
        box(cr, x, 150, 350, 360, '#8E5E40', 14, 5); box(cr, x+18, 168, 314, 324, '#27352F', 6, 2, .03, .05)
        text(cr, x+175, 220, 'HÔM NAY', 34, '#FFF2C9')
        for i, (a, b) in enumerate(rows):
            cr.select_font_face('Segoe UI', 0, 1); cr.set_font_size(27); cr.set_source_rgb(*C('#E9F4EC')); cr.move_to(x+44, 280+i*52); cr.show_text(a); cr.move_to(x+252, 280+i*52); cr.show_text(b); cr.new_path()
    for x in (470, 1450):
        line(cr, (x, 0), (x, 70), '#3A2A20', 4); shape(cr, [(x-56, 122), (x+56, 122), (x+28, 68), (x-28, 68)], C('#E5705C'), 4)
        rgrad(cr, x, 140, 220, C('#FFE6A8'), .4, 0)
    cr = L.begin('ground')
    tile_floor(cr, 768, '#F2E2C8', '#D9956E', 29)
    box(cr, -10, 752, W+20, 24, '#8E5E40', 2, 3)
    disc(cr, 960, 930, 640, 110, '#FFE0A8', .16)
    cr = L.begin('props')
    for x0, seed in ((-60, 1), (1540, 2)):
        shadow(cr, x0+220, 965, 260, 28, .42)
        for lx in (60, 360): box(cr, x0+lx, 830, 24, 130, '#4A5A6E', 4, 3)
        box(cr, x0, 804, 440, 40, '#7FB7C9', 10, 4)
        box(cr, x0+40, 896, 360, 28, '#5E93A6', 8, 4)
        for i, c in enumerate(('#FFF6EC', '#F2C36B', '#FFF6EC')):
            bx = x0+90+i*120
            shape(cr, [(bx-44, 778), (bx+44, 778), (bx+28, 806), (bx-28, 806)], C(c), 3); disc(cr, bx, 776, 38, 9, '#F2A45C' if i != 1 else '#8FBC62')
            for d in (-8, 10): line(cr, (bx+d, 770), (bx+d+40, 732), '#A8764F', 5)
        box(cr, x0+170+seed*20, 726, 34, 78, '#E86A6A', 10, 3)
    bokeh(cr, 24, 14, (100, 100, 1820, 560), (3, 9), [(1, .88, .6)], .22)
    done(L, 'canteen', vig=.38, exposure=.91)


# ================================================================== YUKI'S GAMER ROOM
def yuki_room():
    L = Layers()
    cr = L.begin('far')
    wall(cr, '#342A5E', .78, 15)
    for x in range(0, W, 120):
        for y in range(60, 600, 120):
            cr.new_path()
            for k in range(6): cr.line_to(x+(y//120 % 2)*60+math.cos(k*TAU/6)*46, y+math.sin(k*TAU/6)*46)
            cr.close_path(); cr.set_source_rgba(.6, .5, 1, .07); cr.set_line_width(3); cr.stroke()
    box(cr, -10, 640, W+20, 130, '#2A2250', 4, 3)
    cr = L.begin('mid')
    for x0, x1, col in ((0, 1920, '#FF5CC8'),):
        line(cr, (x0, 96), (x1, 96), col, 26, .18); line(cr, (x0, 96), (x1, 96), '#FFD6F4', 5, .9)
    line(cr, (0, 632), (W, 632), '#4FE0FF', 24, .16); line(cr, (0, 632), (W, 632), '#D6F8FF', 4, .9)
    window(cr, 790, 180, 340, 290, ('#0B1233', '#4A2E78'), '#7A6AAE', True, 9)
    posters(cr, ((560, 180, 150, 220, '#6E3AA8', 'BOSS'), (1200, 200, 150, 220, '#2E6A9A', 'LEVEL 99')))
    shelf_unit(cr, 80, 240, 440, 3, 41, '#6A58A0')
    shelf_unit(cr, 1420, 240, 440, 2, 52, '#6A58A0')
    cr = L.begin('ground')
    plank_floor(cr, 756, '#4A3A72', 27)
    box(cr, -10, 740, W+20, 26, '#1E1840', 2, 3)
    disc(cr, 960, 962, 620, 96, '#5E48A0'); disc(cr, 960, 958, 500, 76, '#7A5CC0'); disc(cr, 960, 956, 360, 54, '#5E48A0')
    for k in range(3): rgrad(cr, 300+k*660, 840, 340, C(('#FF5CC8', '#4FE0FF', '#B45CF0')[k]), .16, 0)
    cr = L.begin('props')
    shadow(cr, 1720, 955, 260, 28, .45)
    box(cr, 1500, 744, 440, 34, '#2A2448', 8, 4); box(cr, 1520, 778, 24, 176, '#1E1A34', 4, 3); box(cr, 1880, 778, 24, 176, '#1E1A34', 4, 3)
    for x, w, y, c in ((1530, 190, 556, '#4FE0FF'), (1736, 180, 536, '#FF5CC8')):
        box(cr, x, y, w, 134, '#15122A', 10, 4); vgrad(cr, x+10, y+10, w-20, 114, [(0, sh(C(c), .55)), (1, C('#1A1440'))])
        for i in range(5): line(cr, (x+22, y+28+i*20), (x+40+random.Random(i+x).randint(30, 110), y+28+i*20), c, 5, .9)
        box(cr, x+w/2-10, y+134, 20, 56, '#15122A', 3, 2); rgrad(cr, x+w/2, y+70, 190, C(c), .22, 0)
    box(cr, 1590, 724, 210, 22, '#3A3460', 6, 3)
    for i in range(12): box(cr, 1602+i*16, 728, 11, 8, ('#FF5CC8', '#4FE0FF', '#FFD97A')[i % 3], 2, 0)
    disc(cr, 1846, 734, 18, 12, '#3A3460')
    shadow(cr, 220, 955, 230, 26, .42)
    shape(cr, [(70, 930), (60, 780), (130, 700), (260, 694), (356, 790), (380, 930), (230, 960)], C('#C45CA8'), 5, smooth=True)   # bean bag
    curve(cr, (120, 800), (190, 850), (270, 846), (330, 812), '#9A3E86', 7, .8)
    plush(cr, 214, 752, 1.15, '#B9B4E6')
    disc(cr, 420, 930, 44, 26, '#2A2448'); disc(cr, 406, 924, 8, 8, '#FF5C6A'); disc(cr, 434, 932, 8, 8, '#4FE0FF')   # gamepad
    bokeh(cr, 40, 17, (60, 100, 1860, 700), (3, 9), [(1, .5, .85), (.45, .85, 1)], .24)
    done(L, 'yuki_room', exposure=1.02, vig=.5, bloom=.16, thr=.74, sat=1.02)


# ================================================================== GAME WORLD: VILLAGE
def cottage(cr, x, y, w, roof, sign):
    shadow(cr, x+w/2, y+6, w*.6, 24, .34)
    box(cr, x, y-230, w, 230, '#F6E6C4', 8, 4)
    for dx in (14, w-30): box(cr, x+dx, y-230, 16, 230, '#8A5C3C', 3, 2)
    line(cr, (x+20, y-120), (x+w-20, y-120), '#8A5C3C', 12)
    shape(cr, [(x-40, y-222), (x+w/2, y-400), (x+w+40, y-222)], C(roof), 5)
    for r in range(5):
        yy = y-240-r*30; hw = (w/2+30)*(1-r/6.0)
        for i in range(int(hw*2//34)): curve(cr, (x+w/2-hw+i*34, yy), (x+w/2-hw+i*34+6, yy+18), (x+w/2-hw+i*34+28, yy+18), (x+w/2-hw+i*34+34, yy), sh(C(roof), .72), 4, .8)
    box(cr, x+w/2-42, y-112, 84, 112, '#8A5C3C', 40, 4); disc(cr, x+w/2+22, y-56, 7, 7, '#FFD66B')
    for wx in (x+44, x+w-108):
        box(cr, wx, y-206, 64, 64, '#8A5C3C', 30, 3); vgrad(cr, wx+9, y-197, 46, 46, [(0, C('#FFF0A8')), (1, C('#FFC46A'))]); line(cr, (wx+32, y-197), (wx+32, y-151), '#8A5C3C', 5)
    box(cr, x+w/2-80, y-178, 160, 44, '#C48B58', 8, 3); text(cr, x+w/2, y-146, sign, 26, '#3A2416')


def village():
    L = Layers()
    cr = L.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, C('#4FB4F4')), (.45, C('#A8E4FA')), (.7, C('#E8FBE8'))])
    for x, y, s in ((200, 170, 1.0), (760, 110, .55), (1250, 200, .9), (1740, 120, .7)): cloud2(cr, x, y, s, C('#FFFFFF'), C('#CFE8FA'))
    for x, y in ((520, 250), (1520, 300)):                       # floating pixel islands
        for i, w in enumerate((200, 156, 104, 48)): box(cr, x-w/2, y+i*22, w, 24, '#9A7A5C' if i else '#7FCB5C', 2, 2)
        box(cr, x-30, y-48, 26, 50, '#4E9A45', 2, 2); box(cr, x+20, y-32, 22, 34, '#63B04E', 2, 2)
    hz, h = layer()
    hills(h, 560, 70, C('#8EC8B8'), 21, 260); hills(h, 640, 50, C('#7CBE7C'), 22, 190)
    box(h, 1010, 270, 110, 300, '#B8A8C8', 6, 0)                 # distant tower
    shape(h, [(994, 280), (1065, 180), (1136, 280)], C('#8A6AA8'), 0)
    for i in range(3): box(h, 1052, 320+i*70, 26, 36, '#5E4A7A', 10, 0)
    paste(cr, hz, 1.8)
    cr = L.begin('mid')
    cottage(cr, 80, 770, 320, '#D9604E', 'TRANG BỊ'); cottage(cr, 1560, 770, 300, '#4E86C8', 'NHÀ TRỌ')
    for i, x in enumerate((470, 1440, 1900)): foliage(cr, x, 610, 100, 110, 70+i, n=170, size=(16, 28), clumps=10); box(cr, x-14, 680, 28, 90, '#8A5C3C', 6, 3)
    for x in range(520, 1420, 70):
        box(cr, x, 696, 18, 76, '#C48B58', 6, 2.5)
    for y in (712, 744): box(cr, 500, y, 940, 11, '#C48B58', 4, 2)
    for x, c in ((600, '#E5484D'), (900, '#FFD66B'), (1220, '#4F7DB8')):
        line(cr, (x, 700), (x, 560), '#8A5C3C', 8); shape(cr, [(x+4, 562), (x+80, 582), (x+4, 608)], C(c), 3)
    cr = L.begin('ground')
    vgrad(cr, 0, 766, W, HH-766, [(0, C('#8FD05C')), (1, C('#5CA23C'))])
    rnd = random.Random(27)
    for i in range(28):
        for j in range(7):
            if (i+j) % 2: box(cr, i*72-20, 772+j*46, 72, 46, '#86C854', 2, 0, 0, 0)
    shape(cr, [(880, 766), (1060, 766), (1500, 1085), (420, 1085)], C('#E8CC94'), 4)
    for _ in range(120):
        x, y = rnd.uniform(0, W), rnd.uniform(786, 1070)
        for d in (-.5, 0, .5): line(cr, (x, y), (x+d*14, y-14), '#4E8A30', 3)
        if rnd.random() < .3: box(cr, x-6, y-22, 12, 12, rnd.choice(('#FFFFFF', '#FFD66B', '#F27BA5')), 2, 1.5)
    cr = L.begin('props')
    box(cr, 60, 850, 110, 110, '#C48B58', 8, 4); line(cr, (70, 860), (160, 950), '#8A5C3C', 9); line(cr, (160, 860), (70, 950), '#8A5C3C', 9)
    shadow(cr, 220, 962, 200, 22, .35)
    ell(cr, 250, 910, 52, 62); fs(cr, H('#A8764F'), 5); line(cr, (202, 892), (298, 892), '#5E3C26', 8); line(cr, (204, 934), (296, 934), '#5E3C26', 8)
    line(cr, (1800, 960), (1800, 780), '#8A5C3C', 18); box(cr, 1706, 746, 196, 74, '#C48B58', 10, 4); text(cr, 1804, 794, 'THÁP  →', 34, '#3A2416')
    pot_plant(cr, 1660, 985, 1.4, 88, '#8E5E40', 'flower', '#FF8A5C'); pot_plant(cr, 380, 1010, 1.2, 89, '#4F7DB8', 'flower', '#FFFFFF')
    bokeh(cr, 30, 19, (60, 100, 1860, 800), (3, 8), [(1, 1, .8)], .22)
    done(L, 'village', vig=.3, exposure=.9, sat=1.02)


# ================================================================== GAME WORLD: TOWER DUNGEON
def torch(cr, x, y):
    rgrad(cr, x, y-30, 330, C('#FF9A3E'), .46, 0)
    line(cr, (x, y+70), (x, y), '#5E3C26', 18); box(cr, x-26, y-8, 52, 22, '#4A4A56', 6, 3)
    for col, k in (('#F25C2A', 1.0), ('#FF9A2E', .7), ('#FFE27A', .4)):
        cr.new_path(); cr.move_to(x, y-90*k-6); cr.curve_to(x+44*k, y-40*k, x+38*k, y, x, y-4); cr.curve_to(x-38*k, y, x-44*k, y-40*k, x, y-90*k-6); cr.set_source_rgb(*C(col)); cr.fill()


def stone_wall(cr, col, y1, seed):
    rnd = random.Random(seed)
    for row, y in enumerate(range(0, y1, 82)):
        x = -100+(row % 2)*76
        while x < W:
            w = rnd.uniform(120, 180); box(cr, x+3, y+3, w-6, 76, sh(C(col), rnd.uniform(.84, 1.14)), 14, 3, .1, .16)
            if rnd.random() < .16: curve(cr, (x+20, y+20), (x+50, y+30), (x+40, y+54), (x+80, y+62), sh(C(col), .55), 3, .8)
            for _ in range(5): disc(cr, x+rnd.uniform(10, w-10), y+rnd.uniform(10, 70), rnd.uniform(2, 5), rnd.uniform(2, 4), sh(C(col), .7), .6)
            x += w


def dungeon():
    L = Layers()
    cr = L.begin('far')
    cr.rectangle(0, 0, W, HH); cr.set_source_rgb(*C('#2A2440')); cr.fill()
    stone_wall(cr, '#62587E', 780, 5)
    cr = L.begin('mid')
    box(cr, 780, 170, 360, 600, '#3A3050', 180, 6)               # barred cell window arch
    vgrad(cr, 812, 230, 296, 470, [(0, C('#1A2458')), (1, C('#4A3A78'))])
    rnd = random.Random(9)
    for _ in range(50): disc(cr, rnd.uniform(830, 1090), rnd.uniform(260, 520), 2, 2, '#FFF6D8', rnd.uniform(.3, 1))
    disc(cr, 1040, 310, 32, 32, '#FFF3C4'); rgrad(cr, 1040, 310, 180, C('#FFF3C4'), .3, 0)
    for x in range(836, 1100, 52): line(cr, (x, 232), (x, 700), '#1E1A2C', 16); line(cr, (x-4, 232), (x-4, 700), '#8A86A0', 4, .6)
    for y in (330, 560): line(cr, (812, y), (1108, y), '#1E1A2C', 16)
    for x in (430, 1490): torch(cr, x, 420)
    for x, c in ((200, '#8E2F4A'), (1720, '#2F4A8E')):
        line(cr, (x-90, 140), (x+90, 140), '#4A4A56', 12); shape(cr, [(x-70, 146), (x+70, 146), (x+70, 520), (x, 470), (x-70, 520)], C(c), 5)
        disc(cr, x, 290, 40, 40, '#FFD66B'); shape(cr, [(x-22, 304), (x-26, 272), (x-8, 288), (x, 262), (x+8, 288), (x+26, 272), (x+22, 304)], C(c), 0)
    for x in (620, 1300):                                        # chains
        for i in range(12): ell(cr, x, 20+i*30, 12 if i % 2 else 6, 19); cr.set_source_rgb(*C('#8A86A0')); cr.set_line_width(5); cr.stroke()
    cr = L.begin('ground')
    tile_floor(cr, 772, '#5C5474', '#4C4664', 31)
    box(cr, -10, 756, W+20, 26, '#2A2440', 2, 3)
    for x in (430, 1490): disc(cr, x, 870, 300, 70, '#FF9A3E', .16)
    beam(cr, [(850, 780), (1070, 780), (1280, 1080), (700, 1080)], '#B0B8FF', .18, .02)
    cr = L.begin('props')
    for i in range(6): box(cr, -20, 1040-i*52, 330-i*50, 56, '#6E6690', 6, 4)   # stairs
    shadow(cr, 1740, 965, 210, 24, .45)
    box(cr, 1630, 840, 210, 122, '#8A5C3C', 14, 5); box(cr, 1624, 806, 222, 50, '#A8764F', 24, 5); box(cr, 1718, 842, 34, 40, '#FFD66B', 6, 3)   # chest
    for x, y in ((1860, 968), (1590, 978)): disc(cr, x, y, 34, 30, '#E9E4D6'); disc(cr, x-12, y-2, 7, 9, '#2A2440'); disc(cr, x+12, y-2, 7, 9, '#2A2440'); box(cr, x-16, y+22, 32, 16, '#E9E4D6', 4, 2)
    for x, y in ((0, 0), (1920, 0)):                             # cobwebs
        d = 1 if x == 0 else -1
        for k in range(5): a = k*math.pi/8; line(cr, (x, y), (x+d*math.cos(a)*260, y+math.sin(a)*260), '#FFFFFF', 2, .35)
        for r in (80, 150, 220): cr.new_path(); cr.arc(x, y, r, 0 if d > 0 else math.pi/2, math.pi/2 if d > 0 else math.pi); cr.set_source_rgba(1, 1, 1, .3); cr.set_line_width(2); cr.stroke()
    bokeh(cr, 30, 23, (200, 200, 1720, 800), (2, 6), [(1, .7, .3)], .3)
    done(L, 'dungeon', exposure=1.04, vig=.52, bloom=.15, thr=.74)


# ================================================================== GAME WORLD: CASTLE FRONT
def castle():
    L = Layers()
    cr = L.begin('far')
    vgrad(cr, 0, 0, W, HH, [(0, C('#1E1440')), (.35, C('#56306E')), (.58, C('#B0506E')), (.75, C('#F2946A'))])
    rnd = random.Random(6)
    for _ in range(120): disc(cr, rnd.uniform(0, W), rnd.uniform(0, 330), 1.8, 1.8, '#FFF6D8', rnd.uniform(.3, 1))
    disc(cr, 1600, 190, 74, 74, '#FFE0B0'); rgrad(cr, 1600, 190, 300, C('#FFB080'), .5, 0)
    for x, y, s in ((200, 230, 1.2), (700, 140, .8), (1250, 280, 1.0), (1800, 390, .9)): cloud2(cr, x, y, s, C('#6E3E7E'), C('#3A2458'))
    hz, h = layer()
    hills(h, 590, 80, C('#5A3A6E'), 31, 280); hills(h, 670, 40, C('#43295A'), 32, 180)
    paste(cr, hz, 1.8)
    cr = L.begin('mid')
    for x, w, top in ((600, 120, 300), (1200, 120, 300), (710, 500, 440), (880, 160, 210)):
        box(cr, x, top, w, 770-top, '#4E3A66', 6, 4)
        for i in range(int(w//44)): box(cr, x+6+i*44, top-30, 28, 34, '#4E3A66', 4, 3)
        if w < 200:
            shape(cr, [(x-16, top-24), (x+w/2, top-170), (x+w+16, top-24)], C('#8E2F5A'), 5)
            line(cr, (x+w/2, top-170), (x+w/2, top-214), '#8A86A0', 5); shape(cr, [(x+w/2, top-214), (x+w/2+52, top-202), (x+w/2, top-188)], C('#E5484D'), 2)
            box(cr, x+w/2-18, top+60, 36, 70, '#FFC46A', 18, 4); rgrad(cr, x+w/2, top+95, 90, C('#FFC46A'), .35, 0)
    box(cr, 896, 600, 128, 170, '#241A36', 62, 6)
    for x in range(915, 1020, 22): line(cr, (x, 640), (x, 766), '#4A4A5A', 7)
    for x in (770, 1120): box(cr, x, 520, 34, 62, '#FFC46A', 17, 4)
    for x, d in ((150, 1), (1770, -1)):                          # dead trees
        curve(cr, (x, 780), (x-d*30, 620), (x+d*20, 520), (x, 360), '#241A36', 34)
        for y, ln, up in ((560, 120, 60), (470, -90, 90), (410, 100, 80)):
            curve(cr, (x, y), (x+d*ln*.4, y-10), (x+d*ln*.8, y-up*.5), (x+d*ln, y-up), '#241A36', 14)
    cr = L.begin('ground')
    vgrad(cr, 0, 766, W, HH-766, [(0, C('#6E5070')), (1, C('#3E2A4A'))])
    tile_floor(cr, 768, '#6C5072', '#5C4464', 33)
    rnd = random.Random(35)
    for _ in range(24):
        x, y = rnd.uniform(0, W), rnd.uniform(800, 1070)
        curve(cr, (x, y), (x+20, y+8), (x+34, y-4), (x+60, y+rnd.uniform(-8, 14)), '#2A1A34', 3, .8)
    disc(cr, 960, 920, 660, 120, '#FF8AB0', .11)
    cr = L.begin('props')
    for x in (90, 1830):
        shadow(cr, x, 975, 130, 20, .45)
        box(cr, x-46, 760, 92, 210, '#5A4672', 10, 5); box(cr, x-62, 736, 124, 34, '#6E5A88', 8, 4); torch(cr, x, 690)
    for x, y, s in ((300, 960, 1.0), (380, 990, .7), (1600, 975, .9), (1520, 1000, .6)):
        shape(cr, [(x-60*s, y), (x-36*s, y-52*s), (x+6*s, y-66*s), (x+52*s, y-28*s), (x+62*s, y)], C('#4A3A5E'), 4)
    petals(cr, 40, 37, (40, 200, 1880, 900), ('#B45CF0', '#FF5C8A'), (8, 16))
    bokeh(cr, 36, 39, (60, 100, 1860, 800), (3, 9), [(1, .6, .8), (.7, .5, 1)], .25)
    done(L, 'castle', exposure=1.0, vig=.46, bloom=.15, thr=.76, sat=1.02)


ALL = dict(mia_room=mia_room, classroom=classroom, hallway=hallway, rooftop=rooftop, lab=lab, infirmary=infirmary,
           canteen=canteen, yuki_room=yuki_room, village=village, dungeon=dungeon, castle=castle)
if __name__ == '__main__':
    for n in (sys.argv[1:] or ALL):
        ALL[n](); print('ok', n)
