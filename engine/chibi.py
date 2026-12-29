"""Tay Du Ky 4.0 - chibi comedy characters (pycairo). Units: R = head radius."""
import math, cairo

INK = (0.09, 0.06, 0.06)
def H(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
def sh(c, k): return tuple(max(0, min(1, v*k)) for v in c)

def ell(cr, x, y, rx, ry, rot=0):
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(max(rx, 1e-3), max(ry, 1e-3))
    cr.new_sub_path(); cr.arc(0, 0, 1, 0, 2*math.pi); cr.restore()

def fs(cr, fill, lw, keep=False, stroke=True):
    if fill is not None:
        cr.set_source_rgb(*fill); cr.fill_preserve()
    if stroke:
        cr.set_source_rgb(*INK); cr.set_line_width(lw); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve() if keep else cr.stroke()
    elif not keep:
        cr.new_path()

def poly(cr, pts, fill, lw, close=True, smooth=False):
    cr.new_path(); cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    if close: cr.close_path()
    fs(cr, fill, lw)

def rrect(cr, x, y, w, h, r):
    cr.new_path()
    cr.arc(x+w-r, y+r, r, -math.pi/2, 0); cr.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    cr.arc(x+r, y+h-r, r, math.pi/2, math.pi); cr.arc(x+r, y+r, r, math.pi, 1.5*math.pi); cr.close_path()

def stroke_curve(cr, pts, lw, col=INK, cap=cairo.LINE_CAP_ROUND):
    cr.new_path(); cr.move_to(*pts[0])
    for i in range(1, len(pts)-2, 3):
        cr.curve_to(*pts[i], *pts[i+1], *pts[i+2])
    cr.set_source_rgb(*col); cr.set_line_width(lw); cr.set_line_cap(cap); cr.stroke()

# ------------------------------------------------------------------ face parts
def eye(cr, x, y, R, kind='open', look=(0, 0), s=1.0, side=1, col=INK, lw=None, iris=None):
    lw = lw or R*0.036
    w, h = R*0.19*s, R*0.25*s
    if kind == 'dots':
        ell(cr, x, y, R*0.06*s, R*0.075*s); fs(cr, INK, 0, stroke=False); return
    if kind == 'smug':
        ell(cr, x, y, w, h*0.8); fs(cr, (1, 1, 1), lw, keep=True)
        cr.save(); cr.clip_preserve(); cr.new_path()
        ell(cr, x+look[0]*w*0.5, y+h*0.15, w*0.62, h*0.55); cr.set_source_rgb(*(iris or col)); cr.fill()
        ell(cr, x+look[0]*w*0.5, y+h*0.15, w*0.3, h*0.3); cr.set_source_rgb(*INK); cr.fill()
        cr.rectangle(x-w*1.2, y-h*1.2, w*2.4, h*1.2); cr.set_source_rgb(0.2, 0.15, 0.15); cr.fill(); cr.restore()
        cr.new_path(); cr.move_to(x-w*1.05, y-h*0.05); cr.line_to(x+w*1.05, y-h*0.05)
        cr.set_source_rgb(*INK); cr.set_line_width(lw*1.9); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke(); return
    if kind == 'happy':
        stroke_curve(cr, [(x-w, y+h*0.3), (x-w*0.5, y-h*0.7), (x+w*0.5, y-h*0.7), (x+w, y+h*0.3)], lw*2.4); return
    if kind == 'closed':
        stroke_curve(cr, [(x-w, y), (x-w*0.5, y+h*0.5), (x+w*0.5, y+h*0.5), (x+w, y)], lw*2.4); return
    if kind == 'x':
        for a_, b_ in (((-1, -1), (1, 1)), ((-1, 1), (1, -1))):
            cr.new_path(); cr.move_to(x+a_[0]*w, y+a_[1]*h*0.8); cr.line_to(x+b_[0]*w, y+b_[1]*h*0.8)
            cr.set_source_rgb(*INK); cr.set_line_width(lw*2.4); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        return
    shock = kind == 'shock'
    if shock: w *= 1.3; h *= 1.35
    if kind == 'angry': h *= 0.85
    ell(cr, x, y, w, h); cr.set_source_rgb(1, 1, 1); cr.fill_preserve()
    cr.save(); cr.clip()
    ic = iris or col
    ir = w*(0.42 if shock else 0.64)
    px, py = x+look[0]*(w-ir)*0.8, y+look[1]*(h-ir)*0.8 + (0 if shock else h*0.04)
    ry_ = ir*(1.0 if shock else 1.22)
    g = cairo.RadialGradient(px, py+ry_*.3, ir*.1, px, py, ry_*1.1)
    g.add_color_stop_rgb(0, *sh(ic, 1.35)); g.add_color_stop_rgb(1, *sh(ic, .72))
    ell(cr, px, py, ir, ry_); cr.set_source(g); cr.fill()
    ell(cr, px, py, ir, ry_); cr.set_source_rgb(*INK); cr.set_line_width(lw*.8); cr.stroke()
    ell(cr, px, py, ir*.5, ry_*.5); cr.set_source_rgb(*INK); cr.fill()
    ell(cr, px-ir*.38, py-ry_*.42, ir*.34, ir*.34); cr.set_source_rgb(1, 1, 1); cr.fill()
    ell(cr, px+ir*.35, py+ry_*.4, ir*.14, ir*.14); cr.set_source_rgb(1, 1, 1); cr.fill()
    # soft top-lid shadow on the white
    cr.rectangle(x-w, y-h, w*2, h*.38); cr.set_source_rgba(0, 0, 0, .13); cr.fill()
    cr.restore()
    # thick upper lid + outer flick
    cr.save(); cr.translate(x, y); cr.scale(w, h); cr.new_path(); cr.arc(0, 0, 1, math.pi*1.02, math.pi*1.98); cr.restore()
    cr.set_source_rgb(*INK); cr.set_line_width(lw*2.2); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    ell(cr, x, y, w, h); cr.set_source_rgb(*INK); cr.set_line_width(lw*.8); cr.stroke()

def brow(cr, x, y, R, raise_=0.0, ang=0.0, side=1, thick=1.0, col=INK, w=0.2):
    """ang>0: inner end down (angry). side=-1 left eye, 1 right eye (inner end toward centre)."""
    L = R*w; lw = R*0.06*thick
    ix, ox = x - side*L, x + side*L
    iy = y - raise_*R + ang*R*0.18
    oy = y - raise_*R - ang*R*0.10
    cr.new_path(); cr.move_to(ix, iy); cr.line_to(ox, oy)
    cr.set_source_rgb(*col); cr.set_line_width(lw); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()

def mouth(cr, x, y, R, kind='smile', op=0.5, fang=False):
    lw = R*0.05
    if kind == 'smile':
        stroke_curve(cr, [(x-R*.17, y), (x-R*.09, y+R*.13), (x+R*.09, y+R*.13), (x+R*.17, y)], lw*1.3)
    elif kind == 'smirk':
        stroke_curve(cr, [(x-R*.14, y+R*.03), (x-R*.04, y+R*.05), (x+R*.06, y+R*.03), (x+R*.19, y-R*.07)], lw*1.3)
    elif kind == 'vM':
        cr.new_path(); cr.move_to(x-R*.12, y+R*.04); cr.curve_to(x-R*.05, y+R*.0, x+R*.05, y+R*.0, x+R*.12, y+R*.04)
        cr.set_source_rgb(*INK); cr.set_line_width(lw*1.9); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    elif kind == 'flat':
        cr.new_path(); cr.move_to(x-R*.12, y+R*.03); cr.line_to(x+R*.12, y+R*.03)
        cr.set_source_rgb(*INK); cr.set_line_width(lw*1.4); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    elif kind == 'frown':
        stroke_curve(cr, [(x-R*.15, y+R*.1), (x-R*.08, y-R*.05), (x+R*.08, y-R*.05), (x+R*.15, y+R*.1)], lw*1.3)
    elif kind == 'wavy':
        stroke_curve(cr, [(x-R*.2, y), (x-R*.12, y-R*.08), (x-R*.06, y+R*.08), (x, y), (x+R*.06, y-R*.08), (x+R*.12, y+R*.08), (x+R*.2, y)], lw*1.3)
    else:    # open shapes
        w = R*{'o': .09, 'open': .17, 'scream': .22, 'grin': .21, 'talk': .13, 'vA': .15, 'vE': .20, 'vO': .095, 'vU': .06}[kind]
        h = R*{'o': .12, 'open': .13, 'scream': .30, 'grin': .12, 'talk': .08, 'vA': .17, 'vE': .06, 'vO': .125, 'vU': .07}[kind]*(0.6+op)
        cr.new_path()
        if kind == 'grin':
            cr.move_to(x-w, y-h*.2); cr.curve_to(x-w*.6, y+h*1.6, x+w*.6, y+h*1.6, x+w, y-h*.2); cr.close_path()
        else:
            ell(cr, x, y+h*.5, w, h)
        cr.set_source_rgb(0.45, 0.08, 0.1); cr.fill_preserve()
        cr.save(); cr.clip()
        ell(cr, x, y+h*1.9, w*0.8, h*0.7); cr.set_source_rgb(0.95, 0.45, 0.5); cr.fill()
        if kind in ('grin', 'scream', 'open', 'vE'):
            cr.rectangle(x-w, y-h*.3, w*2, h*.55); cr.set_source_rgb(1, 1, 1); cr.fill()
        cr.restore()
        cr.new_path()
        if kind == 'grin':
            cr.move_to(x-w, y-h*.2); cr.curve_to(x-w*.6, y+h*1.6, x+w*.6, y+h*1.6, x+w, y-h*.2); cr.close_path()
        else:
            ell(cr, x, y+h*.5, w, h)
        cr.set_source_rgb(*INK); cr.set_line_width(lw*1.3); cr.stroke()
    if fang:
        for sx in (-1, 1):
            poly(cr, [(x+sx*R*.1, y), (x+sx*R*.15, y), (x+sx*R*.125, y+R*.1)], (1, 1, 1), lw*.6)

def sweat(cr, x, y, R, n=1):
    for i in range(n):
        cx, cy = x+i*R*.12, y+i*R*.1
        cr.new_path(); cr.move_to(cx, cy-R*.1); cr.curve_to(cx+R*.07, cy, cx+R*.07, cy+R*.08, cx, cy+R*.08)
        cr.curve_to(cx-R*.07, cy+R*.08, cx-R*.07, cy, cx, cy-R*.1)
        fs(cr, H('#9FE3FF'), R*.03)

def blush(cr, x, y, R):
    ell(cr, x, y, R*.11, R*.06); cr.set_source_rgba(1, .35, .4, .55); cr.fill()

def head_shape(cr, cx, cy, R, skin, rx=1.0, ry=0.92, lw=None):
    lw = lw or R*0.07
    ell(cr, cx, cy, R*rx, R*ry)
    g = cairo.RadialGradient(cx-R*.35, cy-R*.45, R*.1, cx, cy, R*1.25)
    g.add_color_stop_rgb(0, *sh(skin, 1.05)); g.add_color_stop_rgb(.55, *skin); g.add_color_stop_rgb(1, *sh(skin, .82))
    cr.set_source(g); cr.fill_preserve(); cr.save(); cr.clip()
    # warm bounce light on lower right + cool crescent shade
    ell(cr, cx+R*.7, cy+R*.75, R*.75, R*.6); cr.set_source_rgba(1, .55, .35, .12); cr.fill()
    cr.new_path(); cr.rectangle(cx-R*2, cy-R*2, R*4, R*4); cr.new_sub_path()
    ell(cr, cx-R*.14, cy-R*.18, R*rx*1.0, R*ry*1.0); cr.set_source_rgba(.35, .15, .1, .12)
    cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); cr.fill(); cr.set_fill_rule(cairo.FILL_RULE_WINDING)
    # rim light on the right edge
    cr.save(); cr.translate(cx, cy); cr.scale(R*rx*.93, R*ry*.93); cr.new_path(); cr.arc(0, 0, 1, -.9, .6); cr.restore()
    cr.set_source_rgba(1, 1, 1, .35); cr.set_line_width(R*.035); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    cr.restore()
    ell(cr, cx, cy, R*rx, R*ry); cr.set_source_rgb(*INK); cr.set_line_width(lw*.8); cr.stroke()
    cr.save(); cr.translate(cx, cy); cr.scale(R*rx, R*ry); cr.new_path(); cr.arc(0, 0, 1, -.35, 2.15); cr.restore()
    cr.set_source_rgb(*INK); cr.set_line_width(lw*1.5); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()

def face(cr, cx, cy, R, e, ex=0.30, ey=0.0, my=0.42, eye_col=INK, brow_col=INK, brow_thick=1.0, brow_w=0.2, eye_s=1.0, iris=None, nose='human', nose_col=None):
    for side in (-1, 1):
        x = cx+side*R*ex
        eye(cr, x, cy+R*ey, R, e.get('eyes', 'open'), e.get('look', (0, 0)), eye_s, side, eye_col, None, iris)
        ba = e.get('brow', (0, 0))
        up = min(ba[0], .30 - max(0, -ba[1]*.18, ba[1]*.10))      # dau may cao nhat van nam tren tran, khong bay len dinh dau
        brow(cr, x, cy+R*(ey-0.27), R, up, ba[1], side, brow_thick, brow_col, brow_w)
        if e.get('blush'): blush(cr, x+side*R*.05, cy+R*(ey+.25), R)
    if nose == 'human':
        nc = nose_col or (.62, .36, .28)
        stroke_curve(cr, [(cx-R*.045, cy+R*(ey+.2)), (cx-R*.04, cy+R*(ey+.3)), (cx+R*.0, cy+R*(ey+.33)), (cx+R*.06, cy+R*(ey+.29))], R*.04, nc)
    elif nose == 'dot':
        ell(cr, cx, cy+R*(ey+.3), R*.045, R*.032); cr.set_source_rgb(*(nose_col or (.62, .36, .28))); cr.fill()
    mouth(cr, cx, cy+R*my, R, e.get('mouth', 'smile'), e.get('mop', 0.5), e.get('fang', False))
    if e.get('sweat'): sweat(cr, cx+R*.72, cy-R*.3, R, e['sweat'])

# ------------------------------------------------------------------ bodies
def limb(cr, a, b, lw, col=INK):
    cr.new_path(); cr.move_to(*a); cr.line_to(*b)
    cr.set_source_rgb(*col); cr.set_line_width(lw); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()

def hand(cr, p, r, col):
    ell(cr, p[0], p[1], r, r); fs(cr, col, r*.35)

def legs(cr, cx, y, R, col, shoe, spread=.28, ln=.45):
    for s in (-1, 1):
        x = cx+s*R*spread
        rrect(cr, x-R*.13, y, R*.26, R*ln, R*.1); fs(cr, col, R*.06)
        rrect(cr, x-R*.2+s*R*.03, y+R*ln-R*.12, R*.4, R*.2, R*.1); fs(cr, shoe, R*.06)

def torso(cr, cx, y, R, w, h, col, shade_k=.82):
    rrect(cr, cx-w/2, y, w, h, R*.28)
    g = cairo.LinearGradient(cx-w/2, y, cx+w/2, y+h)
    g.add_color_stop_rgb(0, *sh(col, 1.14)); g.add_color_stop_rgb(.5, *col); g.add_color_stop_rgb(1, *sh(col, .76))
    cr.set_source(g); cr.fill_preserve(); cr.save(); cr.clip()
    cr.rectangle(cx+w*.2, y, w, h); cr.set_source_rgba(0, 0, 0, .13); cr.fill()
    rrect(cr, cx-w*.4, y+h*.1, w*.07, h*.5, w*.035); cr.set_source_rgba(1, 1, 1, .28); cr.fill()
    fc = sh(col, .62)
    for dx, dy in ((-.12, .5), (.14, .66), (-.02, .3)):
        stroke_curve(cr, [(cx+dx*w, y+h*dy), (cx+dx*w+w*.06, y+h*(dy+.07)), (cx+dx*w-w*.05, y+h*(dy+.13)), (cx+dx*w+w*.02, y+h*(dy+.2))], R*.028, fc)
    ell(cr, cx, y+R*.04, w*.5, R*.2); cr.set_source_rgba(.1, .05, .05, .28); cr.fill()
    cr.restore()
    rrect(cr, cx-w/2, y, w, h, R*.28); cr.set_source_rgb(*INK); cr.set_line_width(R*.055); cr.stroke()
    cr.new_path(); cr.move_to(cx+w/2, y+R*.35); cr.line_to(cx+w/2, y+h-R*.28); cr.arc(cx+w/2-R*.28, y+h-R*.28, R*.28, 0, math.pi/2); cr.line_to(cx-w*.1, y+h)
    cr.set_source_rgb(*INK); cr.set_line_width(R*.1); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()

def arms(cr, cx, sy, R, w, skin, sleeve, pose='down', lw=None):
    lw = lw or R*.22
    for s in (-1, 1):
        sx = cx+s*w/2
        if pose == 'down':
            e = (sx+s*R*.28, sy+R*.62)
        elif pose == 'up':
            e = (sx+s*R*.42, sy-R*.45)
        elif pose == 'hips':
            e = (sx+s*R*.05, sy+R*.55)
        elif pose == 'cross':
            e = (cx-s*R*.2, sy+R*.5)
        elif pose == 'wide':
            e = (sx+s*R*.7, sy+R*.1)
        else:
            e = (sx+s*R*.28, sy+R*.62)
        limb(cr, (sx, sy), e, lw+R*.1, INK); limb(cr, (sx, sy), e, lw, sleeve)
        hand(cr, e, R*.17, skin)

# ------------------------------------------------------------------ characters
SK_HUMAN = H('#FFE3C4')
SK_MONK = H('#FBD9AE')
SK_MONKEY = H('#F5C25B')

def spiky_hair(cr, cx, cy, R, col):
    pts = [(-1.0, -0.15), (-1.15, -0.55), (-0.85, -0.5), (-0.95, -1.0), (-0.55, -0.8), (-0.45, -1.2), (-0.1, -0.9), (0.15, -1.25),
           (0.35, -0.9), (0.7, -1.1), (0.75, -0.7), (1.1, -0.75), (0.95, -0.35), (1.1, -0.1), (0.8, -0.3), (0.55, -0.55), (0.15, -0.5), (-0.3, -0.58), (-0.7, -0.45)]
    poly(cr, [(cx+x*R, cy+y*R*0.95) for x, y in pts], col, R*.06)

def minh(cr, cx, fy, R, e, body='down', mug=False):
    """Le Minh: modern 30yo programmer. fy = feet y."""
    skin = SK_HUMAN; hair = H('#2A2230'); tee = H('#4B5563'); jean = H('#2F4B8A')
    ly = fy-R*.62; ty = ly-R*1.05; cy = ty-R*.85
    legs(cr, cx, ly, R, jean, H('#EDEDED'), .3, .62)
    arms(cr, cx, ty+R*.2, R, R*.95, skin, tee, body)
    torso(cr, cx, ty, R, R*.95, R*1.15, tee)
    # tee print
    cr.set_source_rgb(.55, 1, .75); cr.select_font_face('Consolas', 0, 1); cr.set_font_size(R*.2)
    cr.move_to(cx-R*.35, ty+R*.55); cr.show_text('</>');
    head_shape(cr, cx, cy, R, skin)
    spiky_hair(cr, cx, cy, R, hair)
    # eye bags
    for s in (-1, 1):
        ell(cr, cx+s*R*.3, cy+R*.2, R*.17, R*.045); cr.set_source_rgba(.45, .3, .5, .7); cr.fill()
    face(cr, cx, cy, R, e, ex=.3, ey=0.0, my=.5)
    if mug:
        rrect(cr, cx+R*.95, ty+R*.55, R*.32, R*.36, R*.06); fs(cr, H('#E8553D'), R*.05)
        ell(cr, cx+R*1.27, ty+R*.72, R*.12, R*.1); fs(cr, None, R*.05)
    return cy

def tang(cr, cx, fy, R, e, body='down', wearing='monk'):
    """Duong Tang body with Le Minh inside. Bald, mustache, kasaya, beads."""
    skin = SK_MONK; robe = H('#E8A317'); sash = H('#B3261E'); under = H('#F2D9A0')
    ly = fy-R*.62; ty = ly-R*1.05; cy = ty-R*.85
    legs(cr, cx, ly, R, H('#D9C9A0'), H('#7A5A3A'), .3, .62)
    arms(cr, cx, ty+R*.2, R, R*1.0, skin, robe, body)
    torso(cr, cx, ty, R, R*1.0, R*1.2, robe)
    # kasaya diagonal sash + under robe
    cr.save(); rrect(cr, cx-R*.5, ty, R*1.0, R*1.2, R*.28); cr.clip()
    poly(cr, [(cx-R*.5, ty), (cx-R*.05, ty), (cx+R*.5, ty+R*.9), (cx+R*.5, ty+R*1.2), (cx+R*.1, ty+R*1.2), (cx-R*.5, ty+R*.35)], sash, R*.05)
    cr.restore()
    rrect(cr, cx-R*.5, ty+R*.95, R*1.0, R*.12, R*.04); fs(cr, sash, R*.05)
    # beads
    for i in range(9):
        a = math.pi*(0.1+0.8*i/8)
        bx, by = cx+math.cos(a)*R*.42, ty+R*.05+math.sin(a)*R*.7
        ell(cr, bx, by, R*.08, R*.08); fs(cr, H('#6B3F1D'), R*.035)
    head_shape(cr, cx, cy, R, skin, 1.02, .95)
    # ear
    for s in (-1, 1):
        ell(cr, cx+s*R*1.0, cy+R*.1, R*.11, R*.2); fs(cr, skin, R*.05)
    # 戒疤 dots (monk burn marks) - comedic
    for dx in (-.28, 0, .28):
        ell(cr, cx+dx*R, cy-R*.62, R*.035, R*.035); cr.set_source_rgb(.55, .3, .2); cr.fill()
    # shine on bald head
    ell(cr, cx-R*.35, cy-R*.55, R*.16, R*.08, -.5); cr.set_source_rgba(1, 1, 1, .8); cr.fill()
    face(cr, cx, cy, R, e, ex=.3, ey=-.02, my=.52, brow_col=H('#5A3A22'), brow_thick=2.0, brow_w=.23, eye_s=.85)
    # curled mustache over mouth
    mc = H('#7B4A28')
    my = cy+R*.43
    for s in (-1, 1):
        cr.new_path(); cr.move_to(cx, my)
        cr.curve_to(cx+s*R*.18, my-R*.06, cx+s*R*.36, my+R*.0, cx+s*R*.4, my-R*.14)
        cr.curve_to(cx+s*R*.3, my+R*.12, cx+s*R*.1, my+R*.1, cx, my+R*.04); cr.close_path()
        fs(cr, mc, R*.04)
    return cy

def little_monk(cr, cx, fy, R, e, body='down'):
    skin = H('#FFDDB5'); robe = H('#9AA7A0')
    ly = fy-R*.5; ty = ly-R*.85; cy = ty-R*.78
    legs(cr, cx, ly, R, H('#D9C9A0'), H('#6B4A2A'), .25, .5)
    arms(cr, cx, ty+R*.15, R, R*.8, skin, robe, body)
    torso(cr, cx, ty, R, R*.8, R*.95, robe)
    rrect(cr, cx-R*.4, ty+R*.75, R*.8, R*.1, R*.04); fs(cr, H('#8B5A2B'), R*.04)
    head_shape(cr, cx, cy, R, skin, 1.0, .93)
    for s in (-1, 1):
        ell(cr, cx+s*R*.98, cy+R*.1, R*.1, R*.18); fs(cr, skin, R*.05)
    ell(cr, cx-R*.35, cy-R*.55, R*.15, R*.07, -.5); cr.set_source_rgba(1, 1, 1, .8); cr.fill()
    e = dict(e); e.setdefault('blush', True)
    face(cr, cx, cy, R, e, ex=.32, ey=.05, my=.5, eye_s=1.25)
    return cy

def wukong(cr, cx, fy, R, e, body='cross', rock=False):
    fur = H('#D9992A'); fur_l = H('#F7D58A'); skin_f = H('#F4C98B')
    red = H('#C8232C'); gold = H('#F0B648')
    ly = fy-R*.62; ty = ly-R*1.0; cy = ty-R*.85
    if not rock:
        # tail
        stroke_curve(cr, [(cx-R*.4, ty+R*.9), (cx-R*1.3, ty+R*1.0), (cx-R*1.5, ty+R*.1), (cx-R*1.0, ty-R*.2)], R*.26, INK)
        stroke_curve(cr, [(cx-R*.4, ty+R*.9), (cx-R*1.3, ty+R*1.0), (cx-R*1.5, ty+R*.1), (cx-R*1.0, ty-R*.2)], R*.15, fur)
        legs(cr, cx, ly, R, fur, H('#3A2A1A'), .3, .62)
        # red cape
        poly(cr, [(cx-R*.5, ty+R*.1), (cx-R*1.0, ty+R*1.5), (cx-R*.3, ty+R*1.3)], red, R*.06)
        arms(cr, cx, ty+R*.2, R, R*1.0, skin_f, fur, body)
        torso(cr, cx, ty, R, R*1.0, R*1.15, H('#F0B648'))
        # tiger skin skirt
        poly(cr, [(cx-R*.5, ty+R*.8), (cx+R*.5, ty+R*.8), (cx+R*.55, ty+R*1.3), (cx+R*.3, ty+R*1.18), (cx, ty+R*1.32), (cx-R*.3, ty+R*1.18), (cx-R*.55, ty+R*1.3)], H('#F07A1F'), R*.05)
        for i in (-.3, 0, .3):
            limb(cr, (cx+i*R, ty+R*.88), (cx+i*R+R*.05, ty+R*1.08), R*.05)
    # ears
    for s in (-1, 1):
        ell(cr, cx+s*R*1.02, cy+R*.0, R*.26, R*.3); fs(cr, fur, R*.06)
        ell(cr, cx+s*R*1.04, cy+R*.0, R*.13, R*.18); fs(cr, skin_f, R*.03, stroke=False)
    head_shape(cr, cx, cy, R, fur, 1.0, .95)
    # light face mask (heart shape)
    cr.save(); ell(cr, cx, cy, R*.96, R*.91); cr.clip()
    cr.new_path(); cr.move_to(cx, cy-R*.35)
    cr.curve_to(cx-R*.1, cy-R*.75, cx-R*.75, cy-R*.55, cx-R*.7, cy+R*.1)
    cr.curve_to(cx-R*.75, cy+R*.75, cx-R*.2, cy+R*1.0, cx, cy+R*.95)
    cr.curve_to(cx+R*.2, cy+R*1.0, cx+R*.75, cy+R*.75, cx+R*.7, cy+R*.1)
    cr.curve_to(cx+R*.75, cy-R*.55, cx+R*.1, cy-R*.75, cx, cy-R*.35); cr.close_path()
    cr.set_source_rgb(*fur_l); cr.fill(); cr.restore()
    # golden fillet (kim co)
    stroke_curve(cr, [(cx-R*.95, cy-R*.5), (cx-R*.5, cy-R*.72), (cx+R*.5, cy-R*.72), (cx+R*.95, cy-R*.5)], R*.2, INK)
    stroke_curve(cr, [(cx-R*.95, cy-R*.5), (cx-R*.5, cy-R*.72), (cx+R*.5, cy-R*.72), (cx+R*.95, cy-R*.5)], R*.12, gold)
    ell(cr, cx, cy-R*.7, R*.11, R*.11); fs(cr, red, R*.04)
    # fur tuft
    for dx in (-.15, 0, .15):
        poly(cr, [(cx+dx*R-R*.07, cy-R*.82), (cx+dx*R, cy-R*1.12), (cx+dx*R+R*.07, cy-R*.82)], fur, R*.04)
    e = dict(e);
    face(cr, cx, cy, R, e, ex=.29, ey=.0, my=.55, eye_col=H('#C14A12'), brow_col=H('#7A4A12'), brow_thick=2.2, brow_w=.2)
    # nose dots
    for s in (-1, 1):
        ell(cr, cx+s*R*.05, cy+R*.3, R*.022, R*.03); cr.set_source_rgb(*INK); cr.fill()
    return cy

def system_orb(cr, cx, cy, R, e, t=0.0):
    """WESTWARD SYSTEM: floating holo-bot: rounded screen head with cyan glow."""
    cyan = H('#27D9F5'); dk = H('#0B2A4A')
    # glow
    for k, a in ((1.7, .08), (1.45, .12), (1.25, .18)):
        rrect(cr, cx-R*k, cy-R*k*.8, R*k*2, R*k*1.6, R*.7); cr.set_source_rgba(*cyan, a); cr.fill()
    # antenna
    limb(cr, (cx, cy-R*.82), (cx, cy-R*1.2), R*.07)
    ell(cr, cx, cy-R*1.25, R*.11, R*.11); fs(cr, H('#FF4B6E'), R*.05)
    rrect(cr, cx-R*1.0, cy-R*.8, R*2.0, R*1.6, R*.55); fs(cr, H('#DCE7F2'), R*.08)
    rrect(cr, cx-R*.82, cy-R*.62, R*1.64, R*1.2, R*.4); fs(cr, dk, R*.05)
    # scanlines
    cr.save(); rrect(cr, cx-R*.82, cy-R*.62, R*1.64, R*1.2, R*.4); cr.clip()
    for i in range(10):
        cr.rectangle(cx-R, cy-R*.62+i*R*.13, R*2, R*.025); cr.set_source_rgba(*cyan, .13); cr.fill()
    cr.restore()
    k = e.get('eyes', 'open')
    for s in (-1, 1):
        x = cx+s*R*.36; y = cy-R*.12
        if k == 'flat':
            rrect(cr, x-R*.2, y-R*.02, R*.4, R*.08, R*.03); cr.set_source_rgb(*cyan); cr.fill()
        elif k == 'smile':
            stroke_curve(cr, [(x-R*.18, y+R*.06), (x-R*.1, y-R*.14), (x+R*.1, y-R*.14), (x+R*.18, y+R*.06)], R*.07, cyan)
        elif k == 'x':
            for a, b in (((-1, -1), (1, 1)), ((-1, 1), (1, -1))):
                limb(cr, (x+a[0]*R*.12, y+a[1]*R*.12), (x+b[0]*R*.12, y+b[1]*R*.12), R*.06, cyan)
        else:
            rrect(cr, x-R*.13, y-R*.2, R*.26, R*.38, R*.12); cr.set_source_rgb(*cyan); cr.fill()
    m = e.get('mouth', 'flat')
    if m == 'flat':
        rrect(cr, cx-R*.2, cy+R*.28, R*.4, R*.06, R*.03); cr.set_source_rgb(*cyan); cr.fill()
    elif m == 'smile':
        stroke_curve(cr, [(cx-R*.25, cy+R*.25), (cx-R*.12, cy+R*.4), (cx+R*.12, cy+R*.4), (cx+R*.25, cy+R*.25)], R*.06, cyan)
    elif m == 'wavy':
        stroke_curve(cr, [(cx-R*.25, cy+R*.3), (cx-R*.15, cy+R*.22), (cx-R*.05, cy+R*.38), (cx+R*.05, cy+R*.3), (cx+R*.15, cy+R*.22), (cx+R*.25, cy+R*.3)], R*.05, cyan)
    # side "ears"
    for s in (-1, 1):
        rrect(cr, cx+s*R*1.0-(R*.1 if s > 0 else R*.1), cy-R*.2, R*.2, R*.4, R*.08); fs(cr, cyan, R*.05)

def hud_panel(cr, x, y, w, h, title, lines, R=20):
    cyan = H('#27D9F5')
    rrect(cr, x, y, w, h, R*.5); cr.set_source_rgba(.04, .16, .3, .88); cr.fill_preserve()
    cr.set_source_rgb(*cyan); cr.set_line_width(R*.12); cr.stroke()
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(R*1.1); cr.set_source_rgb(*cyan)
    cr.move_to(x+R, y+R*1.8); cr.show_text(title)
    cr.set_font_size(R*.85); cr.set_source_rgb(.85, 1, 1)
    for i, l in enumerate(lines):
        cr.move_to(x+R, y+R*3.4+i*R*1.3); cr.show_text(l)

CHAR_FN = {'minh': minh, 'tang': tang, 'monk': little_monk, 'wukong': wukong}

# ------------------------------------------------------------------ expression presets
EXPR = {
 'neutral': dict(eyes='open', mouth='smile', brow=(0, 0)),
 'shock':   dict(eyes='shock', mouth='scream', brow=(.35, -.5), sweat=2),
 'rage':    dict(eyes='angry', mouth='grin', brow=(0, 1.1), fang=True),
 'smug':    dict(eyes='smug', mouth='smirk', brow=(.05, .5)),
 'deadpan': dict(eyes='dots', mouth='flat', brow=(0, 0), sweat=1),
 'tired':   dict(eyes='smug', mouth='wavy', brow=(0, -.3)),
 'happy':   dict(eyes='happy', mouth='grin', brow=(.1, 0), blush=True),
 'worried': dict(eyes='open', mouth='frown', brow=(.2, -.7), sweat=2),
 'cry':     dict(eyes='closed', mouth='scream', brow=(.1, -.8)),
 'scheme':  dict(eyes='smug', mouth='grin', brow=(.05, .9)),
}
