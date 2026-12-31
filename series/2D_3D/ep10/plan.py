"""Tập 10 (đốt lúa cứu làng): mốc thời gian, máy quay, diễn viên. Chỉ dùng thư viện chuẩn để Blender cũng nạp được.
Hai khu: làng dưới thấp và đồi ruộng (gốc toạ độ), bờ đê ban ngày (x = DIKE)."""
import math, wave, pathlib

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep10'
N = 14                  # đoạn cuối là câu hỏi cho người xem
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

DIKE = 100.0
TOP = 3.2                                    # độ cao mặt đồi
STACKS = ((4.0, 1.2), (6.0, 2.6), (6.6, -.2))

def ground(x): return TOP*clamp((x-.5)/2.5)

def fire(t):
    """0..1: lửa trên các đống lúa"""
    i, k = seg(t)
    if i == 0: return 1.0
    if i < 5: return 0.0
    if i == 5: return .45*ease((k-.55)/.4)
    if i == 6: return lerp(.45, 1.0, ease(k/.6))
    return 0.0 if i == 12 else 1.0

def quake(t):
    i, k = seg(t)
    return (1-ease((k-.8)/.2))*ease((k-.3)/.1) if i == 1 else 0.0

def wave_x(t):
    """mép trước của con sóng"""
    i, k = seg(t)
    if i < 10: return -16.0
    if i == 10: return lerp(-13.0, 1.6, ease_out(k/.8))
    return 1.6 if i == 11 else -16.0

def actors(t):
    i, k = seg(t); out = []
    def put(who, x, y, h=2.2, act='idle', expr='flat', turn=0.0, lean=0.0, talk=False, phase=0.0, flip=False, z=None):
        out.append(dict(who=who, pos=(x, y, ground(x) if z is None else z), h=h, act=act, expr=expr, turn=turn, lean=lean, talk=talk, phase=phase, mouth=None, lump=0.0, air=False, flip=flip))
    VILL = ('dan1', 'dan2', 'dan3', 'linh1')
    if i == 0:
        put('hama', 4.0, -3.0, 2.8, 'present', 'happy' if k > .8 else 'strain', turn=-.3)
        put('dan2', 6.0, -2.2, 2.2, 'idle', 'shock', turn=-.6)
    elif i == 1:
        for j, (x, y) in enumerate(((-4.6, -2.0), (-3.0, -.5), (-1.4, -2.6))):
            put(VILL[j], x+.12*math.sin(t*40+j)*quake(t), y, 2.2, 'fall' if quake(t) > .5 else 'idle', 'shock' if k > .35 else 'happy', phase=j*.3)
    elif i == 2:
        put('hama', 3.8, -2.6, 3.0, 'point', 'worry', turn=-.6, talk=True, flip=True)
    elif i == 3:
        for j, (x, y) in enumerate(((-4.4, -2.2), (-2.6, -1.0), (-1.2, -3.0))):
            put(VILL[j], x, y, 2.3, 'idle', 'worry', turn=(.5, 0, -.5)[j], phase=j*.3)
    elif i == 4:
        put('hama', lerp(8.6, 4.8, ease(k/.9)), -2.0, 2.8, 'walk' if k < .9 else 'idle', 'strain', turn=-.5, flip=False)
    elif i == 5:
        put('hama', 4.8, -2.0, 2.8, 'present', 'strain', turn=-.4)
        put('linh1', lerp(9.0, 6.6, ease(k/.3)), -2.8, 2.5, 'walk' if k < .3 else 'point', 'angry', turn=-.6, talk=k > .3, flip=True)
    elif i == 6:
        put('hama', 4.0, -3.2, 2.4, 'idle', 'flat')
        put('linh1', 6.2, -3.0, 2.3, 'idle', 'worry', turn=-.4)
    elif i == 7:
        for j, (w, y) in enumerate((('dan1', -2.6), ('dan2', -.8), ('dan3', -4.0), ('nai1', -1.8), ('nai2', -3.2))):
            x = lerp(-4.6+j*.55, 2.6+j*.7, clamp(k*1.05-j*.03))
            put(w, x, y, 2.2, 'walk', 'shock', turn=.6, phase=j*.21)
    elif i == 8:
        put('hama', 5.4, -2.6, 2.8, 'present', 'happy', turn=-.5, talk=True)
        for j, w in enumerate(('dan1', 'dan2', 'dan3')):
            x = lerp(.8+j*.7, 2.6+j*.7, ease(k/.7))
            put(w, x, -3.4+j*.9, 2.2, 'walk' if k < .7 else 'idle', 'shock', turn=.6, phase=j*.3)
    elif i in (9, 10, 11):
        if i == 11:
            b = ease((k-.55)/.25)
            put('hama', 5.6, -3.2, 2.7, 'idle', 'happy' if k > .7 else 'flat', turn=-.5)
            put('linh1', 3.7, -3.4, 2.6, 'idle', 'worry' if k < .55 else 'flat', turn=.6, lean=.22*b)
        else:
            put('hama', 4.3, -3.2, 2.5, 'idle', 'worry' if i == 10 else 'flat', turn=-.5)
            for j, (w, x) in enumerate((('dan1', 3.2), ('dan2', 5.6), ('dan3', 6.7), ('linh1', 5.0))):
                put(w, x, -1.4+(j % 2)*1.1, 2.0, 'point' if i == 10 and j % 2 == 0 else 'idle', 'shock' if i == 10 else 'flat', turn=-.6, phase=j*.3, flip=i == 10)
    else:
        put('hama', DIKE, -3.4, 2.8, 'present', 'happy', turn=.2, z=1.0)
        put('dan1', DIKE-2.6, -4.6, 2.1, 'jump', 'joy', turn=.5, z=0); put('dan2', DIKE+2.6, -4.4, 2.1, 'jump', 'joy', turn=-.5, phase=.5, z=0)
        put('linh1', DIKE+1.7, -3.0, 2.2, 'idle', 'happy', turn=-.4, z=1.0)
    return out

# ---------------------------------------------------------------- máy quay
def glide(k):
    k = clamp(k); return .7*k+.3*ease(k)

def _shot(i, k, t):
    e = glide(k)
    def mv(e0, e1, g0, g1, f0, f1, q=e): return vlerp(e0, e1, q), vlerp(g0, g1, q), lerp(f0, f1, q)
    if i == 0: return mv((3.4, -18.0, 7.0), (4.6, -16.0, 6.4), (4.8, 0, 4.2), (4.6, 0, 4.2), 50, 47)
    if i == 1: return mv((-3.4, -18.0, 4.6), (-2.6, -16.0, 4.2), (-3.0, -1.0, 1.8), (-3.0, -1.0, 1.8), 50, 48)
    if i == 2: return mv((6.0, -17.0, 7.4), (4.6, -16.0, 7.0), (2.6, 0, 3.8), (1.2, 0, 3.4), 50, 50)
    if i == 3: return mv((-2.4, -16.0, 3.6), (-3.2, -14.0, 3.2), (-2.8, -2.0, 1.6), (-2.8, -2.0, 1.6), 48, 45)
    if i == 4: return mv((6.4, -18.0, 7.0), (5.0, -16.0, 6.4), (6.0, 0, 4.4), (4.8, 0, 4.2), 50, 48)
    if i == 5: return mv((5.8, -17.0, 6.4), (5.4, -15.4, 6.0), (5.6, -1.0, 4.4), (5.6, -1.0, 4.4), 50, 46)
    if i == 6: return mv((3.0, -20.0, 5.0), (2.0, -28.0, 8.0), (4.8, 0, 5.0), (3.0, 0, 3.8), 50, 52, ease(k))
    if i == 7: return mv((-1.4, -21.0, 7.0), (1.6, -20.0, 7.6), (-.8, -1.0, 2.0), (2.0, -1.0, 3.0), 52, 50)
    if i == 8: return mv((3.2, -18.0, 7.0), (4.2, -16.4, 6.8), (3.8, -1.0, 4.0), (4.0, -1.0, 4.0), 50, 47)
    if i == 9: return mv((3.0, -18.0, 7.0), (.8, -28.0, 10.0), (4.6, 0, 4.2), (2.0, 0, 3.6), 50, 53, ease(k))
    if i == 10: return mv((-.6, -27.0, 10.0), (.4, -24.0, 9.0), (-.8, 0, 2.8), (.8, 0, 3.0), 53, 51)
    if i == 11: return mv((4.2, -16.0, 6.0), (4.8, -13.4, 5.2), (4.6, -3.0, 4.2), (4.6, -3.2, 4.1), 46, 43)
    return mv((DIKE-.8, -18.0, 5.0), (DIKE+.4, -16.0, 4.6), (DIKE, -3.0, 2.4), (DIKE, -3.0, 2.4), 50, 48)

def camera(t):
    i, k = seg(t)
    eye, tgt, fov = _shot(i, k, t)
    s = quake(t)*.22
    if s: eye, tgt = add(eye, (s*math.sin(t*53), 0, s*math.sin(t*67))), add(tgt, (s*math.sin(t*53), 0, s*math.sin(t*67)))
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
