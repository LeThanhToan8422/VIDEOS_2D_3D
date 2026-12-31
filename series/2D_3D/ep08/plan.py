"""Tập 8 (ong ôm ong bắp cày): mốc thời gian, máy quay, vị trí ong. Chỉ dùng thư viện chuẩn để Blender cũng nạp được.
Hai khu: tổ ong trong hốc cây (gốc toạ độ), bãi tuyết (x = SNOW)."""
import math, wave, pathlib

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep08'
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

SNOW = 100.0
NEST = (0.0, -1.0, 3.6)                      # nơi quả cầu ong hình thành

def hornet(t):
    """vị trí ong bắp cày"""
    i, k = seg(t)
    bob = .12*math.sin(t*6)
    if i == 0: return add(vlerp((6.5, -5.0, 6.0), (1.0, -2.0, 4.0), ease_out(k/.7)), (0, 0, bob))
    if i == 1: return (.6, -2.0, 3.8+bob)
    if i == 2: return (.2, -1.6, 3.7+bob)
    if i == 3: return (0, -1.8, 3.8+bob)
    if i == 10:
        u = clamp((k-.25)/.45)
        return (1.6*u, -1.0-1.5*u, max(.55, NEST[2]-3.4*u*u))
    j = .07 if i in (5, 6, 7) else .03
    return add(NEST, (j*math.sin(t*47), 0, j*math.sin(t*59)))

def ball(t):
    """0..1: đàn ong bọc lại; >1 không dùng; ở đoạn 10 thì tản ra"""
    i, k = seg(t)
    if i < 4: return 0.0
    if i == 4: return ease(k/.8)
    if i == 10: return 1-ease((k-.1)/.4)
    return 1.0

def temp(t):
    """nhiệt độ trong quả cầu (độ C)"""
    i, k = seg(t)
    if i < 5: return 30.0
    if i == 5: return lerp(30, 36, k)
    if i == 6: return lerp(36, 39, k)
    if i == 7: return lerp(39, 46, ease(k/.8))
    return 46.0

def actors(t):
    i, k = seg(t)
    if i != 6: return []
    j = .06*math.sin(t*55)
    return [dict(who='kid', pos=(SNOW+j, -2.0, 0.0), h=3.2, act='cross', expr='strain', turn=0.0, lean=0.0, talk=False, phase=0.0, mouth=None, lump=0.0, air=False, flip=False)]

def glide(k):
    k = clamp(k); return .7*k+.3*ease(k)

def _shot(i, k, t):
    e = glide(k)
    def mv(e0, e1, g0, g1, f0, f1, q=e): return vlerp(e0, e1, q), vlerp(g0, g1, q), lerp(f0, f1, q)
    c = (0, -1.0, 3.6)
    if i == 0: return mv((.8, -17.0, 4.6), (.2, -13.0, 4.2), (.6, -1.0, 3.6), (.3, -1.0, 3.6), 50, 48)
    if i == 1: return mv((-.4, -12.0, 4.0), (.3, -10.6, 3.9), (.2, -2.0, 3.6), (.4, -2.0, 3.7), 46, 43)
    if i == 2: return mv((.8, -11.4, 4.6), (-.2, -10.2, 4.2), (0, -1.6, 3.6), (0, -1.6, 3.6), 46, 43)
    if i == 3: return mv((-.3, -9.8, 3.6), (.2, -8.6, 3.6), (0, -1.8, 3.6), (0, -1.8, 3.7), 44, 40)
    if i == 4: return mv((-1.2, -14.0, 5.0), (.4, -12.0, 4.4), c, c, 50, 46)
    if i == 5: return mv((.6, -11.0, 4.2), (-.4, -10.0, 4.0), (0, -1.0, 3.9), (0, -1.0, 3.9), 46, 44)
    if i == 6: return mv((SNOW-.6, -13.0, 3.4), (SNOW+.3, -11.0, 3.0), (SNOW, -2.0, 2.4), (SNOW, -2.0, 2.3), 46, 42)
    if i == 7: return mv((-.5, -12.6, 4.0), (.3, -11.4, 3.9), c, c, 48, 45)
    if i == 8: return mv((.8, -12.0, 4.6), (-.5, -10.8, 4.2), c, c, 48, 44)
    if i == 9: return mv((-.4, -14.0, 4.6), (.4, -13.2, 4.4), (0, -1.0, 4.0), (0, -1.0, 4.0), 50, 48)
    return mv((-.3, -12.0, 4.0), (1.0, -13.0, 3.4), (0, -1.0, 3.2), (1.2, -2.0, 1.9), 48, 48)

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
