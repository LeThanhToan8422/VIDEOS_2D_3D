"""Tập 13 (tháp nghiêng Pisa): mốc thời gian, máy quay, diễn viên. Chỉ dùng thư viện chuẩn để Blender cũng nạp được.
Một bãi cỏ có tháp nghiêng."""
import math, wave, pathlib

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep13'
N = 12                  # đoạn cuối là câu hỏi cho người xem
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

def lean(t):
    """góc nghiêng của tháp (độ, phóng đại cho dễ thấy); nghiêng về bên phải"""
    i, k = seg(t)
    if i == 0: return 12.0+.5*math.sin(t*9)*(1 if k > .5 else 0)
    if i == 1: return lerp(5.0, 12.0, ease(k/.7))
    if i == 7: return lerp(12.0, 8.5, ease((k-.15)/.8))
    if i >= 8: return 8.5
    return 12.0

def actors(t):
    i, k = seg(t); out = []
    def put(who, x, y, h=2.4, act='idle', expr='flat', turn=0.0, lean_=0.0, talk=False, phase=0.0, flip=False, z=0.0):
        out.append(dict(who=who, pos=(x, y, z), h=h, act=act, expr=expr, turn=turn, lean=lean_, talk=talk, phase=phase, mouth=None, lump=0.0, air=False, flip=flip))
    if i == 0:
        put('binh', -2.9, -5.4, 2.8, 'point', 'smug', turn=.4, talk=True)
        put('nghi', 2.9, -5.0, 2.5, 'idle', 'shock', turn=-.5)
    elif i == 1:
        put('dan2', -2.8, -5.4, 2.4, 'idle', 'happy' if k < .5 else 'shock', turn=.4)
        put('kid', 2.6, -5.8, 2.1, 'idle', 'happy' if k < .5 else 'worry', turn=-.4, phase=.4)
    elif i == 2:
        put('nghi', -2.8, -5.6, 2.5, 'point', 'worry', turn=.5, talk=True)
        put('sep', 2.8, -5.4, 2.4, 'idle', 'doubt', turn=-.5)
    elif i == 3:
        put('binh', -1.2, -6.0, 3.1, 'present', 'happy', turn=.3, talk=True)
        put('nghi', 2.9, -4.4, 2.3, 'idle', 'doubt', turn=-.5)
    elif i == 4:
        put('nghi', -2.3, -5.6, 2.7, 'recoil', 'shock', turn=.4)
        put('sep', 2.3, -5.4, 2.6, 'idle', 'shock', turn=-.4, phase=.4)
        put('dan1', 0, -3.8, 2.3, 'jump', 'shock', phase=.7)
    elif i == 5:
        put('binh', -1.9, -6.0, 2.8, 'cross', 'smug', turn=.3, talk=True)
        put('nghi', 2.6, -5.4, 2.4, 'idle', 'doubt', turn=-.5)
    elif i in (6, 7):
        put('binh', -3.0, -7.2, 2.3, 'point', 'happy', turn=.5, talk=i == 6)
        put('nghi', 3.0, -7.0, 2.2, 'idle', 'worry' if i == 6 else 'shock', turn=-.5)
    elif i == 8:
        put('binh', -3.0, -7.2, 2.3, 'present', 'happy', turn=.5)
        put('nghi', 3.0, -7.0, 2.2, 'idle', 'happy', turn=-.5)
    elif i == 9:
        for j, (w, x, y) in enumerate((('dan2', -3.0, -5.0), ('kid', -.8, -6.2), ('dan3', 1.4, -5.2), ('dan1', 3.2, -4.0))):
            put(w, x, y, 2.3, 'jump' if j % 2 == 0 else 'present', 'joy', turn=(.5, .2, -.3, -.6)[j], phase=j*.27)
    else:
        put('binh', -2.3, -5.6, 2.8, 'cross', 'smug', turn=.4)
        put('dan3', 2.2, -5.8, 2.5, 'present' if i == 10 and k < .5 else 'laugh', 'joy', turn=-.4)
    return out

# ---------------------------------------------------------------- máy quay
def glide(k):
    k = clamp(k); return .7*k+.3*ease(k)

def _shot(i, k, t):
    e = glide(k)
    def mv(e0, e1, g0, g1, f0, f1, q=e): return vlerp(e0, e1, q), vlerp(g0, g1, q), lerp(f0, f1, q)
    if i == 0: return mv((-1.0, -27.0, 5.0), (.6, -24.0, 4.2), (.4, 0, 4.8), (.4, 0, 4.6), 52, 50)
    if i == 1: return mv((.4, -23.0, 3.0), (-.4, -27.0, 6.0), (.2, 0, 3.0), (.4, 0, 5.2), 50, 52)
    if i == 2: return mv((-2.6, -25.0, 6.0), (-1.6, -23.0, 5.4), (-.8, 0, 4.4), (-.6, 0, 4.2), 52, 50)
    if i == 3: return mv((-.4, -20.0, 3.6), (.2, -17.6, 3.4), (0, -3.0, 3.0), (-.4, -4.0, 2.8), 50, 47)
    if i == 4: return mv((.6, -19.0, 3.2), (-.4, -21.0, 4.0), (0, -3.0, 3.0), (0, -3.0, 3.2), 50, 51)
    if i == 5: return mv((-1.0, -24.0, 5.0), (.8, -23.0, 4.8), (.4, 0, 4.2), (.6, 0, 4.0), 51, 49)
    if i in (6, 7, 8): return mv((-.4, -26.0, 6.0), (.4, -25.0, 5.8), (0, 0, 4.2), (0, 0, 4.2), 52, 51)
    if i == 9: return mv((-.6, -24.0, 3.6), (.6, -27.0, 6.4), (.2, -2.0, 3.6), (.4, -1.0, 5.0), 52, 52)
    return mv((.6, -23.0, 4.0), (-.4, -20.0, 3.4), (.3, -2.0, 4.0), (0, -3.0, 3.4), 50, 48)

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
