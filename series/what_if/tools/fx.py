"""Extra staging commands used by episodes 2+ (pure functions of time, so rendering is resumable).

  !tag who TEXT...|-      name tag above the head ('-' removes)
  !hp who cur max|-       game health bar above the head
  !wear who thing|-       glasses, mask, box, crown, cape, hair (wig), bandage
  !prop who thing         held: lid, ladle, stick, staff, bottle, phone, book, bun, mic, shield, sand (hourglass), paper
  !item id thing x y [s]  static object in the world ;  !unitem id
  !throw thing x0 y0 x1 y1 dur [n]     projectile(s)
  !move who x dur ; !jump who x height dur
  !skill TEXT...          named attack banner
  !hud TEXT...|-          corner counter
  !bg name                change background inside a scene
"""
import math, random
import cairo
from chibi import H, sh, ell, rrect, poly, fs, INK

FEET = 930
HELD = {'lid', 'ladle', 'stick', 'staff', 'bottle', 'phone', 'book', 'bun', 'mic', 'shield', 'sand', 'paper'}


def init(st):
    st.update(tag={}, hp={}, wear={}, items={}, throws=[], hops={}, skill=None, hud=None, bg=None)


def apply(st, cmd, a, dt):
    """dt = seconds since the command fired"""
    if cmd == 'tag':
        if a[1] == '-': st['tag'].pop(a[0], None)
        else: st['tag'][a[0]] = ' '.join(a[1:])
    elif cmd == 'hp':
        if a[1] == '-': st['hp'].pop(a[0], None)
        else: st['hp'][a[0]] = (int(a[1]), int(a[2]))
    elif cmd == 'wear':
        if a[1] == '-': st['wear'].pop(a[0], None)
        else: st['wear'].setdefault(a[0], set()).add(a[1])
    elif cmd == 'item': st['items'][a[0]] = (a[1], int(a[2]), int(a[3]), float(a[4]) if len(a) > 4 else 1.0)
    elif cmd == 'unitem': st['items'].pop(a[0], None)
    elif cmd == 'throw':
        d = float(a[5]); n = int(a[6]) if len(a) > 6 else 1
        if dt < d+n*.08: st['throws'].append((a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4]), d, n, dt))
    elif cmd in ('move', 'jump'):
        w, x1 = a[0], int(a[1]); h = float(a[2]) if cmd == 'jump' else 0.0; d = float(a[3] if cmd == 'jump' else a[2])
        x0 = st['x'].get(w, x1)
        if dt < d:
            u = dt/d; k = u*u*(3-2*u); st['x'][w] = x0+(x1-x0)*k; st['hops'][w] = (-h*math.sin(math.pi*u), abs(x1-x0) > 60 and not h, h > 0)
        else: st['x'][w] = x1
    elif cmd == 'skill' and dt < 1.8: st['skill'] = (' '.join(a), dt)
    elif cmd == 'hud': st['hud'] = None if a[0] == '-' else ' '.join(a)
    elif cmd == 'bg': st['bg'] = a[0]


def _ln(cr, a, b, col, w):
    cr.new_path(); cr.move_to(*a); cr.line_to(*b); cr.set_source_rgb(*col); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()


def _txt(cr, x, y, s, size, col, outline=INK, lw=8):
    cr.select_font_face('Segoe UI', 0, 1); cr.set_font_size(size); cr.new_path(); cr.move_to(x-cr.text_extents(s).width/2, y); cr.text_path(s)
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_source_rgb(*outline); cr.set_line_width(lw); cr.stroke_preserve(); cr.set_source_rgb(*col); cr.fill()


def thing(cr, name):
    """draw an object centred near (0,0), base roughly at y=+60"""
    if name in ('lid', 'shield'):
        ell(cr, 0, 0, 74, 66); fs(cr, H('#C9CDD6'), 7); ell(cr, 0, 0, 52, 46); fs(cr, H('#E6E9EF'), 4); ell(cr, 0, 0, 17, 15); fs(cr, H('#3A3A44'), 5)
    elif name == 'ladle':
        _ln(cr, (0, 60), (0, -80), INK, 20); _ln(cr, (0, 60), (0, -80), H('#B9824F'), 12); ell(cr, 0, -100, 36, 32); fs(cr, H('#C9CDD6'), 6)
    elif name == 'stick':
        _ln(cr, (-6, 70), (14, -90), INK, 34); _ln(cr, (-6, 70), (14, -90), H('#B9824F'), 22)
    elif name == 'staff':
        _ln(cr, (0, 90), (0, -150), INK, 22); _ln(cr, (0, 90), (0, -150), H('#4A3560'), 13); ell(cr, 0, -175, 34, 34); fs(cr, H('#B45CF0'), 6); ell(cr, -10, -186, 9, 9); fs(cr, H('#F0D8FF'), 0, stroke=False)
    elif name == 'bottle':
        rrect(cr, -24, -40, 48, 96, 14); fs(cr, H('#9FE0C8'), 6); rrect(cr, -13, -66, 26, 28, 5); fs(cr, H('#3A5A70'), 5); rrect(cr, -24, -6, 48, 32, 3); fs(cr, H('#FFF6E2'), 4); _txt(cr, 0, 20, '?', 34, H('#E5484D'), lw=2)
    elif name == 'phone':
        rrect(cr, -30, -55, 60, 108, 12); fs(cr, H('#2A2A34'), 5); rrect(cr, -22, -45, 44, 82, 5); fs(cr, H('#8FD0F0'), 3)
    elif name == 'book':
        rrect(cr, -52, -40, 104, 80, 6); fs(cr, H('#C85A54'), 6); _ln(cr, (0, -36), (0, 36), INK, 4)
        for y in (-18, 0, 18): _ln(cr, (10, y), (40, y), H('#FFF3D0'), 5)
    elif name == 'paper':
        poly(cr, [(-40, -52), (40, -52), (40, 52), (-40, 52)], H('#FFFDF5'), 5)
        for y in (-30, -12, 6, 24): _ln(cr, (-26, y), (24, y), H('#8A8A9A'), 4)
    elif name == 'bun':
        ell(cr, 0, 0, 46, 40); fs(cr, H('#FFF6E6'), 6)
        for a in (-.6, 0, .6): _ln(cr, (0, -34), (a*30, -14), H('#D9C0A0'), 4)
    elif name == 'mic':
        _ln(cr, (0, 60), (0, 0), INK, 18); ell(cr, 0, -16, 24, 26); fs(cr, H('#8E8E9A'), 5)
    elif name == 'sand':
        poly(cr, [(-34, -55), (34, -55), (6, 0), (34, 55), (-34, 55), (-6, 0)], H('#DDF2FF'), 5); poly(cr, [(-24, 50), (24, 50), (0, 20)], H('#F2C86B'), 0)
        for y in (-62, 56): rrect(cr, -44, y, 88, 14, 5); fs(cr, H('#8E5E40'), 4)
    elif name == 'banana':
        cr.new_path(); cr.move_to(-60, 40); cr.curve_to(-20, 80, 40, 75, 70, 30); cr.curve_to(30, 55, -20, 55, -48, 26); cr.close_path(); fs(cr, H('#FFD83D'), 6)
    elif name == 'box':
        poly(cr, [(-120, -80), (120, -80), (120, 110), (-120, 110)], H('#C99A62'), 7); poly(cr, [(-120, -80), (-90, -122), (90, -122), (120, -80)], H('#DDB27A'), 6); _ln(cr, (0, -118), (0, -80), H('#8A6238'), 8)
        rrect(cr, -52, -20, 104, 26, 8); fs(cr, H('#2A1E14'), 4); _txt(cr, 0, 70, 'DỄ VỠ', 34, H('#B23B3B'), H('#FFF3D0'), 4)
    elif name == 'mirror':
        rrect(cr, -110, -330, 220, 390, 100); fs(cr, H('#C9925F'), 8); rrect(cr, -90, -310, 180, 350, 85); fs(cr, H('#CFEAF6'), 5); _ln(cr, (-50, -190), (10, -270), (1, 1, 1), 14)
    elif name == 'cart':
        rrect(cr, -110, -60, 220, 90, 14); fs(cr, H('#4F7DB8'), 7)
        for i in range(4): rrect(cr, -90+i*48, -120, 34, 66, 9); fs(cr, H(('#F2C36B', '#E9837B', '#9FD6A8', '#C4A3E6')[i]), 4)
        for x in (-70, 70): ell(cr, x, 45, 24, 24); fs(cr, H('#2A2A34'), 5)
    elif name in ('chicken', 'rabbit'):
        body = H('#FFF7EA') if name == 'chicken' else H('#FFFFFF')
        ell(cr, 0, 10, 70, 58); fs(cr, body, 6); ell(cr, 42, -40, 40, 38); fs(cr, body, 6)
        if name == 'chicken':
            for dx in (30, 46, 60): ell(cr, dx, -80, 12, 13); fs(cr, H('#E5484D'), 4)
            poly(cr, [(76, -44), (104, -32), (76, -24)], H('#F5A623'), 4); poly(cr, [(-62, -10), (-104, -52), (-52, -36)], body, 5)
            for x in (-18, 20): _ln(cr, (x, 64), (x, 88), H('#F5A623'), 9)
        else:
            for dx, ang in ((28, -.25), (58, .25)):
                cr.save(); cr.translate(dx, -100); cr.rotate(ang); ell(cr, 0, 0, 13, 44); fs(cr, body, 5); ell(cr, 0, 2, 5, 30); fs(cr, H('#F7B6C2'), 0, stroke=False); cr.restore()
            ell(cr, -70, 8, 20, 20); fs(cr, body, 5)
        ell(cr, 52, -46, 6, 8); cr.set_source_rgb(*INK); cr.fill()
    elif name == 'fire':
        for col, k in (('#F25C2A', 1.0), ('#FF9A2E', .72), ('#FFE27A', .42)):
            cr.new_path(); cr.move_to(0, -120*k+40*(1-k)); cr.curve_to(70*k, -40*k, 66*k, 56, 0, 62); cr.curve_to(-66*k, 56, -70*k, -40*k, 0, -120*k+40*(1-k)); fs(cr, H(col), 3 if k == 1 else 0, stroke=k == 1)
        for d in (-1, 1): _ln(cr, (d*70, 70), (-d*40, 46), H('#6B4528'), 18)
    elif name == 'orb':
        g = cairo.RadialGradient(0, 0, 6, 0, 0, 80); g.add_color_stop_rgba(0, 1, .9, 1, 1); g.add_color_stop_rgba(.35, .65, .25, .9, 1); g.add_color_stop_rgba(1, .15, .02, .3, 0)
        cr.set_source(g); cr.arc(0, 0, 80, 0, math.tau); cr.fill()
    elif name == 'bigorb':
        cr.save(); cr.scale(3, 3); thing(cr, 'orb'); cr.restore()
    elif name == 'straw':
        for k in range(46):
            rnd = random.Random(k); x = rnd.uniform(-130, 130); _ln(cr, (x, 60), (x+rnd.uniform(-60, 60), rnd.uniform(-40, 30)), H(rnd.choice(('#E8C45A', '#D9AE3E', '#F4D97A'))), 9)
    elif name == 'heart':
        cr.new_path(); cr.move_to(0, 46); cr.curve_to(-92, -12, -54, -80, 0, -34); cr.curve_to(54, -80, 92, -12, 0, 46); fs(cr, H('#FF5C8A'), 7)
    elif name == 'goggles':
        rrect(cr, -70, -28, 140, 66, 24); fs(cr, H('#2A2448'), 6); rrect(cr, -56, -16, 112, 36, 14); fs(cr, H('#4FE0FF'), 3)
        for d in (-1, 1): _ln(cr, (d*70, 0), (d*102, -26), INK, 10)
    elif name == 'pot':
        rrect(cr, -56, -26, 112, 76, 20); fs(cr, H('#5A6070'), 6); rrect(cr, -66, -40, 132, 22, 10); fs(cr, H('#8A90A0'), 5)
        for d in (-24, 20): _ln(cr, (d, -48), (d+10, -84), (1, 1, 1), 7)
    elif name == 'mop':
        _ln(cr, (0, -160), (0, 40), INK, 18); _ln(cr, (0, -160), (0, 40), H('#B9824F'), 11)
        for k in range(-5, 6): _ln(cr, (0, 36), (k*13, 90), H('#E9E6F0'), 9)


def _wear(cr, name, x, y, s, t):
    """y = feet; offsets measured on the chibi rig (head centre about 3.55 R above feet)"""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    if name == 'glasses':
        for d in (-1, 1): rrect(cr, d*42-32, -420, 64, 52, 18); cr.set_source_rgba(.8, .92, 1, .18); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(7); cr.stroke()
        _ln(cr, (-10, -398), (10, -398), INK, 7)
    elif name == 'mask':
        rrect(cr, -66, -368, 132, 76, 26); fs(cr, H('#8FD0F0'), 6)
        for k in (-350, -332, -314): _ln(cr, (-52, k), (52, k), H('#5A9AC0'), 4)
        for d in (-1, 1): _ln(cr, (d*66, -352), (d*112, -390), INK, 4)
    elif name == 'box':
        cr.translate(0, -420); cr.scale(1.35, 1.35); thing(cr, 'box')
    elif name == 'crown':
        poly(cr, [(-60, -520), (-70, -600), (-30, -560), (0, -620), (30, -560), (70, -600), (60, -520)], H('#FFD83D'), 6); ell(cr, 0, -542, 12, 12); fs(cr, H('#E5484D'), 4)
    elif name == 'wig':
        for d in (-1, 1):
            for k in range(5):
                ell(cr, d*(128+k*5), -420+k*48, 34, 34); fs(cr, H('#9A9AA6'), 5)
        cr.new_path(); cr.arc(0, -470, 112, math.pi, math.tau); cr.close_path(); fs(cr, H('#A8A8B4'), 6)
    elif name == 'bandage':
        rrect(cr, -90, -488, 180, 34, 10); fs(cr, H('#FFF6EC'), 5); ell(cr, 30, -471, 10, 10); fs(cr, H('#E5484D'), 0, stroke=False)
    cr.restore()


def draw(S, st, X, t):
    """world objects, wearables, tags, projectiles, banners"""
    it = S['items']
    for name, x, y, s in st['items'].values():
        it.append((lambda cr, a, b, z, n=name: (cr.save(), cr.translate(a, b), cr.scale(z, z), thing(cr, n), cr.restore()), x, y, s))
    low = {}                                         # neighbours closer than 330 px: put one plate set lower
    prev = None
    for w in sorted(S['show'], key=lambda k: X.get(k, 0)):
        if w not in st['tag'] and w not in st['hp']: continue
        low[w] = 0 if prev is None or X[w]-X[prev] > 330 or low[prev] else 112
        prev = w
    for w in S['show']:
        x = X.get(w); dy = S['dy'].get(w, 0); off = low.get(w, 0)
        for name in st['wear'].get(w, ()):
            it.append((lambda cr, a, b, z, n=name: _wear(cr, n, a, b, z, t), x, FEET+dy, 1))
        for name, on in st['prop'].get(w, {}).items():
            if name in HELD:
                side = -1 if x > 960 else 1
                it.append((lambda cr, a, b, z, n=name: (cr.save(), cr.translate(a, b), cr.scale(z*.82, z*.82), thing(cr, n), cr.restore()), x+side*108, FEET-175+dy, 1))
        if w in st['tag']:
            def tag(cr, a, b, z, s=st['tag'][w], o=off):
                cr.save(); cr.select_font_face('Segoe UI', 0, 1); cr.set_font_size(38); tw = cr.text_extents(s).width+44; half = tw*z/2+10
                cr.translate(min(max(a, half), 1920-half), max(b, 44*z)+o*z); cr.scale(z, z)
                rrect(cr, -tw/2, -34, tw, 58, 20); cr.set_source_rgba(.14, .06, .2, .86); cr.fill_preserve(); cr.set_source_rgb(1, .8, .35); cr.set_line_width(4); cr.stroke()
                _txt(cr, 0, 9, s, 38, (1, 1, 1), lw=4); cr.restore()
            it.append((tag, x, FEET-650+dy, 1))
        if w in st['hp']:
            cur, mx = st['hp'][w]
            def bar(cr, a, b, z, c=cur, m=mx, o=off, top=(98 if w in st['tag'] else 34)):
                cr.save(); cr.translate(min(max(a, 100*z), 1920-100*z), max(b, top*z)+o*z); cr.scale(z, z); rrect(cr, -90, -14, 180, 30, 12); fs(cr, H('#2A1A30'), 5)
                if c > 0: rrect(cr, -84, -8, 168*min(1, c/m), 18, 8); fs(cr, H('#57D162' if c/m > .4 else '#E5484D'), 0, stroke=False)
                _txt(cr, 0, 8, f'{c}/{m}', 24, (1, 1, 1), lw=4); cr.restore()
            it.append((bar, x, FEET-598+dy, 1))
    for name, x0, y0, x1, y1, d, n, dt in st['throws']:
        rnd = random.Random(x0*7+x1)
        for i in range(n):
            u = (dt-i*.08)/d
            if not 0 <= u <= 1: continue
            jx = rnd.uniform(-260, 260) if n > 1 else 0
            x = x0+(x1-x0)*u+jx; y = y0+(y1-y0)*u-(0 if n > 1 else 150*math.sin(math.pi*u))
            it.append((lambda cr, a, b, z, nm=name, r=u: (cr.save(), cr.translate(a, b), cr.scale(z*.8, z*.8), cr.rotate(r*5 if nm not in ('orb', 'bigorb', 'heart') else 0), thing(cr, nm), cr.restore()), x, y, 1))
    scr = S['screen']
    if st['skill']:
        text, dt = st['skill']
        def banner(cr, s=text, d=dt):
            k = min(1.0, d/.15, (1.8-d)/.2); rnd = random.Random(int(d*24))
            for _ in range(60):
                a = rnd.uniform(0, math.tau); r0 = rnd.uniform(620, 820); _ln(cr, (960+math.cos(a)*r0, 540+math.sin(a)*r0*.62), (960+math.cos(a)*1300, 540+math.sin(a)*1300*.62), (1, 1, 1), rnd.uniform(2, 7))
            cr.save(); cr.translate(960-(1-k)*1400, 190); cr.rotate(-.04)
            rrect(cr, -900, -70, 1800, 140, 20); cr.set_source_rgba(.35, .04, .45, .9); cr.fill_preserve(); cr.set_source_rgb(1, .82, .3); cr.set_line_width(8); cr.stroke()
            _txt(cr, 0, 30, s, 82, (1, .95, .6), lw=14); cr.restore()
        scr.append(banner)
    if st['hud']:
        def hud(cr, s=st['hud']):
            cr.select_font_face('Segoe UI', 0, 1); cr.set_font_size(46); tw = cr.text_extents(s).width+70
            rrect(cr, 40, 36, tw, 84, 26); cr.set_source_rgba(.12, .05, .18, .85); cr.fill_preserve(); cr.set_source_rgb(1, .55, .72); cr.set_line_width(5); cr.stroke()
            _txt(cr, 40+tw/2, 94, s, 46, (1, 1, 1), lw=4)
        scr.append(hud)


def sfx(a, t0, cmd, x):
    if cmd == 'skill': a.boom(t0+.1, .5); a.swoosh(t0, .5, .22)
    elif cmd == 'jump': a.swoosh(t0, .4, .14); a.punch(t0+float(x[3]), .35, .6)
    elif cmd == 'throw':
        a.swoosh(t0, .35, .16)
        if x[0] in ('orb', 'bigorb'): a.boom(t0+float(x[5]), .6)
        else: a.punch(t0+float(x[5]), .5, .7)
    elif cmd == 'hp': a.beep(t0, 420, .18, .18); a.beep(t0+.14, 300, .2, .16)
    elif cmd == 'tag' and x[1] != '-': a.ping(t0, .1)
    elif cmd == 'item': a.beep(t0, 900, .08, .08)
