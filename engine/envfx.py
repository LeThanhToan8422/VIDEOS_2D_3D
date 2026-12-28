"""Hieu ung MOI TRUONG (muc 5 lo trinh): nen khong con 'dong bang'.
apply(S, t, bg) them cac lop man hinh (duoi HUD): bui/phan hoa troi theo gio, la bay (ngoai troi), tia nang quet, co tien canh lay theo gio co thi sai theo camera.
Khong phu thuoc tung tap: tu chon theo ten bg. Tat: S['no_env']=True hoac cfg['env']=False."""
import math, random, cairo

W, H = 1920, 1080

# bg -> (mood, grass, leaves)
MOOD = dict(
    ngu_hanh_son=('sunset', True, 'ember'), mountain_road=('day', True, 'leaf'), foothill=('day', True, 'leaf'), village=('day', True, 'leaf'),
    forest=('forest', True, 'leaf'), forest_deep=('forest', True, 'leaf'), riverbank=('day', True, 'leaf'), lake=('day', True, 'leaf'),
    lang_tieu=('day', True, 'leaf'), tich_loi=('day', True, 'leaf'), courtyard=('day', False, 'leaf'),
    cave=('cave', False, None), ancient_cave=('cave', False, None), bone_cave=('cave', False, None), mine_pit=('cave', False, None), heifeng=('cave', False, None),
    shop=('indoor', False, None), tea_house=('indoor', False, None), inn_room=('indoor', False, None), ox_hall=('indoor', False, None),
    market=('indoor', False, None), hoa_van=('indoor', False, None), alley=('indoor', False, None), heaven_room=('indoor', False, None),
)
PAL = dict(  # mau bui, mau co tien canh, mau la
    sunset=dict(mote=(1.0, .78, .42), grass=(.16, .08, .05), leaf=[(1, .55, .2), (1, .75, .3), (.95, .4, .15)], ray=(1, .72, .35, .07)),
    day=dict(mote=(1.0, .98, .8), grass=(.07, .22, .08), leaf=[(.45, .75, .25), (.85, .75, .25), (.6, .85, .35)], ray=(1, .98, .8, .06)),
    forest=dict(mote=(.85, 1.0, .75), grass=(.04, .15, .07), leaf=[(.35, .65, .2), (.6, .8, .3), (.8, .7, .2)], ray=(.9, 1, .7, .08)),
    cave=dict(mote=(.7, .85, 1.0), grass=None, leaf=[], ray=None),
    indoor=dict(mote=(1.0, .88, .6), grass=None, leaf=[], ray=None),
)


def _soft(cr, x, y, r, c, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, c[0], c[1], c[2], a); g.add_color_stop_rgba(.55, c[0], c[1], c[2], a*.55); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    cr.set_source(g); cr.arc(x, y, r, 0, math.tau); cr.fill()


def _wind(t):
    return .6+.4*math.sin(t*.55)+.25*math.sin(t*1.7+1.3)   # gio giat nhe


def _motes(cr, t, focus, zoom, pal, n, seed):
    rnd = random.Random(seed); c = pal['mote']; w = _wind(t)
    for i in range(n):
        near = rnd.random(); x0 = rnd.random()*W; y0 = rnd.random()*H; sp = 8+30*near; ph = rnd.random()*6.28; r = 3+13*near*near
        par = .35+.9*near          # lop gan troi theo camera nhanh hon
        x = (x0+t*sp*(.6+.7*w)+math.sin(t*.7+ph)*30-focus[0]*zoom*par) % (W+80)-40
        y = (y0-t*sp*.18+math.cos(t*.9+ph)*22+focus[1]*zoom*par*.25) % (H+80)-40
        a = (.16+.34*near)*(.6+.4*math.sin(t*1.9+ph))
        _soft(cr, x, y, r*(1+.15*zoom), c, a)


def _leaves(cr, t, focus, zoom, pal, kind, seed):
    rnd = random.Random(seed+99); w = _wind(t)
    for i in range(7 if kind == 'leaf' else 12):
        x0 = rnd.random()*W; y0 = rnd.random()*H; sp = 60+90*rnd.random(); ph = rnd.random()*6.28; L = 11+10*rnd.random(); col = rnd.choice(pal['leaf'] or [(1, .6, .2)])
        x = (x0+t*sp*(.5+.8*w)-focus[0]*zoom*.8) % (W+160)-80
        fall = 40*rnd.random()+25 if kind == 'leaf' else -35
        y = (y0+t*fall+math.sin(t*2.1+ph)*40-focus[1]*zoom*.15) % (H+160)-80
        ang = t*(1.8+rnd.random()*2)+ph
        cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(1, .45+.55*abs(math.cos(t*2.4+ph)))
        if kind == 'leaf':
            cr.new_path(); cr.move_to(-L, 0); cr.curve_to(-L*.4, -L*.7, L*.4, -L*.7, L, 0); cr.curve_to(L*.4, L*.7, -L*.4, L*.7, -L, 0)
            cr.set_source_rgba(col[0], col[1], col[2], .85); cr.fill_preserve(); cr.set_source_rgba(.1, .2, .05, .7); cr.set_line_width(1.6); cr.stroke()
        else:   # tan lua/tro bay len, sang
            cr.arc(0, 0, L*.22, 0, math.tau); cr.set_source_rgba(col[0], col[1], col[2], .9*(.5+.5*math.sin(t*5+ph))); cr.fill()
        cr.restore()


def _rays(cr, t, pal, focus, zoom):
    c = pal['ray']
    if not c: return
    for k in range(4):
        x = (180+k*470-focus[0]*zoom*.12+math.sin(t*.35+k*1.7)*60) % (W+400)-200; wd = 90+60*((k*37) % 3)
        a = c[3]*(.55+.45*math.sin(t*.8+k*2.1))
        g = cairo.LinearGradient(x, 0, x+260, H); g.add_color_stop_rgba(0, c[0], c[1], c[2], a); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
        cr.set_source(g); cr.move_to(x, 0); cr.line_to(x+wd, 0); cr.line_to(x+wd+330, H*.75); cr.line_to(x+300, H*.75); cr.close_path(); cr.fill()


def _grass(cr, t, focus, zoom, pal, seed):
    col = pal['grass']; w = _wind(t); par = 1.25
    step = 17; off = (-focus[0]*zoom*par) % step
    n = int(W/step)+3
    for i in range(n):
        gx = i*step-off; idx = int(round((gx+focus[0]*zoom*par)/step)); rr = random.Random(idx*7919+seed)
        hgt = 55+75*rr.random()*(1.0+.12*(zoom-1.0)); sw = (.18+.16*math.sin(t*1.5+idx*.37))*w+.06*math.sin(t*3.1+idx)
        tipx = gx+sw*hgt; tipy = H-hgt
        cr.new_path(); cr.move_to(gx-7, H+2); cr.curve_to(gx-3, H-hgt*.5, gx+sw*hgt*.35, H-hgt*.8, tipx, tipy); cr.curve_to(gx+sw*hgt*.35+4, H-hgt*.7, gx+4, H-hgt*.45, gx+8, H+2); cr.close_path()
        sh = .6+.5*rr.random(); cr.set_source_rgba(col[0]*sh, col[1]*sh, col[2]*sh, .93); cr.fill()


def _birds(cr, t, focus, zoom, pal, seed, dark):
    """dan chim bay ngang troi (chu ky ~28s, moi lan 3-5 con), vo canh theo nhip"""
    per = 28.0; k = int(t//per); u = (t % per)/per
    rnd = random.Random(seed*31+k)
    if rnd.random() < .25: return
    n = 3+int(rnd.random()*3); y0 = 90+rnd.random()*170; dirn = 1 if rnd.random() < .6 else -1; spd = 1.0
    for i in range(n):
        lag = i*.012; uu = u*2.2-lag-.2
        if not 0 <= uu <= 1: continue
        x = (-60+uu*(W+120)) if dirn > 0 else (W+60-uu*(W+120)); x -= focus[0]*zoom*.05
        y = y0+(i % 2)*38*(1 if i % 2 else -1)+i*14+math.sin(uu*9+i)*14-focus[1]*zoom*.03; sz = 15+8*((i*7) % 3)/2
        fl = math.sin(t*9+i*1.3)
        cr.new_path(); cr.move_to(x-sz*2, y-sz*(.2+.7*fl)); cr.curve_to(x-sz, y-sz*(.5+.5*fl)-4, x-sz*.3, y-3, x, y); cr.curve_to(x+sz*.3, y-3, x+sz, y-sz*(.5+.5*fl)-4, x+sz*2, y-sz*(.2+.7*fl))
        cr.set_source_rgba(*dark, .75); cr.set_line_width(3.2); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()


def apply(S, t, bg):
    if S.get('no_env') or bg not in MOOD: return
    mood, grass, leaves = MOOD[bg]; pal = PAL[mood]
    def layer(cr):
        fx = S['focus']; z = S['zoom']; seed = sum(map(ord, bg))
        _rays(cr, t, pal, fx, z)
        if mood in ('day', 'sunset', 'forest') and S.get('sky') is None: _birds(cr, t, fx, z, pal, seed, (.18, .1, .14) if mood == 'sunset' else (.12, .16, .2))
        _motes(cr, t, fx, z, pal, 46 if mood in ('cave', 'indoor') else 58, seed)
        if leaves: _leaves(cr, t, fx, z, pal, leaves, seed)
        if grass and pal['grass'] and S.get('sky') is None: _grass(cr, t, fx, z, pal, seed)
    S['screen'].insert(0, layer)
