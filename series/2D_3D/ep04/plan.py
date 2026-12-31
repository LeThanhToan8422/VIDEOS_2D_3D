"""Tập 4 (Điền Kỵ đua ngựa): mốc thời gian, máy quay, diễn viên, ngựa chạy. Chỉ dùng thư viện chuẩn để Blender cũng nạp được.
Ba khu: đường đua (gốc toạ độ, chạy theo +x), khán đài vua (x = PV), sân xếp ngựa (x = LU)."""
import math, wave, pathlib

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep04'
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

# ---------------------------------------------------------------- ngựa: D* của Điền Kỵ, V* của vua; 1 = hay nhất, 3 = bét
PV, LU = -100.0, 100.0
FINISH = 12.0
SCALE = {'V1': 1.22, 'V2': 1.06, 'V3': .9, 'D1': 1.12, 'D2': .96, 'D3': .76}
RACES = {4: ('D3', 'V1'), 5: ('D3', 'V1'), 6: ('D1', 'V2'), 7: ('D2', 'V3')}

def _race_x(i, k):
    """(x ngựa Điền Kỵ, x ngựa vua) trong đoạn đua"""
    if i == 4: return lerp(-9.0, -3.2, ease(max(0, k-.12)/.88)), lerp(-9.0, -.6, ease(max(0, k-.12)/.88))
    if i == 5: u = clamp(k/.55); return lerp(-1.0, 6.5, u), lerp(4.0, FINISH+1.6, u)
    u = ease_out(k/.7)*.35+clamp(k/.7)*.65
    return lerp(-7.0, FINISH+1.4, u), lerp(-6.0, FINISH-1.6, u)

def horses(t):
    """{tên: (x, y, hướng rad, đang chạy)} – ngựa không nêu tên thì ẩn"""
    i, k = seg(t)
    if i == 0:
        x = lerp(-3.4, -1.2, ease(k/.55))
        return {'D3': (x, -1.0, 0.0, k < .55), 'V1': (.9, 2.6, 0.0, False)}
    if i in (1, 3): return {}
    if i in (2, 8, 9):
        out = {}
        order = ('D1', 'D2', 'D3') if i == 2 else ('D3', 'D1', 'D2')
        u = ease((k-.15)/.5) if i == 8 else 1.0
        for j, (d, v) in enumerate(zip(order, ('V1', 'V2', 'V3'))):
            x0 = LU+('D1', 'D2', 'D3').index(d)*0.0
            y = lerp((('D1', 'D2', 'D3').index(d)-1)*6.0, (j-1)*6.0, u) if i == 8 else (j-1)*6.0
            out[d] = (LU-2.3, y, 0.0, i == 8 and .15 < k < .65)
            out[v] = (LU+2.3, (j-1)*6.0, math.pi, False)
        return out
    if i in RACES:
        d, v = RACES[i]; xd, xv = _race_x(i, k)
        return {d: (xd, -1.2, 0.0, i == 4 and k > .12 or i > 4 and k < .8), v: (xv, 2.4, 0.0, i == 4 and k > .12 or i > 4 and k < .8)}
    if i == 10: return {'D3': (-3.0, -1.0, 0.0, False), 'D1': (0.0, 1.0, 0.0, False), 'D2': (3.0, 3.0, 0.0, False)}
    return {'D2': (5.5, 3.5, math.pi, False)}

def saddle(name, x, y, t, running):
    """điểm ngồi trên lưng ngựa"""
    s = SCALE[name]; bob = .16*abs(math.sin(t*11+len(name)+ord(name[1]))) if running else 0.0
    return (x-.15*s, y-.35*s, 2.68*s+bob)

# ---------------------------------------------------------------- diễn viên
def actors(t):
    i, k = seg(t); out = []
    def put(who, x, y, z, h, act='idle', expr='flat', turn=0.0, lean=0.0, talk=False, phase=0.0, flip=False, mouth=None, air=False):
        out.append(dict(who=who, pos=(x, y, z), h=h, act=act, expr=expr, turn=turn, lean=lean, talk=talk, phase=phase, mouth=mouth, lump=0.0, air=air, flip=flip))
    hs = horses(t)
    if i in RACES:                                                        # hai nài trên lưng ngựa
        for name, who, expr in zip(RACES[i], ('nai1', 'nai2'), (('strain', 'smug') if i < 6 else ('joy', 'shock'))):
            x, y, _, run = hs[name]; p = saddle(name, x, y, t, run)
            put(who, p[0], p[1], p[2]-.44*SCALE[name]**.3, 1.9, 'sit', expr, turn=.8, lean=.2 if run else 0.0, air=True, phase=.4)
    if i == 0:
        x = hs['D3'][0]
        put('tuong', x+1.9, -2.6, 0, 2.5, 'walk' if k < .55 else 'present', 'happy' if k < .55 else 'smug', turn=.6, talk=k > .55)
    elif i == 1:
        put('vua', PV+1.3, .2, 1.0, 2.7, 'cross' if k < .5 else 'laugh', 'smug' if k < .5 else 'joy', turn=-.6)
        put('tuong', PV-1.5, -2.2, 0, 2.5, 'present', 'happy', turn=.6, talk=True)
    elif i == 2:
        put('tuong', LU-3.4, -10.2, 0, 2.4, 'idle', 'worry', turn=.8)
    elif i == 3:
        put('quansu', PV-12+1.0, -.2, 1.05, 2.3, 'present' if k > .35 else 'idle', 'smug', turn=-.5, talk=k > .3)
        put('tuong', PV-12-1.5, -1.0, 0, 2.5, 'idle', 'doubt' if k < .6 else 'happy', turn=.7, phase=.3)
    elif i == 5:
        put('vua', 8.6, -3.6, 0, 2.4, 'laugh', 'joy', turn=-.5, talk=True)
    elif i == 6:
        put('tuong', 9.0, -3.8, 0, 2.4, 'jump' if k > .6 else 'point', 'joy' if k > .6 else 'happy', turn=.5)
    elif i == 7:
        put('tuong', 8.6, -3.8, 0, 2.4, 'jump' if k > .55 else 'point', 'joy' if k > .55 else 'happy', turn=.5)
        if k > .5: put('vua', 11.6, -3.4, 0, 2.4, 'recoil', 'shock', turn=-.5)
    elif i == 8:
        put('quansu', LU-4.9, -9.0, 1.05, 2.2, 'present', 'smug', turn=.7, talk=True)
    elif i == 9:
        put('quansu', LU-1.6, -10.5, 1.05, 2.3, 'present', 'smug', turn=.5, talk=True)
    elif i == 10:
        put('quansu', -1.7, -3.6, 1.05, 2.2, 'idle', 'smug', turn=.5)
        put('tuong', 1.4, -3.6, 0, 2.4, 'point', 'happy', turn=-.4)
    elif i == 11:
        put('vua', PV+1.3, .2, 1.0, 2.7, 'cross' if k < .5 else 'recoil', 'worry' if k < .5 else 'angry', turn=-.6)
        put('tuong', PV-1.6, -2.4, 0, 2.5, 'laugh', 'joy', turn=.5, talk=True)
    return out

def cart(t):
    """chỗ đặt xe của Tôn Tẫn, hoặc None"""
    for a in actors(t):
        if a['who'] == 'quansu': return (a['pos'][0], a['pos'][1]+.15, 0.0)
    return None

def gold(t):
    """vị trí túi vàng"""
    i, k = seg(t)
    if i == 1: return (PV-.1, -1.0, 1.0+.25*abs(math.sin(t*3))*(k < .5))
    if i == 11:
        u = ease((k-.2)/.55); p = vlerp((PV+.4, -.8, 1.0), (PV-1.0, -2.9, .5), u)
        return (p[0], p[1], p[2]+1.8*math.sin(math.pi*u))
    return (-60.0, 0.0, -20.0)

# ---------------------------------------------------------------- máy quay
def glide(k):
    k = clamp(k); return .7*k+.3*ease(k)

def _shot(i, k, t):
    e = glide(k)
    def mv(e0, e1, g0, g1, f0, f1, q=e): return vlerp(e0, e1, q), vlerp(g0, g1, q), lerp(f0, f1, q)
    if i == 0:
        if k < .55: return mv((-1.6, -11.5, 2.6), (.2, -11.5, 2.8), (-1.4, -1.0, 1.7), (-.1, -.8, 1.8), 47, 46, glide(k/.55))
        return mv((.2, -14.5, 3.2), (.4, -16.0, 3.8), (.3, .2, 2.1), (.4, .6, 2.3), 48, 49, glide((k-.55)/.45))
    if i == 1: return mv((PV-.6, -14.0, 3.6), (PV, -12.4, 3.2), (PV-.1, -.6, 2.2), (PV, -.6, 2.1), 47, 45)
    if i == 2:                                                             # lướt dọc ba cặp ngựa
        return mv((LU+1.2, -27.0, 16.5), (LU, -23.0, 14.0), (LU, -.6, .8), (LU, -.4, .8), 47, 45)
    if i == 3: return mv((PV-12-.6, -11.0, 2.4), (PV-12, -9.6, 2.6), (PV-12-.2, -.5, 1.8), (PV-12-.1, -.4, 1.8), 46, 44)
    if i == 4:
        x = sum(_race_x(i, k))/2
        return mv((x-2.6, -15.0, 3.6), (x+.8, -14.0, 3.2), (x-.2, .4, 2.0), (x+.1, .4, 2.0), 50, 48)
    if i == 5:
        if k < .55:
            x = lerp(3.0, 9.5, clamp(k/.55)); return (x-1.0, -16.0, 4.2), (x, .5, 1.9), 49
        return mv((9.6, -11.5, 1.6), (9.0, -10.5, 1.6), (8.8, -2.4, 2.0), (8.8, -2.6, 2.0), 47, 44, glide((k-.55)/.45))
    if i in (6, 7):
        x = clamp(sum(_race_x(i, k))/2, -5.0, 10.2)
        return (x-1.2+2.0*e, -17.0+1.0*e, 4.4-.8*e), (x, -.6, 1.9), 49-2*e
    if i == 8: return mv((LU-1.0, -25.0, 15.0), (LU, -23.0, 14.0), (LU, -.6, .8), (LU, -.4, .8), 47, 46)
    if i == 9: return mv((LU-.8, -19.5, 3.6), (LU-1.2, -18.2, 3.4), (LU-1.4, -8.0, 2.6), (LU-1.4, -8.0, 2.6), 44, 42)
    if i == 10: return mv((-.4, -17.0, 4.6), (.2, -15.6, 4.2), (0, -.4, 2.4), (0, -.4, 2.4), 49, 48)
    if k < .5: return mv((PV+1.6, -10.0, 2.4), (PV+1.0, -9.0, 2.6), (PV+.7, -.4, 2.6), (PV+.8, -.4, 2.6), 45, 43, glide(k/.5))
    return mv((PV-.6, -14.0, 3.4), (PV-1.0, -12.6, 3.0), (PV-.4, -1.2, 2.0), (PV-.6, -1.4, 2.0), 46, 45, glide((k-.5)/.5))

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
