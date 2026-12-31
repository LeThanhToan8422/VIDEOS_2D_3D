"""Tập 7 (ba cánh cửa): mốc thời gian, máy quay, diễn viên, độ mở cửa, con dê. Chỉ dùng thư viện chuẩn để Blender cũng nạp được.
Hai khu: sân khấu ba cửa (gốc toạ độ), bức tường trăm cửa (x = WALL)."""
import math, wave, pathlib

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep07'
N = 13                  # đoạn cuối là câu hỏi cho người xem
OUTRO = True
HOLD = .9               # lặng một nhịp cho nhân vật phản ứng trước câu hỏi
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

# ---------------------------------------------------------------- cửa
DOORS = (-3.2, 0.0, 3.2)          # người chơi chọn cửa 0, xe ở cửa 1, cửa 2 bị mở trước
WALL = 100.0
MINE, OTHER = 72, 27              # hai cửa còn đóng trên tường trăm cửa (hàng*10+cột, hàng 0 ở dưới)

def cell(n):
    """tâm cửa thứ n trên tường"""
    r, c = divmod(n, 10)
    return (WALL+(c-4.5)*.98, 0.0, .9+r*1.42)

def door(j, t):
    """0 đóng .. 1 mở hết"""
    i, k = seg(t)
    def up(a, d=.14): return ease_out((k-a)/d)
    if i == 1: return up(.22+j*.1)*(1-ease((k-.86)/.12))
    if j == 2:
        if i == 2: return up(.68)
        return 1.0 if i in (3, 4, 5, 9, 10, 11) else 0.0
    if j == 0:
        if i == 10: return up(.55)
        return 1.0 if i == 11 else 0.0
    return 0.0

def wall_open(n, t):
    i, k = seg(t)
    if n in (MINE, OTHER) or i < 7: return 0.0
    if i > 7: return 1.0
    return ease_out((k-.42-.34*((n*37) % 100)/100)/.1)

def goat(j, t):
    """vị trí con dê sau cửa j (0 hoặc 2)"""
    i, k = seg(t)
    x = DOORS[j]
    if j == 0 and i == 11:
        u = ease((k-.05)/.6)
        return (x+1.2*u, .9-4.2*u, .55*abs(math.sin(k*19))*(1-.4*u)), -.5*u
    return (x, .9, 0.0), 0.0

# ---------------------------------------------------------------- diễn viên
def actors(t):
    i, k = seg(t); out = []
    def put(who, x, y, h=2.3, act='idle', expr='flat', turn=0.0, lean=0.0, talk=False, phase=0.0, flip=False):
        out.append(dict(who=who, pos=(x, y, 0.0), h=h, act=act, expr=expr, turn=turn, lean=lean, talk=talk, phase=phase, mouth=None, lump=0.0, air=False, flip=flip))
    def crowd(act, expr, y=-5.0):
        for j, (w, x, dy) in enumerate((('nghi', -3.1, 0), ('dan1', -1.9, 1.4), ('sep', 1.9, 1.3), ('dan2', 3.1, -.1))):
            put(w, x, y+dy, 2.3, act, expr, turn=.6 if x < 0 else -.6, phase=j*.29, flip=x > 0)
    if i == 0:
        put('co', 0, -7.6, 2.7, 'idle' if k < .6 else 'present', 'worry' if k < .6 else 'smug')
        crowd('point', 'angry', -6.2)
    elif i == 1:
        put('mc', 1.6, -6.6, 2.5, 'present', 'happy', turn=-.5, talk=True)
        put('ong', -2.0, -7.0, 2.4, 'idle', 'shock' if .35 < k < .8 else 'happy', turn=.5)
    elif i == 2:
        put('ong', -2.3, -6.6, 2.5, 'point', 'happy', turn=-.2 if k < .5 else .5, talk=k < .4)
        put('mc', 2.1, -6.6, 2.5, 'present' if k < .65 else 'point', 'smug', turn=-.5, talk=k >= .4)
    elif i == 3:
        put('ong', -2.0, -6.8, 2.4, 'idle', 'doubt', turn=.5)
        put('mc', 1.7, -6.8, 2.6, 'present', 'smug', turn=-.4, talk=True)
    elif i == 4:
        put('ong', -.1, -7.8, 2.5, 'cross', 'smug', talk=True)
        crowd('cross', 'happy', -6.4)
    elif i == 5:
        put('ong', -1.6, -7.4, 2.6, 'cross' if k < .45 else 'laugh', 'smug' if k < .45 else 'joy', turn=.5)
        put('co', 1.8, -7.0, 2.5, 'idle', 'doubt', turn=-.5)
    elif i in (6, 7, 8):
        put('co', WALL-2.6, -6.5, 2.4, 'present', 'smug' if i == 8 else 'happy', turn=.5, talk=i == 6)
        put('ong', WALL+2.6, -6.5, 2.4, 'idle', 'doubt' if i < 8 else 'worry', turn=-.5, talk=i == 7)
    elif i == 9:
        put('co', 1.9, -7.0, 2.6, 'present', 'happy', turn=-.4, talk=True)
        put('ong', -2.1, -7.0, 2.4, 'idle', 'doubt', turn=.5)
    elif i == 10:
        put('ong', -1.7, -5.6, 2.5, 'cross' if k < .55 else 'recoil', 'smug' if k < .55 else 'shock', turn=.2)
        put('co', 2.0, -6.8, 2.4, 'idle' if k < .6 else 'laugh', 'flat' if k < .6 else 'joy', turn=-.5)
    else:
        put('ong', -2.6, -5.4, 2.4, 'idle', 'worry', turn=.6)
        put('co', 2.5, -5.8, 2.4, 'laugh', 'joy', turn=-.5)
    return out

# ---------------------------------------------------------------- máy quay
def glide(k):
    k = clamp(k); return .7*k+.3*ease(k)

def _shot(i, k, t):
    e = glide(k)
    def mv(e0, e1, g0, g1, f0, f1, q=e): return vlerp(e0, e1, q), vlerp(g0, g1, q), lerp(f0, f1, q)
    wide = ((0, -19.0, 6.2), (0, 0, 1.4))
    if i == 0: return mv((-1.0, -18.0, 4.6), (.4, -16.6, 4.4), (0, -4.0, 1.9), (0, -4.0, 1.9), 48, 46)
    if i == 1: return mv((-.8, -19.5, 6.4), (.6, -18.0, 6.0), (0, 0, 1.4), (0, 0, 1.4), 52, 50)
    if i == 2: return mv((-.5, -19.0, 6.2), (.5, -17.6, 5.8), (0, 0, 1.4), (.3, 0, 1.4), 51, 49)
    if i == 3: return mv((-1.0, -17.8, 5.6), (-.4, -16.4, 5.4), (-.4, 0, 1.4), (-.6, 0, 1.4), 50, 48)
    if i == 4: return mv((1.0, -18.5, 3.8), (-.2, -17.0, 3.8), (0, -4.0, 2.2), (0, -4.0, 2.2), 46, 44)
    if i == 5: return mv((-.2, -16.4, 3.4), (-.8, -14.6, 3.2), (0, -5.0, 2.0), (-.3, -6.0, 1.9), 44, 41)
    if i == 6: return mv((WALL-.8, -18.0, 2.6), (WALL, -27.0, 8.6), (WALL-.5, 0, 3.0), (WALL, 0, 6.2), 50, 52, ease(k/.85))
    if i == 7: return mv((WALL, -26.0, 8.6), (WALL, -24.0, 8.4), (WALL, 0, 6.2), (WALL, 0, 6.4), 52, 50)
    if i == 8: return mv((WALL, -25.0, 8.4), (WALL-.3, -23.0, 8.2), (WALL, 0, 6.2), (WALL-.3, 0, 6.5), 51, 49)
    if i == 9: return mv((wide[0][0]+.6, -18.4, 6.0), (-.4, -17.0, 5.6), wide[1], (-.3, 0, 1.4), 51, 49)
    if i == 10: return mv((-2.0, -16.4, 5.0), (-2.8, -13.0, 4.4), (-2.0, 0, 1.3), (-2.8, 0, 1.3), 48, 44)
    return mv((-1.6, -14.0, 4.0), (-1.0, -12.4, 3.0), (-1.8, -1.0, 1.4), (-1.6, -3.0, 1.2), 48, 46)

def camera(t):
    i, k = seg(t)
    eye, tgt, fov = _shot(i, k, t)
    eye = vlerp(eye, tgt, .10*(glide(k)-.5))
    j, q = part(t)
    if j == N-1: eye = vlerp(eye, tgt, -.14*ease(q))          # lùi chậm ở phần kết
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
