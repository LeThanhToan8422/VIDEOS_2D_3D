"""What If series - cast redrawn in the TDK vector chibi style (pycairo). Units: R = head radius.
Same calling convention as TDK characters: fn(cr, cx, fy, R, e, body='down') -> head centre y.
All cast members are adults; outfits are everyday, fully covering."""
import math, cairo, importlib.util, pathlib
from chibi import *
from rig import *

_spec = importlib.util.spec_from_file_location('tdk_chars', pathlib.Path(__file__).resolve().parents[1]/'tay_du_ky'/'characters.py')
_t = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_t)
posed, arms2, hb, he = _t.posed, _t.arms2, _t.hb, _t.he

WHITE = (1, 1, 1)
_HAIR_DIR = pathlib.Path(__file__).resolve().parent / 'assets' / 'hair'
_HAIR_CACHE = {}

def _hair_png(cr, name, cx, cy, w_px, h_px):
    """Draw a cached transparent RGBA hair PNG sprite centered at (cx, cy). Returns True if drawn."""
    surf = _HAIR_CACHE.get(name)
    if surf is None:
        fp = _HAIR_DIR / f'{name}.png'
        surf = cairo.ImageSurface.create_from_png(str(fp)) if fp.exists() else False
        _HAIR_CACHE[name] = surf
    if not surf:
        return False
    sw, sh_ = surf.get_width(), surf.get_height()
    cr.save()
    cr.translate(cx - w_px / 2, cy - h_px / 2)
    cr.scale(w_px / sw, h_px / sh_)
    cr.set_source_surface(surf, 0, 0)
    cr.get_source().set_filter(cairo.FILTER_BEST)
    cr.paint()
    cr.restore()
    return True

_OUTFIT_DIR = pathlib.Path(__file__).resolve().parent / 'assets' / 'outfits'
_OUTFIT_CACHE = {}

def _outfit_png(cr, name, cx, cy, w_px, h_px):
    """Draw a cached transparent RGBA torso+outfit PNG sprite centered at (cx, cy), preserving exact aspect ratio."""
    surf = _OUTFIT_CACHE.get(name)
    if surf is None:
        fp = _OUTFIT_DIR / f'{name}.png'
        surf = cairo.ImageSurface.create_from_png(str(fp)) if fp.exists() else False
        _OUTFIT_CACHE[name] = surf
    if not surf:
        return False
    sw, sh_ = surf.get_width(), surf.get_height()
    # preserve native aspect ratio cleanly based on h_px (or w_px if h_px is None)
    if w_px is None:
        w_px = h_px * (sw / sh_)
    cr.save()
    cr.translate(cx - w_px / 2, cy - h_px / 2)
    cr.scale(w_px / sw, h_px / sh_)
    cr.set_source_surface(surf, 0, 0)
    cr.get_source().set_filter(cairo.FILTER_BEST)
    cr.paint()
    cr.restore()
    return True

POSES.setdefault('cheer_w', dict(arms={-1: (-1.02, -.78), 1: (1.02, -.78)}, layer='late'))

def torso(cr, cx, y, R, w, h, col):
    rrect(cr, cx-w/2, y, w, h, R*.28)
    g = cairo.LinearGradient(cx-w/2, y, cx+w/2, y+h)
    g.add_color_stop_rgb(0, *sh(col, 1.1)); g.add_color_stop_rgb(.55, *col); g.add_color_stop_rgb(1, *sh(col, .8))
    cr.set_source(g); cr.fill_preserve(); cr.save(); cr.clip()
    cr.rectangle(cx+w*.24, y, w, h); cr.set_source_rgba(0, 0, 0, .09); cr.fill()
    ell(cr, cx, y+R*.04, w*.5, R*.2); cr.set_source_rgba(.1, .05, .05, .22); cr.fill()
    cr.restore()
    rrect(cr, cx-w/2, y, w, h, R*.28); cr.set_source_rgb(*INK); cr.set_line_width(R*.065); cr.stroke()

# ------------------------------------------------------------------ path helpers (head-relative)
def shape(cr, cx, cy, R, cmds, fill, lw=None, stroke=True):
    """cmds: 'M x y', 'L x y', 'C x1 y1 x2 y2 x y' in R units around (cx, cy)."""
    cr.new_path()
    for c in cmds:
        k, v = c[0], [float(n) for n in c[1:].split()]
        p = [(cx+v[i]*R) if i % 2 == 0 else (cy+v[i]*R) for i in range(len(v))]
        {'M': cr.move_to, 'L': cr.line_to, 'C': cr.curve_to}[k](*p)
    cr.close_path(); fs(cr, fill, lw or R*.055, stroke=stroke)

def line(cr, cx, cy, R, pts, col, lw):
    stroke_curve(cr, [(cx+x*R, cy+y*R) for x, y in pts], R*lw, col)

def dot(cr, x, y, rx, ry, col, lw=0, rot=0):
    ell(cr, x, y, rx, ry, rot); fs(cr, col, lw, stroke=lw > 0)

def shine(cr, cx, cy, R, hair):
    """anime-like glossy band on the crown, same language as the TDK head specular."""
    c = tuple(min(1, v*1.5+.12) for v in hair)
    line(cr, cx, cy, R, [(-.72, -.66), (-.5, -.93), (-.18, -1.0), (.08, -.98)], c, .075)
    line(cr, cx, cy, R, [(.3, -.95), (.4, -.93), (.5, -.89), (.58, -.83)], c, .05)

BANGS = {
 # side-swept, long sides
 'sweep': ['M -1.07 .18', 'C -1.2 -.75 -.62 -1.17 .02 -1.17', 'C .68 -1.17 1.2 -.75 1.07 .18',
           'C .96 .02 .93 -.18 .86 -.36', 'C .72 -.3 .55 -.38 .44 -.52', 'C .22 -.3 -.22 -.3 -.5 -.42',
           'C -.55 -.34 -.68 -.3 -.78 -.34', 'C -.86 -.2 -.93 .0 -1.07 .18'],
 # three soft locks
 'locks': ['M -1.07 .18', 'C -1.2 -.75 -.62 -1.17 .02 -1.17', 'C .68 -1.17 1.2 -.75 1.07 .18',
           'C .93 .0 .9 -.2 .82 -.38', 'C .7 -.34 .6 -.34 .52 -.4', 'C .46 -.34 .3 -.3 .14 -.42', 'C .08 -.34 -.1 -.3 -.26 -.42',
           'C -.34 -.34 -.52 -.32 -.66 -.42', 'C -.82 -.28 -.94 -.02 -1.07 .18'],
 # centre part, forehead open
 'part':  ['M -1.07 .18', 'C -1.2 -.75 -.62 -1.17 .02 -1.17', 'C .68 -1.17 1.2 -.75 1.07 .18',
           'C .92 -.04 .9 -.22 .8 -.4', 'C .5 -.45 .18 -.58 .0 -.8', 'C -.18 -.58 -.5 -.45 -.8 -.4', 'C -.9 -.22 -.92 -.04 -1.07 .18'],
}

def cap(cr, cx, cy, R, hair, kind):
    shape(cr, cx, cy, R, BANGS[kind], hair)
    shine(cr, cx, cy, R, hair)

def long_back(cr, cx, cy, R, hair, length=2.45, flare=1.5):
    L, F = length, flare
    shape(cr, cx, cy, R, ['M -.6 -1.0', f'C -1.5 -.7 -1.05 .3 -1.3 .8', f'C {-F-.1} 1.3 {-F+.3} 1.6 {-F} {L-.25}',
        f'C {-F+.3} {L+.05} -1.05 {L-.1} -.85 {L}', f'C -.8 {L-.4} -.6 1.2 -.3 .8', 'L .3 .8',
        f'C .6 1.2 .8 {L-.4} .85 {L}', f'C 1.05 {L-.1} {F-.3} {L+.05} {F} {L-.25}', f'C {F-.3} 1.6 {F+.1} 1.3 1.3 .8',
        'C 1.05 .3 1.5 -.7 .6 -1.0', 'C .2 -1.15 -.2 -1.15 -.6 -1.0'], sh(hair, .82))
    for s in (-1, 1):
        line(cr, cx, cy, R, [(s*1.1, .45), (s*1.3, .95), (s*.92, 1.35), (s*1.12, 1.85)], sh(hair, 1.25), .045)

def lashes(cr, cx, cy, R, e, ex=.31):
    if e.get('eyes', 'open') not in ('open', 'angry', 'shock'):
        return
    k = 1.3 if e.get('eyes') == 'shock' else 1.0
    for s in (-1, 1):
        x = cx+s*R*(ex+.17*k)
        stroke_curve(cr, [(x, cy-R*.11*k), (x+s*R*.04, cy-R*.14*k), (x+s*R*.07, cy-R*.16*k), (x+s*R*.1, cy-R*.2*k)], R*.04)

# ------------------------------------------------------------------ clothes helpers
def sneaker(cr, f, s, R, col, trim, sole=WHITE):
    x, y = f[0]+s*R*.04, f[1]
    rrect(cr, x-R*.2, y-R*.08, R*.42, R*.2, R*.09); fs(cr, col, R*.055)
    rrect(cr, x-R*.21, y+R*.06, R*.44, R*.08, R*.04); fs(cr, sole, R*.035)
    limb(cr, (x-R*.08, y-R*.02), (x+R*.08, y-R*.02), R*.035, trim)

def flat_shoe(cr, f, s, R, col):
    x, y = f[0]+s*R*.04, f[1]
    rrect(cr, x-R*.19, y-R*.02, R*.4, R*.15, R*.07); fs(cr, col, R*.055)
    line(cr, x, y, R, [(-.1, .02), (-.04, .0), (.0, .0), (.05, .01)], sh(col, 2.2), .03)

def boot(cr, f, s, R, col):
    x, y = f[0]+s*R*.03, f[1]
    rrect(cr, x-R*.15, y-R*.38, R*.3, R*.44, R*.07); fs(cr, col, R*.055)
    rrect(cr, x-R*.19, y-R*.04, R*.4, R*.17, R*.07); fs(cr, col, R*.055)
    limb(cr, (x-R*.11, y-R*.32), (x+R*.11, y-R*.32), R*.075, sh(col, 3.4))

def skirt(cr, cx, ly, R, col, down, hem, pleats=False):
    top = ly-R*.22
    poly(cr, [(cx-R*.42, top), (cx+R*.42, top), (cx+R*hem, ly+R*down), (cx-R*hem, ly+R*down)], col, R*.055)
    if pleats:
        for k in (-.6, -.2, .2, .6):
            limb(cr, (cx+k*R*.4, top+R*.08), (cx+k*R*hem, ly+R*(down-.04)), R*.028, sh(col, 1.9))
    rrect(cr, cx-R*.43, top-R*.03, R*.86, R*.11, R*.03); fs(cr, sh(col, 1.5), R*.045)

def jacket(cr, cx, ty, R, col, w, h, gap=.24):
    """open jacket / cardigan / coat: two front panels over the shirt."""
    for s in (-1, 1):
        poly(cr, [(cx+s*R*gap*.7, ty+R*.02), (cx+s*R*w*.5, ty+R*.1), (cx+s*R*(w*.5+.05), ty+R*h),
                  (cx+s*R*gap, ty+R*h)], col, R*.055)
        poly(cr, [(cx+s*R*gap*.7, ty+R*.02), (cx+s*R*(gap+.2), ty+R*.1), (cx+s*R*gap*.95, ty+R*.4)], sh(col, 1.18), R*.04)

def shirt_collar(cr, cx, ty, R, col):
    for s in (-1, 1):
        poly(cr, [(cx, ty+R*.12), (cx+s*R*.3, ty-R*.04), (cx+s*R*.28, ty+R*.24)], col, R*.04)

def buttons(cr, cx, ty, R, n, col):
    for i in range(n):
        dot(cr, cx, ty+R*(.34+i*.24), R*.035, R*.035, col, R*.022)

def belt(cr, cx, ly, R, col, w):
    rrect(cr, cx-R*w/2, ly-R*.17, R*w, R*.13, R*.03); fs(cr, col, R*.045)
    rrect(cr, cx-R*.08, ly-R*.19, R*.16, R*.17, R*.03); fs(cr, H('#F5C842'), R*.035)

def mouth_y(m):
    return {'scream': .37, 'open': .45, 'vA': .45}.get(m, .5)

def half_eye(cr, x, y, R, look, iris, s=1.0):
    w, h = R*.19*s, R*.25*s
    def white():
        cr.new_path(); cr.move_to(x-w, y-h*.08); cr.line_to(x+w, y-h*.08)
        cr.curve_to(x+w, y+h*.75, x+w*.55, y+h*.95, x, y+h*.95); cr.curve_to(x-w*.55, y+h*.95, x-w, y+h*.75, x-w, y-h*.08); cr.close_path()
    white(); cr.set_source_rgb(1, 1, 1); cr.fill()
    cr.save(); white(); cr.clip()
    px, py = x+look[0]*w*.3, y+h*.22+look[1]*h*.2
    dot(cr, px, py, w*.6, h*.56, H(iris)); dot(cr, px, py, w*.3, h*.3, INK); dot(cr, px-w*.22, py-h*.05, w*.16, w*.16, WHITE)
    cr.restore()
    white(); cr.set_source_rgb(*INK); cr.set_line_width(R*.03); cr.stroke()
    limb(cr, (x-w*1.08, y-h*.08), (x+w*1.08, y-h*.08), R*.07)

def pface(cr, cx, cy, R, e, ex, iris, woman, eye_s):
    kind = e.get('eyes', 'open'); look = e.get('look', (0, 0))
    for s in (-1, 1):
        x = cx+s*R*ex
        if kind == 'smug': half_eye(cr, x, cy, R, look, iris, eye_s)
        else: eye(cr, x, cy, R, kind, look, eye_s, s, INK, None, H(iris))
        if e.get('blush'): blush(cr, x+s*R*.05, cy+R*.25, R)
    nc = (.62, .36, .28)
    if woman: dot(cr, cx, cy+R*.3, R*.045, R*.032, nc)
    else: stroke_curve(cr, [(cx-R*.045, cy+R*.2), (cx-R*.04, cy+R*.3), (cx, cy+R*.33), (cx+R*.06, cy+R*.29)], R*.04, nc)
    m = e.get('mouth', 'smile')
    mouth(cr, cx, cy+R*mouth_y(m), R, m, e.get('mop', .5), e.get('fang', False))
    if e.get('sweat'): sweat(cr, cx+R*.72, cy-R*.3, R, e['sweat'])

# ------------------------------------------------------------------ generic person
def person(cr, cx, fy, R, e, body, *, skin, sleeve, top, width, leg, shoe, back=None, under=None, deco=None,
           hair=None, extra=None, legw=.24, spread=.26, ex=.31, iris='#6B4226', woman=False, brow_col='#4A2E20',
           brow_thick=None, eye_s=1.0, legs_h=.92, torso_h=1.3, ears=True):
    brow_thick = brow_thick or (.75 if woman else 1.0)
    ly = fy-R*legs_h; ty = ly-R*torso_h; cy = ty-R*.85
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy-R*.12)-ly; _dr = (P or {}).get('drop', 0)*R
    ly += _dr; ty += _dr; cy += _dr
    if back:
        hb(cr, cx, ty, R, e); back(cr, cx, cy, ty); he(cr)
    draw_legs(cr, cx, ly, fy, R, P, spread, R*legw, H(leg) if isinstance(leg, str) else leg, shoe, _nom)
    hold = pose_hold(P, cx, ty+R*.2, R, R*width, 1.0, None)
    _arms = lambda: arms2(cr, cx, ty+R*.2, R, R*width, skin, H(sleeve), body, hold)
    if _lay == 'back': _arms()
    torso(cr, cx, ty, R, R*width, R*torso_h, H(top))
    if under: under(cr, cx, ty, ly)
    if _lay == 'front': _arms()
    if deco: deco(cr, cx, ty, ly)
    hb(cr, cx, ty, R, e)
    if ears:
        for s in (-1, 1): dot(cr, cx+s*R*.99, cy+R*.15, R*.1, R*.17, skin, R*.05)
    head_shape(cr, cx, cy, R, skin)
    ee = dict(e)
    if woman: ee.setdefault('blush', True)
    pface(cr, cx, cy, R, ee, ex, iris, woman, eye_s)
    if woman: lashes(cr, cx, cy, R, ee, ex)
    if hair: hair(cr, cx, cy)
    if extra: extra(cr, cx, cy)
    ba = ee.get('brow', (0, 0))
    for s in (-1, 1):
        brow(cr, cx+s*R*ex, cy-R*.29, R, ba[0]*.8, ba[1], s, brow_thick, H(brow_col), .17 if woman else .2)
    he(cr)
    if _lay == 'late': _arms()
    return cy

# ------------------------------------------------------------------ MAIN (PETER)
def _peter_eye(cr, x, y, R, kind='open', look=(0, 0), s=1.0, side=1):
    """Cool, confident sharp anime-male eye with charcoal-slate gradient iris."""
    lw = R * .034
    w, h = R * .22 * s, R * .17 * s
    if kind in ('happy', 'closed', 'dots', 'x'):
        eye(cr, x, y, R, kind, look, s, side, INK, lw, H('#4A4256')); return
    shock = kind == 'shock'
    smug = kind == 'smug'
    angry = kind == 'angry'
    if shock: w *= 1.15; h *= 1.38
    elif smug: h *= .82
    elif angry: h *= .86
    def sclera():
        cr.new_path()
        # sleek confident half-lidded male anime eye: flat-angled top lid, clean lower curve
        top_y_in = y - h * (.72 if shock else .52 if smug else .64)
        top_y_out = y - h * (.82 if shock else .62 if smug else .78)
        cr.move_to(x - side * w, top_y_in)
        cr.line_to(x + side * w, top_y_out)
        cr.curve_to(x + side * w * .92, y + h * .95, x - side * w * .85, y + h * .98, x - side * w, top_y_in)
        cr.close_path()
    sclera(); cr.set_source_rgb(1, 1, 1); cr.fill()
    cr.save(); sclera(); cr.clip()
    ir = w * (.42 if shock else .60)
    ry = h * (.70 if shock else 1.04)
    px = x + look[0] * (w - ir) * .75
    py = y + look[1] * (h - ry * .4) * .5 + (0 if shock else h * .05)
    g = cairo.LinearGradient(px, py - ry, px, py + ry)
    g.add_color_stop_rgb(0.0, *H('#1A1620'))
    g.add_color_stop_rgb(0.45, *H('#463E52'))
    g.add_color_stop_rgb(0.80, *H('#7D738C'))
    g.add_color_stop_rgb(1.0, *H('#B8B0C6'))
    ell(cr, px, py, ir, ry); cr.set_source(g); cr.fill()
    ell(cr, px, py, ir, ry); cr.set_source_rgb(*H('#16121A')); cr.set_line_width(lw * .8); cr.stroke()
    ell(cr, px, py - ry * .04, ir * .44, ry * .44); cr.set_source_rgb(*H('#100D14')); cr.fill()
    ell(cr, px - ir * .35, py - ry * .28, ir * .30, ir * .28); cr.set_source_rgb(1, 1, 1); cr.fill()
    ell(cr, px + ir * .30, py + ry * .28, ir * .14, ir * .14); cr.set_source_rgb(1, 1, 1); cr.fill()
    cr.rectangle(x - w * 1.1, y - h * 1.1, w * 2.2, h * .76); cr.set_source_rgba(.12, .10, .16, .20); cr.fill()
    cr.restore()
    # crisp lower lid
    stroke_curve(cr, [(x - w * .65, y + h * .78), (x - w * .2, y + h * .92), (x + w * .2, y + h * .92), (x + w * .65, y + h * .78)], lw * .55, H('#4A424E'))
    # thick sharp upper eyelid
    top_y_in = y - h * (.72 if shock else .52 if smug else .64)
    top_y_out = y - h * (.82 if shock else .62 if smug else .78)
    limb(cr, (x - side * w * 1.04, top_y_in), (x + side * w * 1.08, top_y_out), lw * 2.4, INK)

def _peter_face(cr, cx, cy, R, e):
    kind = e.get('eyes', 'open'); look = e.get('look', (0, 0))
    for s in (-1, 1):
        x = cx + s * R * .32
        _peter_eye(cr, x, cy + R * .15, R, kind, look, 1.0, s)
        if e.get('blush'):
            ell(cr, x + s * R * .08, cy + R * .35, R * .12, R * .055); cr.set_source_rgba(.94, .42, .48, .32); cr.fill()
    # crisp anime male nose dot/flick
    dot(cr, cx, cy + R * .36, R * .026, R * .020, H('#B68272'))
    m = e.get('mouth', 'smirk')
    if m in ('smile', 'smirk'):
        # cool confident slight smirk
        my = cy + R * .54
        stroke_curve(cr, [(cx - R * .14, my + R * .02), (cx - R * .04, my + R * .08),
                          (cx + R * .08, my + R * .06), (cx + R * .17, my - R * .03)], R * .042, INK)
    else:
        mouth(cr, cx, cy + R * (mouth_y(m) + .04), R, m, e.get('mop', .5), e.get('fang', False))
    if e.get('sweat'): sweat(cr, cx + R * .74, cy - R * .3, R, e['sweat'])

@posed
def main(cr, cx, fy, R, e, body='down'):
    """Peter (Main): cool anime-chibi guy with fluffy layered black Korean hair, sharp slate eyes, black & neon-green streetwear hoodie jacket over white tee w/ green shield logo, black cargo pants w/ neon-green utility straps, black-white-green chunky sneakers."""
    skin = H('#FFEAD8')
    hair = H('#2B2326'); hair_d = H('#181316'); hair_hi = H('#5E5056')
    blk = H('#26262C'); blk_d = H('#18181D'); neon = H('#92DC32'); neon_d = H('#6EB01C')
    ly = fy - R * 1.06; ty = ly - R * 1.24; cy = ty - R * .88
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy - R * .12) - ly; _dr = (P or {}).get('drop', 0) * R
    ly += _dr; ty += _dr; cy += _dr

    # 1) Slim nape hair + chunky black hoodie collar with bright neon-green inner lining
    hb(cr, cx, ty, R, e)
    shape(cr, cx, cy, R, [
        'M -.62 -.74', 'C -.94 -.42 -.96 .12 -.84 .50',
        'C -.74 .68 -.58 .78 -.40 .76', 'L .40 .76',
        'C .58 .78 .74 .68 .84 .50', 'C .96 .12 .94 -.42 .62 -.74'
    ], hair_d, R * .044)
    # chunky open hoodie collar behind neck
    shape(cr, cx, ty, R, [
        'M -.76 .16', 'C -.94 -.12 -.78 -.38 -.42 -.32', 'L .42 -.32',
        'C .78 -.38 .94 -.12 .76 .16', 'C .52 .28 -.52 .28 -.76 .16'
    ], blk, R * .052)
    shape(cr, cx, ty, R, [
        'M -.62 .12', 'C -.76 -.08 -.62 -.28 -.34 -.22', 'L .34 -.22',
        'C .62 -.28 .76 -.08 .62 .12', 'C .42 .22 -.42 .22 -.62 .12'
    ], neon, R * .034)
    he(cr)

    # 2) Streetwear black cargo pants + flap cargo pockets w/ neon-green trim + chunky black/white/green sneakers
    def _shoe(cr, f, s):
        x, y = f[0] + s * R * .04, f[1]
        rrect(cr, x - R * .25, y + R * .04, R * .50, R * .11, R * .055); fs(cr, WHITE, R * .044)
        rrect(cr, x - R * .23, y - R * .11, R * .46, R * .20, R * .09); fs(cr, blk, R * .048)
        # white toe-cap & neon-green sole/side accent
        ell(cr, x + s * R * .06, y + R * .03, R * .15, R * .055); fs(cr, WHITE, R * .024)
        rrect(cr, x - s * R * .16, y + R * .06, R * .14, R * .05, R * .02); fs(cr, neon, R * .018)
        for ly_ in (-.07, -.02):
            limb(cr, (x - R * .08, y + R * ly_), (x + R * .08, y + R * ly_), R * .022, WHITE)

    def _cargo(cr, pt, s):
        px, py, nx, ny = pt(.46)
        ox = px + s * R * .14
        rrect(cr, ox - R * .10, py - R * .14, R * .20, R * .26, R * .035); fs(cr, sh(blk, 1.22), R * .040)
        limb(cr, (ox - R * .09, py + R * .08), (ox + R * .09, py + R * .08), R * .028, neon)
        rrect(cr, ox - R * .105, py - R * .15, R * .21, R * .08, R * .025); fs(cr, sh(blk, 1.38), R * .032)

    # Natural gentle leg bend for Peter (no frog-knee splay!)
    def _peter_legs():
        lw = R * .058; ank = fy - R * .12
        for s in (-1, 1):
            dx, lift = (P['legs'][s] if P and 'legs' in P else (0, 0))
            hip = (cx + s * .25 * R, ly); foot = (hip[0] + dx * R, ank - lift * R)
            d = math.hypot(foot[0] - hip[0], foot[1] - hip[1])
            bend = math.sqrt(max(0, _nom**2 - d**2)) * .16
            mid = ((hip[0] + foot[0]) / 2 + s * bend, (hip[1] + foot[1]) / 2 + bend * .1)
            c = (2 * mid[0] - (hip[0] + foot[0]) / 2, 2 * mid[1] - (hip[1] + foot[1]) / 2)
            for ww, cc in ((R * .30 + lw * 2.1, INK), (R * .30, blk)):
                cr.new_path(); cr.move_to(*hip)
                cr.curve_to(hip[0]+(c[0]-hip[0])*2/3, hip[1]+(c[1]-hip[1])*2/3,
                            foot[0]+(c[0]-foot[0])*2/3, foot[1]+(c[1]-foot[1])*2/3, *foot)
                cr.set_source_rgb(*cc); cr.set_line_width(ww); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
            _cargo(cr, lambda t, _h=hip, _c=c, _f=foot: (
                (1-t)**2*_h[0] + 2*(1-t)*t*_c[0] + t*t*_f[0],
                (1-t)**2*_h[1] + 2*(1-t)*t*_c[1] + t*t*_f[1], 0, 1), s)
            _shoe(cr, foot, s)
    _peter_legs()

    # 3) Arms: black streetwear jacket sleeves w/ neon-green stripe, white ribbed cuffs & black smartwatch (L)
    w_torso = R * .90
    hold = pose_hold(P, cx, ty + R * .22, R, w_torso, 1.0, None)
    def _arms():
        lw = R * .23; h_ = hold or {}
        for s in (-1, 1):
            sx = cx + s * w_torso * .48
            end = {'down': (sx + s * R * .26, ty + R * .88), 'up': (sx + s * R * .42, ty - R * .25),
                   'hips': (sx + s * R * .05, ty + R * .75), 'cross': (cx - s * R * .2, ty + R * .72),
                   'wide': (sx + s * R * .7, ty + R * .32)}.get(body, (sx + s * R * .26, ty + R * .88))
            if s in h_: end = h_[s]
            c = ((sx + end[0]) / 2 + s * R * .16, (ty + R * .22 + end[1]) / 2 + R * .06)
            c1 = (sx + (c[0] - sx) * 2 / 3, ty + R * .22 + (c[1] - (ty + R * .22)) * 2 / 3)
            c2 = (end[0] + (c[0] - end[0]) * 2 / 3, end[1] + (c[1] - end[1]) * 2 / 3)
            for lw_, col in ((lw + R * .095, INK), (lw, blk)):
                cr.new_path(); cr.move_to(sx, ty + R * .22); cr.curve_to(*c1, *c2, *end)
                cr.set_source_rgb(*col); cr.set_line_width(lw_); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
            # neon-green outer sleeve stripe
            cr.new_path(); cr.move_to(sx + s * lw * .16, ty + R * .24)
            cr.curve_to(c1[0] + s * lw * .16, c1[1], c2[0] + s * lw * .16, c2[1], end[0] + s * lw * .10, end[1] - R * .08)
            cr.set_source_rgb(*neon); cr.set_line_width(R * .044); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
            # crisp white ribbed cuff near wrist
            mx, my_ = end[0] + (c[0] - end[0]) * .22, end[1] + (c[1] - end[1]) * .22
            limb(cr, (mx, my_), end, lw * .98, INK)
            limb(cr, (mx, my_), end, lw * .82, WHITE)
            if s == -1:
                dot(cr, end[0] - R * .04, end[1] - R * .08, R * .075, R * .060, H('#1E1E24'), R * .028)
            _t.hand2(cr, end, R * .165, skin, s)
    if _lay == 'back': _arms()

    if not _outfit_png(cr, 'peter_torso', cx, ty + R * .70, None, R * 1.92):
        # 4) White graphic tee w/ neon-green shield logo + open black streetwear zip hoodie jacket + dangling neon-green utility straps
        torso(cr, cx, ty, R, w_torso, R * 1.24, WHITE)
        # neck cutout
        ell(cr, cx, ty + R * .04, R * .22, R * .13); fs(cr, skin, R * .036)
        # neon-green geometric shield/V emblem on white tee
        poly(cr, [(cx - R * .14, ty + R * .34), (cx + R * .14, ty + R * .34),
                  (cx + R * .11, ty + R * .54), (cx, ty + R * .64), (cx - R * .11, ty + R * .54)], neon, R * .032)
        poly(cr, [(cx - R * .06, ty + R * .40), (cx + R * .06, ty + R * .40), (cx, ty + R * .52)], WHITE, R * .014)
        # open black hoodie jacket front panels + white drawstrings + neon-green pocket accents
        for s in (-1, 1):
            poly(cr, [(cx + s * R * .19, ty + R * .04), (cx + s * R * .46, ty + R * .12),
                      (cx + s * R * .50, ty + R * 1.18), (cx + s * R * .24, ty + R * 1.18)], blk, R * .048)
            limb(cr, (cx + s * R * .22, ty + R * .10), (cx + s * R * .23, ty + R * .56), R * .048, INK)
            limb(cr, (cx + s * R * .22, ty + R * .10), (cx + s * R * .23, ty + R * .56), R * .028, WHITE)
            limb(cr, (cx + s * R * .30, ty + R * .92), (cx + s * R * .44, ty + R * .88), R * .032, neon)
        # black streetwear belt + 2 dangling neon-green utility straps!
        rrect(cr, cx - R * .46, ly - R * .12, R * .92, R * .11, R * .03); fs(cr, blk_d, R * .040)
        rrect(cr, cx - R * .08, ly - R * .13, R * .16, R * .13, R * .025); fs(cr, H('#C8CCD4'), R * .026)
        for s, dx_ in ((-1, -.26), (1, .34)):
            poly(cr, [(cx + dx_ * R, ly - R * .02), (cx + (dx_ + s * .08) * R, ly - R * .02),
                      (cx + (dx_ + s * .18) * R, ly + R * .44), (cx + (dx_ + s * .09) * R, ly + R * .46)], neon, R * .034)

    if _lay == 'front': _arms()

    # 5) Head, cute ears, sharp cool slate eyes, confident smirk & fluffy layered black Korean hair!
    hb(cr, cx, ty, R, e)
    for s in (-1, 1):
        dot(cr, cx + s * R * .90, cy + R * .16, R * .09, R * .15, skin, R * .044)
    _chibi_head(cr, cx, cy, R, skin, .92, .88)
    _peter_face(cr, cx, cy, R, e)
    ba = e.get('brow', (0, 0))
    for s in (-1, 1):
        brow(cr, cx + s * R * .31, cy - R * .10, R, ba[0] * .8, ba[1] + .18, s, 1.15, hair_d, .20)

    if not _hair_png(cr, 'peter_front', cx + R * .03, cy - R * .07, R * 3.28, R * 3.22):
        # Crisp, cool tapered spiky-soft layered black Korean anime-boy hair!
        _hair_grad_shape(cr, cx, cy, R, [
            'M -1.00 .22',
            'C -1.18 .02 -1.26 -.24 -1.36 -.42',     # sharp left cheek tuft
            'C -1.16 -.44 -1.10 -.56 -1.30 -.80',    # sharp upper-left tuft
            'C -1.04 -.86 -.94 -.96 -1.02 -1.16',    # sharp crown-left feather
            'C -.76 -1.10 -.60 -1.22 -.48 -1.42',    # sharp top-left spike
            'C -.26 -1.26 -.08 -1.26 .06 -1.44',     # hero top center tuft
            'C .24 -1.26 .44 -1.24 .64 -1.36',       # sharp top-right spike
            'C .72 -1.14 .86 -1.06 1.10 -1.08',      # sharp crown-right feather
            'C 1.02 -.86 1.12 -.74 1.34 -.64',       # sharp upper-right tuft
            'C 1.14 -.46 1.18 -.26 1.32 -.12',       # sharp right side tuft
            'C 1.14 .02 1.08 .14 1.00 .24',
            # right temple & cool tapered center-parted Korean bangs
            'C .98 -.06 .90 -.26 .78 -.36',
            'C .70 -.16 .58 -.04 .50 -.02',
            'C .50 -.22 .46 -.42 .36 -.52',
            'C .24 -.28 .12 -.10 .02 -.04',
            'C .04 -.28 .00 -.50 -.06 -.66',
            'C -.16 -.38 -.26 -.14 -.38 -.06',
            'C -.40 -.26 -.48 -.44 -.58 -.50',
            'C -.66 -.26 -.76 -.10 -.84 -.08',
            'C -.92 -.20 -.96 -.02 -1.00 .22'
        ], hair, H('#382E32'), -1.44, .3, lw=.048)
        # rich inner strand lines & cool glossy ash-grey anime highlight bands!
        for pts in (
            [(-.06, -.66), (-.32, -.98), (-.74, -.94), (-1.04, -.54)],
            [(-.04, -.66), (.26, -1.02), (.72, -.94), (1.04, -.50)],
            [(-.54, -.98), (-.42, -.76), (-.36, -.52), (-.38, -.28)],
            [(.50, -.96), (.38, -.74), (.32, -.50), (.34, -.26)],
        ):
            line(cr, cx, cy, R, pts, hair_d, .022)
        _hair_gloss(cr, cx, cy, R, hair_hi, y_off=-.80)

    he(cr)
    if _lay == 'late': _arms()
    return cy

peter = main

# ------------------------------------------------------------------ SHARED FEMININE ANIME-CHIBI HELPERS (Main 5 girls)
def _anime_eye(cr, x, y, R, kind='open', look=(0, 0), s=1.0, side=1,
               c_top='#3B0E1E', c_mid='#9C294B', c_low='#E05A80', c_glow='#FFB4CA'):
    """Alluring almond-anime eye with rich 4-stop iris gradient & winged lashes."""
    lw = R * .034
    w, h = R * .225 * s, R * .195 * s
    if kind in ('happy', 'closed', 'dots', 'x'):
        eye(cr, x, y, R, kind, look, s, side, INK, lw, H(c_mid))
        if kind == 'happy':
            stroke_curve(cr, [(x+side*w*.86, y+h*.14), (x+side*w*1.04, y+h*.02), (x+side*w*1.14, y-h*.08), (x+side*w*1.24, y-h*.20)], R*.038)
        return
    if kind == 'smug':
        half_eye(cr, x, y, R, look, c_mid, s * 1.04)
        stroke_curve(cr, [(x+side*w*.95, y-h*.08), (x+side*w*1.10, y-h*.16), (x+side*w*1.20, y-h*.26), (x+side*w*1.28, y-h*.36)], R*.042)
        return
    shock = kind == 'shock'
    angry = kind == 'angry'
    if shock: w *= 1.18; h *= 1.32
    elif angry: h *= .84
    def sclera():
        cr.new_path()
        cr.move_to(x - side * w * .98, y + h * .08)
        cr.curve_to(x - side * w * .72, y - h * 1.02, x + side * w * .68, y - h * 1.08, x + side * w * 1.02, y - h * .04)
        cr.curve_to(x + side * w * .84, y + h * 1.00, x - side * w * .78, y + h * 1.02, x - side * w * .98, y + h * .08)
        cr.close_path()
    sclera(); cr.set_source_rgb(1, 1, 1); cr.fill()
    cr.save(); sclera(); cr.clip()
    ir = w * (.42 if shock else .66)
    ry = h * (.66 if shock else 1.02)
    px = x + look[0] * (w - ir) * .75
    py = y + look[1] * (h - ry * .5) * .6 + (0 if shock else h * .04)
    g = cairo.LinearGradient(px, py - ry, px, py + ry)
    g.add_color_stop_rgb(0.0, *H(c_top))
    g.add_color_stop_rgb(0.40, *H(c_mid))
    g.add_color_stop_rgb(0.74, *H(c_low))
    g.add_color_stop_rgb(1.0, *H(c_glow))
    ell(cr, px, py, ir, ry); cr.set_source(g); cr.fill()
    ell(cr, px, py, ir, ry); cr.set_source_rgb(*H(c_top)); cr.set_line_width(lw * .8); cr.stroke()
    ell(cr, px, py + ry * .38, ir * .64, ry * .34); cr.set_source_rgba(*H(c_glow), .62); cr.fill()
    ell(cr, px, py - ry * .04, ir * .44, ry * .42); cr.set_source_rgb(*sh(H(c_top), .65)); cr.fill()
    ell(cr, px - ir * .36, py - ry * .32, ir * .34, ir * .32); cr.set_source_rgb(1, 1, 1); cr.fill()
    ell(cr, px + ir * .34, py + ry * .30, ir * .16, ir * .16); cr.set_source_rgb(1, 1, 1); cr.fill()
    cr.rectangle(x - w * 1.1, y - h * 1.1, w * 2.2, h * .72); cr.set_source_rgba(.18, .05, .10, .18); cr.fill()
    cr.restore()
    stroke_curve(cr, [(x - w * .54, y + h * .82), (x - w * .18, y + h * .95), (x + w * .18, y + h * .95), (x + w * .54, y + h * .82)], lw * .50, H('#7A4A52'))
    cr.new_path()
    cr.move_to(x - side * w * 1.00, y + h * .06)
    cr.curve_to(x - side * w * .72, y - h * 1.02, x + side * w * .64, y - h * 1.10, x + side * w * 1.05, y - h * .02)
    cr.curve_to(x + side * w * 1.18, y - h * .14, x + side * w * 1.28, y - h * .28, x + side * w * 1.34, y - h * .38)
    cr.set_source_rgb(*INK); cr.set_line_width(lw * 2.6); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    stroke_curve(cr, [(x + side * w * .94, y + h * .14), (x + side * w * 1.08, y + h * .10), (x + side * w * 1.18, y + h * .02), (x + side * w * 1.26, y - h * .08)], lw * 1.1)

def _anime_face(cr, cx, cy, R, e, eye_cols, ex=.32, smile_kind='sweet', y_off=0.0):
    kind = e.get('eyes', 'open'); look = e.get('look', (0, 0))
    dy = R * y_off
    for s in (-1, 1):
        x = cx + s * R * ex
        _anime_eye(cr, x, cy + R * .04 + dy, R, kind, look, 1.0, s, *eye_cols)
        if e.get('blush', True):
            bx, by = x + s * R * .06, cy + R * .26 + dy
            ell(cr, bx, by, R * .16, R * .076); cr.set_source_rgba(.96, .42, .52, .42); cr.fill()
            ell(cr, bx, by, R * .095, R * .044); cr.set_source_rgba(.96, .34, .46, .28); cr.fill()
            for dx in (-.05, .02):
                limb(cr, (bx + dx * R, by + R * .028), (bx + (dx + .04) * R, by - R * .028), R * .015, H('#E8647A'))
    dot(cr, cx, cy + R * .29 + dy, R * .026, R * .018, H('#C27D6E'))
    m = e.get('mouth', 'smile')
    if m == 'smile':
        my = cy + R * .48 + dy * .75
        if smile_kind == 'open':
            # bright playful open anime smile (Gamer) with crisp dark outline
            w, h = R * .18, R * .11
            def _mpath():
                cr.new_path(); cr.move_to(cx - w, my - h * .1); cr.line_to(cx + w, my - h * .1)
                cr.curve_to(cx + w * .72, my + h * 1.25, cx - w * .72, my + h * 1.25, cx - w, my - h * .1); cr.close_path()
            _mpath(); cr.set_source_rgb(*H('#F28B9C')); cr.fill()
            cr.save(); _mpath(); cr.clip()
            cr.rectangle(cx - w, my - h * .2, w * 2, h * .46); cr.set_source_rgb(1, 1, 1); cr.fill()
            cr.restore()
            _mpath(); cr.set_source_rgb(*INK); cr.set_line_width(R * .038); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
        else:
            stroke_curve(cr, [(cx - R * .18, my - R * .02), (cx - R * .07, my + R * .11),
                              (cx + R * .07, my + R * .11), (cx + R * .18, my - R * .02)], R * .040, INK)
            ell(cr, cx, my + R * .115, R * .075, R * .028); cr.set_source_rgba(.96, .52, .62, .52); cr.fill()
            ell(cr, cx - R * .015, my + R * .11, R * .028, R * .011); cr.set_source_rgba(1, 1, 1, .65); cr.fill()
    else:
        mouth(cr, cx, cy + R * mouth_y(m) + dy * .75, R, m, e.get('mop', .5), e.get('fang', False))
    if e.get('sweat'): sweat(cr, cx + R * .74, cy - R * .3, R, e['sweat'])

def _chibi_head(cr, cx, cy, R, skin, rx=.98, ry=.92):
    """Sleek anime-chibi head matching the delicate outline weight of Hybrid PNG hair & outfits (no thick black chin bar!)."""
    ell(cr, cx, cy, R * rx, R * ry)
    g = cairo.RadialGradient(cx - R * .35, cy - R * .45, R * .1, cx, cy, R * 1.25)
    g.add_color_stop_rgb(0, *sh(skin, 1.04)); g.add_color_stop_rgb(.58, *skin); g.add_color_stop_rgb(1, *sh(skin, .88))
    cr.set_source(g); cr.fill_preserve(); cr.save(); cr.clip()
    ell(cr, cx + R * .7, cy + R * .75, R * .75, R * .6); cr.set_source_rgba(1, .55, .35, .09); cr.fill()
    cr.restore()
    ell(cr, cx, cy, R * rx, R * ry)
    cr.set_source_rgb(*H('#382428')); cr.set_line_width(R * .042); cr.stroke()

def _fem_body_path(cr, cx, ty, R):
    """Curvy, plump hourglass anime-chibi torso matching the upgraded reference."""
    cr.new_path()
    cr.move_to(cx - R * .15, ty - R * .06)
    cr.curve_to(cx - R * .18, ty + R * .08, cx - R * .40, ty + R * .11, cx - R * .45, ty + R * .26)
    cr.curve_to(cx - R * .52, ty + R * .46, cx - R * .34, ty + R * .66, cx - R * .26, ty + R * .82)
    cr.curve_to(cx - R * .26, ty + R * .96, cx - R * .44, ty + R * 1.08, cx - R * .48, ty + R * 1.22)
    cr.line_to(cx + R * .48, ty + R * 1.22)
    cr.curve_to(cx + R * .44, ty + R * 1.08, cx + R * .26, ty + R * .96, cx + R * .26, ty + R * .82)
    cr.curve_to(cx + R * .34, ty + R * .66, cx + R * .52, ty + R * .46, cx + R * .45, ty + R * .26)
    cr.curve_to(cx + R * .40, ty + R * .11, cx + R * .18, ty + R * .08, cx + R * .15, ty - R * .06)
    cr.close_path()

def _fem_skin_torso(cr, cx, ty, R, skin, cleavage=True, navel=True, cleav_y=.30):
    _fem_body_path(cr, cx, ty, R)
    g_sk = cairo.LinearGradient(cx - R * .46, ty, cx + R * .46, ty + R * 1.20)
    g_sk.add_color_stop_rgb(0, *sh(skin, 1.03)); g_sk.add_color_stop_rgb(.62, *skin); g_sk.add_color_stop_rgb(1, *sh(skin, .89))
    cr.set_source(g_sk); cr.fill_preserve()
    cr.save(); cr.clip()
    # soft chin shadow on slender neck
    ell(cr, cx, ty - R * .02, R * .20, R * .09); cr.set_source_rgba(.35, .15, .14, .18); cr.fill()
    # delicate collarbones
    for s in (-1, 1):
        stroke_curve(cr, [(cx + s * R * .05, ty + R * .16), (cx + s * R * .16, ty + R * .14),
                          (cx + s * R * .26, ty + R * .13), (cx + s * R * .35, ty + R * .16)], R * .017, H('#D9A58E'))
    if cleavage:
        # soft peach cleavage valley shading + crisp anime Y-curve cleavage lines
        ell(cr, cx, ty + R * (cleav_y + .10), R * .075, R * .12); cr.set_source_rgba(.84, .50, .42, .26); cr.fill()
        limb(cr, (cx, ty + R * (cleav_y + .02)), (cx, ty + R * (cleav_y + .22)), R * .024, H('#8F5446'))
        for s in (-1, 1):
            # upper rounded breast contour arcs meeting at the cleavage valley
            stroke_curve(cr, [(cx + s * R * .015, ty + R * (cleav_y + .06)),
                              (cx + s * R * .07, ty + R * (cleav_y - .01)),
                              (cx + s * R * .16, ty + R * (cleav_y - .02)),
                              (cx + s * R * .23, ty + R * (cleav_y + .03))], R * .022, H('#9C6050'))
            # subtle warm highlight on upper chest curves
            ell(cr, cx + s * R * .14, ty + R * (cleav_y + .04), R * .065, R * .035, s * -.2)
            cr.set_source_rgba(1, .98, .96, .48); cr.fill()
    if navel:
        for s in (-1, 1):
            stroke_curve(cr, [(cx + s * R * .21, ty + R * .84), (cx + s * R * .20, ty + R * .90),
                              (cx + s * R * .21, ty + R * .96), (cx + s * R * .24, ty + R * 1.02)], R * .022, H('#F0CCBA'))
        dot(cr, cx, ty + R * .93, R * .017, R * .026, H('#C88E78'))
    cr.restore()
    _fem_body_path(cr, cx, ty, R)
    cr.set_source_rgb(*INK); cr.set_line_width(R * .048); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()

def _bust_shading(cr, cx, top_y, R, shade_col, hi_col=(1, 1, 1), hi_a=.28, cup_y=.38, depth=.13):
    """Crisp 3D rounded anime bust shading: two sculpted under-bust crescents + glossy upper-cup highlights."""
    for s in (-1, 1):
        # upper-outer rounded cup highlight
        ell(cr, cx + s * R * .20, top_y + R * (cup_y - .15), R * .135, R * .080, s * -.25)
        cr.set_source_rgba(*hi_col, hi_a); cr.fill()
        # sculpted under-bust shadow crescent
        stroke_curve(cr, [(cx + s * R * .03, top_y + R * (cup_y - .02)),
                          (cx + s * R * .16, top_y + R * (cup_y + depth)),
                          (cx + s * R * .32, top_y + R * (cup_y + depth * .78)),
                          (cx + s * R * .43, top_y + R * (cup_y - .04))], R * .048, shade_col)
        # crisp thin under-bust contour line for unmistakable 3D form
        stroke_curve(cr, [(cx + s * R * .05, top_y + R * (cup_y + .01)),
                          (cx + s * R * .17, top_y + R * (cup_y + depth * .92)),
                          (cx + s * R * .31, top_y + R * (cup_y + depth * .70)),
                          (cx + s * R * .40, top_y + R * (cup_y - .02))], R * .020, sh(shade_col, .65))

def _fem_legs(cr, cx, hip_y, fy, R, P, spread, skin, nominal, stocking_fn, shoe_fn, bend_k=.14):
    """Shapely tapered feminine legs with natural gentle knee bend (no bow-legged frog splay!)."""
    lw = R * .052
    ank = fy - R * .11
    def bez_pt(p0, c, p1, t):
        x = (1-t)**2*p0[0] + 2*(1-t)*t*c[0] + t*t*p1[0]
        y = (1-t)**2*p0[1] + 2*(1-t)*t*c[1] + t*t*p1[1]
        dx = 2*(1-t)*(c[0]-p0[0]) + 2*t*(p1[0]-c[0])
        dy = 2*(1-t)*(c[1]-p0[1]) + 2*t*(p1[1]-c[1])
        n = math.hypot(dx, dy) or 1
        return x, y, dx/n, dy/n
    def leg_r(t):
        # curvy, plump shapely upper thighs tapering gracefully to dainty ankles
        base = R * (.182 * (1 - t) + .090 * t)
        curve = R * (.020 * math.sin(math.pi * min(1, t * 1.35)) - .008 * math.exp(-((t - .46) / .06) ** 2))
        return base + curve
    for s in (-1, 1):
        dx, lift = (P['legs'][s] if P and 'legs' in P else (0, 0))
        hip = (cx + s * spread * R, hip_y)
        foot = (hip[0] + (dx - s * .02) * R, ank - lift * R)
        d = math.hypot(foot[0] - hip[0], foot[1] - hip[1])
        bend = math.sqrt(max(0, nominal**2 - d**2)) * bend_k
        mid = ((hip[0] + foot[0]) / 2 + s * bend, (hip[1] + foot[1]) / 2 + bend * .1)
        c = (2 * mid[0] - (hip[0] + foot[0]) / 2, 2 * mid[1] - (hip[1] + foot[1]) / 2)
        pt = lambda t, _h=hip, _c=c, _f=foot: bez_pt(_h, _c, _f, t)
        ts_all = [i / 18 for i in range(19)]
        pts_all = [pt(t) for t in ts_all]
        l_all = [(px - ny * leg_r(t), py + nx * leg_r(t)) for (px, py, nx, ny), t in zip(pts_all, ts_all)]
        r_all = [(px + ny * leg_r(t), py - nx * leg_r(t)) for (px, py, nx, ny), t in zip(pts_all, ts_all)]
        poly(cr, l_all + r_all[::-1], skin, lw)
        cr.new_path(); cr.move_to(pts_all[2][0], pts_all[2][1])
        for px, py, *_ in pts_all[3:9]: cr.line_to(px, py)
        cr.set_source_rgba(1, .84, .82, .35); cr.set_line_width(R * .055); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        if stocking_fn: stocking_fn(cr, pt, leg_r, s, lw)
        shoe_fn(cr, foot, s)

def _fem_arms(cr, cx, sy, R, w, skin, body, hold, sleeve_col=None, sleeve_range=(.18, .56),
              sleeve_w_k=.66, cuff_col=None, stripe_col=None, bracelet_s=None):
    """Slender bare feminine arms with anime-matched thin outline & seamless shoulder attachment."""
    lw = R * .165; hold = hold or {}
    for s in (-1, 1):
        sx = cx + s * w * .43
        e = {'down': (sx + s * R * .20, sy + R * .68), 'up': (sx + s * R * .42, sy - R * .45),
             'hips': (sx + s * R * .05, sy + R * .55), 'cross': (cx - s * R * .2, sy + R * .5),
             'wide': (sx + s * R * .7, sy + R * .1)}.get(body, (sx + s * R * .20, sy + R * .68))
        if s in hold: e = hold[s]
        c = ((sx + e[0]) / 2 + s * R * .12, (sy + e[1]) / 2 + R * .06)
        c1 = (sx + (c[0] - sx) * 2 / 3, sy + (c[1] - sy) * 2 / 3)
        c2 = (e[0] + (c[0] - e[0]) * 2 / 3, e[1] + (c[1] - e[1]) * 2 / 3)
        # sleek anime-weight outline matching PNG linework (not heavy thick cartoon border!)
        for lw_, col in ((lw + R * .058, INK), (lw, skin)):
            cr.new_path(); cr.move_to(sx, sy); cr.curve_to(*c1, *c2, *e)
            cr.set_source_rgb(*col); cr.set_line_width(lw_); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        def pt(t):
            x = (1-t)**2*sx + 2*(1-t)*t*c[0] + t*t*e[0]
            y = (1-t)**2*sy + 2*(1-t)*t*c[1] + t*t*e[1]
            dx = 2*(1-t)*(c[0]-sx) + 2*t*(e[0]-c[0])
            dy = 2*(1-t)*(c[1]-sy) + 2*t*(e[1]-c[1])
            n = math.hypot(dx, dy) or 1
            return x, y, dx/n, dy/n
        if sleeve_col is not None:
            t0, t1 = sleeve_range
            ts = [t0 + (t1 - t0) * i / 7 for i in range(8)]
            spts = [pt(t) for t in ts]
            sw = lw * sleeve_w_k
            lp = [(px - ny * sw, py + nx * sw) for px, py, nx, ny in spts]
            rp = [(px + ny * sw, py - nx * sw) for px, py, nx, ny in spts]
            poly(cr, lp + rp[::-1], sleeve_col, R * .045)
            if stripe_col:
                limb(cr, (spts[1][0], spts[1][1]), (spts[-2][0], spts[-2][1]), R * .040, stripe_col)
            if cuff_col:
                px, py, nx, ny = spts[-1]
                tx, ty_ = -ny, nx
                limb(cr, (px - tx * sw * .95, py - ty_ * sw * .95), (px + tx * sw * .95, py + ty_ * sw * .95), R * .072, INK)
                limb(cr, (px - tx * sw * .92, py - ty_ * sw * .92), (px + tx * sw * .92, py + ty_ * sw * .92), R * .048, cuff_col)
        if bracelet_s == s:
            px, py, nx, ny = pt(.86); tx, ty_ = -ny, nx
            limb(cr, (px - tx * lw * .56, py - ty_ * lw * .56), (px + tx * lw * .56, py + ty_ * lw * .56), R * .045, H('#E6C46A'))
        _t.hand2(cr, e, R * .148, skin, s)

def _fem_shorts(cr, cx, ly, R, col, col_d, belt_col=None, chain=False):
    """High-waisted fitted shorts with fly seam, button & cuffs."""
    top = ly - R * .20; mid_y = ly + R * .12; hem_y = ly + R * .21
    poly(cr, [
        (cx - R * .35, top), (cx + R * .35, top),
        (cx + R * .48, hem_y), (cx + R * .05, hem_y),
        (cx, mid_y),
        (cx - R * .05, hem_y), (cx - R * .48, hem_y)
    ], col, R * .050)
    # fly seam + pocket seams
    limb(cr, (cx, top + R * .08), (cx, mid_y - R * .01), R * .022, col_d)
    for s in (-1, 1):
        stroke_curve(cr, [(cx + s * R * .35, top + R * .10), (cx + s * R * .30, top + R * .18),
                          (cx + s * R * .24, top + R * .22), (cx + s * R * .18, top + R * .22)], R * .018, H('#45434E'))
        # rolled cuff line
        limb(cr, (cx + s * R * .07, hem_y - R * .035), (cx + s * R * .46, hem_y - R * .035), R * .018, col_d)
    # waistband / belt
    rrect(cr, cx - R * .36, top - R * .02, R * .72, R * .09, R * .025); fs(cr, belt_col or col_d, R * .042)
    if belt_col:
        rrect(cr, cx - R * .075, top - R * .03, R * .15, R * .11, R * .025); fs(cr, H('#D8DCE4'), R * .03)
        rrect(cr, cx - R * .04, top - R * .005, R * .08, R * .06, R * .012); fs(cr, belt_col, 0, stroke=False)
    else:
        dot(cr, cx, top + R * .025, R * .028, R * .028, H('#AEB4BE'), R * .015)
    if chain:
        stroke_curve(cr, [(cx - R * .36, top + R * .08), (cx - R * .32, top + R * .20),
                          (cx - R * .22, top + R * .22), (cx - R * .16, top + R * .14)], R * .024, H('#D8DCE4'))

def _fem_heel(cr, f, s, R, col, boot_h=0.0):
    """Sleek pointed black pump or heeled ankle boot."""
    x, y = f[0] + s * R * .02, f[1]
    if boot_h > 0:
        rrect(cr, x - R * .115, y - R * boot_h, R * .23, R * (boot_h + .05), R * .04); fs(cr, col, R * .045)
    poly(cr, [(x - R * .12, y - R * .03), (x + R * .12, y - R * .03),
              (x + R * .14, y + R * .09), (x, y + R * .17), (x - R * .14, y + R * .09)], col, R * .048)
    # glossy specular streak
    limb(cr, (x - R * .04, y + R * .01), (x - R * .02, y + R * .09), R * .022, H('#54505C'))

def _hair_path(cr, cx, cy, R, cmds):
    cr.new_path()
    for c in cmds:
        k, v = c[0], [float(n) for n in c[1:].split()]
        p = [(cx + v[i] * R) if i % 2 == 0 else (cy + v[i] * R) for i in range(len(v))]
        {'M': cr.move_to, 'L': cr.line_to, 'C': cr.curve_to}[k](*p)
    cr.close_path()

def _hair_grad_shape(cr, cx, cy, R, cmds, c_top, c_bot, y0=-1.15, y1=1.6, lw=.048, stroke=True):
    """Draw a sculpted hair layer with smooth vertical gradient & crisp outline."""
    _hair_path(cr, cx, cy, R, cmds)
    g = cairo.LinearGradient(cx, cy + y0 * R, cx, cy + y1 * R)
    g.add_color_stop_rgb(0, *c_top); g.add_color_stop_rgb(1, *c_bot)
    cr.set_source(g); cr.fill_preserve()
    if stroke:
        cr.set_source_rgb(*INK); cr.set_line_width(R * lw); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
    else:
        cr.new_path()

def _hair_gloss(cr, cx, cy, R, col, y_off=-.64):
    """Silky translucent anime hair gloss (trending soft double-band shine)."""
    # soft outer glow band
    cr.save()
    for pts, w_ in (
        ([(-.64, y_off + .09), (-.40, y_off - .05), (-.14, y_off - .07), (.02, y_off - .03)], .082),
        ([(.12, y_off - .03), (.30, y_off - .07), (.50, y_off - .02), (.66, y_off + .10)], .074),
    ):
        cr.new_path(); cr.move_to(cx + pts[0][0] * R, cy + pts[0][1] * R)
        cr.curve_to(cx + pts[1][0] * R, cy + pts[1][1] * R, cx + pts[2][0] * R, cy + pts[2][1] * R, cx + pts[3][0] * R, cy + pts[3][1] * R)
        cr.set_source_rgba(*col, .55); cr.set_line_width(R * w_); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        cr.new_path(); cr.move_to(cx + pts[0][0] * R, cy + pts[0][1] * R)
        cr.curve_to(cx + pts[1][0] * R, cy + pts[1][1] * R, cx + pts[2][0] * R, cy + pts[2][1] * R, cx + pts[3][0] * R, cy + pts[3][1] * R)
        cr.set_source_rgba(1, 1, 1, .32); cr.set_line_width(R * w_ * .42); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    cr.restore()

def _hair_strands(cr, cx, cy, R, strokes, col, lw=.018):
    """Draw delicate fine inner hair-strand flow lines for realistic anime hair depth."""
    for pts in strokes:
        line(cr, cx, cy, R, pts, col, lw)

def _hair_halo(cr, cx, cy, R, col, y_off=-.66, thick=.065):
    _hair_gloss(cr, cx, cy, R, col, y_off)

def _earring(cr, x, y, R, kind='pearl'):
    """Glamorous chibi earrings: pearl drop, gold heart, or purple diamond."""
    if kind == 'pearl':
        dot(cr, x, y + R * .06, R * .072, R * .072, WHITE, R * .030)
        dot(cr, x - R * .02, y + R * .04, R * .022, R * .022, H('#FFF5FA'))
    elif kind == 'heart':
        dot(cr, x - R * .036, y + R * .04, R * .044, R * .044, H('#FFD94A'), R * .022)
        dot(cr, x + R * .036, y + R * .04, R * .044, R * .044, H('#FFD94A'), R * .022)
        poly(cr, [(x - R * .075, y + R * .055), (x + R * .075, y + R * .055), (x, y + R * .14)], H('#FFD94A'), R * .022)
    elif kind == 'diamond':
        poly(cr, [(x, y - R * .02), (x + R * .06, y + R * .08), (x, y + R * .18), (x - R * .06, y + R * .08)], H('#B472F0'), R * .028)
        dot(cr, x - R * .01, y + R * .06, R * .018, R * .030, H('#EAD4FF'))

def _heart_icon(cr, x, y, r, col, lw=None):
    lw = lw or r * .32
    cr.new_path()
    cr.move_to(x, y + r * .85)
    cr.curve_to(x - r * 1.25, y + r * .10, x - r * 1.15, y - r * .95, x, y - r * .32)
    cr.curve_to(x + r * 1.15, y - r * .95, x + r * 1.25, y + r * .10, x, y + r * .85)
    cr.close_path(); fs(cr, col, lw)

def _fem_choker(cr, cx, ty, R, pendant='ring', col='#1E1C22', charm_col='#DCE0E8'):
    rrect(cr, cx - R * .18, ty + R * .01, R * .36, R * .072, R * .028); fs(cr, H(col), R * .034)
    if pendant == 'heart':
        _heart_icon(cr, cx, ty + R * .085, R * .068, H(charm_col), R * .024)
    elif pendant == 'ring':
        dot(cr, cx, ty + R * .10, R * .044, R * .048, H(charm_col), R * .024)
        dot(cr, cx, ty + R * .10, R * .020, R * .022, H('#FFF0E4'))
    else:
        dot(cr, cx, ty + R * .046, R * .038, R * .032, H(charm_col), R * .02)

# ------------------------------------------------------------------ CRUSH
@posed
def crush(cr, cx, fy, R, e, body='down'):
    """Crush: voluminous side-swept Hollywood brown waves + pink bow w/ pearl chain (R) + pearl drop earrings, white-pink heart choker, deep halter pink tie-front crop top + detached pink off-shoulder sleeves, white wrap mini skirt w/ high slit & heart clasp, bare shapely legs, white ankle-strap heels."""
    skin = H('#FFF0E6')
    hair = H('#754238'); hair_d = H('#4B2620'); hair_hi = H('#C48778'); hair_tip = H('#8C5246')
    pink = H('#F78BB0'); pink_d = H('#D6628B'); pink_hi = H('#FFC0D6')
    eye_cols = ('#4A1228', '#B83460', '#ED6490', '#FFB8D0')

    ly = fy - R * 1.12; ty = ly - R * 1.20; cy = ty - R * .88
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy - R * .11) - ly; _dr = (P or {}).get('drop', 0) * R
    ly += _dr; ty += _dr; cy += _dr

    hb(cr, cx, ty, R, e)
    if not _hair_png(cr, 'crush_back', cx, cy + R * .52, R * 3.55, R * 3.85):
        # 1) HUGE, billowing glamorous Hollywood chocolate-brown waves cascading down both sides
        _hair_grad_shape(cr, cx, cy, R, [
            'M -.52 -1.24',
            'C -1.32 -1.04 -1.44 -.26 -1.36 .42',
            'C -1.68 .88 -1.64 1.48 -1.32 1.88',
            'C -1.52 2.16 -1.32 2.40 -.96 2.34',
            'C -.76 2.28 -.64 2.02 -.54 1.66',
            'L .54 1.66',
            'C .64 2.02 .78 2.28 1.02 2.34',
            'C 1.40 2.38 1.64 2.08 1.46 1.76',
            'C 1.78 1.32 1.74 .70 1.46 .26',
            'C 1.50 -.44 1.28 -1.06 .52 -1.24',
            'C .18 -1.36 -.18 -1.36 -.52 -1.24'
        ], hair, hair_d, -1.3, 2.35, lw=.054)
        for s in (-1, 1):
            # delicate curled flyaway wisp at bottom outer wave
            _hair_grad_shape(cr, cx, cy, R, [
                f'M {s*1.34} 1.66', f'C {s*1.58} 1.84 {s*1.66} 2.10 {s*1.44} 2.26',
                f'C {s*1.36} 2.08 {s*1.30} 1.92 {s*1.20} 1.78'
            ], hair, hair_tip, 1.6, 2.3, lw=.034)
            _hair_strands(cr, cx, cy, R, [
                [(s*1.02, -.12), (s*1.32, .48), (s*1.04, 1.12), (s*1.24, 1.78)],
                [(s*1.18, .12), (s*1.48, .72), (s*1.18, 1.34), (s*1.36, 1.98)],
                [(s*.86, .66), (s*1.08, 1.18), (s*.84, 1.68), (s*.98, 2.16)],
                [(s*1.28, .92), (s*1.52, 1.32), (s*1.30, 1.76), (s*1.18, 2.18)],
            ], hair_d, .020)
            _hair_strands(cr, cx, cy, R, [
                [(s*1.26, .46), (s*1.48, .92), (s*1.24, 1.44), (s*1.34, 1.96)],
                [(s*.94, .92), (s*1.12, 1.36), (s*.92, 1.78), (s*1.02, 2.12)],
            ], hair_hi, .026)
    he(cr)

    # 2) Shapely bare legs + sleek white ankle-strap heels
    def _white_heel(cr, f, s):
        _fem_heel(cr, f, s, R, WHITE, boot_h=0.0)
        limb(cr, (f[0] - R * .10, f[1] - R * .06), (f[0] + R * .10, f[1] - R * .06), R * .034, INK)
        limb(cr, (f[0] - R * .09, f[1] - R * .06), (f[0] + R * .09, f[1] - R * .06), R * .018, WHITE)
    _fem_legs(cr, cx, ly, fy, R, P, .20, skin, _nom, None, _white_heel)

    # 3) Slender arms with detached pink off-shoulder sleeves (tay roi) & white cuff trim
    w_torso = R * .82
    hold = pose_hold(P, cx, ty + R * .22, R, w_torso, 1.0, None)
    _arms = lambda: _fem_arms(cr, cx, ty + R * .22, R, w_torso, skin, body, hold,
                              sleeve_col=pink, sleeve_range=(.26, .84), sleeve_w_k=.76, cuff_col=WHITE)
    if _lay == 'back': _arms()

    if not _outfit_png(cr, 'crush_torso', cx, ty + R * .70, None, R * 1.72):
        # 4) Curvy bare torso + white choker w/ pink heart + deep plunging pink halter tie-front crop top
        _fem_skin_torso(cr, cx, ty, R, skin, cleavage=True, navel=True, cleav_y=.24)
        _fem_choker(cr, cx, ty, R, pendant='heart', col='#FFFFFF', charm_col='#F78BB0')
        top_y = ty + R * .22; hem_y = ty + R * .76
        for s in (-1, 1):
            limb(cr, (cx + s * R * .16, ty + R * .08), (cx + s * R * .28, top_y + R * .08), R * .055, INK)
            limb(cr, (cx + s * R * .16, ty + R * .08), (cx + s * R * .28, top_y + R * .08), R * .030, pink)
        def top_path():
            cr.new_path()
            cr.move_to(cx - R * .34, top_y)
            cr.curve_to(cx - R * .20, top_y + R * .06, cx - R * .09, top_y + R * .24, cx, top_y + R * .38)
            cr.curve_to(cx + R * .09, top_y + R * .24, cx + R * .20, top_y + R * .06, cx + R * .34, top_y)
            cr.curve_to(cx + R * .52, top_y + R * .20, cx + R * .48, top_y + R * .48, cx + R * .26, hem_y)
            cr.curve_to(cx + R * .12, hem_y, cx + R * .05, hem_y - R * .08, cx, top_y + R * .42)
            cr.curve_to(cx - R * .05, hem_y - R * .08, cx - R * .12, hem_y, cx - R * .26, hem_y)
            cr.curve_to(cx - R * .48, top_y + R * .48, cx - R * .52, top_y + R * .20, cx - R * .34, top_y)
            cr.close_path()
        top_path()
        g_top = cairo.LinearGradient(cx - R * .48, top_y, cx + R * .48, hem_y)
        g_top.add_color_stop_rgb(0, *pink_hi); g_top.add_color_stop_rgb(.45, *pink); g_top.add_color_stop_rgb(1, *pink_d)
        cr.set_source(g_top); cr.fill_preserve()
        cr.save(); cr.clip()
        _bust_shading(cr, cx, top_y, R, sh(pink_d, .82), (1, .90, .94), .42, cup_y=.38, depth=.13)
        cr.restore()
        top_path(); cr.set_source_rgb(*INK); cr.set_line_width(R * .046); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
        by_ = top_y + R * .44
        for s in (-1, 1):
            poly(cr, [(cx, by_), (cx + s * R * .15, by_ + R * .16), (cx + s * R * .05, by_ + R * .20)], pink_d, R * .030)
            poly(cr, [(cx, by_), (cx + s * R * .16, by_ - R * .04), (cx + s * R * .14, by_ + R * .08)], pink_hi, R * .030)
        dot(cr, cx, by_, R * .048, R * .045, pink, R * .030)

        # 5) White high-waisted wrap mini skirt with high right-thigh slit & pink-gold heart clasp
        sk_top = ly - R * .18; sk_bot = ly + R * .26
        cr.new_path()
        cr.move_to(cx - R * .36, sk_top); cr.line_to(cx + R * .36, sk_top)
        cr.curve_to(cx + R * .54, ly - R * .02, cx + R * .56, ly + R * .14, cx + R * .52, sk_bot)
        cr.line_to(cx + R * .36, sk_top + R * .14)
        cr.curve_to(cx + R * .20, sk_bot - R * .02, cx - R * .16, sk_bot + R * .04, cx - R * .50, sk_bot - R * .02)
        cr.curve_to(cx - R * .54, ly + R * .12, cx - R * .52, ly - R * .02, cx - R * .36, sk_top)
        cr.close_path()
        g_sk = cairo.LinearGradient(cx - R * .52, sk_top, cx + R * .52, sk_bot)
        g_sk.add_color_stop_rgb(0, 1, 1, 1); g_sk.add_color_stop_rgb(.65, *H('#FAF7FC')); g_sk.add_color_stop_rgb(1, *H('#E4DCE8'))
        cr.set_source(g_sk); cr.fill_preserve()
        cr.set_source_rgb(*INK); cr.set_line_width(R * .048); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
        stroke_curve(cr, [(cx - R * .22, sk_bot - R * .02), (cx + R * .02, ly + R * .10),
                          (cx + R * .20, ly), (cx + R * .34, sk_top + R * .12)], R * .024, H('#C8BECF'))
        _heart_icon(cr, cx + R * .32, sk_top + R * .12, R * .095, H('#FFE07A'), R * .030)
        _heart_icon(cr, cx + R * .32, sk_top + R * .12, R * .060, pink, R * .018)

    if _lay == 'front': _arms()

    # 6) Head, cute ears w/ pearl drop earrings, sparkly rose eyes, HUGE glamorous 7/3 Hollywood wave bangs, pink bow + pearl chain (R)
    hb(cr, cx, ty, R, e)
    for s in (-1, 1):
        dot(cr, cx + s * R * .96, cy + R * .16, R * .10, R * .16, skin, R * .044)
        _earring(cr, cx + s * R * 1.00, cy + R * .32, R, 'pearl')
    _chibi_head(cr, cx, cy, R, skin, .98, .92)
    ee = dict(e); ee.setdefault('blush', True)
    _anime_face(cr, cx, cy, R, ee, eye_cols, y_off=.07)
    ba = ee.get('brow', (0, 0))
    for s in (-1, 1):
        brow(cr, cx + s * R * .32, cy - R * .20, R, ba[0] * .8, ba[1], s, .65, hair_d, .15)

    if not _hair_png(cr, 'crush_front', cx - R * .03, cy + R * .11, R * 3.15, R * 3.10):
        _hair_grad_shape(cr, cx, cy, R, [
            'M -1.04 .36',
            'C -1.24 -.14 -1.20 -.88 -.72 -1.26',
            'C -.36 -1.52 .16 -1.50 .42 -1.26',
            'C .76 -1.32 1.08 -1.00 1.18 -.46',
            'C 1.24 -.08 1.18 .32 1.02 .52',
            'C .94 .24 .96 -.08 .88 -.30',
            'C .76 -.48 .58 -.60 .42 -.80',
            'C .26 -.54 -.06 -.46 -.36 -.44',
            'C -.66 -.42 -.86 -.24 -.90 .08',
            'C -.92 .24 -.96 .34 -1.04 .36'
        ], hair, hair_tip, -1.5, .5, lw=.052)
        _hair_strands(cr, cx, cy, R, [
            [(.38, -.82), (.04, -1.20), (-.56, -1.06), (-.98, -.28)],
            [(.34, -.78), (-.12, -1.02), (-.64, -.86), (-.94, -.04)],
            [(.28, -.74), (-.18, -.82), (-.58, -.64), (-.88, .12)],
            [(.46, -.84), (.74, -.98), (.98, -.72), (1.06, -.18)],
            [(.44, -.80), (.68, -.84), (.88, -.56), (.98, -.02)],
        ], hair_d, .018)
        _hair_gloss(cr, cx, cy, R, hair_hi, y_off=-.88)

        bx, by = cx + R * .98, cy - R * .54
        for k in range(5):
            dot(cr, bx + R * (.05 + k * .05), by + R * (.18 + k * .11), R * .045, R * .045, WHITE, R * .022)
        cr.save(); cr.translate(bx, by); cr.rotate(.52)
        poly(cr, [(-R*.04, R*.04), (-R*.14, R*.32), (R*.0, R*.24)], pink_d, R*.034)
        poly(cr, [(R*.04, R*.04), (R*.16, R*.32), (R*.02, R*.24)], pink_d, R*.034)
        for s in (-1, 1):
            cr.new_path(); cr.move_to(0, 0)
            cr.curve_to(s*R*.14, -R*.24, s*R*.40, -R*.22, s*R*.38, R*.02)
            cr.curve_to(s*R*.36, R*.20, s*R*.14, R*.18, 0, R*.04); cr.close_path()
            fs(cr, pink, R * .044)
            dot(cr, s*R*.20, -R*.05, R*.065, R*.032, pink_hi, rot=s*-.2)
        dot(cr, 0, R*.01, R*.088, R*.082, pink, R*.042)
        cr.restore()

    he(cr)
    if _lay == 'late': _arms()
    return cy


# ------------------------------------------------------------------ BESTIE
@posed
def bestie(cr, cx, fy, R, e, body='down'):
    """Bestie: lush high curly chestnut twin-tails w/ 2 big yellow ribbon bows + gold heart earrings, black-gold heart choker, yellow plunging halter tie-front crop top + puffy yellow off-shoulder bomber jacket, white micro shorts w/ gold heart belt buckle, white thigh-high socks w/ double yellow stripes, yellow-white sneakers."""
    skin = H('#FFF0E6')
    hair = H('#924E38'); hair_d = H('#5E2E1E'); hair_hi = H('#D28C6E'); hair_tip = H('#AE6448')
    yel = H('#F8CF4A'); yel_d = H('#D6A228'); yel_hi = H('#FFE888')
    eye_cols = ('#4A200A', '#AE5C1E', '#E4983E', '#FFE28A')

    ly = fy - R * 1.12; ty = ly - R * 1.20; cy = ty - R * .88
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy - R * .11) - ly; _dr = (P or {}).get('drop', 0) * R
    ly += _dr; ty += _dr; cy += _dr

    hb(cr, cx, ty, R, e)
    if not _hair_png(cr, 'bestie_back', cx - R * .02, cy + R * .50, R * 3.32, R * 3.65):
        for s in (-1, 1):
            _hair_grad_shape(cr, cx, cy, R, [
                f'M {s*.78} -.94',
                f'C {s*1.38} -1.16 {s*1.68} -.54 {s*1.52} .18',
                f'C {s*1.38} .72 {s*1.74} 1.14 {s*1.46} 1.56',
                f'C {s*1.26} 1.78 {s*.96} 1.66 {s*1.04} 1.32',
                f'C {s*1.12} .96 {s*.94} .54 {s*1.08} .08',
                f'C {s*1.16} -.34 {s*.96} -.68 {s*.68} -.66'
            ], hair, hair_tip, -1.1, 1.7, lw=.052)
            _hair_grad_shape(cr, cx, cy, R, [
                f'M {s*1.14} .14',
                f'C {s*1.44} .54 {s*1.52} 1.06 {s*1.28} 1.44',
                f'C {s*1.10} 1.52 {s*.96} 1.32 {s*1.06} .98',
                f'C {s*1.12} .68 {s*1.08} .36 {s*1.02} .16'
            ], hair_d, hair, .1, 1.5, lw=.038)
            _hair_strands(cr, cx, cy, R, [
                [(s*1.04, -.76), (s*1.36, -.24), (s*1.16, .48), (s*1.30, 1.22)],
                [(s*1.22, -.52), (s*1.52, .08), (s*1.34, .76), (s*1.44, 1.42)],
                [(s*1.12, .42), (s*1.32, .84), (s*1.18, 1.26), (s*1.22, 1.56)],
            ], hair_d, .018)
            line(cr, cx, cy, R, [(s*1.20, -.68), (s*1.44, -.10), (s*1.24, .56), (s*1.36, 1.24)], hair_hi, .028)
    he(cr)
    if not (_OUTFIT_DIR / 'bestie_torso.png').exists():
        poly(cr, [(cx - R * .66, ty + R * .26), (cx + R * .66, ty + R * .26),
                  (cx + R * .58, ty + R * .90), (cx - R * .58, ty + R * .90)], yel_d, R * .048)

    def _socks(cr, pt, leg_r, s, lw):
        t0 = 0.44
        ts = [t0 + (1.0 - t0) * i / 12 for i in range(13)]
        pts = [pt(t) for t in ts]
        lp = [(px - ny * leg_r(t), py + nx * leg_r(t)) for (px, py, nx, ny), t in zip(pts, ts)]
        rp = [(px + ny * leg_r(t), py - nx * leg_r(t)) for (px, py, nx, ny), t in zip(pts, ts)]
        poly(cr, lp + rp[::-1], WHITE, lw * .85)
        for st in (t0 + .06, t0 + .13):
            px, py, nx, ny = pt(st); tx, ty_ = -ny, nx; rr = leg_r(st) * .96
            limb(cr, (px - tx * rr, py - ty_ * rr), (px + tx * rr, py + ty_ * rr), R * .034, yel)
    def _shoe(cr, f, s):
        x, y = f[0] + s * R * .03, f[1]
        rrect(cr, x - R * .22, y + R * .04, R * .44, R * .10, R * .05); fs(cr, WHITE, R * .042)
        rrect(cr, x - R * .21, y - R * .10, R * .42, R * .19, R * .09); fs(cr, yel, R * .048)
        for ly_ in (-.06, -.015):
            limb(cr, (x - R * .075, y + R * ly_), (x + R * .075, y + R * ly_), R * .024, WHITE)
    _fem_legs(cr, cx, ly, fy, R, P, .20, skin, _nom, _socks, _shoe)

    w_torso = R * .82
    hold = pose_hold(P, cx, ty + R * .22, R, w_torso, 1.0, None)
    _arms = lambda: _fem_arms(cr, cx, ty + R * .22, R, w_torso, skin, body, hold,
                              sleeve_col=yel, sleeve_range=(.22, .86), sleeve_w_k=.88, cuff_col=yel_d)
    if _lay == 'back': _arms()

    if not _outfit_png(cr, 'bestie_torso', cx, ty + R * .68, None, R * 1.68):
        _fem_skin_torso(cr, cx, ty, R, skin, cleavage=True, navel=True, cleav_y=.24)
        _fem_choker(cr, cx, ty, R, pendant='heart', col='#1E1C22', charm_col='#FFD84A')
        top_y = ty + R * .22; hem_y = ty + R * .76
        for s in (-1, 1):
            limb(cr, (cx + s * R * .16, ty + R * .08), (cx + s * R * .28, top_y + R * .08), R * .055, INK)
            limb(cr, (cx + s * R * .16, ty + R * .08), (cx + s * R * .28, top_y + R * .08), R * .030, yel)
        def top_path():
            cr.new_path()
            cr.move_to(cx - R * .34, top_y)
            cr.curve_to(cx - R * .20, top_y + R * .06, cx - R * .09, top_y + R * .24, cx, top_y + R * .38)
            cr.curve_to(cx + R * .09, top_y + R * .24, cx + R * .20, top_y + R * .06, cx + R * .34, top_y)
            cr.curve_to(cx + R * .52, top_y + R * .20, cx + R * .48, top_y + R * .48, cx + R * .26, hem_y)
            cr.curve_to(cx + R * .12, hem_y, cx + R * .05, hem_y - R * .08, cx, top_y + R * .42)
            cr.curve_to(cx - R * .05, hem_y - R * .08, cx - R * .12, hem_y, cx - R * .26, hem_y)
            cr.curve_to(cx - R * .48, top_y + R * .48, cx - R * .52, top_y + R * .20, cx - R * .34, top_y)
            cr.close_path()
        top_path()
        g_t = cairo.LinearGradient(cx - R * .48, top_y, cx + R * .48, hem_y)
        g_t.add_color_stop_rgb(0, *yel_hi); g_t.add_color_stop_rgb(.45, *yel); g_t.add_color_stop_rgb(1, *yel_d)
        cr.set_source(g_t); cr.fill_preserve()
        cr.save(); cr.clip()
        _bust_shading(cr, cx, top_y, R, sh(yel_d, .82), (1, .98, .85), .45, cup_y=.38, depth=.13)
        cr.restore()
        top_path(); cr.set_source_rgb(*INK); cr.set_line_width(R * .046); cr.stroke()
        by_ = top_y + R * .44
        for s in (-1, 1):
            poly(cr, [(cx, by_), (cx + s * R * .15, by_ + R * .16), (cx + s * R * .05, by_ + R * .20)], yel_d, R * .030)
            poly(cr, [(cx, by_), (cx + s * R * .16, by_ - R * .04), (cx + s * R * .14, by_ + R * .08)], yel_hi, R * .030)
        dot(cr, cx, by_, R * .048, R * .045, yel, R * .030)

        _fem_shorts(cr, cx, ly, R, WHITE, H('#D6CEDE'), belt_col=WHITE)
        _heart_icon(cr, cx, ly - R * .16, R * .095, H('#FFE066'), R * .028)
        _heart_icon(cr, cx, ly - R * .16, R * .052, WHITE, R * .014)

    if _lay == 'front': _arms()

    hb(cr, cx, ty, R, e)
    for s in (-1, 1):
        dot(cr, cx + s * R * .88, cy + R * .20, R * .085, R * .14, skin, R * .042)
        _earring(cr, cx + s * R * .92, cy + R * .35, R, 'heart')
    _chibi_head(cr, cx, cy, R, skin, .89, .88)
    ee = dict(e); ee.setdefault('blush', True)
    _anime_face(cr, cx, cy, R, ee, eye_cols, y_off=.09)
    ba = ee.get('brow', (0, 0))
    for s in (-1, 1):
        brow(cr, cx + s * R * .31, cy - R * .17, R, ba[0] * .8, ba[1], s, .65, hair_d, .15)

    if not _hair_png(cr, 'bestie_front', cx - R * .01, cy - R * .01, R * 3.56, R * 3.42):
        _hair_grad_shape(cr, cx, cy, R, [
            'M -1.04 .34',
            'C -1.24 -.16 -1.18 -.94 -.72 -1.26',
            'C -.40 -1.42 -.10 -1.32 .00 -1.16',
            'C .10 -1.32 .40 -1.42 .72 -1.26',
            'C 1.18 -.94 1.24 -.16 1.04 .34',
            'C .94 .16 .94 -.10 .86 -.30',
            'C .72 -.48 .46 -.54 .22 -.62',
            'C .10 -.68 .04 -.82 .00 -.94',
            'C -.04 -.82 -.10 -.68 -.22 -.62',
            'C -.46 -.54 -.72 -.48 -.86 -.30',
            'C -.94 -.10 -.94 .16 -1.04 .34'
        ], hair, hair_tip, -1.4, .4, lw=.052)
        for s in (-1, 1):
            _hair_strands(cr, cx, cy, R, [
                [(s*.04, -.96), (s*.34, -1.14), (s*.72, -.92), (s*.94, -.34)],
                [(s*.06, -.90), (s*.36, -.96), (s*.68, -.74), (s*.88, -.16)],
                [(s*.12, -.82), (s*.40, -.76), (s*.68, -.58), (s*.84, -.04)],
            ], hair_d, .018)
        _hair_gloss(cr, cx, cy, R, hair_hi, y_off=-.84)
        # 2 big bright yellow satin ribbon bows drawn cleanly ON TOP of twin-tail bases!
        for s in (-1, 1):
            bx, by = cx + s * R * .88, cy - R * .98
            cr.save(); cr.translate(bx, by); cr.rotate(s * .52)
            poly(cr, [(0, R*.06), (s*R*.14, R*.44), (s*R*.02, R*.36)], yel_d, R*.036)
            poly(cr, [(0, R*.06), (-s*R*.10, R*.38), (s*R*.02, R*.30)], yel_d, R*.034)
            for bs in (-1, 1):
                cr.new_path(); cr.move_to(0, 0)
                cr.curve_to(bs*R*.12, -R*.24, bs*R*.38, -R*.22, bs*R*.36, R*.02)
                cr.curve_to(bs*R*.34, R*.18, bs*R*.12, R*.16, 0, R*.04); cr.close_path()
                fs(cr, yel, R * .044)
                dot(cr, bs*R*.18, -R*.05, R*.06, R*.03, yel_hi)
            dot(cr, 0, R*.01, R*.085, R*.08, yel, R*.040)
            cr.restore()

    he(cr)
    if _lay == 'late': _arms()
    return cy


# ------------------------------------------------------------------ RIVAL
@posed
def rival(cr, cx, fy, R, e, body='down'):
    """Rival: HUGE glamorous plum-violet high ponytail + dramatic diagonal side bang (mai xeo) + purple diamond earrings + gold bangles, black-gold heart choker, plunging black halter maxi slit gown exposing right thigh w/ black-gold garter strap, sleek black strappy heels."""
    skin = H('#FFF0E6')
    hair = H('#4A2858'); hair_d = H('#281434'); hair_hi = H('#9868B0'); hair_tip = H('#683B7E')
    dress = H('#24222A'); dress_d = H('#15141A'); dress_hi = H('#44404E')
    eye_cols = ('#341458', '#8248BC', '#B87EE8', '#E5C6FF')

    ly = fy - R * 1.12; ty = ly - R * 1.20; cy = ty - R * .88
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy - R * .11) - ly; _dr = (P or {}).get('drop', 0) * R
    ly += _dr; ty += _dr; cy += _dr

    hb(cr, cx, ty, R, e)
    if not _hair_png(cr, 'rival_back', cx - R * .16, cy + R * .46, R * 3.65, R * 3.85):
        # 1) HUGE dramatic plum-violet high ponytail arching from high crown (-1.56*R) & cascading past hips
        _hair_grad_shape(cr, cx, cy, R, [
            'M .12 -1.14',
            'C .58 -1.70 1.48 -1.52 1.62 -.66',
            'C 1.76 .04 1.54 .74 1.70 1.38',
            'C 1.82 1.84 1.46 2.24 1.08 2.22',
            'C .90 2.02 1.08 1.58 1.00 1.04',
            'C .92 .44 1.14 -.20 1.04 -.74',
            'C .94 -1.04 .50 -1.08 .10 -1.02'
        ], hair, hair_d, -1.65, 2.25, lw=.054)
        _hair_grad_shape(cr, cx, cy, R, [
            'M 1.48 1.64', 'C 1.74 1.84 1.72 2.14 1.44 2.26', 'C 1.40 2.06 1.38 1.90 1.30 1.78'
        ], hair, hair_tip, 1.6, 2.3, lw=.034)
        _hair_strands(cr, cx, cy, R, [
            [(.62, -1.36), (1.26, -1.04), (1.40, -.16), (1.48, 1.12)],
            [(.88, -1.16), (1.28, -.52), (1.20, .38), (1.36, 1.56)],
            [(1.08, -.78), (1.44, -.04), (1.32, .88), (1.48, 1.84)],
            [(1.06, .66), (1.24, 1.24), (1.18, 1.74), (1.10, 2.10)],
        ], hair_d, .020)
        _hair_strands(cr, cx, cy, R, [
            [(.52, -1.42), (1.18, -1.20), (1.42, -.38), (1.44, .78)],
            [(1.16, .48), (1.34, 1.08), (1.28, 1.66), (1.18, 2.04)],
        ], hair_hi, .028)
        # thick black ponytail tie
        cr.save(); cr.translate(cx + R * .34, cy - R * 1.14); cr.rotate(.52)
        rrect(cr, -R * .20, -R * .08, R * .40, R * .16, R * .07); fs(cr, H('#1E1B24'), R * .042)
        cr.restore()
    he(cr)
    if not (_OUTFIT_DIR / 'rival_torso.png').exists():
        # flowing black maxi gown back tail behind legs
        poly(cr, [(cx - R * .48, ly), (cx + R * .44, ly), (cx + R * .56, fy - R * .08), (cx - R * .58, fy - R * .08)], dress_d, R * .048)

    # 2) Shapely bare legs + black-gold garter strap on right thigh + sleek black strappy high heels
    def _garter(cr, pt, leg_r, s, lw):
        if s == 1:
            lx, ly_, nx, ny = pt(.40); tx, ty_ = -ny, nx; rr = leg_r(.40) * 1.04
            limb(cr, (lx - tx * rr, ly_ - ty_ * rr), (lx + tx * rr, ly_ + ty_ * rr), R * .055, H('#18161E'))
            dot(cr, lx, ly_, R * .046, R * .046, H('#F2CA52'), R * .020)
    def _heel(cr, f, s):
        _fem_heel(cr, f, s, R, H('#1E1C24'), boot_h=0.0)
        limb(cr, (f[0] - R * .10, f[1] - R * .06), (f[0] + R * .10, f[1] - R * .06), R * .034, H('#1E1C24'))
    _fem_legs(cr, cx, ly, fy, R, P, .16, skin, _nom, _garter, _heel, bend_k=.06)

    # 3) Slender bare arms aligned cleanly to rival_torso shoulders
    w_torso = R * .66
    hold = pose_hold(P, cx, ty + R * .22, R, w_torso, 1.0, None)
    _arms = lambda: _fem_arms(cr, cx, ty + R * .22, R, w_torso, skin, body, hold, sleeve_col=None, bracelet_s=-1)
    if _lay == 'back': _arms()

    if not _outfit_png(cr, 'rival_torso', cx + R * .02, ty + R * 1.04, R * 1.12, R * 2.38):
        # 4) Curvy bare torso + black-gold heart choker + plunging black halter maxi slit gown
        _fem_skin_torso(cr, cx, ty, R, skin, cleavage=True, navel=False, cleav_y=.24)
        _fem_choker(cr, cx, ty, R, pendant='heart', col='#1E1C22', charm_col='#F2CA52')
        top_y = ty + R * .22
        for s in (-1, 1):
            limb(cr, (cx + s * R * .16, ty + R * .08), (cx + s * R * .28, top_y + R * .08), R * .052, INK)
        def gown_path():
            cr.new_path()
            # plunging halter keyhole V-neck
            cr.move_to(cx - R * .36, top_y)
            cr.curve_to(cx - R * .20, top_y + R * .04, cx - R * .08, top_y + R * .24, cx, top_y + R * .40)
            cr.curve_to(cx + R * .08, top_y + R * .24, cx + R * .20, top_y + R * .04, cx + R * .36, top_y)
            cr.curve_to(cx + R * .52, top_y + R * .20, cx + R * .46, top_y + R * .44, cx + R * .32, top_y + R * .58)
            # dramatic high slit exposing right hip & bare right leg!
            cr.curve_to(cx + R * .46, ly - R * .12, cx + R * .48, ly + R * .02, cx + R * .40, ly + R * .08)
            cr.curve_to(cx + R * .22, ly + R * .06, cx + R * .04, ly + R * .44, cx - R * .08, fy - R * .08)
            cr.line_to(cx - R * .54, fy - R * .08)
            cr.curve_to(cx - R * .52, ly + R * .34, cx - R * .54, ly - R * .06, cx - R * .34, top_y + R * .58)
            cr.curve_to(cx - R * .46, top_y + R * .44, cx - R * .52, top_y + R * .20, cx - R * .36, top_y)
            cr.close_path()
        gown_path()
        g_dr = cairo.LinearGradient(cx - R * .52, top_y, cx + R * .48, fy)
        g_dr.add_color_stop_rgb(0, *dress_hi); g_dr.add_color_stop_rgb(.42, *dress); g_dr.add_color_stop_rgb(1, *dress_d)
        cr.set_source(g_dr); cr.fill_preserve()
        cr.save(); cr.clip()
        _bust_shading(cr, cx, top_y, R, H('#100E14'), (1, 1, 1), .24, cup_y=.38, depth=.12)
        # glossy silk drape fold highlight
        stroke_curve(cr, [(cx - R * .24, ly), (cx - R * .30, ly + R * .36), (cx - R * .36, ly + R * .70), (cx - R * .40, fy - R * .14)], R * .04, H('#3A3644'))
        cr.restore()
        gown_path(); cr.set_source_rgb(*INK); cr.set_line_width(R * .048); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()

    if _lay == 'front': _arms()

    # 5) Head, cute ears w/ purple diamond earrings, violet eyes, voluminous high crown + dramatic sleek diagonal side bang (mai xeo)
    hb(cr, cx, ty, R, e)
    for s in (-1, 1):
        dot(cr, cx + s * R * .96, cy + R * .16, R * .10, R * .16, skin, R * .044)
        _earring(cr, cx + s * R * 1.00, cy + R * .32, R, 'diamond')
    _chibi_head(cr, cx, cy, R, skin, .98, .92)
    ee = dict(e); ee.setdefault('blush', True)
    _anime_face(cr, cx, cy, R, ee, eye_cols, y_off=.09)
    ba = ee.get('brow', (0, 0))
    for s in (-1, 1):
        brow(cr, cx + s * R * .32, cy - R * .18, R, ba[0] * .8, ba[1], s, .65, hair_d, .15)

    if not _hair_png(cr, 'rival_front', cx, cy - R * .06, R * 3.08, R * 3.00):
        _hair_grad_shape(cr, cx, cy, R, [
            'M -1.04 .58',
            'C -1.24 .06 -1.24 -.74 -.76 -1.16',
            'C -.42 -1.40 .10 -1.42 .50 -1.24',
            'C .92 -1.06 1.14 -.64 1.16 -.10',
            'C 1.18 .14 1.12 .34 1.00 .44',
            'C .92 .18 .92 -.10 .82 -.32',
            'C .66 -.56 .38 -.72 .18 -.90',
            'C .02 -.54 -.30 -.26 -.66 .06',       # long dramatic diagonal sweeping bang (mai xeo) framing left cheek!
            'C -.84 .26 -.92 .54 -.96 .88',
            'C -1.06 .82 -1.08 .70 -1.04 .58'
        ], hair, hair_tip, -1.4, .9, lw=.052)
        _hair_strands(cr, cx, cy, R, [
            [(.18, -.92), (-.26, -1.14), (-.84, -.76), (-1.00, .24)],
            [(.16, -.88), (-.20, -.92), (-.68, -.56), (-.96, .44)],
            [(.12, -.82), (-.16, -.66), (-.52, -.32), (-.88, .58)],
            [(.22, -.92), (.62, -.98), (.94, -.64), (1.02, -.10)],
            [(.24, -.86), (.56, -.84), (.82, -.50), (.94, .06)],
        ], hair_d, .018)
        _hair_gloss(cr, cx, cy, R, hair_hi, y_off=-.84)

    he(cr)
    if _lay == 'late': _arms()
    return cy


# ------------------------------------------------------------------ GAMER
@posed
def gamer(cr, cx, fy, R, e, body='down'):
    """Gamer: long flowing pastel lavender-silver waves + glowing purple LED cat-ear headphones + airy bangs + black X pin (R), black choker, black halter crop top w/ purple cat-paw print, off-shoulder black-purple hoodie, belted black pleated mini skirt w/ silver chain, mismatched stockings (solid black L, purple-black striped R), black-purple lace-up boots."""
    skin = H('#FFF0E6')
    hair = H('#DDD7EE'); hair_d = H('#9D94BA'); hair_hi = WHITE; hair_tip = H('#F0ECFA')
    pur = H('#8E56D6'); pur_d = H('#562C94'); black = H('#24222B'); pinkh = H('#F262B0')
    eye_cols = ('#5A103E', '#C83282', '#F268B2', '#FFB8E0')

    ly = fy - R * 1.12; ty = ly - R * 1.20; cy = ty - R * .88
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy - R * .11) - ly; _dr = (P or {}).get('drop', 0) * R
    ly += _dr; ty += _dr; cy += _dr

    hb(cr, cx, ty, R, e)
    if not _hair_png(cr, 'gamer_back', cx, cy + R * .50, R * 3.55, R * 3.75):
        # 1) Long, flowing, voluminous pastel lavender-silver waves cascading past hips!
        _hair_grad_shape(cr, cx, cy, R, [
            'M -.58 -1.12',
            'C -1.30 -.86 -1.42 -.12 -1.36 .54',
            'C -1.68 .98 -1.68 1.48 -1.34 1.82',
            'C -1.16 2.00 -.88 1.96 -.72 1.72',
            'L .72 1.72',
            'C .88 1.96 1.16 2.00 1.34 1.82',
            'C 1.68 1.48 1.68 .98 1.36 .54',
            'C 1.42 -.12 1.30 -.86 .58 -1.12'
        ], hair, hair_d, -1.1, 2.0, lw=.052)
        for s in (-1, 1):
            _hair_grad_shape(cr, cx, cy, R, [
                f'M {s*1.32} 1.48', f'C {s*1.58} 1.62 {s*1.64} 1.84 {s*1.44} 1.98',
                f'C {s*1.36} 1.84 {s*1.28} 1.70 {s*1.20} 1.60'
            ], hair, hair_tip, 1.4, 2.0, lw=.032)
            _hair_strands(cr, cx, cy, R, [
                [(s*1.04, .22), (s*1.30, .78), (s*1.10, 1.32), (s*1.22, 1.78)],
                [(s*1.20, .38), (s*1.46, .92), (s*1.30, 1.44), (s*1.34, 1.82)],
                [(s*.92, .76), (s*1.12, 1.24), (s*.96, 1.62), (s*1.04, 1.88)],
            ], hair_d, .018)
            line(cr, cx, cy, R, [(s*1.24, .56), (s*1.48, 1.04), (s*1.32, 1.46), (s*1.22, 1.76)], hair_hi, .030)
    he(cr)
    if not (_OUTFIT_DIR / 'gamer_torso.png').exists():
        # off-shoulder black hoodie back w/ purple hood & lining
        poly(cr, [(cx - R * .66, ty + R * .26), (cx + R * .66, ty + R * .26),
                  (cx + R * .58, ty + R * .92), (cx - R * .58, ty + R * .92)], pur, R * .048)

    # 2) Shapely legs: MISMATCHED stockings (solid black sheer L, purple-black horizontal stripes R) + lace-up black-purple boots
    def _stockings(cr, pt, leg_r, s, lw):
        t0 = 0.42
        ts = [t0 + (1.0 - t0) * i / 14 for i in range(15)]
        pts = [pt(t) for t in ts]
        lp = [(px - ny * leg_r(t), py + nx * leg_r(t)) for (px, py, nx, ny), t in zip(pts, ts)]
        rp = [(px + ny * leg_r(t), py - nx * leg_r(t)) for (px, py, nx, ny), t in zip(pts, ts)]
        if s == -1:
            # viewer's left: sleek solid sheer black thigh-high
            poly(cr, lp + rp[::-1], H('#27232C'), lw * .85)
            cr.new_path(); cr.move_to(pts[1][0], pts[1][1])
            for px, py, *_ in pts[2:-1]: cr.line_to(px, py)
            cr.set_source_rgba(*H('#665664'), .52); cr.set_line_width(R * .09); cr.stroke()
        else:
            # viewer's right: vibrant purple & black horizontal striped thigh-high!
            poly(cr, lp + rp[::-1], pur, lw * .85)
            for st in (.46, .54, .62, .70, .78, .86, .94):
                px, py, nx, ny = pt(st); tx, ty_ = -ny, nx; rr = leg_r(st) * .96
                limb(cr, (px - tx * rr, py - ty_ * rr), (px + tx * rr, py + ty_ * rr), R * .044, H('#1E1B24'))
    def _shoe(cr, f, s):
        x, y = f[0] + s * R * .03, f[1]
        rrect(cr, x - R * .22, y + R * .04, R * .44, R * .10, R * .05); fs(cr, pur_d, R * .042)
        rrect(cr, x - R * .21, y - R * .14, R * .42, R * .23, R * .09); fs(cr, black, R * .048)
        for ly_ in (-.09, -.04, .01):
            limb(cr, (x - R * .075, y + R * ly_), (x + R * .075, y + R * ly_), R * .022, H('#C898F8'))
    _fem_legs(cr, cx, ly, fy, R, P, .20, skin, _nom, _stockings, _shoe)

    # 3) Slender arms with off-shoulder purple-black oversized hoodie sleeves
    w_torso = R * .82
    hold = pose_hold(P, cx, ty + R * .22, R, w_torso, 1.0, None)
    _arms = lambda: _fem_arms(cr, cx, ty + R * .22, R, w_torso, skin, body, hold,
                              sleeve_col=pur, sleeve_range=(.22, .86), sleeve_w_k=.88, cuff_col=black)
    if _lay == 'back': _arms()

    if not _outfit_png(cr, 'gamer_torso', cx, ty + R * .69, None, R * 1.72):
        # 4) Curvy bare torso + black heart choker + deep plunging black halter crop top w/ purple cat-paw print
        _fem_skin_torso(cr, cx, ty, R, skin, cleavage=True, navel=True, cleav_y=.24)
        _fem_choker(cr, cx, ty, R, pendant='heart', col='#1E1C22', charm_col='#DCE0E8')
        top_y = ty + R * .22; hem_y = ty + R * .76
        for s in (-1, 1):
            limb(cr, (cx + s * R * .16, ty + R * .08), (cx + s * R * .28, top_y + R * .08), R * .052, INK)
        def cami_path():
            cr.new_path()
            cr.move_to(cx - R * .34, top_y)
            cr.curve_to(cx - R * .20, top_y + R * .06, cx - R * .09, top_y + R * .24, cx, top_y + R * .38)
            cr.curve_to(cx + R * .09, top_y + R * .24, cx + R * .20, top_y + R * .06, cx + R * .34, top_y)
            cr.curve_to(cx + R * .52, top_y + R * .20, cx + R * .48, top_y + R * .48, cx + R * .28, hem_y)
            cr.curve_to(cx + R * .10, hem_y + R * .02, cx - R * .10, hem_y + R * .02, cx - R * .28, hem_y)
            cr.curve_to(cx - R * .48, top_y + R * .48, cx - R * .52, top_y + R * .20, cx - R * .34, top_y)
            cr.close_path()
        cami_path(); fs(cr, black, R * .046, keep=True)
        cr.save(); cr.clip()
        _bust_shading(cr, cx, top_y, R, H('#100E14'), (1, 1, 1), .20, cup_y=.38, depth=.12)
        # cute purple/white cat-paw icon on right cup (viewer's right)!
        px, py = cx + R * .22, top_y + R * .32
        dot(cr, px, py, R * .056, R * .044, H('#CFA8FF'))
        for dx_, dy_ in ((-.06, -.055), (-.02, -.08), (.02, -.08), (.06, -.055)):
            dot(cr, px + dx_ * R, py + dy_ * R, R * .022, R * .026, H('#CFA8FF'))
        cr.restore()
        cami_path(); cr.set_source_rgb(*INK); cr.set_line_width(R * .046); cr.stroke()

        # 5) Black pleated belted mini skirt with silver buckle, hip chain & purple hem trim!
        sk_top = ly - R * .18; sk_bot = ly + R * .22; hem_w = R * .66
        poly(cr, [(cx - R * .36, sk_top), (cx + R * .36, sk_top), (cx + hem_w, sk_bot), (cx - hem_w, sk_bot)], black, R * .050)
        limb(cr, (cx - hem_w * .94, sk_bot - R * .03), (cx + hem_w * .94, sk_bot - R * .03), R * .032, pur)
        for k in (-.56, -.18, .18, .56):
            limb(cr, (cx + k * R * .32, sk_top + R * .08), (cx + k * hem_w * .90, sk_bot - R * .04), R * .024, H('#141218'))
        rrect(cr, cx - R * .38, sk_top - R * .02, R * .76, R * .09, R * .025); fs(cr, H('#18161E'), R * .040)
        rrect(cr, cx - R * .075, sk_top - R * .03, R * .15, R * .11, R * .025); fs(cr, H('#DCE0E8'), R * .028)
        stroke_curve(cr, [(cx + R * .14, sk_top + R * .07), (cx + R * .28, sk_top + R * .22),
                          (cx + R * .40, sk_top + R * .24), (cx + R * .46, sk_top + R * .14)], R * .024, H('#DCE0E8'))

    if _lay == 'front': _arms()

    # 6) Head, magenta eyes, playful smile, airy bangs, black X pin (R), glowing purple LED cat-ear headphones
    hb(cr, cx, ty, R, e)
    _chibi_head(cr, cx, cy, R, skin, .95, .90)
    ee = dict(e); ee.setdefault('blush', True)
    _anime_face(cr, cx, cy, R, ee, eye_cols, smile_kind='open', y_off=.07)
    ba = ee.get('brow', (0, 0))
    for s in (-1, 1):
        brow(cr, cx + s * R * .32, cy - R * .20, R, ba[0] * .8, ba[1], s, .65, hair_d, .15)

    if not _hair_png(cr, 'gamer_front', cx, cy - R * .06, R * 3.22, R * 3.20):
        _hair_grad_shape(cr, cx, cy, R, [
            'M -1.04 .44',
            'C -1.20 -.06 -1.16 -.82 -.80 -1.14',
            'C -.52 -1.32 -.18 -1.32 .00 -1.22',
            'C .18 -1.32 .52 -1.32 .80 -1.14',
            'C 1.16 -.82 1.20 -.06 1.04 .44',
            'C .94 .66 .80 .82 .70 .86',
            'C .78 .56 .88 .22 .88 -.10',
            'C .88 -.30 .76 -.42 .56 -.44',
            'C .38 -.42 .22 -.46 .12 -.58',
            'C .06 -.38 .00 -.28 -.04 -.24',
            'C -.08 -.38 -.14 -.50 -.24 -.58',
            'C -.36 -.44 -.50 -.42 -.66 -.44',
            'C -.80 -.40 -.88 -.26 -.88 -.10',
            'C -.88 .22 -.78 .56 -.70 .86',
            'C -.80 .82 -.94 .66 -1.04 .44'
        ], hair, hair_tip, -1.3, .9, lw=.050)
        _hair_gloss(cr, cx, cy, R, WHITE, y_off=-.76)
        px, py = cx + R * .60, cy - R * .62
        for a in (-1, 1):
            limb(cr, (px - R * .085, py - a * R * .085), (px + R * .085, py + a * R * .085), R * .058, INK)
        # glowing purple LED cat-ear gaming headphones!
        stroke_curve(cr, [(cx - R * 1.06, cy - R * .08), (cx - R * 1.08, cy - R * 1.62),
                          (cx + R * 1.08, cy - R * 1.62), (cx + R * 1.06, cy - R * .08)], R * .20, INK)
        stroke_curve(cr, [(cx - R * 1.06, cy - R * .08), (cx - R * 1.08, cy - R * 1.62),
                          (cx + R * 1.08, cy - R * 1.62), (cx + R * 1.06, cy - R * .08)], R * .10, black)
        for s in (-1, 1):
            poly(cr, [(cx + s * R * .34, cy - R * 1.24), (cx + s * R * .84, cy - R * 1.76),
                      (cx + s * R * .92, cy - R * 1.02)], black, R * .052)
            poly(cr, [(cx + s * R * .48, cy - R * 1.26), (cx + s * R * .76, cy - R * 1.56),
                      (cx + s * R * .82, cy - R * 1.14)], H('#C868FF'), R * .026)
            poly(cr, [(cx + s * R * .56, cy - R * 1.28), (cx + s * R * .72, cy - R * 1.46),
                      (cx + s * R * .76, cy - R * 1.22)], WHITE, R * .010)
            rrect(cr, cx + s * R * 1.06 - R * .17, cy - R * .30, R * .34, R * .62, R * .15); fs(cr, black, R * .052)
            dot(cr, cx + s * R * 1.08, cy + R * .01, R * .095, R * .21, H('#C868FF'), R * .030)
            dot(cr, cx + s * R * 1.08, cy + R * .01, R * .045, R * .12, WHITE)

    he(cr)
    if _lay == 'late': _arms()
    return cy


# ------------------------------------------------------------------ SIDE
@posed
def side(cr, cx, fy, R, e, body='down'):
    """Side: high voluminous honey-ginger top bun + long flowing waves + mai bay + round dark glasses + pearl earrings, white lace bow-front crop bustier + oversized white off-shoulder shirt, white lace-trim mini skirt w/ side ribbon bows & garter straps, sheer white lace-top thigh-high stockings, white pointed heels."""
    skin = H('#FFF0E6')
    hair = H('#E08446'); hair_d = H('#A65220'); hair_hi = H('#FBC68E'); hair_tip = H('#EE9B5C')
    lace_c = H('#F5EEF8'); shirt_s = H('#E6E2EE')
    eye_cols = ('#4A2612', '#9A5A30', '#D88E56', '#FCD29C')

    ly = fy - R * 1.12; ty = ly - R * 1.20; cy = ty - R * .88
    P = pose_of(e); _lay = (P or {}).get('layer', 'back'); _nom = (fy - R * .11) - ly; _dr = (P or {}).get('drop', 0) * R
    ly += _dr; ty += _dr; cy += _dr

    hb(cr, cx, ty, R, e)
    if not _hair_png(cr, 'side_back', cx, cy + R * .50, R * 3.55, R * 3.80):
        # 1) High voluminous honey-ginger top bun + long flowing waves cascading past waist!
        # lush high twisted top bun perched proudly above crown (-1.38*R)
        dot(cr, cx, cy - R * 1.32, R * .54, R * .38, hair, R * .052)
        line(cr, cx, cy - R * 1.32, R, [(-.34, .02), (-.12, -.16), (.16, -.16), (.34, .04)], hair_d, .022)
        line(cr, cx, cy - R * 1.32, R, [(-.26, -.12), (-.08, -.24), (.14, -.24), (.28, -.10)], hair_hi, .036)
        # long flowing wavy back hair cascading down both sides past waist
        _hair_grad_shape(cr, cx, cy, R, [
            'M -.54 -1.10',
            'C -1.28 -.84 -1.36 -.12 -1.28 .52',
            'C -1.58 .96 -1.56 1.52 -1.26 1.92',
            'C -1.42 2.16 -1.20 2.34 -.88 2.26',
            'C -.70 2.18 -.60 1.92 -.52 1.58',
            'L .52 1.58',
            'C .60 1.92 .70 2.18 .88 2.26',
            'C 1.20 2.34 1.42 2.16 1.26 1.92',
            'C 1.56 1.52 1.58 .96 1.28 .52',
            'C 1.36 -.12 1.28 -.84 .54 -1.10'
        ], hair, hair_d, -1.1, 2.3, lw=.052)
        for s in (-1, 1):
            _hair_grad_shape(cr, cx, cy, R, [
                f'M {s*1.28} 1.68', f'C {s*1.52} 1.84 {s*1.58} 2.08 {s*1.38} 2.22',
                f'C {s*1.30} 2.04 {s*1.24} 1.90 {s*1.16} 1.78'
            ], hair, hair_tip, 1.6, 2.3, lw=.034)
            _hair_strands(cr, cx, cy, R, [
                [(s*1.00, .16), (s*1.26, .74), (s*1.00, 1.32), (s*1.18, 1.90)],
                [(s*1.16, .34), (s*1.42, .90), (s*1.18, 1.48), (s*1.30, 2.02)],
                [(s*.86, .84), (s*1.06, 1.34), (s*.86, 1.78), (s*.98, 2.16)],
            ], hair_d, .019)
            line(cr, cx, cy, R, [(s*1.20, .54), (s*1.42, 1.02), (s*1.20, 1.52), (s*1.28, 1.96)], hair_hi, .026)
    he(cr)
    if not (_OUTFIT_DIR / 'side_torso.png').exists():
        # off-shoulder crisp white oversized shirt back
        poly(cr, [(cx - R * .68, ty + R * .26), (cx + R * .68, ty + R * .26),
                  (cx + R * .62, ty + R * 1.08), (cx - R * .62, ty + R * 1.08)], shirt_s, R * .048)

    # 2) Shapely legs: fair upper thighs -> sheer dark charcoal thigh-high stockings -> sleek black heels (matches navy plaid skirt!)
    def _stockings(cr, pt, leg_r, s, lw):
        t0 = 0.44
        ts = [t0 + (1.0 - t0) * i / 12 for i in range(13)]
        pts = [pt(t) for t in ts]
        lp = [(px - ny * leg_r(t), py + nx * leg_r(t)) for (px, py, nx, ny), t in zip(pts, ts)]
        rp = [(px + ny * leg_r(t), py - nx * leg_r(t)) for (px, py, nx, ny), t in zip(pts, ts)]
        poly(cr, lp + rp[::-1], H('#2B262C'), lw * .85)
        cr.new_path(); cr.move_to(pts[1][0], pts[1][1])
        for px, py, *_ in pts[2:-1]: cr.line_to(px, py)
        cr.set_source_rgba(*H('#6E5C62'), .56); cr.set_line_width(R * .09); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        lx, ly_, nx, ny = pt(t0); tx, ty_ = -ny, nx; rr = leg_r(t0) * 1.02
        limb(cr, (lx - tx * rr, ly_ - ty_ * rr), (lx + tx * rr, ly_ + ty_ * rr), R * .054, H('#1C191F'))
    _fem_legs(cr, cx, ly, fy, R, P, .20, skin, _nom, _stockings,
              lambda cr, f, s: _fem_heel(cr, f, s, R, H('#1E1C23'), boot_h=0.0))

    # 3) Slender arms with oversized crisp white off-shoulder shirt sleeves
    w_torso = R * .82
    hold = pose_hold(P, cx, ty + R * .22, R, w_torso, 1.0, None)
    _arms = lambda: _fem_arms(cr, cx, ty + R * .22, R, w_torso, skin, body, hold,
                              sleeve_col=WHITE, sleeve_range=(.20, .86), sleeve_w_k=.88, cuff_col=shirt_s)
    if _lay == 'back': _arms()

    if not _outfit_png(cr, 'side_torso', cx, ty + R * .70, None, R * 1.72):
        # 4) Curvy bare torso + white lace bow-front halter bustier/crop top + off-shoulder white shirt front drapes
        _fem_skin_torso(cr, cx, ty, R, skin, cleavage=True, navel=True, cleav_y=.24)
        top_y = ty + R * .22; hem_y = ty + R * .74
        for s in (-1, 1):
            limb(cr, (cx + s * R * .26, ty + R * .10), (cx + s * R * .28, top_y + R * .08), R * .036, INK)
        def top_path():
            cr.new_path()
            cr.move_to(cx - R * .34, top_y)
            cr.curve_to(cx - R * .20, top_y + R * .06, cx - R * .09, top_y + R * .24, cx, top_y + R * .36)
            cr.curve_to(cx + R * .09, top_y + R * .24, cx + R * .20, top_y + R * .06, cx + R * .34, top_y)
            cr.curve_to(cx + R * .52, top_y + R * .20, cx + R * .48, top_y + R * .46, cx + R * .26, hem_y)
            cr.curve_to(cx + R * .12, hem_y, cx + R * .05, hem_y - R * .08, cx, top_y + R * .40)
            cr.curve_to(cx - R * .05, hem_y - R * .08, cx - R * .12, hem_y, cx - R * .26, hem_y)
            cr.curve_to(cx - R * .48, top_y + R * .46, cx - R * .52, top_y + R * .20, cx - R * .34, top_y)
            cr.close_path()
        top_path()
        g_w = cairo.LinearGradient(cx - R * .46, top_y, cx + R * .46, hem_y)
        g_w.add_color_stop_rgb(0, 1, 1, 1); g_w.add_color_stop_rgb(.65, *H('#FAF7FC')); g_w.add_color_stop_rgb(1, *H('#E4DCEB'))
        cr.set_source(g_w); cr.fill_preserve()
        cr.save(); cr.clip()
        _bust_shading(cr, cx, top_y, R, H('#CFC5DC'), (1, 1, 1), .50, cup_y=.38, depth=.13)
        cr.restore()
        top_path(); cr.set_source_rgb(*INK); cr.set_line_width(R * .044); cr.stroke()
        # delicate white bow at center bust
        by_ = top_y + R * .40
        for s in (-1, 1):
            poly(cr, [(cx, by_), (cx + s * R * .14, by_ + R * .14), (cx + s * R * .05, by_ + R * .18)], lace_c, R * .028)
            poly(cr, [(cx, by_), (cx + s * R * .15, by_ - R * .04), (cx + s * R * .13, by_ + R * .07)], WHITE, R * .028)
        dot(cr, cx, by_, R * .044, R * .042, WHITE, R * .028)
        # draped off-shoulder oversized white shirt lapels
        for s in (-1, 1):
            poly(cr, [(cx + s * R * .42, ty + R * .26), (cx + s * R * .58, ty + R * .34),
                      (cx + s * R * .54, ty + R * 1.08), (cx + s * R * .40, ty + R * 1.00)], WHITE, R * .044)

        # 5) High-waisted white lace-trim mini skirt / lace-tie shorts with cute side ribbon bows!
        sk_top = ly - R * .16; sk_bot = ly + R * .20
        cr.new_path()
        cr.move_to(cx - R * .36, sk_top); cr.line_to(cx + R * .36, sk_top)
        cr.curve_to(cx + R * .52, ly - R * .02, cx + R * .52, ly + R * .10, cx + R * .44, sk_bot)
        cr.curve_to(cx + R * .20, sk_bot + R * .05, cx - R * .20, sk_bot + R * .05, cx - R * .44, sk_bot)
        cr.curve_to(cx - R * .52, ly + R * .10, cx - R * .52, ly - R * .02, cx - R * .36, sk_top)
        cr.close_path()
        fs(cr, WHITE, R * .046, keep=True)
        # delicate lace hem scallop & cute side ribbon bows at both hips
        for s in (-1, 1):
            bx_, by_ = cx + s * R * .40, sk_top + R * .04
            for bs in (-1, 1):
                dot(cr, bx_ + bs * R * .06, by_, R * .055, R * .038, WHITE, R * .024, bs * .2)
            dot(cr, bx_, by_, R * .032, R * .032, lace_c, R * .020)

    if _lay == 'front': _arms()

    # 6) Head, cute ears w/ pearl earrings, warm amber eyes, round dark glasses, voluminous honey-ginger mai bay!
    hb(cr, cx, ty, R, e)
    for s in (-1, 1):
        dot(cr, cx + s * R * .90, cy + R * .18, R * .09, R * .15, skin, R * .044)
        _earring(cr, cx + s * R * .94, cy + R * .34, R, 'pearl')
    _chibi_head(cr, cx, cy, R, skin, .92, .89)
    ee = dict(e); ee.setdefault('blush', True)
    _anime_face(cr, cx, cy, R, ee, eye_cols, y_off=.07)
    ba = ee.get('brow', (0, 0))
    for s in (-1, 1):
        brow(cr, cx + s * R * .32, cy - R * .20, R, ba[0] * .8, ba[1], s, .65, hair_d, .15)

    if not _hair_png(cr, 'side_front', cx, cy - R * .12, R * 3.42, R * 3.35):
        _hair_grad_shape(cr, cx, cy, R, [
            'M -1.04 .36',
            'C -1.24 -.14 -1.18 -.90 -.72 -1.22',
            'C -.40 -1.36 -.10 -1.26 .00 -1.12',
            'C .10 -1.26 .40 -1.36 .72 -1.22',
            'C 1.18 -.90 1.24 -.14 1.04 .36',
            'C .94 .16 .94 -.10 .86 -.30',
            'C .72 -.48 .46 -.54 .22 -.62',
            'C .10 -.68 .04 -.80 .00 -.92',
            'C -.04 -.80 -.10 -.68 -.22 -.62',
            'C -.46 -.54 -.72 -.48 -.86 -.30',
            'C -.94 -.10 -.94 .16 -1.04 .36'
        ], hair, hair_tip, -1.36, .4, lw=.052)
        for s in (-1, 1):
            _hair_strands(cr, cx, cy, R, [
                [(s*.04, -.94), (s*.34, -1.08), (s*.72, -.86), (s*.92, -.32)],
                [(s*.06, -.88), (s*.36, -.92), (s*.68, -.70), (s*.88, -.14)],
                [(s*.12, -.80), (s*.40, -.74), (s*.68, -.56), (s*.84, -.02)],
            ], hair_d, .018)
        _hair_gloss(cr, cx, cy, R, hair_hi, y_off=-.80)
    # round thin dark glasses aligned to lowered eyes
    gcol = H('#2A2022')
    for s in (-1, 1):
        ell(cr, cx + s * R * .32, cy + R * .11, R * .27, R * .26)
        cr.set_source_rgba(.88, .96, 1, .12); cr.fill_preserve()
        cr.set_source_rgb(*gcol); cr.set_line_width(R * .034); cr.stroke()
        limb(cr, (cx + s * R * .59, cy + R * .09), (cx + s * R * .82, cy + R * .11), R * .032, gcol)
    limb(cr, (cx - R * .05, cy + R * .08), (cx + R * .05, cy + R * .08), R * .032, gcol)

    he(cr)
    if _lay == 'late': _arms()
    return cy

# ------------------------------------------------------------------ LEO
@posed
def leo(cr, cx, fy, R, e, body='down'):
    hair = H('#7A4A2C'); navy = H('#33446B')
    def top(cr, x, ty, ly):
        line(cr, x, ty, R, [(-.2, .02), (-.1, .17), (.1, .17), (.2, .02)], H('#B9BEC8'), .035)
    def deco(cr, x, ty, ly):
        jacket(cr, x, ty, R, navy, 1.0, 1.2, .25)
        for s in (-1, 1):
            rrect(cr, x+s*R*.36-R*.11, ty+R*.48, R*.22, R*.2, R*.03); fs(cr, sh(navy, 1.1), R*.03)
            dot(cr, x+s*R*.36, ty+R*.53, R*.028, R*.028, H('#C9A25A'))
    def fr(cr, x, cy):
        pts = [(-1.02, .02), (-1.15, -.45), (-.95, -.52), (-1.05, -.92), (-.68, -.9), (-.62, -1.28), (-.24, -1.1), (.02, -1.4),
               (.24, -1.12), (.66, -1.28), (.7, -.96), (1.1, -.86), (.94, -.55), (1.14, -.3), (1.02, .02), (.86, -.3),
               (.6, -.5), (.5, -.32), (.24, -.54), (.02, -.34), (-.2, -.54), (-.46, -.34), (-.6, -.5), (-.84, -.32)]
        poly(cr, [(x+a*R, cy+b*R) for a, b in pts], hair, R*.055)
        shine(cr, x, cy, R, hair)
    return person(cr, cx, fy, R, e, body, skin=H('#FBD9B4'), sleeve='#33446B', top='#F7F7F5', width=.98, leg='#9DB8D2',
                  shoe=lambda cr, f, s: sneaker(cr, f, s, R*1.08, H('#F4F4F2'), H('#9AA0AA')), under=top, deco=deco,
                  hair=fr, legs_h=1.08, torso_h=1.35, legw=.28, spread=.28, brow_thick=1.6, eye_s=.95)

# ------------------------------------------------------------------ DAD (main's)
@posed
def dad(cr, cx, fy, R, e, body='down'):
    hair = H('#26242A'); grey = H('#9C9AA2'); blue = H('#B9D9F2')
    def top(cr, x, ty, ly):
        shirt_collar(cr, x, ty, R, sh(blue, 1.08)); buttons(cr, x, ty, R, 4, WHITE)
        rrect(cr, x+R*.16, ty+R*.42, R*.24, R*.27, R*.03); fs(cr, blue, R*.028)
        belt(cr, x, ly, R, H('#5A3A26'), 1.04)
    def fr(cr, x, cy):
        for s in (-1, 1):
            shape(cr, x, cy, R, [f'M {s*.99} .12', f'C {s*1.14} -.3 {s*1.05} -.7 {s*.62} -.86', f'L {s*.68} -.5',
                                 f'C {s*.86} -.36 {s*.86} -.1 {s*.99} .12'], grey, R*.045)
        shape(cr, x, cy, R, ['M -.78 -.56', 'C -1.02 -1.1 -.4 -1.3 .06 -1.2', 'C .5 -1.45 1.08 -1.1 .8 -.56',
                             'C .6 -.78 .3 -.8 .08 -.76', 'C -.2 -.9 -.5 -.66 -.78 -.56'], hair)
        line(cr, x, cy, R, [(-.5, -.92), (-.2, -1.12), (.3, -1.16), (.66, -.92)], sh(hair, 2.3), .05)
    x_e = e
    def specs(cr, x, cy):
        for s in (-1, 1):
            rrect(cr, x+s*R*.32-R*.27, cy-R*.22, R*.54, R*.45, R*.11); cr.set_source_rgba(.85, .95, 1, .10); cr.fill_preserve()
            cr.set_source_rgb(.1, .08, .09); cr.set_line_width(R*.045); cr.stroke()
            if x_e.get('mouth', 'smile') in ('smile', 'smirk', 'flat', 'frown', 'vM'):
              line(cr, x, cy, R, [(s*.12, .66), (s*.18, .62), (s*.24, .55), (s*.28, .47)], (.62, .36, .28), .028)
        limb(cr, (x-R*.05, cy-R*.05), (x+R*.05, cy-R*.05), R*.045)
    return person(cr, cx, fy, R, e, body, skin=H('#F6CDA4'), sleeve='#B9D9F2', top='#B9D9F2', width=1.04, leg='#777983',
                  shoe=lambda cr, f, s: flat_shoe(cr, f, s, R*1.1, H('#6B3F24')), under=top, hair=fr, extra=specs,
                  legs_h=1.02, torso_h=1.35, legw=.3, spread=.27, brow_col='#26242A', brow_thick=1.5, eye_s=.78)

# ------------------------------------------------------------------ MUM (main's)
@posed
def mum(cr, cx, fy, R, e, body='down'):
    hair = H('#1F1B22'); coat = H('#F6EDD6')
    def waves(cr, x, cy, ty):
        shape(cr, x, cy, R, ['M -.7 -.9', 'C -1.25 -.75 -1.12 -.3 -1.22 -.08', 'C -1.5 .14 -1.4 .4 -1.2 .48',
            'C -1.46 .72 -1.24 1.06 -.9 .98', 'C -.82 1.14 -.56 1.1 -.5 .9', 'L .5 .9', 'C .56 1.1 .82 1.14 .9 .98',
            'C 1.24 1.06 1.46 .72 1.2 .48', 'C 1.4 .4 1.5 .14 1.22 -.08', 'C 1.12 -.3 1.25 -.75 .7 -.9'], hair)
        for k in (-1, 1):
            line(cr, x, cy, R, [(k*1.2, .12), (k*1.3, .34), (k*1.02, .46), (k*1.1, .72)], sh(hair, 2.4), .045)
    def deco(cr, x, ty, ly):
        jacket(cr, x, ty, R, coat, .94, 1.82, .27)
    def fr(cr, x, cy):
        cap(cr, x, cy, R, hair, 'sweep')
        for s in (-1, 1): dot(cr, x+s*R*1.02, cy+R*.36, R*.07, R*.07, H('#F5C842'), R*.03)
    return person(cr, cx, fy, R, e, body, skin=H('#FCDABB'), sleeve='#F6EDD6', top='#DCC1A0', width=.86, leg='#34323F',
                  shoe=lambda cr, f, s: flat_shoe(cr, f, s, R, H('#3A2620')), back=waves, deco=deco, hair=fr,
                  woman=True, iris='#3B2618', brow_col='#1F1B22', legw=.27, eye_s=.9)

# ------------------------------------------------------------------ CRUSH'S MUM
@posed
def crush_mum(cr, cx, fy, R, e, body='down'):
    hair = H('#4A2428'); pink = H('#F2A7BC'); navy = H('#38304A')
    def bun(cr, x, cy, ty): dot(cr, x+R*.72, cy+R*.5, R*.46, R*.42, hair, R*.055)
    def top(cr, x, ty, ly):
        shirt_collar(cr, x, ty, R, sh(pink, 1.1)); buttons(cr, x, ty, R, 3, WHITE)
    def deco(cr, x, ty, ly): skirt(cr, x, ly, R, navy, .66, .54)
    def fr(cr, x, cy):
        cap(cr, x, cy, R, hair, 'part')
        fx, fy_ = x-R*.72, cy-R*.66
        for i in range(5):
            a = i*2*math.pi/5-math.pi/2
            dot(cr, fx+math.cos(a)*R*.11, fy_+math.sin(a)*R*.11, R*.085, R*.085, H('#EE6F95'), R*.028)
        dot(cr, fx, fy_, R*.06, R*.06, H('#FFE04A'), R*.025)
    return person(cr, cx, fy, R, e, body, skin=H('#FDDCC0'), sleeve='#F2A7BC', top='#F2A7BC', width=.84, leg='#5A4A52',
                  shoe=lambda cr, f, s: flat_shoe(cr, f, s, R, H('#5E2630')), back=bun, under=top, deco=deco, hair=fr,
                  woman=True, iris='#4A2A1E', brow_col='#4A2428', eye_s=.9)

CAST = [('PETER', main), ('CRUSH', crush), ('BESTIE', bestie), ('RIVAL', rival), ('GAMER', gamer),
        ('SIDE', side), ('LEO', leo), ('BỐ', dad), ('MẸ', mum), ('MẸ CRUSH', crush_mum)]
