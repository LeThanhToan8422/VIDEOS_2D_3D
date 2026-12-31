"""Tập 12 (chở nước đá): mốc thời gian, máy quay, diễn viên. Chỉ dùng thư viện chuẩn để Blender cũng nạp được.
Ba khu: bến cảng quê (gốc toạ độ), bến xứ nóng (x = HOT), bến Ấn Độ (x = IND)."""
import math, wave, pathlib

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep12'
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

HOT, IND = 100.0, 200.0

def ice(t):
    """(khu có thuyền, lượng đá còn lại 0..1)"""
    i, k = seg(t)
    if i == 0: return 1.0
    if i == 1: return .9
    if i == 2: return 1.0
    if i == 3: return lerp(1.0, .22, ease(k/.8))
    if i == 9: return lerp(1.0, .58, ease(k/.85))
    return 1.0

def ship_x(t):
    i, k = seg(t)
    if i == 0: return lerp(-3.0, 1.0, ease(k))
    if i == 1: return HOT
    if i == 3: return HOT+lerp(-2.5, 0, ease_out(k/.5))
    if i == 9: return IND+lerp(-9.0, 0, ease_out(k/.75))
    return 0.0

def actors(t):
    i, k = seg(t); out = []
    def put(who, x, y, h=2.4, act='idle', expr='flat', turn=0.0, lean=0.0, talk=False, phase=0.0, flip=False, z=0.0):
        out.append(dict(who=who, pos=(x, y, z), h=h, act=act, expr=expr, turn=turn, lean=lean, talk=talk, phase=phase, mouth=None, lump=0.0, air=False, flip=flip))
    H, I = HOT, IND
    if i == 0:
        put('tudor', -1.3, -5.0, 3.0, 'present', 'smug', turn=.4, talk=True)
        put('nghi', 2.3, -3.6, 2.4, 'idle', 'shock', turn=-.6)
    elif i == 1:
        for j, (w, x, y) in enumerate((('dan1', -2.6, -4.4), ('dan2', .2, -5.4), ('dan3', 2.6, -3.6))):
            put(w, H+x, y, 2.4, 'idle', 'worry' if k < .5 else 'shock', turn=(.5, 0, -.5)[j], phase=j*.3)
    elif i == 2:
        put('nghi', -2.4, -5.6, 2.6, 'laugh', 'joy', turn=.5, talk=True)
        put('sep', 2.4, -5.4, 2.5, 'laugh', 'joy', turn=-.5, phase=.5)
    elif i == 3:
        put('tudor', H-1.6, -5.0, 2.8, 'idle', 'worry' if k < .55 else 'shock', turn=.4)
        put('dan2', H+2.3, -4.0, 2.2, 'idle', 'doubt', turn=-.5)
    elif i == 4:
        put('nghi', -2.3, -4.2, 2.5, 'point', 'doubt', turn=.6, talk=k < .5)
        put('tudor', .9, -5.4, 3.0, 'cross', 'angry' if k > .5 else 'flat', turn=-.3)
        put('sep', 2.9, -2.8, 2.3, 'idle', 'doubt', turn=-.6)
    elif i == 5:
        put('tudor', -2.0, -5.2, 2.8, 'present', 'happy', turn=.5, talk=True)
        put('binh', 2.2, -4.0, 2.4, 'push', 'strain', turn=-.6, flip=True)
    elif i in (6, 7):
        put('tudor', -2.8, -6.6, 2.4, 'present', 'smug', turn=.5, talk=i == 7)
        put('binh', 2.8, -6.4, 2.2, 'idle', 'happy', turn=-.5)
    elif i == 8:
        put('tudor', -2.8, -6.6, 2.4, 'present', 'happy', turn=.5)
        put('dan1', 2.8, -6.4, 2.2, 'idle', 'doubt' if k < .5 else 'shock', turn=-.5)
    elif i == 9:
        for j, (w, x, y) in enumerate((('quansu', -2.6, -4.0), ('dan2', .0, -5.4), ('dan3', 2.6, -4.2))):
            put(w, I+x, y, 2.4, 'jump' if k > .7 and j else 'idle', 'shock' if k < .7 else 'joy', turn=(.5, 0, -.5)[j], phase=j*.3)
    else:
        put('tudor', 0, -5.0, 3.2, 'present', 'smug' if i == 10 else 'happy', turn=.2)
        put('nghi', -2.8, -2.6, 2.2, 'idle', 'shock', turn=.6); put('sep', 2.8, -2.6, 2.2, 'idle', 'worry', turn=-.6)
    return out

# ---------------------------------------------------------------- máy quay
def glide(k):
    k = clamp(k); return .7*k+.3*ease(k)

def _shot(i, k, t):
    e = glide(k)
    def mv(e0, e1, g0, g1, f0, f1, q=e): return vlerp(e0, e1, q), vlerp(g0, g1, q), lerp(f0, f1, q)
    H, I = HOT, IND
    if i == 0: return mv((-.8, -19.0, 5.6), (.6, -17.0, 4.8), (0, -1.0, 2.4), (0, -1.0, 2.4), 52, 49)
    if i == 1: return mv((H+.8, -17.0, 4.4), (H-.4, -15.0, 3.8), (H, -2.0, 2.2), (H, -2.0, 2.2), 50, 47)
    if i == 2: return mv((-.5, -18.0, 4.8), (.3, -17.0, 4.6), (0, -2.0, 2.4), (0, -2.0, 2.4), 50, 49)
    if i == 3: return mv((H-.4, -19.0, 5.4), (H+.4, -17.0, 4.8), (H, -1.0, 2.4), (H, -1.0, 2.4), 51, 48)
    if i == 4: return mv((.6, -16.0, 3.8), (-.2, -13.6, 3.4), (.2, -3.6, 2.2), (.6, -4.4, 2.1), 49, 45)
    if i == 5: return mv((-.6, -17.0, 4.6), (.4, -15.4, 4.0), (0, -2.0, 2.0), (0, -2.0, 2.0), 50, 47)
    if i in (6, 7, 8): return mv((-.3, -19.0, 5.0), (.3, -18.0, 4.8), (0, -2.0, 2.4), (0, -2.0, 2.4), 50, 49)
    if i == 9: return mv((I-.8, -20.0, 6.0), (I+.4, -17.4, 5.0), (I, -1.0, 2.6), (I, -1.0, 2.4), 52, 49)
    return mv((-.4, -16.0, 3.6), (.3, -14.0, 3.2), (0, -3.6, 2.2), (0, -3.8, 2.2), 49, 46)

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
