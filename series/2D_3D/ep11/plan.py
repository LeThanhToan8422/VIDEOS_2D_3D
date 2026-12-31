"""Tập 11 (tấm da bò của Dido): mốc thời gian, máy quay, diễn viên. Chỉ dùng thư viện chuẩn để Blender cũng nạp được.
Một bờ biển lạ có quả đồi giữa bãi."""
import math, wave, pathlib

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep11'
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

HILL = (0.0, 4.0)                            # tâm quả đồi
RX, RY = 5.2, 3.9                            # đường dây vây quanh chân đồi

def on_rope(u):
    """điểm trên đường vây, u = 0..1, bắt đầu từ mép trước"""
    a = -math.pi/2+2*math.pi*u
    return (HILL[0]+RX*math.cos(a), HILL[1]+RY*math.sin(a), 0.0)

def rope(t):
    i, k = seg(t)
    if i < 7: return 0.0
    return ease(k/.9) if i == 7 else 1.0

def actors(t):
    i, k = seg(t); out = []
    def put(who, x, y, h=2.4, act='idle', expr='flat', turn=0.0, lean=0.0, talk=False, phase=0.0, flip=False, z=0.0):
        out.append(dict(who=who, pos=(x, y, z), h=h, act=act, expr=expr, turn=turn, lean=lean, talk=talk, phase=phase, mouth=None, lump=0.0, air=False, flip=flip))
    if i == 0:
        put('dido', -1.4, -5.0, 3.0, 'present', 'smug', turn=.4, talk=True)
        put('tuongdich', 2.0, -3.6, 2.6, 'laugh' if k > .5 else 'idle', 'joy' if k > .5 else 'doubt', turn=-.5)
    elif i == 1:
        for j, (w, x, y) in enumerate((('dido', -.6, -5.2), ('dan1', -3.0, -3.4), ('dan2', 2.0, -3.0))):
            put(w, x+lerp(-2.4, .4, ease(k/.8)), y, 3.0 if j == 0 else 2.2, 'walk' if k < .8 else 'idle', 'worry', turn=.6, phase=j*.3)
    elif i == 2:
        put('tuongdich', 1.6, -4.6, 3.0, 'point', 'angry', turn=-.5, talk=True)
        put('dich1', 3.2, -2.6, 2.2, 'cross', 'doubt', turn=-.6); put('dido', -2.4, -4.0, 2.6, 'idle', 'worry', turn=.6)
    elif i == 3:
        put('dido', -1.3, -5.2, 3.0, 'present', 'happy', turn=.4, talk=True)
        put('tuongdich', 2.2, -3.8, 2.5, 'idle', 'doubt', turn=-.5)
    elif i == 4:
        put('tuongdich', .6, -5.0, 3.0, 'laugh', 'joy', turn=-.3, talk=True)
        put('dich1', 2.9, -3.2, 2.2, 'laugh', 'joy', turn=-.6, phase=.4); put('dich2', -2.6, -3.0, 2.2, 'laugh', 'joy', turn=.6, phase=.7)
    elif i == 5:
        put('dido', -2.7, -6.4, 2.5, 'push', 'smug', turn=.5)
        put('tuongdich', 2.8, -6.0, 2.3, 'cross', 'joy', turn=-.6)
    elif i == 6:
        put('dido', -2.7, -6.4, 2.5, 'present', 'smug', turn=.5)
        put('tuongdich', 2.8, -6.0, 2.3, 'idle', 'doubt' if k < .5 else 'shock', turn=-.6)
    elif i == 7:
        p = on_rope(rope(t))
        if p[1] < HILL[1]+1.0: put('dan1', p[0], p[1]-.2, 2.2, 'walk', 'happy', turn=.5 if p[0] < 3 else -.5)
        put('dido', -2.6, -4.0, 2.7, 'point', 'happy', turn=.4)
        put('tuongdich', 3.0, -4.2, 2.4, 'idle', 'shock' if k > .5 else 'doubt', turn=-.5)
    elif i in (8, 9):
        put('dido', -2.7, -6.4, 2.5, 'present', 'happy', turn=.5, talk=True)
        put('tuongdich', 2.8, -6.0, 2.3, 'idle', 'doubt' if i == 8 else 'worry', turn=-.6)
    elif i == 10:
        put('dido', 0, 2.2, 3.0, 'present', 'happy', talk=True, z=2.6)
        put('dan1', -3.6, -1.6, 2.3, 'jump', 'joy', turn=.6, phase=.3); put('dan2', 3.6, -1.6, 2.3, 'jump', 'joy', turn=-.6, phase=.7)
    else:
        put('dido', -1.9, -3.6, 2.8, 'idle', 'smug', turn=.5)
        put('tuongdich', 1.6, -4.8, 3.0, 'idle', 'worry', turn=-.4)
    return out

# ---------------------------------------------------------------- máy quay
def glide(k):
    k = clamp(k); return .7*k+.3*ease(k)

def _shot(i, k, t):
    e = glide(k)
    def mv(e0, e1, g0, g1, f0, f1, q=e): return vlerp(e0, e1, q), vlerp(g0, g1, q), lerp(f0, f1, q)
    if i == 0: return mv((-.8, -17.0, 4.6), (.4, -15.0, 4.0), (0, -2.0, 2.2), (0, -2.0, 2.2), 50, 47)
    if i == 1: return mv((-2.6, -19.0, 5.6), (.2, -17.0, 4.8), (-2.0, -2.0, 2.2), (0, -2.0, 2.2), 52, 49)
    if i == 2: return mv((.8, -16.0, 3.8), (-.2, -14.4, 3.6), (.4, -3.0, 2.2), (.4, -3.0, 2.2), 49, 46)
    if i == 3: return mv((-.6, -16.0, 4.0), (.2, -14.0, 3.6), (0, -3.0, 2.1), (-.2, -3.0, 2.1), 48, 45)
    if i == 4: return mv((.4, -14.0, 2.8), (0, -15.6, 3.6), (.2, -3.6, 2.2), (.2, -3.6, 2.2), 48, 49)
    if i in (5, 6): return mv((-.4, -19.0, 5.0), (.3, -18.0, 4.8), (0, -2.0, 2.4), (0, -2.0, 2.4), 50, 49)
    if i == 7: return mv((-1.0, -20.0, 10.0), (.8, -19.0, 14.0), (0, 1.0, 1.4), (0, 2.0, .8), 52, 52)
    if i in (8, 9): return mv((.4, -19.0, 5.0), (-.3, -18.0, 4.8), (0, -2.0, 2.4), (0, -2.0, 2.4), 50, 49)
    if i == 10: return mv((-1.0, -22.0, 8.0), (.6, -18.0, 7.0), (0, 1.0, 2.8), (0, 1.5, 3.0), 52, 48)
    return mv((-.5, -16.0, 4.4), (.5, -14.6, 4.0), (0, -3.0, 2.2), (0, -3.0, 2.2), 49, 47)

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
