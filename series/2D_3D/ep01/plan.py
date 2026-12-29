"""Mọi thứ dùng chung giữa nền 3D (scene3d.py, chạy trong Blender) và lớp nhân vật 2D (build.py):
mốc thời gian, mặt cầu, đường máy quay, vị trí nhân vật. Chỉ dùng thư viện chuẩn để Blender cũng nạp được."""
import math, wave, pathlib, random

W, H, FPS = 1080, 1920, 30
WORK = pathlib.Path.home()/'tdk_work'/'2D_3D'/'ep01'
N = 13                      # số câu kể
FLY = .5                    # giây máy bay chuyển giữa hai đoạn (không cắt cứng)
GAP = .12

def _dur(i):
    w = wave.open(str(WORK/'voice'/f's{i:02d}.wav')); return w.getnframes()/w.getframerate()

DUR = [_dur(i) for i in range(N)]
START, _t = [], .15
for _i, _d in enumerate(DUR):
    START.append(_t); _t += _d+GAP+(FLY*.7 if _i < N-1 else 0)
TOTAL = _t+.6
# đoạn máy quay i chạy từ SEG[i] đến SEG[i+1]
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
def at(i, k):
    """giây ứng với vị trí k (0..1) trong đoạn i"""
    return SEG[i]+(SEG[i+1]-SEG[i])*k

# ---------------------------------------------------------------- cầu chính (bắc theo trục X qua hẻm núi)
HALF = 22.0                                  # nửa nhịp cầu
RUNG = 1.5                                   # nhịp rung (Hz)
CRACK = at(11, .50)
RIVER = -36.6                                # mặt sông                          # lúc con chốt gãy

def sway_amp(t):
    """biên độ đu (m) theo diễn biến câu chuyện"""
    keys = [(0, .04), (at(2, 0), .06), (at(5, 0), .10), (at(5, 1), .55), (at(6, 1), .60), (at(8, 0), .70),
            (at(10, 0), .75), (at(11, .45), 1.05), (TOTAL, 1.05)]
    for (t0, a0), (t1, a1) in zip(keys, keys[1:]):
        if t <= t1: return lerp(a0, a1, ease((t-t0)/max(1e-6, t1-t0)))
    return keys[-1][1]

def fallen(t):
    """0..1: cầu sập tới đâu"""
    return clamp((t-CRACK)/1.5) if t > CRACK else 0.0

def deck(x, t):
    """độ cao mặt cầu tại x"""
    if abs(x) >= HALF: return 0.0
    u = x/HALF; bell = 1-u*u
    z = -1.6*bell + sway_amp(t)*bell*math.sin(2*math.pi*RUNG*t)*(1-ease(fallen(t)*4))
    f = fallen(t)
    if f > 0:
        # đứt ở chốt phía đông: mặt cầu đổ xuống, bản lề là bờ tây
        k = (x+HALF)/(2*HALF)
        z -= 34*k*k*(f*f)
    return z

# ---------------------------------------------------------------- cầu năm 1831 (khu riêng, xa về phía bắc)
OY = 600.0
CRACK2 = at(9, .58)
def deck2(x, t):
    if abs(x) >= 14: return 0.0
    bell = 1-(x/14)**2
    on = clamp((t-at(9, 0))/(CRACK2-at(9, 0)))
    z = -.6*bell + .45*on*bell*math.sin(2*math.pi*2.0*t)
    if t > CRACK2:
        f = clamp((t-CRACK2)/1.0); k = (x+14)/28; z -= 14*k*k*f*f
    return z

# ---------------------------------------------------------------- xích đu
SWING = (-38.0, 14.0)                        # x, y; thanh ngang cao 5 m
SWING_TOP, SWING_LEN = 5.0, 3.9
def swing_angle(t):
    k = clamp((t-at(7, 0))/(at(7, 1)-at(7, 0)))
    return (.16+.85*ease(k))*math.sin(2*math.pi*.8*(t-at(7, 0)))

def cup_pos(t):
    """ly nước đặt trên ván, ngay trước đoàn đi đều"""
    x = 9.0
    return (x, -1.0, deck(x, t))

def cup_state(t):
    """(hiện?, độ sóng 0..1, độ đổ 0..1) của ly nước tại giây t"""
    i, k = seg(t)
    if i == 6: return True, ease(k*1.4), 0.0
    if i == 8 and k < .6: return True, 1.0, ease((k-.26)/.12)
    return False, 0.0, 0.0

# ---------------------------------------------------------------- nhân vật: (vai, kiểu, cao m)
HERO = [('binh', 2.5)]+[(f'blue{i}', 1.95) for i in range(3)]
RIVAL = [('hung', 2.6)]+[(f'green{i}', 2.0) for i in range(3)]

def on_bridge(x, y, t): return (x, y, deck(x, t))

def actors(t):
    """[dict(who, pos=(x,y,z chân), h, act, expr, flip, phase, talk)] tại giây t"""
    i, k = seg(t); out = []
    def put(who, x, y, z, h, act='idle', expr='flat', flip=False, phase=0.0, lean=0.0, talk=False, turn=None, mouth=None):
        out.append(dict(who=who, pos=(x, y, z), h=h, act=act, expr=expr, flip=flip, phase=phase, lean=lean, talk=talk, turn=turn, mouth=mouth, wet=False, splash=-1.0))

    # ---- đội xanh (đội Bình): bờ tây -> qua cầu -> bờ đông
    if i <= 1:
        put('binh', -24.0, -.2, 0, 2.5, 'stop' if i == 0 else 'flag', 'angry' if i == 0 else 'happy', talk=(i == 0))
        for j in range(3):
            put(f'blue{j}', -26.2-1.9*j, .5-.5*j, 0, 1.95, ('hop', 'map', 'eat')[j], ('happy', 'worry', 'happy')[j], phase=j*.37)
    else:
        if i < 10: lead = lerp(-24.0, 6.0, clamp((t-at(3, 0))/(at(10, 0)-at(3, 0))))
        elif i == 10: lead = lerp(11.0, 19.0, k)                                   # đi lệch chân, sắp tới bờ
        else: lead = lerp(23.0, 31.0, clamp((t-at(11, 0))/(at(11, .45)-at(11, 0))))  # cả đội đã lên bờ thì cầu mới gãy
        arrived = i > 11 or (i == 11 and t >= at(11, .45))
        for j, (who, h) in enumerate(HERO):
            x = lead-2.3*j
            act = 'idle' if arrived else 'walk'
            expr = 'smug' if j == 0 else ('doubt', 'joy', 'worry')[j-1]
            if i == 10 and j == 0: expr = 'doubt'
            if i == 11 and j == 0: expr = 'joy'
            if i == 3 and j: act, expr = ('hop', 'drag', 'eat')[j-1], ('happy', 'worry', 'happy')[j-1]     # mỗi người một kiểu
            if i == 4 and j == 0: act = 'cross'
            face = None
            if i == 10 and j == 1: act, expr, face = 'point', 'happy', -.9      # nhắc nhau đi lệch chân
            if i == 10 and j >= 2: face = .9
            if t > CRACK: face = -1.0                                           # quay phắt lại nhìn cầu
            if i == 10 and j == 2: act, expr = 'recoil', 'worry'
            if i == 10 and j == 3: act = 'jump'
            if i == 11 and arrived and j: act = ('jump', 'flag', 'eat')[j-1]
            if i == 3 and j == 0: act, expr = 'recoil', 'worry'                       # đội trưởng ngán cảnh lộn xộn
            if t > CRACK: act, expr = ('point', 'recoil', 'jump', 'recoil')[j], 'shock'
            y = -.6+.2*(j % 2)
            if i == 3 and j: x, y = lead-(1.1, 2.1, 3.3)[j-1], (-2.3, .5, -1.3)[j-1]     # xúm lại, so le
            if i == 3: face = (-.8, .8, -.7, .9)[j]
            put(who, x, y, deck(x, t), h, act, expr, phase=j*.37, turn=face, lean=.16 if (i == 10 and j == 1) else 0.0)

    # ---- đội lục (đội Hùng): đi đều, ra giữa cầu rồi rơi
    if i <= 1:
        put('hung', -24.5, 3.4, 0, 2.6, 'baton', 'smug')
        for j in range(3): put(f'green{j}', -26.6-1.9*j, 3.4, 0, 2.0, 'drum' if j == 0 else 'march', 'flat', phase=0)
    else:
        lead = lerp(-18.0, 4.0, clamp((t-at(2, 0))/(at(6, 0)-at(2, 0))))
        for j, (who, h) in enumerate(RIVAL):
            x = lead-2.4*j; lean = 0.0
            if i >= 10: x = -2.0-2.4*j
            z = deck(x, t); y = .65
            expr, act = ('smug' if j == 0 else ('flat', 'strain', 'joy')[j % 3] if i < 6 else ('joy', 'strain', 'flat', 'joy')[j]), ('baton' if j == 0 else 'drum' if j == 1 else 'march')
            if i == 4 and j == 0: act = 'laugh'
            if i == 2 and j == 0: act = 'march'
            if i == 6 and j == 0: act = 'point'
            if i == 5 and j >= 2: act = 'jump'
            mouth = None
            if t <= CRACK:
                if i == 2 and j == 0 and k > .3: mouth = 'open'                       # hô nhịp
                if i == 4 and j == 0: expr, mouth = 'happy', 'open'
                if i == 5 and (j == 0 and k > .25 or j >= 2): act, expr, mouth = 'rally', ('joy', 'joy', 'strain', 'joy')[j], 'open'
                if i == 6: expr = ('smug', 'strain', 'joy', 'doubt')[j]
                if i == 8 and j == 0: act, expr, mouth = 'rally', 'angry', 'open'
            talk = (j == 0 and (i in (4, 12) or (i == 2 and k > .2)))
            if i == 5: expr = 'happy'
            if t > CRACK:
                f = t-CRACK
                z = max(RIVER+(.12*math.sin(t*3+j)), deck(x, CRACK) - 11.0*max(0.0, f-.12-.08*j)**2)
                wet = z < RIVER+.3
                expr = 'shock' if not wet else ('happy' if j == 0 else 'worry')
                act = 'swim' if wet else 'fall'
                lean = 0.0 if wet else (f-.3)*(2.5+j)
            put(who, x, y, z, h, act, expr, flip=False, phase=j*.37 if t > CRACK else 0, talk=talk, lean=max(0.0, lean), mouth=mouth)
            if t > CRACK:
                hit = .12+.08*j+math.sqrt(max(0.0, deck(x, CRACK)-RIVER)/11.0)          # giây sau khi gãy thì chạm nước
                out[-1]['wet'] = z < RIVER+.3; out[-1]['splash'] = t-CRACK-hit

    if i == 12 and k > .55:                                  # lính trồi lên ngay cạnh, lườm
        boss = next(a for a in out if a['who'] == 'hung'); g = next(a for a in out if a['who'] == 'green1'); u = ease_out((k-.55)/.18)
        g.update(pos=(boss['pos'][0]-.85, boss['pos'][1]-.7, RIVER-1.6*(1-u)), act='idle', expr='angry', wet=True, turn=.7, lean=0.0, splash=(k-.55)*2.0)

    # ---- xích đu
    if i == 7:
        a = swing_angle(t); sx, sy = SWING
        put('kid', sx+SWING_LEN*math.sin(a), sy, SWING_TOP-SWING_LEN*math.cos(a), 1.7, 'sit', 'happy', lean=-a)
        put('binh2', sx-SWING_LEN-.7, sy, 0, 2.5, 'push', 'happy')

    # ---- năm 1831
    if i == 9 or (i == 8 and k > .9):
        for j in range(7):
            x = lerp(-13.0, 3.5, clamp((t-at(9, 0))/(CRACK2-at(9, 0))))-1.9*j+5.0
            z = deck2(x, t); act, expr = 'march', 'flat'
            if t > CRACK2:
                f = t-CRACK2; z = deck2(x, CRACK2)-9.0*max(0.0, f-.2-.08*j)**2; expr = 'shock'
            put(f'red{j % 3}', x, OY, z, 2.1, act, expr, phase=0)
    if i == 10 and k < .0: pass
    return out

# ---------------------------------------------------------------- máy quay
def _orbit(c, r, a0, a1, h0, h1, k):
    a = math.radians(lerp(a0, a1, k)); return (c[0]+r*math.cos(a), c[1]+r*math.sin(a), lerp(h0, h1, k))

def _shot(i, k, t):
    """(mắt, điểm nhìn, góc nhìn dọc độ) của đoạn i ở vị trí k"""
    e = ease(k)
    lead = lambda who: next((a['pos'] for a in actors(t) if a['who'] == who), (0, 0, 0))
    if i == 0:      # áp sát mặt đội trưởng đang giận, rồi giật ra lộ đội đi đều phía sau và lượn vòng
        p = lead('binh'); q = ease((t-.55)/.8)
        near = (p[0]+lerp(1.1, .6, k), p[1]-lerp(3.6, 3.1, k), 1.9)
        eye = vlerp(near, _orbit(p, 6.4, -112, -66, 1.7, 2.3, e), q)
        return eye, (p[0]+lerp(.3, -.3, q), p[1], lerp(2.0, 1.55, q)), lerp(40, 50, q)
    if i == 1:      # nâng máy lộ cả hẻm núi và cây cầu
        eye = vlerp((-27.0, -11.0, 3.0), (-9.0, -66.0, -2.0), e)
        return eye, vlerp((-23.0, -.5, 1.2), (-9.0, 0.0, -9.0), e), lerp(50, 60, e)
    if i == 2:      # bám ngang đội đi đều, máy thấp
        p = lead('hung')
        eye = vlerp((p[0]+2.4, p[1]-7.0, p[2]+1.0), (p[0]+1.6, p[1]-4.2, p[2]+11.0), ease((k-.45)/.35))
        return eye, vlerp((p[0]-2.1, p[1], p[2]+1.45), (p[0]-2.4, p[1], p[2]+1.2), ease((k-.45)/.35)), 50
    if i == 3:      # xoay quanh đội lộn xộn
        p = lead('binh'); c = (p[0]-1.5, -1.1, p[2])
        return _orbit(c, 8.6, -66, -102, c[2]+2.3, c[2]+1.5, e), (c[0], c[1], c[2]+1.1), 50
    if i == 4:      # đẩy sát mặt đối thủ, góc thấp
        p = lead('hung'); q = ease_out(k*1.3)
        eye = (p[0]+lerp(8.5, 4.2, q), p[1]-lerp(1.2, .8, q), p[2]+lerp(3.0, 1.25, q))
        return eye, (p[0], p[1], p[2]+1.8), lerp(52, 42, q)
    if i == 5:      # lùi ra từ dưới gầm, thấy cả cầu đu
        p = lead('hung'); x = p[0]-2.5
        wide = vlerp((x+3.0, -6.4, -1.0), (x+7.5, -13.0, .6), e), (x, 0.0, lerp(.1, -1.2, e)), lerp(46, 54, e)
        q = ease((k-.62)/.14)
        foot = (p[0], p[1], p[2]+1.15)
        under = (x+5.0, -8.0, -7.5)
        wide = (vlerp(under, wide[0], ease(k/.3)), wide[1], wide[2])
        return vlerp(wide[0], (p[0]+2.6, p[1]-1.9, p[2]+.22), q), vlerp(wide[1], foot, q), lerp(wide[2], 66, q)
    if i == 6:      # sát ly nước, đoàn người dậm bước phía sau
        c = cup_pos(t)
        return add(c, vlerp((4.4, -2.0, 2.7), (3.1, -1.4, 2.0), e)), add(c, (-1.9, .6, .7)), lerp(50, 44, e)
    if i == 7:      # lượn quanh xích đu
        sx, sy = SWING
        return _orbit((sx-2.0, sy, 0), 11.0, -146, -124, 1.7, 2.8, e), (sx-2.0, sy, 2.1), 52
    if i == 8:      # thấy đội dậm chân, rồi lao xuống soi con chốt rỉ
        q = ease((k-.52)/.22)
        c = cup_pos(t)
        eye = vlerp(add(c, (2.3, -1.2, .75)), (18.9, -3.5, 1.2), q)
        eye = add(eye, (0, 0, 3.0*math.sin(math.pi*q)))                  # vượt qua lan can, không chui qua ván
        return eye, vlerp(add(c, (-2.2, .7, .95)), (21.45, -1.72, .4), q), lerp(54, 30, q)
    if i == 9:      # 1831: lướt dọc theo toán lính, lùi ra khi sập
        q = ease((t-CRACK2+.3)/1.2)
        eye = vlerp(vlerp((-13.0, OY-6.0, 2.8), (-4.0, OY-9.0, 2.4), ease(k*1.6)), (4.0, OY-22.0, 4.5), q)
        return eye, vlerp(vlerp((-8.0, OY, 2.0), (-.5, OY, 1.2), ease(k*1.6)), (2.0, OY, -3.0), q), 54
    if i == 10:     # sát chân rồi ngẩng lên
        p = lead('binh'); x = p[0]-2.0
        eye = (x+lerp(5.0, 6.4, e), -lerp(4.2, 6.8, e), p[2]+lerp(.45, 2.0, e))
        q = ease((k-.42)/.3)
        return vlerp((p[0]+3.4-.8*k, -3.1, p[2]+.75), eye, q), vlerp((p[0]-1.6, -.5, p[2]+.75), (x, 0.0, p[2]+lerp(.6, 1.4, e)), q), lerp(50, 50, q)
    if i == 11:     # bờ đông: nhìn lại cầu, đẩy vào chốt gãy
        q = ease((t-CRACK+.15)/.55)
        rivals = [a['pos'] for a in actors(t) if a['who'] == 'hung' or a['who'].startswith('green')]     # bám theo người đang rơi
        mid = tuple(sum(v)/len(rivals) for v in zip(*rivals))
        safe = lead('binh')[0]-2.5
        eye = vlerp((safe+6.0, -8.0, 3.0), (mid[0]+8.0, mid[1]-13.0, mid[2]+3.5), q)
        return eye, vlerp((safe, -.5, 1.2), (mid[0], mid[1], mid[2]+1.0), q), 48
    # 12: lao xuống theo đối thủ đang hô
    p = next(a['pos'] for a in actors(t) if a['who'] == 'hung'); q = ease_out(k*1.25)
    c = (p[0], p[1], max(p[2], RIVER))
    eye = (c[0]+lerp(6.0, 1.6, q), c[1]-lerp(11.0, 5.4, q), c[2]+lerp(5.0, 1.9, q))
    return eye, (c[0], c[1], c[2]+1.35), lerp(48, 42, q)

def camera(t):
    """(mắt, điểm nhìn, góc nhìn) tại giây t; đầu mỗi đoạn máy bay một mạch từ vị trí cũ sang"""
    i, k = seg(t)
    eye, tgt, fov = _shot(i, k, t)
    u = (t-SEG[i])/FLY
    if i == 12 and u < 1:                        # đang bám người rơi: hoà hai góc theo vị trí hiện tại, không để họ lọt khung
        e0, g0, f0 = _shot(11, 1.0, t); q = ease(u)
        eye, tgt, fov = vlerp(e0, eye, q), vlerp(g0, tgt, q), lerp(f0, fov, q)
    elif i > 0 and u < 1:
        e0, g0, f0 = _shot(i-1, 1.0, SEG[i]-1e-3)
        e1, g1, f1 = _shot(i, clamp(FLY/(SEG[i+1]-SEG[i])), SEG[i]+FLY)
        q = ease(u); dist = math.dist(e0, e1); lift = math.sin(math.pi*q)*min(45.0, dist*.16)
        eye = add(vlerp(e0, e1, q), (0, 0, lift)); tgt = vlerp(g0, g1, ease(u*1.15))
        fov = lerp(f0, f1, q)+math.sin(math.pi*q)*min(16.0, dist*.5)
        if t > SEG[i]+FLY*.999: eye, tgt, fov = _shot(i, k, t)
        elif u > .8:
            b = (u-.8)/.2; eb, gb, fb = _shot(i, k, t)
            eye, tgt, fov = vlerp(eye, eb, b), vlerp(tgt, gb, b), lerp(fov, fb, b)
    # máy cầm tay: rung nhẹ liên tục, giật mạnh theo bước dậm và lúc gãy
    wob = (.02*math.sin(t*5.3)+.012*math.sin(t*11.7), .012*math.sin(t*7.1), .018*math.sin(t*6.2+1))
    shake = 0.0
    if i in (5, 8): shake = .10*max(0.0, math.sin(2*math.pi*RUNG*t))**8*(sway_amp(t)/.6)
    for c in (CRACK, CRACK2):
        if 0 <= t-c < .5: shake += .5*(1-(t-c)/.5)*math.sin((t-c)*70)
    scale = math.dist(eye, tgt)/10
    tgt = add(tgt, (0, 0, -.15*math.tan(math.radians(fov)/2)*math.dist(eye, tgt)))     # nhìn thấp hơn: người nằm trên dải phụ đề
    tgt = add(tgt, (wob[0]*scale, wob[1]*scale, wob[2]*scale+shake*scale*.6))
    return eye, tgt, fov

# ---------------------------------------------------------------- phép chiếu (khớp camera Blender)
def basis(eye, tgt):
    f = sub(tgt, eye); n = math.hypot(*f) or 1; f = tuple(v/n for v in f)
    r = (f[1], -f[0], 0.0); n = math.hypot(*r) or 1; r = tuple(v/n for v in r)
    u = (r[1]*f[2]-r[2]*f[1], r[2]*f[0]-r[0]*f[2], r[0]*f[1]-r[1]*f[0])
    return f, r, u

def project(p, eye, tgt, fov):
    """điểm thế giới -> (x, y màn hình, độ sâu, px trên mỗi mét); None nếu ở sau máy"""
    f, r, u = basis(eye, tgt); d = sub(p, eye)
    z = sum(a*b for a, b in zip(d, f))
    if z < .3: return None
    focal = (H/2)/math.tan(math.radians(fov)/2)
    return (W/2+focal*sum(a*b for a, b in zip(d, r))/z, H/2-focal*sum(a*b for a, b in zip(d, u))/z, z, focal/z)
