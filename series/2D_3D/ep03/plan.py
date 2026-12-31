"""Tập 3 (cân voi): mốc thời gian, máy quay, diễn viên, sức nặng trên thuyền. Chỉ dùng thư viện chuẩn để Blender cũng nạp được.
Ba khu: bến sông (gốc toạ độ, mặt nước z = 0), sân rồng (x = CT), bể nước minh hoạ (x = DM); hai thuyền so sánh ở y = SO."""
import math, wave, pathlib

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep03'
N = 13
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

# ---------------------------------------------------------------- địa hình và sức nặng
CT, DM, SO = -100.0, 100.0, -60.0
PIER = .6                        # mặt cầu bến
BX = 2.4                         # tâm thuyền
SINK = .55                       # thuyền lún khi chở đủ
MARK = -.35                      # vạch, tính từ mặt sàn thuyền
NSTONE = 46

def load(t):
    """0 = thuyền rỗng, 1 = chở đúng bằng con voi"""
    i, k = seg(t)
    if i == 0: return ease_out((k-.62)/.3)
    if i == 5: return ease_out((k-.05)/.35)+.12*math.sin(max(0, k-.05)*38)*max(0, 1-(k-.05)*3)*(k > .05)
    if i == 6: return 1-ease((k-.38)/.3)
    if i == 7: return .72*ease(k)
    if i == 8: return .72+.28*ease(k/.55)
    return 1.0

def deck(t): return .9-SINK*load(t)

def elephant(t):
    """(vị trí chân, hướng quay rad, đang bước)"""
    i, k = seg(t)
    if i == 0:                                        # từ bến bước xuống thuyền
        u = ease((k-.05)/.8); x = lerp(-6.4, BX+.3, u)
        return (x, .2, lerp(PIER, deck(t), clamp((x+2.6)/1.6))), 0.0, u < .99
    if i in (1, 2, 3, 4): return (CT+2.0, 3.2, 0.0), -1.9, False
    if i == 5: return (BX+.3, .2, deck(t)), 0.0, False
    if i == 6:                                        # dắt lên
        u = ease((k-.1)/.75); x = lerp(BX+.3, -6.6, u)
        return (x, .2, lerp(PIER, deck(t), clamp((x+2.6)/1.6))), math.pi, .02 < u < .98
    if i == 10: return (-.3, SO+5.0, .35), 0.0, False
    if i in (11, 12): return (-11.6, 3.4, PIER), -.5, False
    return (-40.0, 0.0, -20.0), 0.0, False

def stones(t):
    i, k = seg(t)
    if i == 7: return int(NSTONE*.72*ease(k))
    if i == 8: return int(NSTONE*(.72+.28*ease(k/.55)))
    return 0

def mark_on(t):
    i, k = seg(t)
    return (i == 5 and k > .6) or i > 5

# ---------------------------------------------------------------- diễn viên
def actors(t):
    i, k = seg(t); out = []
    def put(who, x, y, z, h, act='idle', expr='flat', turn=0.0, lean=0.0, talk=False, phase=0.0, flip=False, mouth=None):
        out.append(dict(who=who, pos=(x, y, z), h=h, act=act, expr=expr, turn=turn, lean=lean, talk=talk, phase=phase, mouth=mouth, lump=0.0, air=False, flip=flip))
    if i == 0:
        put('trang', -2.9, -3.3, PIER, 2.5, 'point', 'happy', turn=.8, lean=.08)
    elif i == 1:
        put('su', CT-.9, -1.4, 0, 2.6, 'point' if k > .4 else 'present', 'smug', turn=.6, talk=True)
        if k > .5: put('quan1', CT-2.8, 1.8, 0, 2.2, 'idle', 'worry', turn=.7, phase=.3)
    elif i == 2:
        if k < .52:
            for j, (w, x, y, e) in enumerate((('quan1', -1.55, -.6, 'worry'), ('trang', .0, .9, 'flat'), ('quan2', 1.5, -.7, 'shock'))):
                put(w, CT+x, y, 0, 2.3, 'idle', e, turn=(.3, 0, -.4)[j], phase=j*.4)
        else: put('quan2', CT-1.9, -.8, 0, 2.2, 'present', 'worry', turn=-.3, phase=.2)
    elif i == 3:
        u = ease_out(k/.45)
        put('trang', CT-.2, lerp(1.6, -1.8, u), 0, 2.5, 'walk' if u < .97 else 'point', 'happy', talk=k > .45, turn=.3)
        put('quan1', CT-2.3, 1.7, 0, 2.2, 'idle', 'shock', turn=.6); put('quan2', CT+2.2, 1.5, 0, 2.2, 'idle', 'doubt', turn=-.6, phase=.5)
    elif i == 4:
        put('su', CT-.7, -1.6, 0, 2.6, 'laugh', 'joy', turn=.4, talk=True)
        put('trang', CT+1.6, .2, 0, 2.3, 'cross', 'smug', turn=-.7)
    elif i == 5:
        put('trang', -2.5, -3.4, PIER, 2.4, 'point', 'smug' if k > .6 else 'happy', turn=.8, lean=.12 if k > .6 else 0)
    elif i == 6:
        put('su', -2.6, -3.6, PIER, 2.5, 'laugh' if k > .5 else 'idle', 'joy' if k > .5 else 'doubt', turn=.5, talk=k > .55)
    elif i == 7:
        for j, w in enumerate(('linh1', 'linh2', 'linh1')):                 # ba người lính khuân đá nối đuôi
            u = (k*1.15+j*.34) % 1.0
            x = lerp(-5.2, .2, u)
            put(w, x, -2.0, lerp(PIER, deck(t), clamp((x+2.4)/1.2)), 2.2, 'carry', 'strain', turn=.8, phase=j*.33)
    elif i == 8:
        put('trang', -2.45, -3.3, PIER, 2.5, 'present', 'shock' if k < .55 else 'joy', turn=.6, talk=k > .45, mouth='open' if .45 < k < .75 else None)
    elif i == 11:
        put('trang', -9.9, -1.4, PIER, 2.3, 'point', 'smug', turn=.7, talk=True)
        x = -7.0-((k*1.6) % 1.0)*1.2
        put('linh1', x, -.4, PIER, 2.2, 'carry', 'strain', turn=-.8, flip=True)
    else:
        u = ease(k/.65)
        put('su', lerp(-6.6, -8.6, u), -2.2, PIER, 2.6, 'carry', 'strain', turn=-.6, flip=True)
        put('trang', -10.8, -1.3, PIER, 2.3, 'laugh' if k > .55 else 'cross', 'joy' if k > .55 else 'smug', turn=.6)
    return out

# ---------------------------------------------------------------- máy quay
def glide(k):
    k = clamp(k); return .7*k+.3*ease(k)

def _shot(i, k, t):
    e = glide(k)
    def mv(e0, e1, g0, g1, f0, f1, q=e): return vlerp(e0, e1, q), vlerp(g0, g1, q), lerp(f0, f1, q)
    C = CT
    if i == 0:                                        # bám con voi từ bến xuống thuyền
        x = lerp(-3.2, 1.2, ease((k-.1)/.8))
        return mv((x-1.4, -15.0, 4.4), (x-.2, -14.0, 4.2), (x, -.3, 1.9), (x, -.2, 1.8), 49, 48)
    if i == 1:
        if k < .5: return mv((C-2.6, -7.6, 1.2), (C-2.0, -7.0, 1.3), (C-.7, -1.0, 2.0), (C-.7, -1.0, 2.0), 44, 42, glide(k/.5))
        return mv((C-1.5, -15.0, 4.4), (C-.6, -14.0, 4.0), (C+.2, 1.0, 1.9), (C+.5, 1.0, 1.9), 48, 46, glide((k-.5)/.5))
    if i == 2:
        if k < .52: return mv((C+1.6, -9.2, 3.0), (C-.6, -9.0, 2.8), (C, 0, 1.4), (C, 0, 1.4), 46, 44, glide(k/.52))
        return mv((C-3.0, -9.6, 3.2), (C-3.3, -8.4, 2.8), (C-3.0, 1.0, 1.6), (C-3.2, 1.2, 1.6), 46, 43, glide((k-.52)/.48))
    if i == 3: return mv((C+.4, -9.6, .9), (C, -8.0, 1.1), (C-.2, -.6, 1.9), (C-.2, -1.4, 1.9), 46, 44)
    if i == 4:
        if k < .55: return mv((C-1.9, -7.4, 1.0), (C-1.4, -6.8, 1.1), (C-.5, -1.3, 2.1), (C-.5, -1.3, 2.1), 46, 43, glide(k/.55))
        return mv((C+1.8, -10.6, 3.4), (C+1.2, -9.8, 3.0), (C-.2, -.7, 1.6), (C-.2, -.7, 1.6), 44, 42, glide((k-.55)/.45))
    if i == 5:                                        # toàn thuyền, rồi soi vạch
        if k < .58: return mv((-.3, -17.0, 4.2), (0, -16.2, 3.8), (0, 0, 1.6), (.3, 0, 1.5), 49, 48, glide(k/.58))
        return mv((1.2, -8.6, 1.5), (1.0, -7.4, 1.1), (1.2, -1.8, .25), (1.2, -1.8, .2), 42, 40, glide((k-.58)/.42))
    if i == 6: return mv((-1.4, -16.0, 4.0), (-.9, -15.2, 3.7), (-.9, -.5, 1.8), (-.4, -.8, 1.5), 49, 48)
    if i == 7: return mv((-2.8, -15.0, 6.4), (-.4, -14.0, 5.6), (-1.0, -.6, 1.2), (.2, -.4, 1.1), 49, 48)
    if i == 8:
        if k < .5: return mv((1.0, -10.0, 3.0), (1.1, -8.6, 2.2), (1.2, -1.6, .5), (1.2, -1.8, .3), 44, 41, glide(k/.5))
        return mv((-1.5, -14.6, 3.3), (-1.2, -13.8, 3.1), (-.7, -1.2, 1.5), (-.7, -1.4, 1.5), 46, 44, glide((k-.5)/.5))
    if i == 9: return mv((DM+.5, -12.5, 2.6), (DM, -11.2, 2.0), (DM, 0, .1), (DM, 0, .0), 46, 44)
    if i == 10: return mv((.6, SO-16.0, 15.5), (0, SO-14.8, 14.3), (0, SO+.6, .2), (0, SO+.6, .2), 52, 51)
    if i == 11:
        if k < .5: return mv((-7.0, -11.0, 4.4), (-7.6, -10.0, 4.0), (-9.0, 0, 1.8), (-9.1, 0, 1.8), 47, 45, glide(k/.5))
        return mv((-7.2, -8.6, 3.6), (-7.4, -7.8, 3.4), (-8.6, .2, 2.0), (-8.8, .4, 2.0), 46, 44, glide((k-.5)/.5))
    if k < .6: return mv((-6.2, -10.0, 2.0), (-8.0, -9.6, 2.2), (-7.4, -2.0, 1.9), (-9.0, -1.8, 1.9), 46, 45, glide(k/.6))
    return mv((-10.6, -11.0, 4.0), (-10.0, -13.0, 5.0), (-9.6, -.6, 2.0), (-9.4, -.4, 2.0), 46, 48, glide((k-.6)/.4))

def camera(t):
    i, k = seg(t)
    eye, tgt, fov = _shot(i, k, t)
    eye = vlerp(eye, tgt, .14*(glide(k)-.5))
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
