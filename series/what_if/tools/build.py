"""Render one What If scene.  env WI_EP=ep01 WI_SC=0, then:
  python build.py audio | info | test t1 t2 ... | 0 99999"""
import os, sys, pathlib, math, random
os.environ['TDK_SERIES'] = 'what_if'
HERE = pathlib.Path(__file__).resolve().parent
for _a in HERE.parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
sys.path.insert(0, str(HERE))
import paths, wi
import cairo
import lighting, dialogue, director, play, playaudio, envfx
import numpy as np
from PIL import Image
import fast, fx
fast.install()
from chibi import H, sh, ell, rrect, poly, fs, stroke_curve, INK
from dialogue import ease, lerp, walk
from characters import main as peter_fn, crush, bestie, gamer, rival, side

EP = os.environ.get('WI_EP', 'ep01'); SCI = int(os.environ.get('WI_SC', '0'))
TITLE, SCENES = wi.parse(EP); SC = SCENES[SCI]; D = wi.scene_dir(EP, SCI)
FEET = 930; R = 122
FN = dict(peter=peter_fn, mia=crush, bella=bestie, yuki=gamer, vivian=rival, sophie=side)
dialogue.SUBCOL.update(nar=(255, 236, 150), peter=(150, 230, 90), mia=(255, 160, 200), bella=(255, 205, 80), yuki=(205, 160, 255), vivian=(255, 120, 170), sophie=(255, 185, 120),
                    teacher=(170, 200, 255), mom=(255, 175, 120), other=(200, 240, 170), sys=(90, 235, 255))
envfx.MOOD.update(yard=('day', False, 'leaf'), garden=('sunset', False, 'leaf'), rooftop=('sunset', False, 'leaf'), village=('day', False, 'leaf'), cafe=('indoor', False, None), dorm=('indoor', False, None), dorm_night=('indoor', False, None))
envfx.MOOD.update({n: ('indoor', False, None) for n in ('mia_room', 'classroom', 'hallway', 'lab', 'infirmary', 'canteen', 'yuki_room', 'dungeon', 'castle')})
playaudio.AMB.update(mia_room='room', classroom='room', hallway='day', rooftop='dusk', lab='dusk', infirmary='room', canteen='room', yuki_room='room', village='day', dungeon='dusk', castle='dusk')
playaudio.AMB.update(yard='day', garden='day', cafe='room', dorm='room', dorm_night='dusk')
LISTEN = dict(rage='shock', panic='confused', shock='confused', smug='deadpan', scheme='confused', joy='joy', plead='neutral', sad='neutral', dizzy='shock')
BEAT = dict(card=1.5, title=2.6, rewind=1.0, black=.9)

# ---------------------------------------------------------------- script -> timeline
LINES, KIND, head, tail, after, events = [], {}, [('open', .5)], [('end', .7)], {}, []
anchor, nb, last_line = 'open', 0, None
for x in SC['seq']:
    if x[0] == 'line':
        _, lid, who, kind, text = x
        LINES.append((lid, who, text, None, .2)); KIND[lid] = (kind, LISTEN.get(kind, 'neutral')); anchor = last_line = lid
        continue
    cmd, a = x[1], x[2]
    dur = float(a[0]) if cmd == 'beat' else BEAT.get(cmd)
    events.append((anchor, cmd, a))
    if dur:
        nb += 1; bid = f'b{nb}'
        (after.setdefault(last_line, []) if last_line else head).append((bid, dur)); events[-1] = (bid, cmd, a); anchor = bid

# ---------------------------------------------------------------- state at time t (pure function, safe for resume)
_EV = None


def timed(TL):
    global _EV
    if _EV is None:
        _EV = []
        for an, cmd, a in events:
            t0 = TL.SCHED[an][0] if an[0] == 'b' else (0.0 if an == 'open' else TL.SCHED[an][1])
            _EV.append((t0, cmd, a))
    return _EV


def state(TL, t):
    st = dict(show=set(SC['cast']), x=dict(SC['cast']), pose={}, prop={}, move={}, rain=None, sepia=False, pole=False, card=None, title=None, rewind=None, black=None, flash=None, shake=None)
    fx.init(st)
    for t0, cmd, a in timed(TL):
        if t0 > t+1e-6: break
        if cmd == 'hide': st['show'].discard(a[0])
        elif cmd == 'show': st['show'].add(a[0])          # reappear on the spot (no walk-in)
        elif cmd in ('enter', 'exit'):
            w = a[0]; home = st['x'][w]; off = 2140 if home > 960 else -220
            u = (t-t0)/.85
            if cmd == 'enter': st['show'].add(w)
            if u < 1: st['move'][w] = (off, home, u) if cmd == 'enter' else (home, off, u)
            elif cmd == 'exit': st['show'].discard(w)
        elif cmd == 'pose':
            if len(a) < 3 or t-t0 < float(a[2]): st['pose'][a[0]] = a[1]
            else: st['pose'].pop(a[0], None)
        elif cmd == 'pos': w, v = a[0].split('='); st['x'][w] = int(v)
        elif cmd == 'prop':
            if a[0] == 'pole': st['pole'] = True
            elif a[0] == 'pajama': st['prop'].setdefault(a[1], {})['pajama'] = True
            else: st['prop'].setdefault(a[1], {})[a[0]] = a[2] if len(a) > 2 else True
        elif cmd == 'unprop':
            if a[0] == 'pole': st['pole'] = False
            for p in st['prop'].values(): p.pop(a[0], None)
        elif cmd == 'rain': st['rain'] = t0 if a[0] == 'on' else None
        elif cmd == 'sepia': st['sepia'] = a[0] == 'on'
        elif cmd == 'card' and t-t0 < 1.5: st['card'] = (' '.join(a), t-t0)
        elif cmd == 'title' and t-t0 < 2.6: st['title'] = t-t0
        elif cmd == 'rewind' and t-t0 < 1.0: st['rewind'] = t-t0
        elif cmd == 'black': st['black'] = t-t0
        elif cmd == 'flash' and t-t0 < .35: st['flash'] = t-t0
        elif cmd == 'shake' and t-t0 < .6: st['shake'] = t-t0
        elif cmd == 'sfx' and a[0] == 'thunder' and t-t0 < .3: st['flash'] = t-t0
        else: fx.apply(st, cmd, a, t-t0)
    return st


# ---------------------------------------------------------------- props (world space: x, y = feet ; s = zoom)
def _ln(cr, a, b, col, w):
    cr.new_path(); cr.move_to(*a); cr.line_to(*b); cr.set_source_rgb(*col); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()


def p_flowers(cr, x, y, s, side, broken):
    cr.save(); cr.translate(x+side*96*s, y-168*s); cr.scale(s*1.15, s*1.15); cr.rotate(side*(2.2 if broken else .22))
    for a in (-1.0, -.55, .55, 1.0):                                   # leaves behind the blooms
        cr.save(); cr.translate(0, -46); cr.rotate(-math.pi/2+a); ell(cr, 44, 0, 30, 12); fs(cr, H('#4E9A45'), 4); cr.restore()
    for k, (dx, dy) in enumerate(((-34, -66), (34, -68), (0, -92), (-14, -54), (20, -50))):
        col = H(('#E5484D', '#F2657A', '#D93B52')[k % 3]); ell(cr, dx, dy, 24, 22); fs(cr, col, 4.5)
        for r_, a0 in ((15, 0), (9, 2.4), (4, 4.6)):                    # rose spiral
            cr.new_path(); cr.arc(dx, dy, r_, a0, a0+4.2); cr.set_source_rgb(*sh(col, .62)); cr.set_line_width(3.5); cr.stroke()
    poly(cr, [(-48, -46), (-6, -30), (0, 48)], H('#FBE4C4'), 4.5); poly(cr, [(48, -46), (6, -30), (0, 48)], H('#FFF1D6'), 4.5)
    poly(cr, [(-24, -34), (24, -34), (0, 48)], H('#FFF8EA'), 4.5)
    for d in (-1, 1): ell(cr, d*15, 8, 15, 9, d*.5); fs(cr, H('#F27BA5'), 3.5)
    ell(cr, 0, 8, 7, 7); fs(cr, H('#D9517E'), 3.5)
    cr.restore()


def p_umbrella(cr, x, y, s, side, opened):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    if opened:
        cx, cy = side*105, -590
        _ln(cr, (side*88, -170), (cx, cy), INK, 15); _ln(cr, (side*88, -170), (cx, cy), H('#C9CCD6'), 8)
        def dome():
            cr.new_path(); cr.move_to(cx-200, cy+44); cr.curve_to(cx-185, cy-135, cx+185, cy-135, cx+200, cy+44)
            for k in range(4):
                x1 = cx+200-(k+1)*100; cr.curve_to(x1+72, cy+6, x1+28, cy+6, x1, cy+44)
            cr.close_path()
        dome(); g = cairo.LinearGradient(cx-200, cy-90, cx+200, cy+40); g.add_color_stop_rgb(0, *H('#FF9CC0')); g.add_color_stop_rgb(1, *H('#D9558A'))
        cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(7); cr.stroke()
        for k in (-100, 0, 100):
            cr.new_path(); cr.move_to(cx, cy-90); cr.curve_to(cx+k*.6, cy-70, cx+k*.95, cy-30, cx+k, cy+44); cr.set_source_rgb(*H('#B8416F')); cr.set_line_width(4); cr.stroke()
        ell(cr, cx, cy-94, 10, 13); fs(cr, H('#B8416F'), 4)
    else:
        hx, hy = side*92, -172
        cr.translate(hx, hy); cr.rotate(-side*.32)
        cr.new_path(); cr.arc(side*14, -22, 14, 0 if side < 0 else math.pi, math.pi if side < 0 else 2*math.pi); cr.set_source_rgb(*INK); cr.set_line_width(14); cr.stroke()
        _ln(cr, (0, -22), (0, 6), INK, 14)
        poly(cr, [(-20, 0), (20, 0), (30, 46), (4, 150), (-4, 150), (-30, 46)], H('#F27BA5'), 6)
        for dx in (-13, 6): _ln(cr, (dx, 6), (dx*.3, 140), H('#C2517E'), 4)
        rrect(cr, -25, 40, 50, 13, 5); fs(cr, H('#FFF1D6'), 4)
        _ln(cr, (0, 150), (0, 172), INK, 8)
    cr.restore()


def p_nightcap(cr, x, y, s):
    cr.save(); cr.translate(x, y-482*s); cr.scale(s, s)
    cr.new_path(); cr.move_to(-90, 20); cr.curve_to(-60, -100, 60, -120, 150, -20); cr.curve_to(90, -40, 70, 0, 90, 20); cr.close_path(); fs(cr, H('#8EC7F0'), 7)
    ell(cr, 152, -18, 24, 24); fs(cr, H('#FFFFFF'), 6)
    ell(cr, -5, -30, 24, 18); fs(cr, H('#FFD83D'), 4); ell(cr, 16, -48, 13, 12); fs(cr, H('#FFD83D'), 4); poly(cr, [(27, -50), (44, -45), (27, -40)], H('#F5852B'), 3)
    cr.restore()


def p_guitar(cr, x, y, s):
    cr.save(); cr.translate(x, y-175*s); cr.scale(s, s); cr.rotate(-.55)
    _ln(cr, (0, 0), (170, 0), INK, 30); _ln(cr, (0, 0), (170, 0), H('#8A5A36'), 20)
    ell(cr, -55, 0, 62, 55); fs(cr, H('#E0A254'), 7); ell(cr, 18, 0, 44, 40); fs(cr, H('#E0A254'), 7); ell(cr, -30, 0, 20, 20); fs(cr, H('#5A3A24'), 4)
    for k in (-7, 0, 7): _ln(cr, (-80, k), (175, k*.5), H('#F4F1EA'), 2)
    cr.restore()


def p_notebook(cr, x, y, s, side):
    cr.save(); cr.translate(x+side*95*s, y-185*s); cr.scale(s, s); cr.rotate(side*.2)
    rrect(cr, -42, -52, 84, 104, 8); fs(cr, H('#4A7FC1'), 6); rrect(cr, -28, -36, 56, 26, 4); fs(cr, H('#FFF6E2'), 3); cr.restore()


def p_plant(cr, x, y, s, side):
    cr.save(); cr.translate(x+side*105*s, y-160*s); cr.scale(s, s)
    for k in range(-2, 3):
        cr.save(); cr.translate(0, -34); cr.rotate(-math.pi/2+k*.45); ell(cr, 36, 0, 36, 15); fs(cr, H('#62B04B'), 4); cr.restore()
    poly(cr, [(-42, -36), (42, -36), (30, 36), (-30, 36)], H('#C9704A'), 6); cr.restore()


def p_pole(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    rrect(cr, -28, -760, 56, 770, 14); fs(cr, H('#8E8A86'), 7)
    for h in (-700, -640): rrect(cr, -90, h, 180, 20, 6); fs(cr, H('#6B5A4A'), 5)
    cr.restore()


# ---------------------------------------------------------------- screen overlays
def o_rain(t):
    def f(cr):
        cr.rectangle(0, 0, 1920, 1080); cr.set_source_rgba(.14, .2, .36, .26); cr.fill()
        rnd = random.Random(5)
        for i in range(260):
            x0, y0, v, L = rnd.random()*2200, rnd.random()*1180, rnd.uniform(1500, 2100), rnd.uniform(28, 62)
            y = (y0+t*v) % 1180-60; x = (x0-t*v*.18) % 2200-100
            _ln(cr, (x, y), (x-L*.18, y+L), (.82, .9, 1), 2.2)
    return f


def _txt(cr, x, y, s, size, col, outline=(.12, .06, .1), lw=12):
    cr.select_font_face('Segoe UI', 0, 1); cr.set_font_size(size); cr.new_path(); cr.move_to(x-cr.text_extents(s).width/2, y); cr.text_path(s)
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_source_rgb(*outline); cr.set_line_width(lw); cr.stroke_preserve(); cr.set_source_rgb(*col); cr.fill()


def o_card(text, u):
    def f(cr):
        k = min(1.0, u/.18, (1.5-u)/.2); w = 260+len(text)*36
        cr.translate(960, 170); cr.scale(max(.01, ease(k)), max(.01, ease(k))); cr.rotate(-.04)
        rrect(cr, -w/2, -80, w, 160, 26); cr.set_source_rgb(1, .97, .9); cr.fill_preserve(); cr.set_source_rgb(.12, .06, .1); cr.set_line_width(9); cr.stroke()
        rrect(cr, -w/2, -80, w, 36, 18); cr.set_source_rgb(.88, .25, .35); cr.fill()
        _txt(cr, 0, 46, text, 68, (.2, .1, .16), (1, 1, 1), 4)
    return f


def o_title(u):
    def f(cr):
        a = min(1.0, u/.25, (2.6-u)/.35)
        if a <= 0: return
        cr.push_group()
        cr.rectangle(0, 0, 1920, 330); g = cairo.LinearGradient(0, 0, 0, 330); g.add_color_stop_rgba(0, .1, .02, .12, .85); g.add_color_stop_rgba(1, .1, .02, .12, 0); cr.set_source(g); cr.fill()
        words = TITLE.split(); rows = [' '.join(words[:len(words)//2]), ' '.join(words[len(words)//2:])]
        for i, row in enumerate(rows): _txt(cr, 960, 105+i*100, row, 82, (1, .86, .35) if i else (1, 1, 1), lw=18)
        cr.pop_group_to_source(); cr.paint_with_alpha(a)
    return f


def o_rewind(u):
    def f(cr):
        a = math.sin(math.pi*min(1, u/1.0))
        cr.rectangle(0, 0, 1920, 1080); cr.set_source_rgba(.25, .2, .6, .5*a); cr.fill()
        rnd = random.Random(int(u*24))
        for y in range(0, 1080, 12):
            cr.rectangle(0, y, 1920, 3); cr.set_source_rgba(0, 0, 0, .22*a); cr.fill()
        for _ in range(16):
            cr.rectangle(rnd.uniform(-200, 1700), rnd.uniform(0, 1080), rnd.uniform(200, 900), rnd.uniform(3, 16)); cr.set_source_rgba(.8, .95, 1, .5*a); cr.fill()
        for dx in (-90, 90): poly(cr, [(960+dx-80, 540), (960+dx+80, 440), (960+dx+80, 640)], (1, 1, 1), 10)
        _txt(cr, 960, 770, 'TUA LẠI', 74, (1, 1, 1))
    return f


def o_sepia(cr):
    cr.rectangle(0, 0, 1920, 1080); cr.set_source_rgba(.55, .38, .16, .42); cr.fill()
    g = cairo.RadialGradient(960, 540, 420, 960, 540, 1150); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, .12, .06, 0, .75)
    cr.rectangle(0, 0, 1920, 1080); cr.set_source(g); cr.fill()
    _txt(cr, 960, 110, 'HỒI TƯỞNG', 52, (1, .93, .75))


def o_black(u):
    def f(cr):
        cr.rectangle(0, 0, 1920, 1080); cr.set_source_rgba(.02, .01, .04, ease(min(1, u/.6))); cr.fill()
    return f


def spread(st, gap=270):
    """big hair sprites: standing characters never hide each other"""
    ws = sorted((w for w in st['show'] if w not in st['move'] and not st['hops'].get(w, (0, 0, 0))[2]), key=lambda w: st['x'][w])
    for _ in range(3):
        for a, b in zip(ws, ws[1:]):
            d = gap-(st['x'][b]-st['x'][a])
            if d > 0: st['x'][a] -= d/2; st['x'][b] += d/2


# ---------------------------------------------------------------- stage hook
def stage(S, t, TL, u):
    st = state(TL, t)
    S['show'] = set(st['show'])
    if st['bg']: S['bg'] = st['bg']
    spread(st)
    X = S.setdefault('x', {}); X.clear(); X.update(st['x'])
    director.cam(S, TL, t, {w: st['x'][w] for w in S['show']}, z0=1.3, fy=665)
    S['zoom'] = min(S['zoom'], 1.55)                     # keep hands, hair and props readable
    S['focus'] = (S['focus'][0], max(S['focus'][1], 650))
    for w, props in st['prop'].items():                  # hands stay with the prop: no big gestures while holding something
        if w in S['show'] and set(props) & ({'flowers', 'umbrella', 'guitar', 'notebook', 'plant'} | fx.HELD):
            ex = S.setdefault('ex', {}).setdefault(w, {}); ex['pose'] = 'stand'; ex.pop('pose_mix', None)
    for w, p in st['pose'].items():
        if w not in S['show']: continue
        S['base'][w] = dict(pose=p, eyes='x', mouth='vO') if p == 'fall' else dict(pose=p)
        ex = S.setdefault('ex', {}).setdefault(w, {}); ex['pose'] = p; ex.pop('pose_mix', None)
    for w, (x0, x1, uu) in st['move'].items():
        X[w] = lerp(x0, x1, ease(uu)); ex = S.setdefault('ex', {}).setdefault(w, {}); ex['pose'] = walk(t, 7); ex.pop('pose_mix', None)
    if st['shake'] is not None: S['shake'] = 14*(1-st['shake']/.6)
    if st['flash'] is not None: S['flash'] = .85*(1-st['flash']/.35)
    xs = [X[w] for w in S['show']] or [960]; mid = sum(xs)/len(xs)
    for w, props in st['prop'].items():
        if w not in S['show']: continue
        x = X[w]; side = 1 if mid >= x else -1; dy = S['dy'].get(w, 0); it = S['items']
        for name, val in props.items():
            if name == 'flowers': it.append((lambda cr, a, b, s, d=side, br=(val == 'broken'): p_flowers(cr, a, b, s, d, br), x, FEET+dy, 1))
            elif name == 'umbrella': it.append((lambda cr, a, b, s, d=side, op=(val == 'open'): p_umbrella(cr, a, b, s, d, op), x, FEET+dy, 1))
            elif name == 'pajama': it.append((p_nightcap, x, FEET+dy, 1))
            elif name == 'guitar': it.append((p_guitar, x, FEET+dy, 1))
            elif name == 'notebook': it.append((lambda cr, a, b, s, d=side: p_notebook(cr, a, b, s, d), x, FEET+dy, 1))
            elif name == 'plant': it.append((lambda cr, a, b, s, d=side: p_plant(cr, a, b, s, d), x, FEET+dy, 1))
    if st['pole']: S['items'].append((p_pole, 1640, FEET+20, 1))
    for w, (dy, walking, hop) in st['hops'].items():
        S['dy'][w] = S['dy'].get(w, 0)+dy
        if walking or hop:
            ex = S.setdefault('ex', {}).setdefault(w, {}); ex['pose'] = walk(t, 7) if walking else 'cheer'; ex.pop('pose_mix', None)
    fx.draw(S, st, X, t)
    scr = S['screen']
    if st['rain'] is not None: scr.append(o_rain(t))
    if st['sepia']: scr.append(o_sepia)
    if st['rewind'] is not None:
        scr.append(o_rewind(st['rewind'])); S['aberr'] = 14*math.sin(math.pi*st['rewind']); S['zoom'] = 1.12
    if st['card']: scr.append(o_card(*st['card']))
    if st['title'] is not None: scr.append(o_title(st['title']))
    if st['black'] is not None: scr.append(o_black(st['black']))
    if SCI == len(SCENES)-1 and t > TL.END_T-.6: S['fade'] = ease((t-TL.END_T+.6)/.6)


def sfx(a, S):
    TL = NS['TL']; END = a.END
    rain_on = None
    for t0, cmd, x in timed(TL):
        if cmd == 'sfx':
            k = x[0]
            if k == 'thunder': a.boom(t0, .8); a.punch(t0, .5, 1.6)
            elif k == 'alarm':
                for i in range(6): a.beep(t0+i*.2, 1500 if i % 2 else 1150, .12, .22)
            elif k == 'door': a.punch(t0, .7, .8); a.swoosh(t0+.05, .3, .14)
            elif k == 'thud': a.punch(t0+.05, .6, 1.2)
            elif k == 'ping': a.ping(t0, .22)
            elif k == 'chime': a.bell(t0, .18); a.ping(t0+.1, .15)
            elif k == 'whoosh': a.whoosh(t0, .7, .2)
            elif k == 'splash': a.whoosh(t0, .8, .3); a.punch(t0, .4, .6)
            elif k == 'snap': a.beep(t0, 330, .35, .4); a.punch(t0+.12, .5, .5)
            elif k == 'boing':
                import numpy as np
                s = np.arange(int(.4*48000))/48000; a.add((np.sin(2*np.pi*(220+260*np.abs(np.sin(s*22)))*s)*np.exp(-s*6)*.3).astype('float32'), t0)
        elif cmd == 'rewind':
            for i in range(10): a.beep(t0+i*.08, 1700-i*110, .06, .14)
            a.swoosh(t0, .9, .2)
        elif cmd == 'card': a.ping(t0, .14)
        elif cmd in ('skill', 'jump', 'throw', 'hp', 'tag', 'item'): fx.sfx(a, t0, cmd, x)
        elif cmd == 'enter': a.swoosh(t0, .35, .1)
        elif cmd == 'rain':
            if x[0] == 'on': rain_on = t0
            elif rain_on is not None: _rain(a, rain_on, t0); rain_on = None
    if rain_on is not None: _rain(a, rain_on, END-.2)


def _rain(a, t0, t1):
    import numpy as np
    n = int((t1-t0)*48000)
    if n <= 0: return
    x = np.random.default_rng(2).normal(0, 1, n).astype('float32'); x = np.convolve(x, np.ones(5)/5, 'same').astype('float32')
    f = int(min(.5, (t1-t0)/3)*48000); env = np.ones(n, 'float32')
    if f: env[:f] = np.linspace(0, 1, f); env[-f:] = np.linspace(1, 0, f)
    a.add(x*env*.09, t0)


def render(i):
    """play.render with fast PNG compression (module level: Windows spawn)"""
    p = f'{play._FR}/{i:05d}.png'
    if not (os.path.exists(p) and os.path.getsize(p) > 5000):
        Image.fromarray((play._FRAME(i/24)*255).astype(np.uint8)).save(p, compress_level=1)
    return i


NS = None
if (D/'audio'/'dur.json').exists():
    cast = {w: dict(fn=FN[w], x=x, R=R, pose='stand') for w, x in SC['cast'].items()}
    NS = play.run(dict(dir=D, ep=EP, sc=f's{SCI:02d}', bg=SC['bg'], feet=FEET, LINES=LINES, KIND=KIND, cast=cast, head=head, tail=tail, beats_after=after, stage=stage))
    NS['render'] = render
    NS['TL'].sub_image = lambda t: None      # no subtitles (user, 2026-12-27); delete this line to bring them back

if __name__ == '__main__':
    if sys.argv[1] == 'audio':
        playaudio.mix(NS, D, sfx=sfx, bpm=92 if SC['bg'] != 'dorm_night' else 70, seed=SCI+3)
    else:
        play.main(NS)
