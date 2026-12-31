"""Tập 14 (bớt bếp, trận Mã Lăng): mốc thời gian, máy quay, diễn viên. Chỉ dùng thư viện chuẩn để Blender cũng nạp được.
Đường hành quân đầy bếp, cuối là hẻm núi ban đêm."""
import math, wave, pathlib

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep14'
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

def night(t): return seg(t)[0] >= 10

def actors(t):
    i, k = seg(t); out = []
    def put(who, x, y, h=2.4, act='idle', expr='flat', turn=0.0, lean_=0.0, talk=False, phase=0.0, flip=False, z=0.0):
        out.append(dict(who=who, pos=(x, y, z), h=h, act=act, expr=expr, turn=turn, lean=lean_, talk=talk, phase=phase, mouth=None, lump=0.0, air=False, flip=flip))
    if i == 0:
        put('quansu', -2.6, -5.6, 2.9, 'sit', 'smug', turn=.4, talk=True)
        put('linh1', 2.8, -5.0, 2.5, 'idle', 'shock', turn=-.5)
    elif i == 1:
        put('quansu', 1.6+1.6*k, -5.4, 2.5, 'sit', 'flat', turn=.4)
        put('linh1', 3.4+.8*k, -3.4, 2.1, 'walk', 'worry', turn=.6, phase=.3)
        put('tuongdich', -4.4+2.0*k, -6.0, 2.9, 'march', 'strain', turn=.6, talk=True)
    elif i == 2:
        put('quansu', -2.8, -6.2, 2.6, 'sit', 'smug', turn=.5, talk=True)
        put('linh2', 3.0, -5.8, 2.3, 'present', 'happy', turn=-.5)
    elif i == 3:
        put('quansu', -2.8, -6.2, 2.6, 'sit', 'smug', turn=.5, talk=True)
        put('linh2', 3.0, -5.8, 2.3, 'idle', 'doubt' if k < .5 else 'shock', turn=-.5)
    elif i == 4:
        put('linh1', -2.3, -5.6, 2.8, 'present', 'worry', turn=.4, talk=True)
        put('linh2', 2.4, -5.4, 2.6, 'idle', 'worry', turn=-.4, phase=.4)
    elif i == 5:
        put('tuongdich', -1.4, -6.0, 3.0, 'idle' if k < .65 else 'laugh', 'doubt' if k < .65 else 'joy', turn=.3)
        put('dich1', 3.0, -4.6, 2.3, 'idle', 'flat', turn=-.5)
    elif i == 6:
        put('tuongdich', -.9, -6.4, 3.3, 'present', 'joy', turn=.2, talk=True)
        put('dich1', 3.0, -4.4, 2.3, 'jump', 'happy', turn=-.5)
    elif i == 7:
        put('tuongdich', -2.6+4.2*ease(k), -6.0, 2.9, 'march', 'happy', turn=.7, talk=k < .5)
        put('dich1', -3.4, -2.4, 2.2, 'idle', 'worry', turn=.3)
        put('dich2', -1.6, -1.6, 2.2, 'idle', 'doubt', turn=.3, phase=.4)
    elif i == 8:
        put('nghi', -3.0, -7.2, 2.3, 'present', 'happy', turn=.5)
        put('kid', 3.0, -7.0, 2.0, 'point', 'happy', turn=-.5)
    elif i == 9:
        put('quansu', -2.8, -7.0, 2.4, 'sit', 'smug', turn=.5, talk=True)
        put('kid', 3.0, -7.0, 2.0, 'idle', 'doubt', turn=-.5)
    else:
        put('tuongdich', -2.6+2.6*ease(k/.5) if i == 10 and seg(t)[1] < 1 else 0.0, -5.0, 2.8, 'march' if k < .5 else 'recoil', 'happy' if k < .55 else 'shock', turn=.3)
        for j, (x, y) in enumerate(((-4.3, -3.0), (4.3, -3.0), (-5.0, 1.0), (5.0, 1.0))):
            if k > .45+j*.05:
                put('linh1' if j % 2 else 'linh2', x, y, 2.2, 'point', 'smug', turn=.5 if x < 0 else -.5, phase=j*.27, flip=x > 0, z=4.0)
    return out

# ---------------------------------------------------------------- máy quay
def glide(k):
    k = clamp(k); return .7*k+.3*ease(k)

def _shot(i, k, t):
    e = glide(k)
    def mv(e0, e1, g0, g1, f0, f1, q=e): return vlerp(e0, e1, q), vlerp(g0, g1, q), lerp(f0, f1, q)
    if i == 0: return mv((-1.4, -22.0, 6.0), (.2, -20.0, 5.2), (-.4, -2.0, 3.0), (0, -2.0, 2.8), 52, 50)
    if i == 1: return mv((-1.0, -24.0, 5.0), (1.0, -24.0, 5.0), (-.4, -2.0, 3.0), (.6, -2.0, 3.0), 52, 52)
    if i == 2: return mv((-.4, -22.0, 6.0), (.4, -27.0, 11.0), (0, -1.0, 2.6), (0, 2.0, 2.4), 50, 53)
    if i == 3: return mv((.4, -27.0, 11.0), (-.4, -25.0, 9.5), (0, 2.0, 2.4), (0, 0, 2.6), 53, 51)
    if i == 4: return mv((.6, -20.0, 4.0), (-.4, -18.0, 3.4), (0, -3.0, 2.8), (0, -3.0, 2.8), 50, 48)
    if i == 5: return mv((-1.4, -21.0, 5.0), (.2, -19.0, 3.8), (-.2, -3.0, 2.8), (-.2, -3.0, 3.0), 50, 48)
    if i == 6: return mv((-.6, -17.0, 2.6), (-.4, -15.6, 2.4), (0, -4.0, 3.2), (-.2, -4.0, 3.2), 50, 47)
    if i == 7: return mv((-1.0, -22.0, 4.4), (1.2, -23.0, 4.8), (-.6, -2.0, 3.0), (.6, -2.0, 3.0), 51, 52)
    if i in (8, 9): return mv((-.4, -25.0, 6.0), (.4, -24.0, 5.6), (0, -2.0, 4.0), (0, -2.0, 4.0), 52, 51)
    return mv((0, -26.0, 8.0), (0, -23.0, 5.0), (0, -1.0, 3.6), (0, -2.0, 3.6), 54, 50)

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
