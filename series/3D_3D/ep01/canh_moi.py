"""Cảnh của bản dài (lời mới ở lines.py). film.py nạp tệp này vào cùng không gian tên, sau các cảnh cũ."""

# ---------------------------------------------------------------- đồ cầm tay, đồ đặt
def group(name, parts):
    e = bpy.data.objects.new(name, None); SC.collection.objects.link(e); e.location = (-900, 0, 0)
    for o in parts: o.parent = e
    return e

def chu(body, size, col='#2a2030'):
    cu = bpy.data.curves.new('chu', 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.font = bpy.data.fonts.load(r'C:\Windows\Fonts\arialbd.ttf', check_existing=True); cu.materials.append(C.mat(col, .9, .3))
    o = bpy.data.objects.new('chu', cu); SC.collection.objects.link(o); o.rotation_euler.x = math.pi/2; return o

def at_(o, loc): o.location = loc; return o

PHONE = group('may', [box('#232028', (.3, .08, .5), (0, 0, 0)), box('#57e0ff', (.22, .02, .38), (0, -.05, 0), line=0, emit=1.2)])
ENVE = group('phongbi', [box('#f2c879', (1.5, .12, .95), (0, 0, 0)), box('#e8352b', (.5, .03, .28), (0, -.08, 0), line=.01), at_(chu('5 TRIỆU', .2, '#ffffff'), (0, -.11, 0))])
MIC = group('mic', [cyl('#3c3a48', .05, .45, (0, 0, -.2)), ball('#8d8896', (.2, .2, .2), (0, 0, .1))])
APRON = group('tapde', [box('#e86f8a', (.66, .06, .62), (0, 0, 0)), box('#c8506e', (.46, .04, .26), (0, -.05, -.08), line=.012)])
PAPER = group('giay', [box('#ffffff', (.7, .05, .55), (0, 0, 0)), ball('#ffd9b0', (.26, .03, .26), (0, -.04, .02), line=.01), ball('#c98a5a', (.13, .04, .1), (0, -.06, 0), line=.006)])
NOTE = group('so', [box('#2f7d4a', (.6, .08, .75), (0, 0, 0)), box('#fdf6e8', (.46, .02, .55), (0, -.06, 0), line=0), at_(chu('NÓI DỐI\n= BAY', .1, '#d8322b'), (0, -.09, 0))])
SIGN = group('bang', [box('#8a5a30', (3.4, .16, 2.2), (0, 0, 0)), box('#fdf6e8', (3.1, .06, 1.9), (0, -.1, 0), line=0), at_(chu('THI NHẢY CAO\nGIẢI NHẤT\n5.000.000 đ', .34), (0, -.15, 0))])
PIG = group('lon', [ball('#e88a6a', (.8, .62, .6), (0, 0, .3)), ball('#f2a58a', (.3, .16, .24), (0, -.34, .3)), box('#5a2a1a', (.22, .06, .03), (0, 0, .62), line=0),
                    *[ball('#e88a6a', (.14, .1, .2), (s*.24, -.1, .62)) for s in (-1, 1)], *[ball(C.INK, (.05, .03, .07), (s*.14, -.3, .42), line=0) for s in (-1, 1)]])
CASE = group('tukinh', [box('#8a5a30', (1.6, 1.0, 1.0), (0, 0, .5)), box('#bfeaff', (1.5, .9, .08), (0, 0, 1.04), line=.012), box('#3a2f6a', (1.0, .4, .5), (0, -.1, 1.35)),
                        box('#57e0ff', (.62, .03, .32), (0, -.32, 1.36), line=0, emit=1.3), ball('#e8352b', (.1, .05, .1), (.4, -.32, 1.36), line=.008),
                        box('#e8352b', (1.3, .1, .36), (0, -.52, .5)), at_(chu('5.000.000 đ', .2, '#ffffff'), (0, -.59, .5))])
ROCKS = [group('da%d' % i, [ball(('#8d8896', '#77727f', '#a19caa')[i % 3], (.42, .36, .3), (0, 0, 0))]) for i in range(7)]
BOWL = group('to', [cyl('#fdf6e8', .2, .16, (0, 0, 0), r2=.27)])
CHOP = group('mieng', [ball('#a8502a', (.24, .2, .14), (0, 0, 0))])
LOOSE += [PHONE, ENVE, MIC, APRON, PAPER, NOTE, SIGN, PIG, CASE, BOWL, CHOP, *ROCKS]

# ---------------------------------------------------------------- sân vận động
def build_stadium(x):
    box('#5fae4a', (44, 34, .2), (x, 0, -.1), line=0, bevel=0); box('#c8603d', (44, 4.6, .02), (x, -.4, .01), line=0, bevel=0)
    for y in (-2.0, -.4, 1.2): box('#fdf6e8', (44, .07, .02), (x, y, .03), line=0, bevel=0)
    for k in range(4):
        box('#c3ccd8', (34, 1.2, .5), (x, 7.0+k*1.2, .4+k*.8), line=.02)
        for i in range(34):
            a, c = x-16.5+i+rnd.uniform(-.2, .2), rnd.choice(['#e84a6f', '#ffd23f', '#4a9fe0', '#2fb59a', '#ff7a1a', '#8a5ac8'])
            ball(c, (.55, .45, .65), (a, 6.9+k*1.2, 1.0+k*.8), line=.02); ball('#fbe6d0', (.42, .4, .4), (a, 6.85+k*1.2, 1.48+k*.8), line=.02)
    for s in (-1, 1):
        box('#3c3a48', (.22, .22, 6.5), (x+s*11, 4.6, 3.25)); box('#3c3a48', (1.5, .16, .16), (x+s*11, 4.6, 6.0))
        box('#fdf6e8', (.14, .14, 2.3), (x+s*2.1, 1.0, 1.15))
    box('#e8352b', (4.2, .07, .07), (x, 1.0, 1.75), line=.015); box('#4a6fd0', (3.6, 1.6, .5), (x, 2.3, .25), bevel=.3)

X['stadium'] = 800
MOOD['stadium'] = ('#ffe9c4', 4.4, 50, '#fff4e6', .6, '#6fbcff')
build_stadium(800)

# ---------------------------------------------------------------- trợ giúp
def phone_at(f, x, y, z): f.put(PHONE, x, y, z, (0, 0, .2))
def rocks(f, pts):
    for o, p in zip(ROCKS, pts): f.put(o, *p)
def post(f, u, z=4.35):
    """bạn lơ lửng ôm cột đèn"""
    f.act('bap', 4.5+.06*math.sin(f.t*3), 3.3, z+.1*math.sin(f.t*2.1), roll=.5*math.sin(f.t*1.5)+1.9, mood='worry', arms=('wide', 'up'), legs=('splay', 'kick'))

# ---------------------------------------------------------------- mở đầu
@shot('yard')
def den3(f):
    u = f.u; hanging(f, u)
    f.act('khang', 1.2, .6, yaw=.35, mood='happy', arms=('down', 'face'), lean=-.12, tilt=.06*math.sin(f.t*9))
    phone_at(f, 1.75, .0, 1.95)
    f.cam((-1.4, -5.6, 1.6), (-.4, -4.6, 1.8), (1.6, 1.0, 2.0), (2.0, 1.2, 2.4), 36)
@shot('yard')
def den4(f):
    u = f.u; hanging(f, u)
    f.cam((3.0, -3.4, 4.0), (4.6, -5.4, 4.4), (3.6, 3.0, 4.3), (3.4, 3.0, 4.1), 46)

# ---------------------------------------------------------------- trước khi mọi chuyện bắt đầu
@shot('yard')
def truoc(f):
    u = f.u
    f.act('bap', lerp(-3.0, 0, u), -.4, yaw=.5*(1-u), mood='happy', dang=None, arms=('down', 'hold') if math.sin(f.t*9) > 0 else ('hold', 'down'), legs=('step', 'back') if math.sin(f.t*9) > 0 else ('back', 'step'))
    f.cam((-2.6, -6.0, .6), (.4, -5.6, .7), (-1.4, -.4, 1.1), (0, -.4, 1.2), 38)
@shot('street')
def truoc2(f):
    u = f.u
    f.put(CASE, 0, .4, 0)
    f.act('bap', -1.75, -.2, yaw=.7, mood='happy', arms=('face', 'face'), lean=.24, turn=-.2)
    f.cam((-.2, -7.2, 2.2), (-.3, -5.0, 1.8), (-.4, .2, 1.4), (-.5, .2, 1.4), 45)
@shot('street')
def gia(f):
    u = f.u
    f.put(CASE, 1.0, .4, 0)
    f.put(PIG, -1.2, -1.0, 0, (0, 0, .2+.12*math.sin(f.t*3)))
    f.act('bap', -2.3, .2, yaw=.35, mood='flat' if u < .5 else 'worry', arms=('down', 'point') if u < .5 else ('shrug', 'shrug'))
    f.cam((-1.0, -7.4, 2.2), (-.4, -6.0, 2.0), (-.4, 0, 1.2), (-.7, 0, 1.2), 46)
@shot('bed')
def gia2(f):
    u = f.u
    f.put(PIG, .9, -.9, 0, (0, 0, -.3))
    f.act('bap', -.6, -.2, yaw=.25, mood='worry', arms=('think', 'down') if u < .55 else ('face', 'face'), turn=.25*math.sin(f.t*2))
    f.cam((0, -5.8, 2.4), (.3, -4.4, 1.6), (.1, -.4, 1.2), (.3, -.6, 1.0), 45)
@shot('yard')
def khang(f):
    u = f.u
    f.act('khang', .8, -.2, yaw=-.3, mood='smug', arms=('hips', 'cheer'), lean=-.1)
    f.put(PHONE, 1.45, -.45, 2.45+.05*math.sin(f.t*5)); PHONE.scale = (1.15, 1.15, 1.15)
    f.act('bap', -1.9, .5, yaw=.8, mood='worry', arms=('back', 'back'))
    f.cam((2.4, -6.2, .8), (.2, -6.0, 1.3), (.2, 0, 1.7), (-.1, 0, 1.7), 42)
@shot('yard')
def khang2(f):
    u = f.u
    f.act('khang', .9, -.3, yaw=-.55, mood='smug', arms=('hips', 'hold'), say=u > .2, tilt=-.09)
    f.put(PHONE, .35, -.85, 1.45); PHONE.scale = (1.1, 1.1, 1.1)
    f.act('bap', -1.2, -.1, yaw=.6, mood='flat' if u < .6 else 'angry', lean=.2, arms=('back', 'back'))
    f.cam((-.4, -6.0, 2.2), (-.1, -4.4, 1.9), (0, 0, 1.6), (.1, -.2, 1.6), 46)
@shot('street')
def na(f):
    u = f.u
    f.act('na', .9, -.2, yaw=-.5, mood='happy', arms=('down', 'wave'))
    f.act('bap', -.9, -.2, yaw=.5, mood='happy', arms=('wave', 'down'))
    f.act('ban1', -4.6, 2.2, yaw=.5, mood='happy', arms=('down', 'point'))
    f.cam((-2.0, -7.6, 2.6), (.2, -5.4, 2.0), (-.3, 0, 1.5), (0, -.2, 1.6), 44)
@shot('kitchen')
def bua(f):
    u = f.u
    k = ease((u-.15)/.4)
    f.act('bap', -1.3, .3, .1, yaw=.55, mood='happy', arms=('down', 'hold'))
    f.act('me', 1.3, 1.0, yaw=-.55, mood='happy', arms=('down', 'point'), lean=.1, say=u > .6)
    f.put(CHOP, lerp(.55, -.55, k), lerp(.2, .1, k), 1.75+math.sin(math.pi*k)*.5)
    f.cam((.6, -6.4, 3.4), (0, -4.8, 2.8), (.1, .4, 1.6), (-.1, .3, 1.6), 46)
@shot('kitchen')
def bua2(f):
    u = f.u
    f.act('me', 1.9, -.7, yaw=-.35, mood='flat', arms=('down', 'down'), lean=.04*math.sin(f.t*5))
    f.put(APRON, 1.72, -1.22, 1.05, (0, .03*math.sin(f.t*6), -.35))
    f.act('bap', -1.8, -.9, yaw=.7, mood='happy', arms=('hold', 'hold'))
    f.cam((.4, -6.4, 2.2), (1.2, -5.6, 1.8), (.4, -.6, 1.5), (1.4, -.8, 1.4), 46, k=ease((u-.2)/.6))

# ---------------------------------------------------------------- thử nghiệm trong phòng
@shot('bed')
def thu(f):
    u = f.u
    f.act('bap', lerp(2.8, 0, ease(u/.6)), -.3, .2*ease((u-.55)/.15), yaw=0 if u > .6 else -1.0, mood='smug', arms=('hips', 'hips'), legs=('step', 'back') if u < .55 else ('stand', 'stand'))
    f.put(ROCK, -900, 0, 0)
    f.cam((-1.6, -6.4, 2.6), (0, -5.2, 1.5), (.4, -.2, 1.3), (0, -.3, 1.4), 42)
@shot('bed')
def thu2(f):
    u = f.u
    f.act('bap', 0, -.4, .2+.5*ease((u-.65)/.25), mood='smug', arms=('cheer', 'hips'), say=u < .5, lean=-.1)
    f.cam((-.6, -5.0, .6), (.3, -4.4, .9), (0, -.4, 1.7), (0, -.4, 2.0), 40)
@shot('bed')
def thu3(f):
    u = f.u
    f.act('bap', 0, -.4, .6+.9*ease((u-.55)/.35), mood='smug' if u < .5 else 'shock', arms=('hold', 'point') if u < .5 else ('wide', 'wide'), say=u < .45)
    f.put(BOOK, -1.1, -.9, .08, (0, 0, .5))
    f.cam((.8, -5.6, 1.4), (-.4, -6.6, 1.6), (0, -.4, 1.9), (0, -.4, 2.6), 40)
@shot('bed')
def thu4(f):
    u = f.u
    f.act('bap', .2*math.sin(f.t*2), -.4, 1.2+.18*math.sin(f.t*2.6), mood='happy', arms=('wide', 'wide'), legs=('dangle', 'kick'), roll=.18*math.sin(f.t*1.9))
    f.cam((2.2, -6.2, 1.2), (.6, -6.6, 2.6), (0, -.4, 2.2), (0, -.4, 2.4), 40)
@shot('bed')
def thu5(f):
    u = f.u
    k = clamp((u-.15)/.3); b = ease((u-.45)/.2)
    z = lerp(.2, 4.6, ease(k))-1.6*b
    f.act('bap', 0, -.3, z, mood='happy' if u < .45 else 'shock', arms=('up', 'up') if u < .45 else ('face', 'face'), legs=('dangle', 'bent'))
    f.cam((0, -9.6, 2.4), (.5, -9.0, 3.2), (0, -.3, 2.8), (0, -.3, 4.0), 36, k=ease(u/.5))
@shot('bed')
def thu6(f):
    u = f.u
    f.act('bap', -.2, -.4, .9+.1*math.sin(f.t*3), yaw=.3 if u < .45 else 1.0, mood='shock' if u < .45 else 'worry', arms=('hold', 'wide'), say=u > .55)
    f.act('me', lerp(6.6, 4.6, ease(u*2.5)), 1.6, yaw=-.9, mood='worry', arms=('hips', 'face'), say=u < .4)
    f.cam((-1.2, -8.2, 2.6), (.6, -7.4, 2.4), (1.4, .4, 1.9), (1.2, .4, 2.0), 40)
@shot('yard')
def tin(f):
    u = f.u
    f.put(SIGN, 0, 1.6, 1.9)
    for j, (who, a, b) in enumerate((('bap', -2.6, -.2), ('ban1', -1.2, -1.0), ('khang', 1.3, -.9), ('na', 2.7, 0))):
        f.act(who, a, b, yaw=math.pi+(.4 if a > 0 else -.4), mood='happy', arms=('down', 'point') if j % 2 else ('down', 'down'))
    f.cam((-3.0, -9.4, 4.0), (-.6, -7.6, 2.8), (0, .8, 1.9), (0, 1.2, 2.0), 42)
@shot('yard')
def tin2(f):
    u = f.u
    f.put(SIGN, 0, .4, 1.9)
    f.act('bap', -2.6, -.6, yaw=.55, mood='shock', arms=('face', 'face'))
    f.cam((0, -6.6, 2.1), (.1, -4.8, 2.0), (-.2, .4, 1.9), (0, .4, 1.9), 46)
@shot('yard')
def tin3(f):
    u = f.u
    f.put(CASE, 1.7, .4, 0)
    f.act('bap', -.7, -.3, hop(f.t, 2.0, .3), yaw=.45, mood='happy', arms=('cheer', 'cheer') if u > .35 else ('think', 'down'), turn=.2)
    f.cam((-1.8, -6.0, 1.4), (.6, -6.4, 2.0), (.3, 0, 1.7), (.4, 0, 1.6), 44)

# ---------------------------------------------------------------- lợi dụng
@shot('gym')
def doi(f):
    u = f.u
    f.act('bap', -.9, -.3, yaw=.45, mood='smug', arms=('hips', 'hips'), lean=-.08)
    f.act('khang', 1.3, -.1, yaw=-.5, mood='flat' if u < .45 else 'angry', arms=('cross', 'cross') if u < .6 else ('hips', 'hips'))
    f.act('thay', 3.6, 2.2, yaw=-.6, mood='happy', arms=('down', 'point'))
    f.cam((-2.2, -6.6, 1.0), (1.8, -5.6, 1.6), (0, 0, 1.6), (.5, 0, 1.6), 42)
@shot('gym')
def doi2(f):
    u = f.u
    f.act('khang', -1.1, -.2, yaw=.55, mood='worry', arms=('shrug', 'shrug'), say=u < .4, lean=.16)
    f.act('bap', 1.1, -.2, .35*ease((u-.75)/.2), yaw=-.55, mood='smug', arms=('down', 'think'), say=.45 < u < .75)
    f.cam((-.5, -5.8, 2.0), (.6, -4.8, 2.1), (0, -.2, 1.6), (.3, -.2, 1.7), 46)
@shot('yard')
def doi3(f):
    u = f.u
    f.act('khang', 0, -.3, yaw=.15, mood='angry' if u < .6 else 'worry', arms=('hold', 'face') if math.sin(f.t*7) > 0 else ('hold', 'hold'), legs=('bent', 'bent'), lean=.1, say=True)
    f.put(BOWL, -.15, -1.0, .75)
    f.act('ban1', -3.0, 1.6, yaw=.7, mood='shock', arms=('down', 'point')); f.act('ban2', 3.0, 1.8, yaw=-.7, mood='shock')
    f.cam((.4, -4.2, 1.4), (-1.2, -7.8, 2.8), (0, -.2, 1.3), (0, .4, 1.3), 42)
@shot('bed')
def tap(f):
    u = f.u
    f.act('bap', 0, -.4, .5+.3*ease(u)+.06*math.sin(f.t*3), yaw=.15*math.sin(f.t), mood='smug', arms=('think', 'hips'), legs=('dangle', 'stand'))
    f.cam((-1.8, -5.4, 2.0), (.8, -4.8, 1.9), (0, -.4, 1.9), (0, -.4, 2.1), 44)
@shot('bed')
def tap2(f):
    u = f.u
    f.act('bap', 1.7, .2, .5, yaw=-.35, mood='happy', arms=('down', 'point'), turn=.1*math.sin(f.t*4))

    f.put(LICH_G, -.6, .38, 2.1)
    f.cam((0, -7.6, 2.6), (.1, -6.2, 2.3), (.3, .4, 1.9), (0, .4, 2.0), 45)
@shot('kitchen')
def tap3(f):
    u = f.u
    f.act('bo', 1.2, .4, yaw=-.55, mood='happy', arms=('wave', 'down'), lean=-.06)
    f.act('bap', -1.1, -.3, .2+.2*ease((u-.6)/.3), yaw=.6, mood='smug', arms=('down', 'wave'), say=u > .25)
    f.cam((-1.4, -7.0, 2.4), (-.4, -5.6, 2.2), (0, 0, 1.7), (.1, 0, 1.8), 45)
@shot('street')
def tap4(f):
    u = f.u
    f.act('thay', 1.1, -.2, yaw=-.5, mood='shock' if u < .5 else 'happy', arms=('hips', 'face') if u > .5 else ('back', 'back'))
    f.act('bap', -1.1, -.2, .25+.1*math.sin(f.t*3), yaw=.6, mood='smug', arms=('down', 'point'), say=u > .25)
    f.cam((1.2, -6.6, 2.0), (-.2, -5.8, 2.2), (0, -.2, 1.7), (.1, -.2, 1.7), 45)
@shot('class')
def tap5(f):
    u = f.u
    f.act('co', -1.1, .1, yaw=.55, mood='flat' if u < .5 else 'shock', arms=('hips', 'hips'))
    f.act('bap', 1.0, -.3, .25+.1*math.sin(f.t*3), yaw=-.55, mood='happy', arms=('hold', 'wave'), say=u > .2, lean=-.08)
    f.act('khang', 3.8, 1.8, yaw=-.3, mood='shock')
    f.cam((-.6, -7.4, 2.8), (.5, -6.0, 2.2), (0, 0, 1.6), (.1, 0, 1.7), 44)
@shot('class')
def tap6(f):
    u = f.u
    f.act('co', -1.4, .2, yaw=.5, mood='smug', arms=('down', 'point'), say=u > .6)
    f.put(PAPER, -.55, -.35, 1.75); PAPER.scale = (1.2, 1.2, 1.2)
    f.act('bap', 1.2, -.2, .7+.14*math.sin(f.t*2.6), yaw=-.4, mood='happy' if u < .6 else 'worry', arms=('wide', 'wide'), legs=('dangle', 'kick'))
    f.cam((1.8, -7.0, 1.6), (-.4, -6.6, 2.2), (0, 0, 1.8), (0, 0, 1.9), 42)
@shot('stadium')
def ro2(f):
    u = f.u
    k = ease(u); x = lerp(-4.0, 3.6, k)
    f.act('bap', x, .8, math.sin(math.pi*k)*2.9, yaw=1.0, mood='happy', arms=('down', 'face'), legs=('step', 'back'), roll=.15*math.sin(f.t*3))
    f.put(CHOP, x+.2, .2, math.sin(math.pi*k)*2.9+1.75); CHOP.scale = (1.7, 1.2, 1.2)
    f.act('thay', -3.6, -1.6, yaw=.7, mood='shock', arms=('wide', 'wide'))
    f.cam((-1.6, -10.5, 1.2), (1.4, -9.6, 2.2), (x*.4, 1.0, 2.0), (x*.4, 1.0, 2.4), 36)

# ---------------------------------------------------------------- nổi tiếng
@shot('yard')
def fan4(f):
    u = f.u
    f.act('co', -1.4, -.1, yaw=.55, mood='happy', arms=('down', 'hold'), say=u < .4)
    f.put(MIC, -.62, -.6, 1.75, (0, .9, 0))
    f.act('bap', .9, -.2, .3+2.1*ease((u-.3)/.65), yaw=-.4, mood='smug' if u < .6 else 'worry', arms=('hips', 'wave') if u < .6 else ('wide', 'wide'), legs=('dangle', 'kick'), say=.3 < u < .75)
    f.act('ban2', -3.4, -.6, yaw=.9, mood='flat', arms=('hold', 'hold')); phone_at(f, -2.75, -1.0, 1.5)
    f.cam((0, -7.4, 1.6), (.4, -8.8, 2.4), (-.2, 0, 1.6), (.3, 0, 2.6), 40)
@shot('street')
def fan3(f):
    u = f.u
    f.act('na', -1.0, -.1, yaw=.55, mood='happy' if u < .4 else 'worry', arms=('down', 'wave') if u < .4 else ('down', 'down'), say=u < .4)
    f.act('bap', lerp(.9, 4.4, ease((u-.55)/.45)), -.1, .45, yaw=-.4 if u < .55 else 1.1, mood='smug', arms=('down', 'wave'), say=.4 < u < .65)
    f.cam((-.6, -6.6, 2.1), (0, -7.6, 2.3), (0, 0, 1.6), (.6, 0, 1.6), 42)
@shot('yard')
def na2(f):
    u = f.u
    f.act('bap', .9, -.2, .75+.07*math.sin(f.t*2.6), yaw=-.5, mood='smug', arms=('hips', 'hips'), legs=('dangle', 'stand'), say=.35 < u < .6)
    f.act('na', -1.1, 0, yaw=.55, mood='worry', arms=('down', 'down'), say=u < .3, turn=0)
    cam_low = ease((u-.6)/.3)
    f.cam((0, -5.8, 2.2), (.7, -3.6, .5), (0, 0, 1.8), (.7, -.2, .6), 46, k=cam_low)
@shot('bed')
def na3(f):
    u = f.u
    f.act('na', .2, .1, yaw=.1 if u < .5 else -.1, mood='worry' if u < .7 else 'happy', arms=('hold', 'point') if u > .55 else ('down', 'down'), legs=('step', 'back') if u < .3 else ('stand', 'stand'), lean=.16 if u > .5 else 0, turn=.15*math.sin(f.t*5) if u > .55 else 0)
    f.put(PAPER, -.05, -.75, 1.2, (-.4, 0, .1))
    f.cam((-1.4, -5.6, 2.2), (.6, -3.6, 2.4), (.2, 0, 1.4), (.1, -.3, 1.3), 46)

# ---------------------------------------------------------------- rắc rối
@shot('class')
def quat3(f):
    u = f.u
    a = f.t*2.2
    f.act('co', -.8, .2, yaw=.25, mood='flat', arms=('down', 'hold'), say=u > .3, turn=0)
    f.put(BOOK, -.2, -.35, 1.45, (1.2, 0, 0))
    f.act('bap', 1.4+math.cos(a)*.5, .6, 3.4+.1*math.sin(a*2), yaw=-.4, mood='worry', arms=('wide', 'wide'), legs=('step', 'back'), roll=.7)
    f.cam((-.4, -8.6, 1.6), (.4, -8.0, 2.0), (.2, .3, 2.5), (.2, .3, 2.6), 36)
@shot('bath')
def tam(f):
    u = f.u
    f.put(BOWL, 0, -.6, .3); BOWL.scale = (4.6, 4.6, 2.8)
    push = math.sin(f.t*3)*.12
    f.act('bap', 0, -.6, 1.0+push+.5*ease((u-.6)/.3), mood='worry', arms=('wide', 'wide'), legs=('bent', 'bent'), roll=.2*math.sin(f.t*2.2))
    f.act('me', 2.4, .2, yaw=-.7, mood='angry' if u < .6 else 'shock', arms=('down', 'point'), lean=.18)
    f.cam((-1.6, -6.4, 2.8), (.6, -6.0, 2.4), (.2, -.4, 1.4), (.4, -.4, 1.7), 44)
@shot('bed')
def ngu(f):
    u = f.u
    f.act('bap', -2.6, .6, 4.5+.05*math.sin(f.t*2), mood='flat' if u < .5 else 'worry', arms=('wide', 'face'), legs=('splay', 'bent'), roll=1.5, pitch=-.2)
    f.put(ROCK, -900, 0, 0)
    f.cam((-3.4, -7.6, 1.6), (-2.0, -6.0, 3.4), (-2.6, .6, 3.6), (-2.6, .6, 4.6), 40)
@shot('kitchen')
def ngon2(f):
    u = f.u
    family(f, 'smug' if u > .45 else 'flat', me='happy', bo='happy', bap_say=u < .5, bap_pose=('down', 'wave') if u < .55 else ('wide', 'wide'))
    BAY_LEN = ease((u-.6)/.3)
    P['bap']['root'].location.z += .5*BAY_LEN
    f.cam((.6, -6.8, 3.0), (-.2, -5.4, 2.6), (0, 1.4, 1.8), (0, 1.6, 2.1), 46)

# ---------------------------------------------------------------- Khang giăng bẫy
@shot('class')
def nghingo(f):
    u = f.u
    f.act('khang', .9, -.5, yaw=-.35 if u < .5 else .0, mood='flat' if u < .5 else 'smug', arms=('think', 'down'), lean=-.05, turn=.4*math.sin(f.t*1.4))
    f.act('bap', -3.2, 1.4, .4+.1*math.sin(f.t*3), yaw=.6, mood='happy', arms=('down', 'wave'))
    f.cam((-.8, -7.8, 2.2), (1.3, -4.4, 2.1), (-.5, .2, 1.6), (.8, -.5, 1.8), 46)
@shot('class')
def nghingo2(f):
    u = f.u
    f.act('khang', 2.3, -.6, yaw=-.75, mood='shock' if u > .4 else 'flat', arms=('down', 'point'), lean=.12)
    f.act('bap', -.7, -.2, .15+.45*ease((u-.55)/.2), yaw=.3, mood='smug', arms=('hold', 'down'), say=.35 < u < .55)
    for i, o in enumerate(ROCKS[:3]):
        k = clamp((u-.08-i*.1)/.18)
        f.put(o, -.3+i*.35, -.75, lerp(1.4, .16, k*k))
    f.cam((-.8, -6.0, .9), (.6, -6.8, 1.5), (0, -.3, 1.2), (.4, -.3, 1.5), 42)
@shot('class')
def nghingo3(f):
    u = f.u
    f.act('khang', .7, -.2, yaw=-.15, mood='smug', arms=('hold', 'point') if u < .6 else ('hold', 'face'), lean=.08, say=u > .7)
    f.put(NOTE, -.1, -1.1, 1.5, (.1, 0, -.15)); NOTE.scale = (1.3, 1.3, 1.3)
    f.cam((-.6, -5.8, 2.2), (-.2, -4.2, 1.9), (.1, -.5, 1.5), (0, -.8, 1.4), 50)
@shot('stadium')
def bay(f):
    u = f.u
    f.act('khang', lerp(-4.2, -1.1, ease(u/.55)), -1.0, yaw=.6, mood='happy', arms=('hips', 'hold'), legs=('step', 'back') if u < .5 else ('stand', 'stand'), say=u > .55)
    f.act('bap', 1.0, -1.0, .5+.08*math.sin(f.t*3), yaw=-.5, mood='flat', arms=('down', 'down'))
    f.cam((-3.2, -7.6, 1.8), (.2, -6.2, 2.0), (-1.0, -.9, 1.5), (0, -1.0, 1.7), 42)
@shot('stadium')
def bay2(f):
    u = f.u
    f.act('khang', -1.1, -1.0, yaw=.6, mood='smug', arms=('hips', 'hips'))
    f.act('bap', 1.0, -1.0, .5+.06*math.sin(f.t*9), yaw=-.3 if u < .4 else .6, mood='worry' if u < .45 else 'happy', arms=('down', 'wave'), say=u > .4, legs=('step', 'back'))
    f.cam((.2, -5.6, 2.0), (.8, -4.6, 2.1), (.2, -1.0, 1.7), (.6, -1.0, 1.8), 46)
@shot('stadium')
def bay3(f):
    u = f.u
    f.act('khang', -.6, -1.4, yaw=.1, mood='smug', arms=('cross', 'cross'), lean=-.06, tilt=.08*math.sin(f.t*11) if u > .45 else 0, say=u > .45)
    f.act('bap', 2.0, .6, .6+1.0*ease(u), yaw=1.4, mood='flat', arms=('wide', 'down'), legs=('dangle', 'back'))
    f.cam((-1.6, -5.4, 1.2), (-.9, -4.4, 1.5), (0, -1.0, 1.7), (-.3, -1.2, 1.7), 46)

# ---------------------------------------------------------------- chung kết
@shot('stadium')
def chung(f):
    u = f.u
    f.put(ENVE, .0, -.2, 2.3+.1*math.sin(f.t*2), (0, .04*math.sin(f.t), 0)); ENVE.scale = (1.7, 1.7, 1.7)
    f.act('thay', 2.6, -.2, yaw=-.5, mood='happy', arms=('down', 'point'), say=True)
    f.cam((-6.0, -15.0, 7.0), (-.8, -8.6, 2.8), (0, 3.0, 1.8), (.2, 0, 2.0), 34, k=ease(u/.75))
@shot('stadium')
def chung2(f):
    u = f.u
    k = clamp((u-.1)/.45); x = lerp(-4.2, 3.0, k)
    f.act('khang', x, 1.0, math.sin(math.pi*k)*1.6, yaw=1.1, mood='angry' if k < 1 else 'smug', arms=('wide', 'wide') if 0 < k < 1 else ('hips', 'hips'), legs=('step', 'back') if 0 < k < 1 else ('stand', 'stand'), lean=.2 if 0 < k < 1 else 0)
    f.act('thay', -3.8, -1.6, yaw=.7, mood='flat' if u < .6 else 'happy', arms=('hold', 'hold'))
    f.act('bap', 4.4, -1.4, .5+.08*math.sin(f.t*3), yaw=-.8, mood='smug', arms=('hips', 'hips'))
    f.cam((-.6, -10.0, 1.6), (.4, -9.0, 2.0), (0, .6, 1.5), (.3, .6, 1.5), 38)
@shot('stadium')
def chung3(f):
    u = f.u
    k = ease((u-.2)/.75); x = lerp(-3.0, 3.0, k)
    f.act('bap', x, 1.0, .1+k*7.2, yaw=.8, mood='happy', arms=('up', 'wide'), legs=('step', 'back'), roll=.2*math.sin(f.t*3))
    f.act('khang', -3.8, -1.2, yaw=.6, mood='shock', arms=('down', 'down'))
    f.cam((0, -13.5, .8), (.8, -15.0, 2.4), (-1.0, 1.0, 1.8), (x*.3, 1.0, 1.4+k*4.6), 32)
@shot('stadium')
def chung4(f):
    u = f.u
    k = ease(u/.35)
    f.act('bap', 0, -1.0, 4.0*(1-k)+.2, mood='happy', arms=('cheer', 'cheer'), legs=('bent', 'bent') if k < 1 else ('stand', 'stand'))
    for j, (who, a, b) in enumerate((('na', -2.0, -.4), ('ban1', 2.0, -.3), ('thay', -3.6, .8), ('ban2', 3.6, .9))):
        f.act(who, a, b, hop(f.t+j*.27, 2.2, .45)*k, yaw=.55 if a < 0 else -.55, mood='happy', arms=('up', 'up'))
    f.cam((-3.0, -8.6, 1.0), (1.6, -8.8, 2.6), (0, -.4, 2.6), (0, -.4, 1.7), 36)

def interview(f, u, bap_z=.2, **kw):
    """anh dẫn chương trình chìa micro, Khang đứng sau lưng"""
    f.act('thay', -1.5, -.6, yaw=.6, mood=kw.get('mc', 'happy'), arms=('down', 'hold'), say=kw.get('mc_say', False))
    f.act('bap', 1.1, -.9, bap_z, yaw=-.55, mood=kw.get('me', 'happy'), arms=kw.get('arms', ('down', 'down')), say=kw.get('say', False))

@shot('stadium')
def mic(f):
    u = f.u
    interview(f, u, me='happy' if u < .55 else 'shock', mc_say=u < .4)
    f.put(MIC, -.55, -1.2, 1.75, (0, .9, 0))
    k = ease((u-.5)/.3)
    f.act('khang', lerp(-5.0, -2.5, k), .2, yaw=.4, mood='smug', arms=('hips', 'hips'))
    f.cam((.4, -6.4, 2.0), (-.6, -7.0, 2.3), (.1, -.7, 1.7), (-.7, -.4, 1.8), 45, k=k)
@shot('stadium')
def mic2(f):
    u = f.u
    f.act('khang', -.9, -.8, yaw=.55, mood='angry' if u > .35 else 'smug', arms=('point', 'face'), say=u > .35, lean=.14)
    f.put(MIC, -.35, -1.55, 1.3, (0, .7, 0))
    f.act('bap', 1.3, -.9, .2, yaw=-.55, mood='shock'); f.act('thay', -3.0, .4, yaw=.5, mood='shock', arms=('wide', 'down'))
    f.cam((-.2, -7.0, 1.6), (.4, -4.8, 1.8), (-.2, -.8, 1.6), (.1, -.9, 1.7), 45)
@shot('stadium')
def mic3(f):
    u = f.u
    f.act('bap', .2, -1.0, .2, yaw=0, mood='worry', turn=-.5*ease((u-.45)/.25))
    f.put(ENVE, -1.9, -1.0, 1.5, (0, 0, .25)); ENVE.scale = (.9, .9, .9)
    f.act('co', -3.2, -.6, yaw=.7, mood='flat', arms=('down', 'hold'))
    f.cam((.2, -5.2, 1.9), (-.6, -4.4, 1.8), (.1, -1.0, 1.7), (-.8, -1.0, 1.6), 48)
@shot('stadium')
def mic4(f):
    u = f.u
    f.act('bap', 0, -1.0, .2+.9*ease((u-.65)/.3), yaw=-.15, mood='smug' if u < .65 else 'shock', say=.25 < u < .55, arms=('down', 'down') if u < .65 else ('wide', 'wide'))
    f.put(MIC, -.55, -1.6, 1.75, (0, .9, 0))
    f.cam((0, -4.2, 1.9), (0, -5.4, 2.2), (0, -1.0, 1.75), (0, -1.0, 2.2), 50)
@shot('stadium')
def mic5(f):
    u = f.u
    z = .5+5.5*ease(u)**1.6
    f.act('bap', 0, -1.0, z, mood='shock', arms=('down', 'up'), legs=('dangle', 'kick'), roll=.25*math.sin(f.t*2.4))
    f.put(SLIPPER, -.35, -1.0, max(.06, 1.0-2.6*u), (0, .3, .4))
    f.act('thay', -2.6, .2, yaw=.5, mood='shock', arms=('wide', 'wide')); f.act('na', 2.6, 0, yaw=-.5, mood='shock', arms=('down', 'up'))
    f.cam((.6, -9.4, .6), (1.0, -11.0, 1.4), (0, -.8, 1.5), (0, -.8, 1.4+z*.75), 34)
@shot('stadium')
def mic6(f):
    u = f.u
    f.act('khang', -1.6, -1.2, yaw=.4, mood='smug', arms=('face', 'point'), say=u < .4, lean=-.2)
    f.act('bap', .9, -.6, 2.6+.2*ease(u)+.1*math.sin(f.t*3), yaw=-.3, mood='shock' if u < .7 else 'worry', arms=('face', 'face') if u > .55 else ('wide', 'wide'), legs=('dangle', 'kick'), say=.4 < u < .55)
    f.cam((0, -8.4, 1.4), (.3, -6.8, 2.6), (-.2, -.8, 2.2), (.4, -.7, 3.0), 40)
@shot('yard')
def mic7(f):
    u = f.u
    k = ease(u/.8); x = lerp(-9.0, 4.5, k); z = 3.2+2.4*math.sin(math.pi*k*.9)
    f.act('bap', x, 3.2, z, yaw=1.0, mood='shock', arms=('wide', 'wide') if u < .75 else ('up', 'wide'), legs=('splay', 'step'), roll=(1-k)*math.pi*4+1.6*k)
    f.act('ban1', -2.0, .2, yaw=.3, mood='shock', arms=('down', 'point'))
    f.cam((-1.0, -12.5, 1.6), (3.0, -10.5, 2.4), (x*.7, 3.0, z*.8), (x*.6+1.6, 3.0, 3.6), 34)

# ---------------------------------------------------------------- quay về cột đèn
@shot('yard')
def cot(f):
    u = f.u; post(f, u)
    f.act('me', lerp(-1.0, 2.6, ease(u/.65)), 2.0, yaw=.55, mood='angry', arms=('hips', 'up'), legs=('step', 'back') if u < .65 else ('stand', 'stand'))
    f.put(SLIPPER, lerp(-1.0, 2.6, ease(u/.65))+.75, 1.6, 2.75, (0, -.5, .3))
    f.cam((-2.0, -7.6, 1.2), (1.6, -7.0, 1.6), (1.8, 2.4, 2.2), (3.6, 2.8, 2.8), 38)
@shot('yard')
def cot2(f):
    u = f.u
    x = lerp(3.4, -2.4, ease(u))
    f.act('me', x-1.5, .2, yaw=-1.1, mood='flat', arms=('down', 'back'), legs=('step', 'back') if math.sin(f.t*8) > 0 else ('back', 'step'), lean=.14)
    f.act('bap', x+1.1, .3, 2.7+.16*math.sin(f.t*3), yaw=-.5, mood='worry', arms=('wide', 'hold'), legs=('dangle', 'kick'), roll=.22*math.sin(f.t*2))
    a, b = Vector((X['yard']+x-1.1, .2, 1.3)), Vector((X['yard']+x+1.0, .3, 3.4))
    C.set_limb(ROPE, a, (a+b)/2+Vector((0, 0, -.35)), b); ROPE.hide_render = False
    f.cam((-.4, -8.8, 1.6), (-1.6, -8.6, 2.0), (1.6, .2, 2.0), (-1.8, .2, 2.0), 40)
@shot('stadium')
def cot3(f):
    u = f.u
    f.act('thay', -.7, -1.0, yaw=.35, mood='flat', arms=('hold', 'hold'), say=u > .45, turn=-.1)
    f.put(ENVE, -.45, -1.8, 1.35, (0, 0, .1)); ENVE.scale = (.85, .85, .85)
    f.act('bap', 1.6, -.9, 1.1+.14*math.sin(f.t*2.6), yaw=-.5, mood='worry', arms=('wide', 'wide'), legs=('dangle', 'kick'))
    f.cam((-.4, -7.4, 1.6), (.6, -6.6, 2.0), (.3, -1.0, 1.7), (.4, -1.0, 1.8), 42)
@shot('bed')
def cot4(f):
    u = f.u
    f.act('khang', -.9, -.3, yaw=.45, mood='happy', arms=('down', 'hold'), tilt=.06*math.sin(f.t*9))
    f.put(PHONE, -.05, -1.0, 1.55); PHONE.scale = (2.6, 2.6, 2.6)
    f.cam((.4, -5.8, 1.8), (.1, -3.2, 1.7), (-.2, -.5, 1.6), (0, -.9, 1.55), 48)
@shot('kitchen')
def cot5(f):
    u = f.u
    f.act('me', -1.3, -.3, yaw=.6, mood='worry', arms=('down', 'hold'), say=u < .45, lean=.1)
    f.act('bap', 1.2, -.4, .6+.5*ease((u-.75)/.2), yaw=-.55, mood='happy' if u > .55 else 'worry', say=u > .5, arms=('wide', 'wide'), legs=('dangle', 'stand'))
    f.cam((-.4, -6.8, 2.4), (.5, -5.4, 2.1), (0, -.3, 1.7), (.2, -.3, 1.9), 44)
@shot('kitchen')
def cot6(f):
    u = f.u
    f.act('bap', 0, -.8, 2.6+.2*ease(u)+.12*math.sin(f.t*2.4), mood='worry', arms=('wide', 'wide'), legs=('dangle', 'kick'), roll=.3*math.sin(f.t*1.6))
    f.act('me', lerp(-.6, 2.8, ease((u-.3)/.45)), 1.7, yaw=.9 if u < .75 else -.3, mood='worry', arms=('up', 'down'), legs=('step', 'back') if .3 < u < .75 else ('stand', 'stand'))
    f.cam((-2.0, -7.8, 1.4), (.8, -7.4, 1.8), (0, 0, 2.6), (.4, 0, 2.8), 38)

# ---------------------------------------------------------------- sinh nhật, bức tranh
@shot('party')
def sinhnhat2(f):
    u = f.u
    f.act('na', lerp(-3.2, -.9, ease(u/.6)), .1, yaw=.55, mood='happy', arms=('hold', 'hold'), legs=('step', 'back') if u < .6 else ('stand', 'stand'))
    f.put(BOWL, lerp(-2.9, -.55, ease(u/.6)), -.55, 1.45)
    f.put(CHOP, lerp(-2.9, -.55, ease(u/.6)), -.6, 1.68); CHOP.scale = (2.4, 2.0, 2.0)
    f.act('bap', 1.2, -.1, .45+.07*math.sin(f.t*2.6), yaw=-.55, mood='flat' if u < .7 else 'worry', arms=('down', 'down'), legs=('dangle', 'stand'))
    f.cam((-1.8, -6.6, 2.4), (.4, -5.4, 2.1), (-.3, 0, 1.5), (.1, 0, 1.6), 44)
@shot('party')
def nghi2(f):
    u = f.u
    f.put(PAINT, 0, -.3, 1.9, (0, 0, 0)); PAINT.scale = (1.0, 1.0, 1.0)
    f.act('bap', -2.1, .1, yaw=.5, mood='happy', arms=('down', 'down'))
    f.act('na', 2.1, .1, yaw=-.5, mood='happy', arms=('down', 'down'))
    f.cam((.6, -7.4, 2.2), (0, -4.6, 1.9), (0, 0, 1.7), (0, -.3, 1.9), 45)
@shot('party')
def yen3(f):
    u = f.u
    f.act('bap', .9, -.1, .2*(1-ease((u-.3)/.3)), yaw=-.45, mood='happy' if u < .35 else 'shock', arms=('down', 'down') if u < .35 else ('wide', 'wide'))
    f.act('na', -1.0, .1, yaw=.5, mood='happy' if u < .45 else 'shock', arms=('down', 'up'))
    present(f, y=-.4)
    f.cam((.2, -5.4, 1.0), (1.2, -4.2, .6), (.2, 0, 1.3), (.8, -.1, .9), 45, k=ease((u-.2)/.4))

# ---------------------------------------------------------------- nặng lại
@shot('class')
def nang5(f):
    u = f.u
    f.act('thay', -1.3, .2, yaw=.55, mood='flat' if u < .6 else 'shock', arms=('cross', 'cross') if u < .6 else ('wide', 'wide'))
    f.act('co', -3.2, .9, yaw=.6, mood='flat', arms=('hips', 'hips'))
    f.act('bap', 1.0, -.2, yaw=-.55, mood='worry' if u < .7 else 'happy', arms=('down', 'point') if u < .6 else ('hold', 'hold'), say=u < .6)
    f.cam((.4, -7.6, 2.8), (-.3, -6.2, 2.2), (-.2, 0, 1.6), (0, 0, 1.5), 44)
@shot('yard')
def nang6(f):
    u = f.u
    f.act('bap', -.9, -.2, yaw=.55, mood='angry' if u < .55 else 'happy', arms=('hips', 'hips') if u < .55 else ('down', 'wave'), say=True, lean=.06)
    f.act('khang', 1.1, -.1, yaw=-.55, mood='worry' if u < .6 else 'shock', arms=('cross', 'cross') if u < .6 else ('down', 'down'))
    f.cam((-1.0, -6.6, 1.8), (.6, -5.4, 2.0), (0, -.1, 1.6), (.3, -.1, 1.6), 44)
@shot('yard')
def nang7(f):
    u = f.u
    f.act('khang', .2, -.3, yaw=-.35, mood='worry' if u < .72 else 'happy', arms=('down', 'down') if u < .72 else ('down', 'face'), say=.35 < u < .55, turn=0, tilt=.08)
    f.act('bap', -1.9, .3, yaw=.7, mood='happy')
    f.cam((-.2, -5.4, 2.0), (.2, -3.8, 1.9), (0, -.3, 1.7), (.15, -.3, 1.8), 50)

# ---------------------------------------------------------------- cú lật: mẹ
@shot('kitchen')
def me(f):
    u = f.u
    f.act('me', 1.3, -.6, yaw=.2 if u < .6 else -.2, mood='flat' if u < .6 else 'shock', arms=('hold', 'hold') if u < .6 else ('wide', 'wide'), lean=.1 if u < .6 else -.1)
    f.put(APRON, 1.33, -1.12, 1.05, (0, .25*ease((u-.5)/.3)*math.sin(f.t*14), 0))
    f.act('bap', -2.4, .4, yaw=.8, mood='happy', arms=('hold', 'hold'))
    f.cam((-1.2, -7.6, 2.8), (.2, -6.0, 2.2), (0, -.2, 1.6), (.5, -.4, 1.5), 44)
@shot('kitchen')
def me2(f):
    u = f.u
    k = clamp((u-.2)/.3)
    f.act('me', 1.3, -.6, mood='shock', arms=('wide', 'wide'))
    f.put(APRON, lerp(1.33, .9, k), lerp(-1.12, -1.6, k), lerp(1.05, .06, k*k), (math.pi/2*k, 0, .3*k))
    f.cam((.4, -5.2, 1.8), (.6, -4.4, .9), (1.2, -.9, 1.3), (1.0, -1.5, .25), 45, k=ease(u/.5))
@shot('kitchen')
def me3(f):
    u = f.u
    f.put(APRON, .2, -1.5, .06, (math.pi/2, 0, .3))
    for i, o in enumerate(ROCKS):
        k = ease((u-.05-i*.05)/.3); a = i*2.4
        f.put(o, lerp(.2, .2+math.cos(a)*(.5+i*.12), k), lerp(-1.5, -1.6+math.sin(a)*.45, k), .14+math.sin(math.pi*k)*.5)
    f.act('bap', -1.9, -1.0, yaw=.8, mood='shock', arms=('face', 'face'), lean=.2)
    f.cam((.8, -6.2, 3.2), (.2, -4.6, 1.8), (-.2, -1.3, .8), (0, -1.5, .4), 45)
@shot('kitchen')
def me4(f):
    u = f.u
    f.act('me', 1.2, -.6, .1+1.3*ease(u)+.06*math.sin(f.t*2.4), mood='worry', arms=('wide', 'wide'), legs=('dangle', 'stand'))
    f.act('bap', -1.3, -.8, yaw=.7, mood='shock', arms=('down', 'up'))
    f.cam((0, -6.6, .7), (-.3, -7.4, 1.4), (.2, -.6, 1.4), (.2, -.6, 2.2), 40)
@shot('kitchen')
def me5(f):
    u = f.u
    f.act('me', .2, -.6, .5+.6*ease(u), mood='happy', arms=('down', 'wave') if int(u*5) % 2 == 0 else ('shrug', 'shrug'), say=True, tilt=.08*math.sin(f.t*2))
    f.cam((-.9, -5.6, 2.4), (.7, -4.6, 2.2), (.2, -.6, 2.0), (.2, -.6, 2.4), 46)
@shot('kitchen')
def me6(f):
    u = f.u
    f.act('me', .9, 1.0, .9+.14*math.sin(f.t*1.6), yaw=math.pi-.5, mood='worry', arms=('hold', 'hold'), legs=('dangle', 'stand'))
    f.act('bap', -2.6, -1.4, yaw=-2.5, mood='worry', arms=('down', 'down'))
    f.cam((-3.6, -7.4, 3.0), (-2.4, -5.6, 2.6), (-.2, .4, 1.8), (.2, .6, 2.1), 42)
@shot('kitchen')
def me7(f):
    u = f.u
    f.act('me', .7, -.5, .95+.06*math.sin(f.t*2), mood='shock' if u < .6 else 'worry', arms=('wide', 'wide'), legs=('dangle', 'stand'))
    f.act('bap', -.35, -.9, ease(u/.3)*.25, yaw=.55, mood='worry', arms=('down', 'up'), say=u > .55, lean=-.12)
    f.cam((-1.0, -8.4, 1.6), (-.4, -7.2, 1.9), (.2, -.7, 2.0), (.2, -.7, 2.1), 40)
@shot('kitchen')
def me8(f):
    u = f.u
    f.act('me', .7, -.5, .95+.05*math.sin(f.t*2), yaw=-.3, mood='happy' if u < .35 else 'worry', turn=.35*math.sin(f.t*9) if u < .3 else 0, arms=('wide', 'down'), legs=('dangle', 'stand'))
    f.act('bap', -.35, -.9, .25, yaw=.55, mood='angry' if u > .4 else 'worry', arms=('down', 'up'), say=u > .55)
    f.cam((-.8, -8.0, 1.8), (-.2, -6.6, 2.0), (.1, -.7, 2.0), (.1, -.7, 2.2), 40)
@shot('kitchen')
def me9(f):
    u = f.u
    f.act('me', .5, -.6, .95+.03*math.sin(f.t*1.5), yaw=-.2, mood='worry', turn=0, tilt=.1, say=u > .7)
    f.cam((0, -5.6, 2.8), (.2, -4.2, 2.85), (.5, -.6, 2.8), (.5, -.6, 2.85), 52)
@shot('kitchen')
def me10(f):
    u = f.u
    f.act('me', .7, -.5, .95-.7*ease((u-.2)/.6), yaw=-.3, mood='worry' if u < .5 else 'happy', arms=('down', 'hold'), legs=('dangle', 'stand'))
    f.act('bap', -.45, -.9, .25, yaw=.55, mood='happy', arms=('down', 'up'))
    f.cam((.6, -6.0, .5), (.2, -6.6, 1.1), (.2, -.7, 1.3), (.2, -.7, 1.3), 42)
@shot('kitchen')
def me11(f):
    u = f.u
    family(f, 'happy', me='happy', bo='happy', bap_pose=('down', 'hold'), me_pose=('hold', 'down'))
    k = ease((u-.2)/.4)
    f.put(CHOP, -.12-.75*k, 1.0, 1.45+math.sin(math.pi*k)*.45)
    f.put(BOWL, .12+.0*k, 1.0, 1.36)
    f.cam((0, -4.4, 3.2), (0, -7.4, 3.4), (0, 1.1, 1.6), (0, 1.3, 1.8), 44)
@shot('bed')
def het(f):
    u = f.u
    f.put(CASE, 2.4, 1.0, 0)
    f.put(PIG, .2, -.7, 0, (0, 0, -.2+.1*math.sin(f.t*3)))
    f.act('bap', -1.4, -.2, yaw=.45, mood='happy', arms=('down', 'point') if u < .6 else ('shrug', 'shrug'))
    f.act('na', -3.0, .4, yaw=.6, mood='happy', arms=('down', 'wave'))
    f.cam((-.2, -5.6, 1.6), (-.4, -8.8, 3.0), (.2, -.4, .9), (0, .2, 1.3), 42, k=ease((u-.3)/.6))

# lịch tập dán trên tường (cảnh tap2) và dây phơi (cảnh cot2)
LICH_G = group('lich', [box('#fdf6e8', (2.3, .08, 1.7), (0, 0, 0)), at_(chu('LỊCH TẬP\n6h  khen bố ngáy hay\n7h  khen bác bảo vệ trẻ\n9h  mong được kiểm tra', .18), (0, -.07, 0))])
LICH = [LICH_G]
LOOSE.append(LICH_G)
ROPE = C.limb('#f2c879', .045, None)
LOOSE.append(ROPE)
