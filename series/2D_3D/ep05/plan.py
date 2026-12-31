"""Tập 5 (người rơm lấy tên): mốc thời gian, máy quay, diễn viên, đêm/ngày. Chỉ dùng thư viện chuẩn để Blender cũng nạp được.
Hai khu: tường thành (gốc toạ độ, mặt trước y = 0, mặt thành z = TOP) và trại địch (x = CAMP)."""
import math, wave, pathlib

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep05'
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

# ---------------------------------------------------------------- địa hình và trạng thái
TOP, CAMP = 7.0, 100.0
DAY = (5, 6)                                        # các đoạn ban ngày
CAMP_SHOTS = (6, 8, 11)

def camp_view(t):
    i, k = seg(t)
    return i in CAMP_SHOTS or (i == 4 and k < .46)

def day(t): return seg(t)[0] in DAY

def dummies(t):
    """(độ thòng xuống 0..1, tỉ lệ tên cắm 0..1) hoặc None nếu không treo"""
    i, k = seg(t)
    if i == 0: return ease_out(k/.75), 0.0
    if i == 4: return 1.0, clamp((k-.55)/.4)
    if i == 5: return 1.0-.55*ease((k-.05)/.7), 1.0
    if i == 7: return ease_out(k/.8), 0.0
    return None

CLIMBERS = (-2.9, -.9, 1.1, 3.1)

def climbers(t):
    """[(x, z chân)] của lính thật đang tụt dây"""
    i, k = seg(t)
    if i != 9: return []
    return [(x, lerp(TOP-1.6, 1.2+.35*(j % 2), ease(k*1.15-j*.05))) for j, x in enumerate(CLIMBERS)]

# ---------------------------------------------------------------- diễn viên
def actors(t):
    i, k = seg(t); out = []
    def put(who, x, y, z, h, act='idle', expr='flat', turn=0.0, lean=0.0, talk=False, phase=0.0, flip=False, mouth=None, air=False):
        out.append(dict(who=who, pos=(x, y, z), h=h, act=act, expr=expr, turn=turn, lean=lean, talk=talk, phase=phase, mouth=mouth, lump=0.0, air=air, flip=flip))
    T, C = TOP, CAMP
    if i == 0:
        put('thutuong', -.2, 1.2, T, 2.5, 'point', 'smug', turn=.3)
        put('linh1', -3.4, 1.4, T, 2.2, 'push', 'strain', turn=.4); put('linh2', 3.2, 1.4, T, 2.2, 'push', 'strain', turn=-.4, flip=True, phase=.4)
    elif i == 1:
        put('thutuong', -.5, 1.0, T, 2.5, 'idle', 'worry', turn=.5, talk=True)
        put('linh1', 2.2, 2.0, T, 2.2, 'idle', 'worry', turn=-.6, phase=.4)
    elif i == 2:
        put('thutuong', -2.2, 1.6, T, 2.5, 'point', 'happy', turn=.7, talk=True)
        put('linh1', .5, 1.0, T, 2.2, 'push', 'strain', turn=.6); put('linh2', 3.0, 1.2, T, 2.2, 'push', 'flat', turn=-.7, flip=True, phase=.5)
    elif i == 3:
        put('linh1', -1.3, .9, T, 2.4, 'cross', 'doubt', turn=.5, talk=True)
        put('linh2', 1.4, 1.1, T, 2.4, 'idle', 'doubt', turn=-.6, phase=.4)
    elif i == 4 and k < .46:
        put('tuongdich', C-.2, -1.6, 0, 2.7, 'point', 'angry', turn=.3, talk=True)
        for j, (x, y) in enumerate(((-3.0, .8), (2.6, .6), (-1.6, 3.0), (1.6, 3.2))):
            put('dich1' if j % 2 else 'dich2', C+x, y, 0, 2.2, 'point', 'strain', turn=.6, phase=j*.25)
    elif i == 5:
        put('thutuong', .4, 1.0, T, 2.5, 'laugh', 'joy', turn=.2, talk=True)
        put('linh1', -2.6, 1.3, T, 2.2, 'jump', 'joy'); put('linh2', 3.3, 1.3, T, 2.2, 'jump', 'happy', phase=.5)
    elif i == 6:
        put('tuongdich', C, -1.4, 0, 2.8, 'jump' if k > .5 else 'present', 'angry', turn=.2, talk=True)
        put('dich1', C-2.6, .8, 0, 2.2, 'idle', 'worry', turn=.6); put('dich2', C+2.5, .6, 0, 2.2, 'idle', 'worry', turn=-.6, phase=.4)
    elif i == 8:
        sleepy = k > .7
        put('tuongdich', C-.4, -1.4, 0, 2.8, 'sit' if sleepy else 'laugh', 'happy' if sleepy else 'joy', turn=.3, talk=not sleepy)
        put('dich1', C-2.7, .6, 0, 2.2, 'sit' if sleepy else 'laugh', 'happy' if sleepy else 'joy', turn=.5, phase=.3)
        put('dich2', C+2.4, .9, 0, 2.2, 'sit' if sleepy else 'cross', 'happy' if sleepy else 'smug', turn=-.5)
    elif i == 9:
        for j, (x, z) in enumerate(climbers(t)):
            put('linh1' if j % 2 else 'linh2', x, -.55, z, 2.1, 'climb', ('smug', 'happy', 'flat', 'smug')[j], phase=j*.3, air=True)
    elif i == 10:
        put('thutuong', -.4, .9, T, 2.6, 'cross' if k < .5 else 'point', 'smug', turn=.2 if k < .5 else -.5, talk=True)
        put('linh1', 2.5, 1.7, T, 2.2, 'idle', 'happy', turn=-.6)
    elif i == 11:
        put('tuongdich', C-.3, -1.6, 0, 2.8, 'recoil', 'shock', turn=.2)
        for j, (x, y) in enumerate(((-3.0, .6), (2.7, .2), (.8, 2.8))):
            u = (k*.9+j*.3) % 1.0
            put('dich1' if j % 2 else 'dich2', C+x+(u-.5)*2.0*(1 if j % 2 else -1), y, 0, 2.2, 'walk', 'shock', turn=.7, phase=j*.3, flip=j % 2 == 0)
        put('linh1', C+lerp(-7, -4.2, ease(k/.6)), -1.0, 0, 2.3, 'jump', 'joy', turn=.7)
    return out

# ---------------------------------------------------------------- máy quay
def glide(k):
    k = clamp(k); return .7*k+.3*ease(k)

def _shot(i, k, t):
    e = glide(k)
    def mv(e0, e1, g0, g1, f0, f1, q=e): return vlerp(e0, e1, q), vlerp(g0, g1, q), lerp(f0, f1, q)
    C, T = CAMP, TOP
    if i == 0: return mv((-4.0, -17.0, 9.0), (1.0, -23.0, 8.0), (-.4, 0, 6.3), (0, 0, 5.0), 48, 50)
    if i == 1: return mv((-2.0, -10.5, T+2.6), (-1.0, -9.4, T+2.4), (.2, 1.2, T+1.5), (.3, 1.2, T+1.4), 46, 44)
    if i == 2: return mv((-1.4, -12.0, T+3.2), (.8, -11.0, T+2.8), (.0, 1.2, T+1.2), (.4, 1.2, T+1.2), 47, 45)
    if i == 3: return mv((.8, -8.8, T+2.0), (.2, -7.8, T+1.8), (0, 1.0, T+1.4), (0, 1.0, T+1.4), 45, 43)
    if i == 4:
        if k < .46: return mv((C+1.2, -13.0, 3.6), (C+.4, -11.4, 3.0), (C, 0, 1.9), (C, 0, 1.9), 48, 46, glide(k/.46))
        return mv((4.2, -20.0, 5.0), (2.0, -18.0, 4.8), (0, 0, 4.3), (0, 0, 4.3), 48, 47, glide((k-.46)/.54))
    if i == 5:
        if k < .5: return mv((1.6, -16.0, 5.4), (1.0, -14.5, 5.8), (.4, 0, 4.8), (.4, 0, 5.6), 47, 46, glide(k/.5))
        return mv((-1.0, -13.0, T+2.4), (-.4, -11.6, T+2.2), (.3, 1.0, T+.8), (.4, 1.0, T+1.0), 46, 45, glide((k-.5)/.5))
    if i == 6: return mv((C+.9, -10.6, 2.4), (C+.2, -9.0, 2.2), (C, -.6, 2.0), (C, -.8, 2.1), 46, 43)
    if i == 7: return mv((-6.0, -19.0, 2.6), (-2.6, -18.0, 3.4), (-.4, 0, 4.6), (0, 0, 4.8), 49, 47)
    if i == 8: return mv((C-1.4, -12.0, 3.4), (C-.4, -10.0, 2.4), (C-.2, -.4, 1.8), (C-.4, -.8, 1.6), 47, 44)
    if i == 9:
        z = lerp(T-1.2, 3.4, ease(k*1.1))
        return mv((2.4, -14.0, 7.0), (.6, -13.0, 4.2), (.1, -.5, z), (.1, -.5, z), 47, 46)
    if i == 10: return mv((-1.6, -10.0, T+2.0), (-.6, -8.6, T+1.9), (0, .9, T+1.6), (-.1, .9, T+1.6), 45, 43)
    return mv((C+1.8, -16.0, 5.0), (C-.4, -13.0, 3.6), (C-.4, .4, 2.6), (C-.4, -.4, 2.4), 49, 47)

def camera(t):
    i, k = seg(t)
    eye, tgt, fov = _shot(i, k, t)
    eye = vlerp(eye, tgt, .12*(glide(k)-.5))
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
