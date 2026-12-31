"""Tập 6 (thang máy Otis): mốc thời gian, máy quay, diễn viên, độ cao sàn, lò xo, dây. Chỉ dùng thư viện chuẩn để Blender cũng nạp được.
Ba khu: đại sảnh triển lãm (gốc toạ độ), kho hàng thang cũ (x = OLD), thành phố nhà cao tầng (x = CITY)."""
import math, wave, pathlib

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep06'
N = 12
FLY = .45
CUTS = True
GAP = .1

def _dur(i):
    w = wave.open(str(WORK/'voice'/f's{i:02d}.wav')); return w.getnframes()/w.getframerate()

DUR = [_dur(i) for i in range(N)]
START, _t = [], .12
for _i, _d in enumerate(DUR):
    START.append(_t); _t += _d+GAP+(FLY*.6 if _i < N-1 else 0)
TOTAL = _t+.7
SEG = [0.0]+[START[i]-FLY*.4 for i in range(1, N)]+[TOTAL]

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(k): k = clamp(k); return k*k*(3-2*k)
def ease_out(k): k = clamp(k); return 1-(1-k)**3
def lerp(a, b, k): return a+(b-a)*k
def vlerp(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def add(a, b): return tuple(x+y for x, y in zip(a, b))
def sub(a, b): return tuple(x-y for x, y in zip(a, b))
def seg(t):
    i = 0
    while i < N-1 and t >= SEG[i+1]: i += 1
    return i, clamp((t-SEG[i])/(SEG[i+1]-SEG[i]))
def at(i, k): return SEG[i]+(SEG[i+1]-SEG[i])*k

# ---------------------------------------------------------------- thang
OLD, CITY = 100.0, -100.0
HIGH = 4.6                                   # độ cao trình diễn
CUT = .42                                    # mốc chặt dây trong đoạn 5
SIDE, SIDE_Z = 3.2, 1.5                      # nhánh dây bên và chỗ rìu chặt

def cut(t):
    i, k = seg(t)
    return (i == 5 and k >= CUT) or i in (6, 7) or (i == 9 and k >= .2) or i == 10

def lift(t):
    """độ cao mặt sàn thang"""
    i, k = seg(t)
    if i == 0: return HIGH
    if i == 2 or i == 3: return .12
    if i == 4: return lerp(.12, HIGH, ease(k/.92))
    if i == 5 or i == 6:
        if not cut(t): return HIGH
        u = (k-CUT)/.16 if i == 5 else 1.0
        jolt = .06*math.sin((k-CUT)*60)*max(0, 1-(k-CUT)*3) if i == 5 else 0.0
        return HIGH-.32*ease_out(u)+jolt
    if i == 8: return HIGH
    if i == 9: return HIGH-.32*ease_out((k-.2)/.2)
    return HIGH-.32

def engage(t):
    """0 = dây căng (lò xo cong, chốt thụt), 1 = chốt đã bật vào răng"""
    i, k = seg(t)
    if not cut(t): return 0.0
    if i == 5: return ease_out((k-CUT)/.1)
    if i == 9: return ease_out((k-.2)/.16)
    return 1.0

def old_drop(t):
    """độ cao sàn thang cũ ở kho hàng"""
    i, k = seg(t)
    if i != 1 or k < .38: return 4.2
    u = clamp((k-.38)/.24); return max(.1, 4.2*(1-u*u))

def tower(t):
    """0..1: nhà chọc trời mọc lên"""
    i, k = seg(t)
    return ease_out(k/.7) if i == 11 else 0.0

# ---------------------------------------------------------------- diễn viên
def actors(t):
    i, k = seg(t); out = []
    def put(who, x, y, z, h, act='idle', expr='flat', turn=0.0, lean=0.0, talk=False, phase=0.0, flip=False, mouth=None, air=False):
        out.append(dict(who=who, pos=(x, y, z), h=h, act=act, expr=expr, turn=turn, lean=lean, talk=talk, phase=phase, mouth=mouth, lump=0.0, air=air, flip=flip))
    z = lift(t)+.14
    def crowd(expr, act='idle'):
        for j, (w, x, y) in enumerate((('dan1', -3.4, -3.0), ('dan2', -1.7, -4.2), ('dan3', 1.3, -4.4))):
            put(w, x, y, 0, 2.2, act, expr, turn=(.6, .2, -.3)[j], phase=j*.31)
    if i == 0:
        put('otis', -.1, -.4, z, 2.5, 'present', 'smug', turn=.3, talk=True, air=True)
        put('binh', SIDE+.85, -.3, 0, 2.3, 'present' if k < .7 else 'push', 'strain', turn=-.7, flip=True)
    elif i == 1:
        put('dan1', OLD-.3, -.2, old_drop(t)+.14, 2.2, 'idle' if k < .38 else 'fall', 'worry' if k < .38 else 'shock', turn=.3, air=True)
        put('dan2', OLD-3.0, -2.2, 0, 2.2, 'idle', 'worry' if k < .5 else 'shock', turn=.6, phase=.4)
    elif i == 2:
        put('otis', -2.6, -1.6, 0, 2.6, 'present', 'happy', turn=.6, talk=True)
        put('dan2', 2.9, -2.0, 0, 2.2, 'cross', 'doubt', turn=-.6)
    elif i == 3:
        put('nghi', -.9, -3.4, 0, 2.7, 'point' if k > .4 else 'laugh', 'joy', turn=.4, talk=True)
        put('dan1', -3.0, -2.2, 0, 2.2, 'laugh', 'joy', turn=.6, phase=.3); put('dan3', 1.7, -2.4, 0, 2.2, 'laugh', 'joy', turn=-.5, phase=.6)
    elif i == 4:
        put('otis', -.1, -.4, z, 2.5, 'present' if k < .7 else 'cross', 'smug', turn=.3, air=True)
        crowd('shock' if k > .6 else 'doubt')
    elif i == 5:
        put('otis', -.1, -.4, z, 2.5, 'cross', 'smug', turn=.5 if k < CUT else 0.0, air=True)
        put('binh', SIDE+.85, -.3, 0, 2.3, 'present' if k < CUT-.05 else 'push', 'strain', turn=-.7, flip=True)
    elif i == 6:
        put('otis', -.1, -.4, z, 2.5, 'present' if k > .6 else 'cross', 'happy' if k > .6 else 'smug', turn=0, talk=k > .6, air=True)
        crowd('strain' if k < .4 else 'shock', 'idle')
    elif i == 7:
        put('otis', -.1, -.4, z, 2.4, 'point', 'happy', turn=.3, air=True)
    elif i == 10:
        put('otis', -2.6, -1.8, 0, 2.5, 'present', 'happy', turn=.6, talk=True)
    elif i == 11:
        put('nghi', CITY-2.2, -13.0, 0, 2.6, 'idle', 'shock' if k < .7 else 'happy', turn=.6)
        put('otis', CITY+2.2, -12.4, 0, 2.5, 'cross', 'smug', turn=-.5)
    return out

# ---------------------------------------------------------------- máy quay
def glide(k):
    k = clamp(k); return .7*k+.3*ease(k)

def _shot(i, k, t):
    e = glide(k)
    def mv(e0, e1, g0, g1, f0, f1, q=e): return vlerp(e0, e1, q), vlerp(g0, g1, q), lerp(f0, f1, q)
    z = lift(t)
    if i == 0: return mv((-1.0, -19.0, 4.8), (1.0, -17.0, 4.6), (.9, 0, 4.4), (1.1, 0, 4.2), 50, 49)
    if i == 1: return mv((OLD-2.0, -15.5, 4.0), (OLD-.6, -13.5, 3.0), (OLD-.5, -.4, 3.4), (OLD-.5, -.4, 1.8), 49, 48, ease((k-.3)/.4))
    if i == 2: return mv((-1.4, -16.0, 3.6), (-.6, -14.0, 3.2), (-.2, -.6, 2.4), (-.2, -.6, 2.2), 48, 46)
    if i == 3: return mv((-.2, -12.0, 2.0), (-.8, -10.4, 2.2), (-.7, -3.0, 1.9), (-.8, -3.0, 1.9), 46, 43)
    if i == 4: return mv((-1.6, -17.0, 2.6), (-.6, -17.5, 5.4), (-.1, -.4, z*.55+1.6), (-.1, -.4, z*.72+1.0), 50, 49)
    if i == 5:
        if k < CUT+.12: return mv((SIDE-.2, -10.0, 2.6), (SIDE+.2, -8.6, 2.2), (SIDE+.2, 0, 1.8), (SIDE+.3, 0, 1.7), 46, 43, glide(k/(CUT+.12)))
        return mv((-.6, -15.0, 6.0), (-.2, -13.6, 5.8), (0, 0, z+1.8), (0, 0, z+1.7), 47, 45, glide((k-CUT-.12)/.46))
    if i == 6:
        if k < .5: return mv((1.0, -17.0, 3.4), (.4, -16.0, 3.4), (0, -1.0, 3.4), (0, -1.0, 3.4), 50, 49, glide(k/.5))
        return mv((-.8, -12.0, z+1.8), (-.3, -10.4, z+1.6), (0, -.3, z+1.5), (0, -.3, z+1.5), 46, 44, glide((k-.5)/.5))
    if i == 7: return mv((0, -14.0, z+2.6), (0, -9.6, z+3.8), (0, 0, z+2.2), (0, 0, z+3.3), 46, 40)
    if i in (8, 9): return mv((-.35, -10.0, z+3.6), (.35, -9.2, z+3.5), (0, 0, z+3.25), (0, 0, z+3.25), 40, 38)
    if i == 10: return mv((-1.6, -14.0, 5.0), (-1.0, -12.6, 5.2), (-.6, -.3, 3.9), (-.4, -.3, 4.0), 50, 48)
    return mv((CITY, -22.0, 2.6), (CITY, -27.0, 5.0), (CITY, 0, 3.6), (CITY, 4, 7.0), 52, 55, ease(k/.8))

def camera(t):
    i, k = seg(t)
    eye, tgt, fov = _shot(i, k, t)
    eye = vlerp(eye, tgt, .10*(glide(k)-.5))
    tgt = add(tgt, (0, 0, -.07*math.tan(math.radians(fov)/2)*math.dist(eye, tgt)))     # người nằm trên dải phụ đề
    return eye, tgt, fov

def focus(t, eye, tgt): return math.dist(eye, tgt)

def basis(eye, tgt):
    f = sub(tgt, eye); n = math.hypot(*f) or 1; f = tuple(v/n for v in f)
    r = (f[1], -f[0], 0.0); n = math.hypot(*r) or 1; r = tuple(v/n for v in r)
    u = (r[1]*f[2]-r[2]*f[1], r[2]*f[0]-r[0]*f[2], r[0]*f[1]-r[1]*f[0])
    return f, r, u

def project(p, eye, tgt, fov):
    f, r, u = basis(eye, tgt); d = sub(p, eye)
    z = sum(a*b for a, b in zip(d, f))
    if z < .3: return None
    focal = (H/2)/math.tan(math.radians(fov)/2)
    return (W/2+focal*sum(a*b for a, b in zip(d, r))/z, H/2-focal*sum(a*b for a, b in zip(d, u))/z, z, focal/z)
