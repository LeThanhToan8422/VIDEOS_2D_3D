"""Tập 2: mốc thời gian, máy quay, diễn viên, chuyển động của nắp cống. Chỉ dùng thư viện chuẩn để Blender cũng nạp được.
Ba khu: phố (gốc toạ độ), hố thử nắp trên phố, và mặt cắt đất thấy cả giếng cống (y = CY)."""
import math, wave, pathlib

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep02'
N = 11
FLY = .45                                             # khoảng đệm giữa hai câu
CUTS = True
GAP = .1

def _dur(i):
    w = wave.open(str(WORK/'voice'/f's{i:02d}.wav')); return w.getnframes()/w.getframerate()

DUR = [_dur(i) for i in range(N)]
START, _t = [], .12
for _i, _d in enumerate(DUR):
    START.append(_t); _t += _d+GAP+(FLY*.7 if _i < N-1 else 0)
TOTAL = _t+.7
SEG = [0.0]+[START[i]-FLY*.45 for i in range(1, N)]+[TOTAL]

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

# ---------------------------------------------------------------- địa hình
CY = 200.0                       # mặt cắt: mặt trước khối đất ở y = CY
SHAFT = 1.5                      # nửa bề ngang giếng
FLOOR = -6.0                     # đáy giếng
SQ = (-14.0, 0.0)                # hố vuông trên phố (cạnh 2.4)
RD = (-24.0, 0.0)                # hố tròn trên phố (bán kính 1.2)
HOLE = 1.2                       # nửa cạnh / bán kính miệng
KICK = .55                       # giây ông thợ đạp đổ nắp
GRATE = (9.0, -.4)               # hố ga vuông cuối video
FALL0 = at(4, .10)               # nắp vuông bắt đầu rơi
BONK = at(4, .52)                # trúng đầu sếp
ROLL0, ROLL1 = at(8, 0), at(8, 1)
ROLL_R = 1.15

def roll_x(t): return lerp(-5.0, 5.5, clamp((t-ROLL0)/(ROLL1-ROLL0)))

def fall_lid(t):
    """(z tâm nắp, góc quay quanh trục nhìn, góc dựng đứng) của nắp vuông rơi trong giếng"""
    if t < FALL0: return None
    u = clamp((t-FALL0)/(BONK-FALL0))
    z = lerp(.75, FLOOR+2.55, u*u)
    if t > BONK:                                    # nảy khỏi đầu rồi đáp xuống đáy
        v = t-BONK
        z = max(FLOOR+.75, FLOOR+2.55+3.2*v-9*v*v)
        return z, .9+2.6*min(v, .55), math.pi/2
    return z, .2+.7*u, ease(u*2.2)*math.pi/2

# ---------------------------------------------------------------- diễn viên
def actors(t):
    i, k = seg(t); out = []
    def put(who, x, y, z, h, act='idle', expr='flat', turn=0.0, lean=0.0, talk=False, phase=0.0, mouth=None, lump=0.0, air=False, flip=False):
        out.append(dict(who=who, pos=(x, y, z), h=h, act=act, expr=expr, turn=turn, lean=lean, talk=talk, phase=phase, mouth=mouth, lump=lump, air=air, flip=flip))
    W_, B = 'binh', 'sep'
    if i == 0:          # ông thợ quay ngoắt, sếp ôm nắp vuông năn nỉ
        put(W_, -.7, -1.0, 0, 2.4, 'kick' if t < KICK+.4 else 'quit', 'angry', turn=.6 if t < KICK+.4 else -.7, talk=True)
        put(B, 2.5, .9, 0, 2.3, 'present', 'worry', turn=-.8)
    elif i == 1:        # sếp chào hàng
        put(B, 0, -.8, 0, 2.4, 'present', 'smug' if k < .7 else 'joy', turn=-.3, talk=True)
        put(W_, -2.1, .9, 0, 2.3, 'cross', 'doubt', turn=.8)
    elif i == 2:        # mời sếp xuống giếng
        put(W_, -2.55, CY-.3, 0, 2.1, 'point', 'happy', turn=.9, lean=.1)
        u = ease((k-.12)/.8)
        z = lerp(0.0, FLOOR, u)
        if u < .02: put(B, 2.4, CY-.3, 0, 2.1, 'idle', 'smug', turn=-.8)
        else: put(B, .55, CY+.2, z, 2.1, 'climb' if u < .97 else 'idle', 'joy' if u < .6 else 'doubt', turn=-.2, air=u < .97)
    elif i == 3:        # nhấc nắp vuông
        put(W_, -2.5, CY-.3, 0, 2.3, 'lift', 'strain' if k < .55 else 'smug', turn=.5)
        put(B, .35, CY+.2, FLOOR, 2.1, 'idle', 'doubt' if k < .6 else 'shock', turn=-.3)
    elif i == 4:        # rơi trúng đầu
        put(W_, -2.5, CY-.3, 0, 2.3, 'point', 'happy', turn=.9, lean=.22)
        if t < BONK: put(B, .15, CY+.2, FLOOR, 2.1, 'recoil' if k > .28 else 'idle', 'shock')
        else: put(B, .15, CY+.2, FLOOR, 2.1, 'recoil', 'strain', lump=ease_out((t-BONK)/.25), lean=.12*math.sin((t-BONK)*16)*max(0, 1-(t-BONK)))
    elif i == 5:        # hố vuông, cạnh và đường chéo
        put(W_, SQ[0]-.9, SQ[1]+1.45, 0, 2.3, 'point', 'smug', turn=.6, talk=True)
    elif i == 6:        # hố tròn
        put(W_, RD[0]-.3, RD[1]+1.7, 0, 2.3, 'present', 'joy', turn=-.2, talk=True)
    elif i == 7:        # gờ đỡ nắp
        put(W_, -2.7, CY-.3, 0, 2.2, 'push', 'strain' if k < .65 else 'joy', turn=.8)
    elif i == 8:        # lăn nắp
        x = roll_x(t)
        put(W_, x-1.75, -1.0, 0, 2.3, 'walk', 'happy', turn=.8, lean=.08)
    elif i == 9:        # sếp ký
        put(B, .2, -.8, 0, 2.4, 'sign', 'worry', turn=-.4, lump=1.0)
        put(W_, -1.55, -.2, 0, 2.2, 'idle', 'smug', turn=.8)
    else:               # quay sang làm hố ga vuông
        gx, gy = GRATE
        put(W_, gx-1.9, gy, 0, 2.3, 'lift' if k < .62 else 'point', 'joy', turn=.6)
        if k > .3:
            u = ease_out((k-.3)/.25)
            put(B, gx+lerp(4.0, 1.9, u), gy+.5, 0, 2.3, 'recoil', 'shock', turn=-.9, lump=1.0)
    return out

# ---------------------------------------------------------------- máy quay: (mắt đầu, mắt cuối, nhìn đầu, nhìn cuối, góc đầu, góc cuối)
def glide(k):
    """đi đều, chỉ mềm ở hai đầu: tốc độ đầu cảnh khoảng 0,6 lần giữa cảnh"""
    k = clamp(k); return .7*k+.3*ease(k)

def _shot(i, k, t):
    e = glide(k)
    def mv(e0, e1, g0, g1, f0, f1, q=e): return vlerp(e0, e1, q), vlerp(g0, g1, q), lerp(f0, f1, q)
    if i == 0:          # sát mặt ông thợ đang giận, giật ra thấy sếp
        q = ease((k-.42)/.3)
        near = ((-.6+.5*k, -7.4, 1.3), (.1, -.6, 1.45), 45)          # ngước thấp: ông thợ to, nắp đổ rầm
        far = ((2.4-.9*e, -11.4, 4.2), (.9, 0, 1.4), 48)
        return vlerp(near[0], far[0], q), vlerp(near[1], far[1], q), lerp(near[2], far[2], q)
    if i == 1:          # ngước sếp đang khoe, rồi nhảy qua vai ông thợ nhìn lại sếp
        if k < .58: return mv((2.6, -5.2, .55), (1.0, -5.6, .75), (.1, -.7, 2.0), (0, -.7, 1.9), 46, 44, glide(k/.58))
        return mv((-5.0, 6.2, 4.0), (-4.3, 5.6, 3.6), (-.5, -.3, 1.3), (-.4, -.4, 1.4), 42, 40, glide((k-.58)/.42))
    if i == 2:          # thấy cả mặt cắt, tụt theo sếp
        q = ease((k-.3)/.6)
        return (lerp(2.6, .9, q), CY-lerp(9.0, 8.0, q), lerp(4.6, .4, q)), (lerp(-.6, -.1, q), CY, lerp(.2, -4.0, q)), lerp(48, 50, q)
    if i == 3:          # ngước từ dưới lên ông thợ đội nắp, rồi lùi thấy sếp ở đáy
        if k < .56: return mv((.3, CY-4.6, -2.3), (-.2, CY-5.0, -1.8), (-2.2, CY, 1.55), (-2.3, CY, 1.6), 46, 43, glide(k/.56))
        return mv((-3.6, CY-4.2, 4.4), (-3.2, CY-4.0, 4.2), (-.2, CY, -4.2), (0, CY, -4.4), 50, 48, glide((k-.56)/.44))   # qua vai nhìn xuống sếp
    if i == 4:          # bám nắp rơi xuống đầu sếp
        lid = fall_lid(t); z = lid[0] if lid else .75
        z = clamp(z, FLOOR+2.0, .2)
        q = ease((t-BONK)/.35)
        eye = vlerp((.9, CY-11.0, z+.6), (.5, CY-6.4, FLOOR+2.3), q)
        return eye, vlerp((-.4, CY, z), (.1, CY, FLOOR+1.55), q), lerp(50, 44, q)
    if i == 5:          # nhìn chếch xuống hố vuông
        x, y = SQ
        return mv((x, y-3.4, 9.0), (x, y-2.2, 8.4), (x, y-.35, .2), (x, y-.5, .2), 46, 45)
    if i == 6:
        x, y = RD
        return mv((x-4.2, y-4.4, 3.6), (x+2.6, y-5.4, 4.6), (x, y-.1, .6), (x, y-.2, .5), 47, 46)
    if i == 7:          # sát miệng giếng: nắp tròn bị gờ giữ lại
        if k < .5: return mv((-1.4, CY-10.5, 2.2), (-1.0, CY-9.6, 1.8), (-1.0, CY, .2), (-.8, CY, .1), 46, 44, glide(k/.5))
        return mv((-3.2, CY-7.4, 1.8), (-2.6, CY-6.6, 1.3), (-.5, CY, -.45), (-.5, CY, -.5), 40, 37, glide((k-.5)/.5))   # sát gờ
    if i == 8:          # chạy ngang theo nắp lăn
        x = roll_x(t)
        return (x+3.4-2.0*e, -6.6, .7+.5*e), (x-.6, -.8, 1.35), 48
    if i == 9:
        if k < .5: return mv((2.2, -3.8, 4.4), (1.4, -3.6, 4.0), (.1, -.7, 1.2), (.1, -.7, 1.2), 44, 42, glide(k/.5))       # nhìn xuống tờ giấy
        return mv((-2.6, -8.2, .9), (-1.8, -7.7, 1.1), (-.45, -.5, 1.6), (-.4, -.5, 1.6), 49, 47, glide((k-.5)/.5))
    gx, gy = GRATE
    q = ease((k-.3)/.3)
    return mv((gx-2.2, gy-6.0, 2.6), (gx+.3, gy-11.0, 5.4), (gx-1.2, gy, 1.5), (gx+.1, gy, 1.0), 42, 48, q)

def camera(t):
    """(mắt, điểm nhìn, góc nhìn) tại giây t; đổi đoạn là cắt thẳng, trong đoạn đẩy chậm vào, không rung"""
    i, k = seg(t)
    eye, tgt, fov = _shot(i, k, t)
    if i != 4:                                        # đoạn 4 bám vật rơi, không chen thêm
        eye = vlerp(eye, tgt, .18*(glide(k)-.5))
    shake = .45*(1-(t-BONK)/.5)*math.sin((t-BONK)*70) if 0 <= t-BONK < .5 else 0.0
    scale = math.dist(eye, tgt)/10
    tgt = add(tgt, (0, 0, -.07*math.tan(math.radians(fov)/2)*math.dist(eye, tgt)))     # người nằm trên dải phụ đề
    tgt = add(tgt, (0.0, 0.0, shake*scale*.6))      # chỉ rung đúng lúc bị đập
    return eye, tgt, fov

def focus(t, eye, tgt):
    """khoảng cách lấy nét: người gần điểm nhìn nhất"""
    cast = actors(t)
    if not cast: return math.dist(eye, tgt)
    near = min(cast, key=lambda a: math.dist(add(a['pos'], (0, 0, a['h']*.6)), tgt))
    i, _ = seg(t)
    if i in (5, 6, 7): return math.dist(eye, tgt)
    return math.dist(eye, add(near['pos'], (0, 0, near['h']*.7)))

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
