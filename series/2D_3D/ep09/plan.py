"""Tập 9 (xâu chỉ qua vỏ ốc): mốc thời gian, máy quay, diễn viên. Chỉ dùng thư viện chuẩn để Blender cũng nạp được.
Hai khu: sân rồng (gốc toạ độ), sân làng (x = VIL)."""
import math, wave, pathlib

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep09'
N = 13                  # đoạn cuối là câu hỏi cho người xem
OUTRO = True
HOLD = .9
FLY = .45
CUTS = True
GAP = .1

def _dur(i):
    w = wave.open(str(WORK/'voice'/f's{i:02d}.wav')); return w.getnframes()/w.getframerate()

DUR = [_dur(i) for i in range(N)]
START, _t = [], .12
for _i, _d in enumerate(DUR):
    if _i == N-1: _t += HOLD
    START.append(_t); _t += _d+GAP+(FLY*.6 if _i < N-1 else 0)
TOTAL = _t+1.4
SEG = [0.0]+[START[i]-FLY*.4 for i in range(1, N)]+[TOTAL]

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(k): k = clamp(k); return k*k*(3-2*k)
def ease_out(k): k = clamp(k); return 1-(1-k)**3
def lerp(a, b, k): return a+(b-a)*k
def vlerp(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def add(a, b): return tuple(x+y for x, y in zip(a, b))
def sub(a, b): return tuple(x-y for x, y in zip(a, b))
def part(t):
    i = 0
    while i < N-1 and t >= SEG[i+1]: i += 1
    return i, clamp((t-SEG[i])/(SEG[i+1]-SEG[i]))
def seg(t):
    """đoạn diễn: phần kết giữ nguyên cảnh cuối"""
    i, k = part(t)
    return (i, k) if i < N-1 else (N-2, 1.0)
def at(i, k): return SEG[i]+(SEG[i+1]-SEG[i])*k

VIL = 100.0

def thread(t):
    """0..1: con kiến đã đi được bao xa trong ruột ốc"""
    i, k = seg(t)
    if i == 3: return .16*ease(k/.4) if k < .5 else .16
    if i == 7: return 0.0
    if i == 8: return ease((k-.05)/.9)*.93
    if i >= 9: return 1.0
    return 0.0

def actors(t):
    i, k = seg(t); out = []
    def put(who, x, y, h=2.4, act='idle', expr='flat', turn=0.0, lean=0.0, talk=False, phase=0.0, flip=False):
        out.append(dict(who=who, pos=(x, y, 0.0), h=h, act=act, expr=expr, turn=turn, lean=lean, talk=talk, phase=phase, mouth=None, lump=0.0, air=False, flip=flip))
    V = VIL
    if i == 0:
        put('kid', V-.4, -5.0, 3.0, 'present', 'smug', turn=.3, talk=True)
        put('nai1', V-3.0, -2.0, 2.0, 'idle', 'shock', turn=.6); put('nai2', V+2.8, -2.4, 2.0, 'idle', 'happy', turn=-.6, phase=.4)
    elif i == 1:
        put('tuongdich', -2.3, -4.2, 2.9, 'present', 'smug', turn=.5, talk=True)
        put('quan1', 2.4, -3.0, 2.5, 'idle', 'doubt', turn=-.6)
    elif i == 2:
        put('tuongdich', -2.6, -5.0, 2.6, 'cross' if k > .5 else 'present', 'smug', turn=.5, talk=True)
        put('quan2', 2.6, -5.0, 2.4, 'idle', 'worry', turn=-.5)
    elif i == 3:
        put('quan2', -2.3, -5.2, 2.8, 'push', 'strain', turn=.6)
        put('quan1', 2.5, -4.6, 2.4, 'idle', 'worry', turn=-.5)
    elif i == 4:
        if k < .42:
            put('vua', 0, -2.0, 3.0, 'point', 'angry', talk=False)
            put('quan1', -2.6, -4.5, 2.4, 'idle', 'worry', turn=.5); put('quan2', 2.6, -4.5, 2.4, 'idle', 'worry', turn=-.5)
        else:
            u = ease((k-.42)/.4)
            put('quan1', V+lerp(6.5, 2.4, u), -3.6, 2.6, 'walk' if u < 1 else 'idle', 'worry', turn=-.5, flip=False)
            put('kid', V-1.6, -4.2, 2.4, 'jump', 'joy', turn=.5); put('nai1', V-3.3, -3.0, 2.0, 'idle', 'happy', turn=.6, phase=.3)
    elif i == 5:
        put('kid', V-.6, -5.0, 2.8, 'present', 'joy', turn=.3, talk=True)
        put('nai1', V-2.8, -3.8, 2.1, 'jump', 'joy', turn=.5, phase=.3); put('nai2', V+1.2, -3.0, 2.1, 'jump', 'joy', turn=-.3, phase=.7)
        put('quan1', V+2.9, -4.4, 2.5, 'idle', 'doubt', turn=-.6)
    elif i == 6:
        put('kid', V-2.4, -5.4, 2.6, 'point', 'happy', turn=.6)
    elif i in (7, 8):
        put('quan1', -2.7, -6.0, 2.3, 'idle', 'doubt' if i == 7 else 'shock', turn=.6)
        put('tuongdich', 2.7, -6.0, 2.3, 'cross', 'smug' if k < .6 or i == 7 else 'doubt', turn=-.6)
    elif i == 9:
        put('vua', 0, -2.4, 2.8, 'jump' if k > .25 else 'idle', 'joy' if k > .25 else 'shock')
        put('quan1', -2.6, -4.6, 2.5, 'jump', 'joy', turn=.5, phase=.4); put('quan2', 2.6, -4.6, 2.5, 'jump', 'joy', turn=-.5, phase=.7)
    elif i == 10:
        put('kid', V+2.3, -5.6, 2.4, 'cross', 'smug', turn=-.5)
    else:
        put('tuongdich', -1.5, -5.2, 3.0, 'idle', 'worry', turn=.5)
        put('quan1', 2.5, -3.6, 2.3, 'laugh', 'joy', turn=-.5)
    return out

# ---------------------------------------------------------------- máy quay
def glide(k):
    k = clamp(k); return .7*k+.3*ease(k)

def _shot(i, k, t):
    e = glide(k)
    def mv(e0, e1, g0, g1, f0, f1, q=e): return vlerp(e0, e1, q), vlerp(g0, g1, q), lerp(f0, f1, q)
    V = VIL
    if i == 0: return mv((V-.8, -17.0, 3.8), (V+.2, -15.0, 3.6), (V, -3.0, 2.2), (V, -3.0, 2.2), 48, 45)
    if i == 1: return mv((-.8, -15.5, 4.6), (.4, -13.4, 4.0), (0, -1.5, 2.2), (0, -1.5, 2.2), 50, 46)
    if i == 2: return mv((0, -18.0, 5.0), (0, -17.0, 4.8), (0, -2.0, 2.6), (0, -2.0, 2.6), 50, 49)
    if i == 3: return mv((-.6, -18.0, 4.6), (.4, -17.0, 4.4), (0, -2.0, 2.6), (0, -2.0, 2.6), 50, 48)
    if i == 4:
        if k < .42: return mv((-.5, -16.0, 4.4), (.3, -14.6, 4.2), (0, -2.0, 2.4), (0, -2.0, 2.4), 48, 46, glide(k/.42))
        return mv((V+1.0, -17.0, 4.6), (V-.4, -15.6, 4.0), (V, -2.5, 2.0), (V, -2.5, 2.0), 50, 47, glide((k-.42)/.58))
    if i == 5: return mv((V+.6, -16.0, 3.4), (V-.6, -14.0, 3.2), (V, -3.6, 2.1), (V-.2, -3.6, 2.1), 48, 45)
    if i == 6: return mv((V-.5, -17.0, 4.0), (V+.3, -16.0, 3.8), (V, -3.0, 2.4), (V, -3.0, 2.4), 49, 47)
    if i in (7, 8): return mv((-.4, -19.0, 4.8), (.3, -18.0, 4.6), (0, -2.0, 2.4), (0, -2.0, 2.4), 50, 49)
    if i == 9: return mv((-.8, -16.0, 4.0), (.5, -14.4, 3.8), (0, -2.5, 2.4), (0, -2.5, 2.4), 50, 47)
    if i == 10: return mv((V-.4, -18.0, 4.4), (V+.4, -17.0, 4.2), (V, -3.0, 2.6), (V, -3.0, 2.6), 50, 49)
    return mv((-.5, -15.0, 3.6), (-.9, -12.4, 3.2), (-.3, -3.6, 1.8), (-.6, -4.0, 1.8), 47, 44)

def camera(t):
    i, k = seg(t)
    eye, tgt, fov = _shot(i, k, t)
    eye = vlerp(eye, tgt, .10*(glide(k)-.5))
    j, q = part(t)
    if j == N-1: eye = vlerp(eye, tgt, -.14*ease(q))          # lùi chậm ở phần kết
    tgt = add(tgt, (0, 0, -.07*math.tan(math.radians(fov)/2)*math.dist(eye, tgt)))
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
