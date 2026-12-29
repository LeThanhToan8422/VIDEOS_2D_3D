"""Exaggerated cartoon acting: expression kinds, speech squash&stretch, head wobble, gesture cycling, emote FX, camera punch."""
import math, numpy as np, cairo, cv2, wave
from chibi import H, ell, poly, fs, stroke_curve
def envelope(path, fps=24):
    w = wave.open(path); n = w.getnframes(); sr = w.getframerate(); d = np.frombuffer(w.readframes(n), np.int16).astype(np.float32)/32768
    h = int(sr/fps); k = len(d)//h; r = np.sqrt((d[:k*h].reshape(k, h)**2).mean(1)); r = r/max(r.max(), 1e-4)
    return np.convolve(r, [.25, .5, .25], 'same')
KINDS = {
 'shock':   dict(eyes='shock', mouth='vO', brow=(.6, -1.0), sweat=2, gest=['headhold', 'shrug'], fx=['burst', 'drops'], shake=2.5, punch=.10, wob=.16),
 'panic':   dict(eyes='shock', mouth='vA', brow=(.6, -1.0), sweat=2, gest=['headhold', 'cheer', 'tantrum'], fx=['drops', 'exclaim'], shake=5, punch=.10, wob=.22),
 'rage':    dict(eyes='angry', mouth='vA', brow=(.6, 1.4), fang=True, gest=['tantrum', 'point', 'hips'], fx=['vein', 'steam'], shake=4, punch=.12, wob=.2),
 'smug':    dict(eyes='smug', mouth='smirk', brow=(.1, 1.0), gest=['cross', 'hips', 'point'], fx=['sparkle'], shake=0, punch=.05, wob=.1),
 'scheme':  dict(eyes='smug', mouth='grin', brow=(.1, 1.2), gest=['point', 'cross', 'hips'], fx=['sparkle'], shake=0, punch=.06, wob=.12),
 'joy':     dict(eyes='happy', mouth='grin', brow=(.3, .8), blush=True, gest=['cheer', 'shrug'], fx=['sparkle'], shake=0, punch=.08, wob=.14),
 'plead':   dict(eyes='open', mouth='vA', brow=(.7, .9), blush=True, sweat=1, gest=['pray'], fx=['drops'], shake=0, punch=.04, wob=.12),
 'confused': dict(eyes='open', mouth='vE', brow=(.5, -.2), gest=['shrug', 'point'], fx=['question'], shake=0, punch=.05, wob=.14),
 'deadpan': dict(eyes='dots', mouth='flat', brow=(0, 0), sweat=1, gest=['stand'], fx=['gloom'], shake=0, punch=0, wob=.04),
 'sad':     dict(eyes='closed', mouth='frown', brow=(.5, -.9), sweat=1, gest=['headhold', 'shrug'], fx=['gloom'], shake=0, punch=.03, wob=.1),
 'dizzy':   dict(eyes='x', mouth='wavy', brow=(.3, -.4), gest=['stand'], fx=['dizzy'], shake=0, punch=0, wob=.2),
 'neutral': dict(eyes='open', mouth='smile', brow=(.1, .1), gest=['stand'], fx=[], shake=0, punch=0, wob=.06),
 'sys':     dict(eyes='open', mouth='flat', brow=(0, 0), gest=['stand'], fx=[], shake=0, punch=0, wob=0),
}
def perform(kind, t, speaking, env, base, word_idx=0, tl_t=0.0):
    """returns (expression dict, fx list, shake px, camera punch factor)"""
    K = KINDS[kind]; e = dict(base)
    for k in ('eyes', 'brow', 'sweat', 'fang', 'blush'):
        if k in K and (k not in base or base.get('_force')): e[k] = K[k]
    if 'mouth' not in base or base['mouth'] in ('flat',): e['mouth'] = base.get('mouth', K['mouth'])
    e.setdefault('mouth', K['mouth'])
    # pose: gestures cycle while speaking (only when staging left it at a neutral pose)
    if speaking and base.get('pose', 'stand') in ('stand', 'hips', 'shrug') and K['gest']:
        e['pose'] = K['gest'][word_idx % len(K['gest'])]
    a = float(env) if speaking else 0.0
    e['sy'] = 1+.11*a+.012*math.sin(t*3.1); e['sx'] = 1-.05*a
    e['ht'] = K['wob']*math.sin(t*8.5)*(.3+a) if speaking else .03*math.sin(t*2.3)
    return e, K['fx'], K['shake']*(1.0 if speaking else .5), K['punch']
# ---------------------------------------------------------------- FX shapes (cairo, screen coords, s = size)
def fx_draw(cr, kind, x, y, s, t):
    cr.save(); cr.translate(x, y)
    if kind == 'exclaim':
        p = 1+.18*math.sin(t*16); cr.scale(s*p, s*p); cr.translate(95, -120)
        poly(cr, [(-14, -50), (14, -50), (8, 12), (-8, 12)], H('#E8242B'), 5); ell(cr, 0, 32, 10, 10); fs(cr, H('#E8242B'), 5)
    elif kind == 'question':
        cr.scale(s, s); cr.translate(-95, -130); cr.rotate(.2*math.sin(t*6)); cr.select_font_face('Verdana', 0, 1); cr.set_font_size(110)
        cr.set_source_rgb(.1, .05, .05); cr.move_to(-4, 4); cr.text_path('?'); cr.set_line_width(14); cr.stroke_preserve(); cr.set_source_rgb(1, .85, .2); cr.fill()
    elif kind == 'vein':
        cr.scale(s, s); cr.translate(70, -95); p = 1+.12*math.sin(t*14); cr.scale(p, p)
        for dx, dy, a1, a2 in ((-14, -12, math.pi*1.0, math.pi*1.5), (14, -12, math.pi*1.5, math.pi*2.0), (-14, 12, math.pi*.5, math.pi*1.0), (14, 12, 0, math.pi*.5)):
            cr.new_path(); cr.arc(dx, dy, 14, a1, a2); cr.set_source_rgb(.1, .0, .0); cr.set_line_width(13); cr.stroke_preserve(); cr.set_source_rgb(.9, .1, .1); cr.set_line_width(7); cr.stroke()
    elif kind == 'steam':
        cr.scale(s, s)
        for sd in (-1, 1):
            for k in range(3):
                u = ((t*1.6+k/3) % 1); ell(cr, sd*(165+u*55), -70-u*90, 12+u*18, 12+u*18); cr.set_source_rgba(1, 1, 1, .75*(1-u)); cr.fill()
    elif kind == 'drops':
        cr.scale(s, s)
        for k in range(4):
            u = ((t*1.8+k*.27) % 1); ang = -2.3+k*.55; r0 = 110+u*70
            dx, dy = math.cos(ang)*r0, math.sin(ang)*r0+u*u*60
            cr.new_path(); cr.move_to(dx, dy-14); cr.curve_to(dx+10, dy, dx+9, dy+11, dx, dy+11); cr.curve_to(dx-9, dy+11, dx-10, dy, dx, dy-14)
            cr.set_source_rgba(.55, .85, 1, 1-u); cr.fill_preserve(); cr.set_source_rgba(.1, .2, .4, 1-u); cr.set_line_width(3); cr.stroke()
    elif kind == 'sparkle':
        cr.scale(s, s)
        for k, (dx, dy) in enumerate(((-105, -105), (110, -80), (-120, -10), (100, 20))):
            u = .5+.5*math.sin(t*7+k*1.9); r = 8+22*u; cr.new_path()
            for q in range(8): a = q*math.pi/4; rr = r if q % 2 == 0 else r*.35; (cr.move_to if q == 0 else cr.line_to)(dx+math.cos(a)*rr, dy+math.sin(a)*rr)
            cr.close_path(); cr.set_source_rgba(1, .95, .45, .6+.4*u); cr.fill_preserve(); cr.set_source_rgba(.4, .2, 0, .8); cr.set_line_width(2); cr.stroke()
    elif kind == 'gloom':
        cr.scale(s, s)
        for k in range(6): x0 = -70+k*28; cr.new_path(); cr.move_to(x0, -130); cr.line_to(x0+4, -70-10*(k % 2)); cr.set_source_rgba(.25, .2, .45, .8); cr.set_line_width(8); cr.stroke()
    elif kind == 'dizzy':
        cr.scale(s, s)
        for k in range(3):
            a = t*5+k*2.09; ell(cr, math.cos(a)*70, -150+math.sin(a)*18, 12, 12); cr.set_source_rgb(1, .9, .2); cr.fill_preserve(); cr.set_source_rgb(.3, .15, 0); cr.set_line_width(3); cr.stroke()
    elif kind == 'burst':
        cr.scale(s, s); p = .5+.5*math.sin(t*20)
        for k in range(14):
            a = k*math.pi*2/14+.1; r0, r1 = 170+10*p, 235+25*p*(k % 2); cr.new_path(); cr.move_to(math.cos(a)*r0, math.sin(a)*r0-10); cr.line_to(math.cos(a)*r1, math.sin(a)*r1-10)
            cr.set_source_rgb(.1, .05, .05); cr.set_line_width(9); cr.stroke_preserve(); cr.set_source_rgb(1, .95, .5); cr.set_line_width(4); cr.stroke()
    cr.restore()

# ---------------------------------------------------------------- screen-space helpers shared by scenes
W, HH = 1920, 1080
def _pixels(sf):
    """(rgb, alpha) cả khung, nhưng chỉ đổi số trong vùng có nét vẽ"""
    sf.flush(); raw = np.frombuffer(sf.get_data(), np.uint8).reshape(HH, W, 4)
    rgb = np.zeros((HH, W, 3), np.float32); al = np.zeros((HH, W, 1), np.float32)
    x, y, w, h = cv2.boundingRect(raw[..., 3])
    if w and h:
        a = raw[y:y+h, x:x+w].astype(np.float32)/255; k = a[..., 3:4]
        rgb[y:y+h, x:x+w] = np.where(k > 1e-4, a[..., [2, 1, 0]]/np.maximum(k, 1e-4), 0); al[y:y+h, x:x+w] = k
    return rgb, al
def overlay_world(items, zoom, focus, pan=0):
    """items: (fn(cr, sx, sy, s), world_x, world_y, size). Returns (rgb, alpha) arrays."""
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH); cr = cairo.Context(sf)
    for fn, wx, wy, s in items:
        fn(cr, (wx-focus[0]-pan)*zoom+W/2, (wy-focus[1])*zoom+HH/2, s*zoom)
    return _pixels(sf)
def screen_layer(fn):
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH); cr = cairo.Context(sf); fn(cr)
    return _pixels(sf)
def blend(acc, layer, k=1.0):
    rgb, al = layer; out = acc.copy()
    x, y, w, h = cv2.boundingRect((al[..., 0] > 0).astype(np.uint8))
    if w and h:
        a = al[y:y+h, x:x+w]*k; out[y:y+h, x:x+w] = acc[y:y+h, x:x+w]*(1-a)+rgb[y:y+h, x:x+w]*a
    return out
