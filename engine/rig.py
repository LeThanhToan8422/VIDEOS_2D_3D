"""Shared posing: arms (hand offset from shoulder, in R, screen coords, y down), legs (dx, lift) per foot, body drop."""
import math, cairo
from chibi import *

POSES = {
 'stand':   dict(arms={-1: (-.28, .62), 1: (.28, .62)}),
 'walk_a':  dict(arms={-1: (-.25, .45), 1: (.30, .75)}, legs={-1: (-.12, .0), 1: (.22, .30)}, tilt=.03),
 'walk_b':  dict(arms={-1: (-.30, .75), 1: (.25, .45)}, legs={-1: (-.22, .30), 1: (.12, .0)}, tilt=-.03),
 'run_a':   dict(arms={-1: (-.75, .25), 1: (.65, .75)}, legs={-1: (-.45, .0), 1: (.35, .62)}, tilt=.16, drop=.08),
 'run_b':   dict(arms={-1: (-.65, .75), 1: (.75, .25)}, legs={-1: (-.35, .62), 1: (.45, .0)}, tilt=.16, drop=.08),
 'sit':     dict(arms={-1: (-.25, .65), 1: (.25, .65)}, legs={-1: (-.22, .0), 1: (.22, .0)}, drop=.34),
 'type':    dict(arms={-1: (.3, .52), 1: (-.3, .52)}, legs={-1: (-.12, .0), 1: (.12, .0)}, drop=.02, layer='front'),
 'kneel':   dict(arms={-1: (.25, -.35), 1: (-.25, -.35)}, legs={-1: (-.38, .0), 1: (.38, .0)}, drop=.5),
 'point':   dict(arms={-1: (-.25, .62), 1: (1.15, -.12)}),
 'cross':   dict(arms={-1: (.62, .48), 1: (-.62, .48)}, layer='front'),
 'headhold': dict(arms={-1: (-.62, -.95), 1: (.62, -.95)}, layer='late'),
 'cheer':   dict(arms={-1: (-.55, -.95), 1: (.55, -.95)}),
 'shrug':   dict(arms={-1: (-.78, .2), 1: (.78, .2)}),
 'hips':    dict(arms={-1: (-.02, .55), 1: (.02, .55)}),
 'pray':    dict(arms={-1: (.42, .38), 1: (-.42, .38)}, layer='front'),
 'fall':    dict(arms={-1: (-.8, -.2), 1: (.8, -.2)}, legs={-1: (-.55, .25), 1: (.55, .25)}, tilt=1.5, drop=-.1),
 'tantrum': dict(arms={-1: (-.7, -.7), 1: (.7, -.7)}, legs={-1: (-.3, .0), 1: (.35, .4)}, tilt=-.05),
}

def _blend_pose(A, B, u):
    """tron 2 dang theo u (u co the >1 de 'vuot' nhe: giat/snap). Tay, chan, nghieng, ha thap, deu noi suy; layer lay theo dang dich."""
    def lp(a, b): return a+(b-a)*u
    out = {}
    out['arms'] = {s: (lp(A['arms'].get(s, POSES['stand']['arms'][s])[0], B['arms'].get(s, POSES['stand']['arms'][s])[0]),
                       lp(A['arms'].get(s, POSES['stand']['arms'][s])[1], B['arms'].get(s, POSES['stand']['arms'][s])[1])) for s in (-1, 1)}
    if 'legs' in A or 'legs' in B:
        la, lb = A.get('legs', {}), B.get('legs', {})
        out['legs'] = {s: (lp(la.get(s, (0, 0))[0], lb.get(s, (0, 0))[0]), lp(max(0, la.get(s, (0, 0))[1]), max(0, lb.get(s, (0, 0))[1]))) for s in (-1, 1)}
    out['tilt'] = lp(A.get('tilt', 0), B.get('tilt', 0)); out['drop'] = lp(A.get('drop', 0), B.get('drop', 0))
    lay = B.get('layer') if u >= .5 else A.get('layer')
    if lay: out['layer'] = lay
    return out

def pose_of(e):
    mix = e.get('pose_mix')
    if mix:
        a, b, u = mix; A, B = POSES.get(a), POSES.get(b)
        if A and B and u < .999: return _blend_pose(A, B, u)
        return B or POSES.get(e.get('pose'))
    return POSES.get(e.get('pose'))

def pose_hold(P, cx, sy, R, w, scale=1.0, hold=None):
    h = dict(hold or {})
    if P:
        for s, (dx, dy) in P['arms'].items(): h[s] = (cx+s*w/2+dx*R/scale, sy+dy*R)
    return h or None

def _bez(p0, c, p1, t):
    x = (1-t)**2*p0[0]+2*(1-t)*t*c[0]+t*t*p1[0]; y = (1-t)**2*p0[1]+2*(1-t)*t*c[1]+t*t*p1[1]
    dx = 2*(1-t)*(c[0]-p0[0])+2*t*(p1[0]-c[0]); dy = 2*(1-t)*(c[1]-p0[1])+2*t*(p1[1]-c[1])
    n = math.hypot(dx, dy) or 1; return x, y, dx/n, dy/n

def draw_legs(cr, cx, hip_y, fy, R, P, spread, w, col, shoe, nominal, deco=None):
    lw = R*.06
    ank = fy-R*.12
    for s in (-1, 1):
        dx, lift = (P['legs'][s] if P and 'legs' in P else (0, 0))
        hip = (cx+s*spread*R, hip_y); foot = (hip[0]+dx*R, ank-lift*R)
        d = math.hypot(foot[0]-hip[0], foot[1]-hip[1]); bend = math.sqrt(max(0, nominal**2-d**2))*.55
        mid = ((hip[0]+foot[0])/2+s*bend, (hip[1]+foot[1])/2+bend*.1)
        c = (2*mid[0]-(hip[0]+foot[0])/2, 2*mid[1]-(hip[1]+foot[1])/2)
        for ww, cc in ((w+lw*2.2, INK), (w, col)):
            cr.new_path(); cr.move_to(*hip); cr.curve_to(hip[0]+(c[0]-hip[0])*2/3, hip[1]+(c[1]-hip[1])*2/3, foot[0]+(c[0]-foot[0])*2/3, foot[1]+(c[1]-foot[1])*2/3, *foot)
            cr.set_source_rgb(*cc); cr.set_line_width(ww); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
        if deco: deco(cr, lambda t: _bez(hip, c, foot, t), s)
        shoe(cr, foot, s)
