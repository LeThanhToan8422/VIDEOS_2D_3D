"""Lop dan canh HANH DONG cho canh danh nhau (dung trong ham stage cua play.py).

Y tuong: dinh nghia canh danh bang cac moc thoi gian tuyet doi (giay) - lao toi, danh, van, nhay, camera, hieu ung;
moi khung hinh goi A.apply(S, t, ...) de dat vi tri / dang / camera / hieu ung cho thoi diem t.

  A = Action()
  A.move('wukong', 3.0, 3.45, 700, 1180)            # lao (x tu 700 -> 1180), tu dong dung dang chay + do nghieng
  A.pose('wukong', 3.45, 3.7, 'punch_r')            # dang danh
  A.hit(3.55, 1250, 600, text='BOP!', dirn=1)       # tia va cham + chu + rung + flash + khung hinh khung lai (hit-stop)
  A.knock('hacphong', 3.55, 3.95, 1380, 1500)       # van ra (bay + nghieng + dang bi danh)
  A.hop('wukong', 4.2, .6, 260)                     # nhay len
  A.cam(3.0, 3.5, (900, 640), (1100, 640), 1.2, 1.35)   # moc camera: tu t0 den t1 tien/lia, giu nguyen den moc ke
  A.apply(S, t, base=S['base'])
"""
import math, random
import cairo, numpy as np, cv2
from chibi import H, ell, poly, fs
import rig
from bg import W, HH

# ---- dang danh moi them vao bang dang chung (cung dinh dang: arms={dau: (dx, dy)} theo R, legs={dau: (dx, nang)})
rig.POSES.update({
    'punch_r': dict(arms={-1: (-.45, .35), 1: (1.3, -.08)}, legs={-1: (-.55, .0), 1: (.5, .0)}, tilt=.13, drop=.06),
    'punch_l': dict(arms={-1: (-1.3, -.08), 1: (.45, .35)}, legs={-1: (-.5, .0), 1: (.55, .0)}, tilt=-.13, drop=.06),
    'windup_r': dict(arms={-1: (-.5, .3), 1: (-.9, .1)}, legs={-1: (-.5, .0), 1: (.5, .0)}, tilt=-.10, drop=.08),
    'windup_l': dict(arms={-1: (.9, .1), 1: (.5, .3)}, legs={-1: (-.5, .0), 1: (.5, .0)}, tilt=.10, drop=.08),
    'guard': dict(arms={-1: (.35, -.25), 1: (-.35, -.25)}, legs={-1: (-.35, .0), 1: (.35, .0)}, drop=.08),
    'kick_r': dict(arms={-1: (-.75, .25), 1: (.75, .2)}, legs={-1: (-.3, .0), 1: (1.2, .9)}, tilt=-.12),
    'kick_l': dict(arms={-1: (-.75, .2), 1: (.75, .25)}, legs={-1: (-1.2, .9), 1: (.3, .0)}, tilt=.12),
    'knocked': dict(arms={-1: (-.8, -.7), 1: (.8, -.5)}, legs={-1: (-.55, .3), 1: (.5, .6)}, drop=-.05),
    'dash_r': dict(arms={-1: (-.9, .15), 1: (-.8, .45)}, legs={-1: (-.7, .0), 1: (.7, .35)}, tilt=.28, drop=.1),
    'dash_l': dict(arms={-1: (.8, .45), 1: (.9, .15)}, legs={-1: (-.7, .35), 1: (.7, .0)}, tilt=-.28, drop=.1),
    'flip': dict(arms={-1: (-.6, -.6), 1: (.6, -.6)}, legs={-1: (-.3, .5), 1: (.3, .5)}),
})

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def e_out(u): u = clamp(u); return 1-(1-u)**3
def e_in(u): u = clamp(u); return u*u*u
def e_io(u): u = clamp(u); return u*u*(3-2*u)
def e_back(u): u = clamp(u); c = 1.70158; return 1+(c+1)*(u-1)**3+c*(u-1)**2
def lerp(a, b, u): return a+(b-a)*u
EASE = dict(out=e_out, in_=e_in, io=e_io, back=e_back, lin=clamp)


# ====================================================================== FX (ve trong the gioi: fn(cr, sx, sy, s))
def fx_star(cr, sx, sy, s, a, rot=0.0, n=11):
    """tia va cham: gai nhon bung ra roi tan"""
    r = (70+130*e_out(a*1.4))*s; al = clamp(1.25-a*1.25)
    cr.save(); cr.translate(sx, sy); cr.rotate(rot)
    for k, (rr, col) in enumerate(((1.0, (.95, .45, .1)), (.74, (1, .86, .25)), (.45, (1, 1, .92)))):
        cr.new_path()
        for i in range(n*2):
            ang = math.pi*i/n; rad = r*rr*(1 if i % 2 == 0 else .42+.12*((i*7) % 3)/3)
            (cr.move_to if i == 0 else cr.line_to)(math.cos(ang)*rad, math.sin(ang)*rad)
        cr.close_path()
        if k == 0: cr.set_source_rgba(.15, .03, .02, al); cr.set_line_width(7*s); cr.stroke_preserve()
        cr.set_source_rgba(*col, al); cr.fill()
    cr.restore()

def fx_ring(cr, sx, sy, s, a, r0=30, r1=330, w=22):
    al = clamp(1-a)**1.5
    cr.save(); cr.translate(sx, sy); cr.scale(1, .55); cr.new_path(); cr.arc(0, 0, (r0+(r1-r0)*e_out(a))*s, 0, 2*math.pi)
    cr.set_source_rgba(1, 1, 1, .85*al); cr.set_line_width(w*(1-a)*s+1); cr.stroke(); cr.restore()

def fx_slash(cr, sx, sy, s, a, ang=-.5, length=330, flip=1):
    """vet chem hinh luoi liem: dau luoi quet nhanh, duoi tan dan"""
    head = e_out(clamp(a*2.2)); tail = e_out(clamp(a*2.2-.5)); al = clamp(1.3-a*1.3)
    if head <= 0: return
    cr.save(); cr.translate(sx, sy); cr.rotate(ang); cr.scale(flip, 1)
    R = length*s; a0, a1 = -1.15, 1.15
    t0 = lerp(a0, a1, tail); t1 = lerp(a0, a1, head)
    if t1-t0 > .02:
        cr.new_path(); N = 22
        for i in range(N+1):
            th = lerp(t0, t1, i/N); cr.line_to(math.cos(th)*R, math.sin(th)*R)
        for i in range(N+1):
            th = lerp(t1, t0, i/N); k = math.sin(math.pi*(i/N))*.22+.04; cr.line_to(math.cos(th)*R*(1-k), math.sin(th)*R*(1-k))
        cr.close_path(); cr.set_source_rgba(1, 1, 1, .95*al); cr.fill_preserve(); cr.set_source_rgba(.5, .9, 1, .9*al); cr.set_line_width(5*s); cr.stroke()
    cr.restore()

def fx_dust(cr, sx, sy, s, a, seed=1, n=7, spread=210):
    rnd = random.Random(seed)
    for i in range(n):
        dx = rnd.uniform(-1, 1)*spread*e_out(a)*s; ry = (40+rnd.uniform(0, 50))*s*(.5+e_out(a)); dy = -rnd.uniform(10, 110)*e_out(a)*s
        al = .55*clamp(1-a)
        ell(cr, sx+dx, sy+dy, ry, ry*.8); cr.set_source_rgba(.86, .78, .62, al); cr.fill()

def fx_text(cr, sx, sy, s, a, text, rot=-.12, size=118):
    pop = e_back(clamp(a*6)) if a < .75 else 1-(a-.75)*3
    if pop <= .02: return
    cr.save(); cr.translate(sx, sy); cr.rotate(rot); cr.scale(pop*s, pop*s)
    cr.select_font_face('Verdana', 0, 1); cr.set_font_size(size); ex = cr.text_extents(text); cr.move_to(-ex.width/2, ex.height/2); cr.text_path(text)
    cr.set_source_rgba(.12, .02, .02, 1); cr.set_line_width(26); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(1, .86, .12, 1); cr.fill_preserve(); cr.set_source_rgba(.85, .1, .12, 1); cr.set_line_width(5); cr.stroke(); cr.restore()

def fx_vspeed(cr, a, direction=1, seed=5):
    """duong toc do DOC (man hinh): vet chay xuong khi bay len (direction=1) / chay len khi lao xuong (-1)"""
    rnd = random.Random(seed); al = math.sin(math.pi*clamp(a))*.6
    for i in range(30):
        x = rnd.uniform(0, 1920); y0 = rnd.uniform(-200, 1100); L = rnd.uniform(180, 520); sp = rnd.uniform(.6, 1.4)
        y = (y0+direction*a*2400*sp) % 1500-200
        cr.set_line_width(rnd.uniform(3, 8)); cr.set_source_rgba(1, 1, 1, al*rnd.uniform(.4, 1)); cr.move_to(x, y); cr.line_to(x, y-direction*L); cr.stroke()

def fx_speed(cr, a, direction=1, seed=3):
    """duong toc do (man hinh): cac vet ngang chay nguoc huong lao"""
    rnd = random.Random(seed); al = math.sin(math.pi*clamp(a))*.55
    for i in range(26):
        y = rnd.uniform(60, HH-60); L = rnd.uniform(260, 700); x = rnd.uniform(0, W)+(a*direction*-900)
        x = (x % (W+L))-L*.3
        cr.move_to(x, y); cr.line_to(x+L*direction*-1, y); cr.set_source_rgba(1, 1, 1, al*rnd.uniform(.4, 1)); cr.set_line_width(rnd.uniform(2, 6)); cr.stroke()

def fx_vignette(cr, a, col=(.9, .1, .1)):
    g = cairo.RadialGradient(W/2, HH/2, HH*.45, W/2, HH/2, HH*.95); g.add_color_stop_rgba(0, *col, 0); g.add_color_stop_rgba(1, *col, .55*a)
    cr.set_source(g); cr.rectangle(0, 0, W, HH); cr.fill()


# ---- hau ky tren anh (numpy, goi tu play.py)
def chroma(acc, px):
    """lech mau RGB (quang sai mau) khi va cham: px = do lech (pixel)"""
    import cv2
    if px < .5: return acc
    out = acc.copy(); M = lambda d: np.array([[1, 0, d], [0, 1, 0]], np.float32)
    out[..., 0] = cv2.warpAffine(acc[..., 0], M(px), (W, HH), borderMode=cv2.BORDER_REFLECT)
    out[..., 2] = cv2.warpAffine(acc[..., 2], M(-px), (W, HH), borderMode=cv2.BORDER_REFLECT)
    return out

def radial_blur(acc, cx, cy, amt):
    """nhoe xuyen tam (zoom blur) tai diem va cham"""
    import cv2
    if amt < .003: return acc
    out = acc.copy(); n = 6
    for i in range(1, n+1):
        k = 1+amt*i/n; M = np.array([[k, 0, cx-cx*k], [0, k, cy-cy*k]], np.float32)
        out += cv2.warpAffine(acc, M, (W, HH), borderMode=cv2.BORDER_REFLECT)
    return out/(n+1)


def fx_bolt(cr, sx, sy, s, a, dx=0.0, dy=0.0, col=(.75, .35, 1.0), r=34):
    """dan nang luong bay tu diem neo (sx,sy) toi (sx+dx*s, sy+dy*s); a: 0..1 hanh trinh. duoi sang keo phia sau"""
    a = clamp(a); hx, hy = sx+dx*s*a, sy+dy*s*a; L = math.hypot(dx, dy)*s+1e-3
    tx, ty = sx+dx*s*max(0, a-.28), sy+dy*s*max(0, a-.28)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, al in ((r*1.9, .22), (r*1.1, .45), (r*.5, .95)):
        cr.move_to(tx, ty); cr.line_to(hx, hy); cr.set_source_rgba(*col, al); cr.set_line_width(w*s); cr.stroke()
    ell(cr, hx, hy, r*1.5*s, r*1.5*s); cr.set_source_rgba(*col, .35); cr.fill()
    ell(cr, hx, hy, r*.9*s, r*.9*s); cr.set_source_rgba(1, .95, 1, .98); cr.fill()

def fx_lightning(cr, sx, sy, s, a, seed=1, length=520, ang=-1.57, n=3, col=(.85, .6, 1.0)):
    """tia set zigzag nhap nhay quanh diem neo"""
    rnd = random.Random(int(a*14)+seed*101)
    for k in range(n):
        x, y = sx, sy; th = ang+rnd.uniform(-1.3, 1.3); step = length*s/7; cr.move_to(x, y)
        for i in range(7):
            th += rnd.uniform(-.7, .7); x += math.cos(th)*step; y += math.sin(th)*step; cr.line_to(x, y)
        for w, al in ((10, .35), (4, 1.0)): cr.set_source_rgba(*col, al); cr.set_line_width(w*s); cr.stroke_preserve()
        cr.new_path()

def fx_aura(cr, sx, sy, s, a, col=(.7, .25, 1.0), height=520, w=150):
    """hao quang/ngon lua nang luong boc quanh than nguoi (neo tai chan), a la thoi gian cho dao dong"""
    cr.save(); cr.translate(sx, sy)
    g = cairo.RadialGradient(0, -height*.45*s, 10*s, 0, -height*.45*s, height*.8*s); g.add_color_stop_rgba(0, *col, .38); g.add_color_stop_rgba(1, *col, 0)
    cr.set_source(g); cr.rectangle(-height*s, -height*1.6*s, height*2*s, height*1.8*s); cr.fill()
    for i in range(9):
        ph = (a*2.2+i*.37) % 1; x0 = (i/8-.5)*w*2*s; hh = (height*.5+120*math.sin(i*2.3))*ph*s
        cr.move_to(x0-16*s, 0); cr.curve_to(x0-30*s, -hh*.5, x0+20*s, -hh*.7, x0+math.sin(i)*20*s, -hh); cr.curve_to(x0+34*s, -hh*.6, x0+30*s, -hh*.3, x0+16*s, 0); cr.close_path()
        cr.set_source_rgba(*col, .5*(1-ph)); cr.fill()
    cr.restore()

# ---- hieu ung moi truong
def fx_crack(cr, sx, sy, s, a, seed=1, size=1.0):
    """vet nut + vet chay tren mat dat, xuat hien nhanh roi o lai (a=tuoi 0..1+, ve day du khi a>=1)"""
    rnd = random.Random(seed); g = e_out(clamp(a*3)); cr.save(); cr.translate(sx, sy); cr.scale(1, .32)
    ell(cr, 0, 0, 120*size*s*g, 90*size*s*g); cr.set_source_rgba(.08, .05, .04, .42); cr.fill()      # vet chay
    for i in range(9):
        ang = rnd.uniform(0, 2*math.pi); L = rnd.uniform(110, 300)*size*s*g; x, y = 0, 0
        cr.move_to(0, 0)
        for k in range(4):
            ang += rnd.uniform(-.55, .55); x += math.cos(ang)*L/4; y += math.sin(ang)*L/4; cr.line_to(x, y)
        cr.set_source_rgba(.07, .04, .03, .9); cr.set_line_width(max(2, 7*s*(1-i*.07))); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    cr.restore()

def fx_wallcrack(cr, sx, sy, s, a, seed=1, size=1.0):
    """vet nut tren tuong/cong (ve trong the gioi, o lai)"""
    rnd = random.Random(seed); g = e_out(clamp(a*4)); cr.save(); cr.translate(sx, sy)
    for i in range(7):
        ang = rnd.uniform(0, 2*math.pi); L = rnd.uniform(60, 190)*size*s*g; x, y = 0, 0; cr.move_to(0, 0)
        for k in range(3):
            ang += rnd.uniform(-.7, .7); x += math.cos(ang)*L/3; y += math.sin(ang)*L/3; cr.line_to(x, y)
        cr.set_source_rgba(.07, .05, .05, .88); cr.set_line_width(max(2, 5*s)); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    ell(cr, 0, 0, 26*s*g, 20*s*g); cr.set_source_rgba(.05, .03, .03, .8); cr.fill(); cr.restore()

def fx_debris(cr, sx, sy, s, age, seed=1, n=9, power=1.0, ground=0.0):
    """manh da/gach vang theo quy dao parabol, nay 1 lan khi cham dat. toa do local: (0,0)=diem va cham; ground = do sau mat dat tu diem va cham (px the gioi)"""
    rnd = random.Random(seed)
    for i in range(n):
        vx = rnd.uniform(-1, 1)*520*power; vy = -rnd.uniform(380, 900)*power; sz = rnd.uniform(9, 24)*(.6+power*.4); rot0 = rnd.uniform(0, 6.28); w = rnd.uniform(-9, 9)
        x = vx*age; y = vy*age+1500*age*age
        if ground and y > ground:
            tb = (-vy+math.sqrt(vy*vy+4*750*ground))/(2*1500) if ground else 0   # thoi diem cham dat
            xb = vx*tb; y = ground-abs(vy)*.32*max(0, math.sin(min(1, (age-tb)*3.2)*math.pi)) if age > tb else y; x = xb+vx*.25*max(0, age-tb) if age > tb else x
        al = clamp(1.6-age)/1.0
        if al <= 0: continue
        cr.save(); cr.translate(sx+x*s, sy+y*s); cr.rotate(rot0+w*age); cr.new_path()
        pts = [(-1, -.7), (.9, -1), (1.1, .5), (-.2, 1)]
        for k, (px, py) in enumerate(pts): (cr.move_to if k == 0 else cr.line_to)(px*sz*s, py*sz*s)
        cr.close_path(); cr.set_source_rgba(.62, .5, .38, min(1, al)); cr.fill_preserve(); cr.set_source_rgba(.18, .1, .06, min(1, al)); cr.set_line_width(3*s); cr.stroke(); cr.restore()

def fx_puff(cr, sx, sy, s, a, r=40, up=60):
    al = .5*clamp(1-a); rr = (r+r*1.4*e_out(a))*s
    ell(cr, sx, sy-up*e_out(a)*s, rr, rr*.78); cr.set_source_rgba(.88, .8, .66, al); cr.fill()

def fx_bars(cr, a, amount=1.0):
    """dai den dien anh truot vao/ra (a: 0..1 theo cua so thoi gian; vao nhanh - o - ra nhanh)"""
    k = amount*(e_out(clamp(a*6)) if a < .5 else e_out(clamp((1-a)*6))); h = HH*.11*k
    cr.set_source_rgba(0, 0, 0, 1); cr.rectangle(0, 0, W, h); cr.rectangle(0, HH-h, W, h); cr.fill()

def fx_tint(cr, a, col=(.35, .1, .5), peak=.35):
    cr.set_source_rgba(*col, peak*math.sin(math.pi*clamp(a))); cr.rectangle(0, 0, W, HH); cr.fill()


def _herm(keys, tc, i):
    (t0, x0, y0), (t1, x1, y1) = keys[i], keys[i+1]; h = t1-t0; u = (tc-t0)/h
    def tan(j, c):
        a_ = keys[max(j-1, 0)]; b_ = keys[min(j+1, len(keys)-1)]; dt = (b_[0]-a_[0]) or 1.0
        return (b_[c]-a_[c])/dt
    out = []
    for c, (p0, p1) in ((1, (x0, x1)), (2, (y0, y1))):
        m0 = tan(i, c)*h; m1 = tan(i+1, c)*h
        out.append((2*u**3-3*u**2+1)*p0+(u**3-2*u**2+u)*m0+(-2*u**3+3*u**2)*p1+(u**3-u**2)*m1)
    return out[0], out[1]

def path_at(keys, tc):
    """(x, cao) tai tc; None neu truoc moc dau"""
    if tc < keys[0][0]: return None
    if tc >= keys[-1][0]: return keys[-1][1], keys[-1][2]
    for i in range(len(keys)-1):
        if keys[i][0] <= tc <= keys[i+1][0]: return _herm(keys, tc, i)


# ====================================================================== Action

# ---------------------------------------------------------------- the gioi len troi
_CL = {}
def _cloud_field():
    if 'f' in _CL: return _CL['f']
    r = random.Random(11); F = []
    for k, n, sz, ys in ((.22, 20, 1.5, (-6200, 150)), (.45, 20, 1.0, (-6200, 120)), (.8, 14, .6, (-6200, 60))):
        cl = []
        for _ in range(n):
            nb = r.randint(3, 6); offs = [(r.uniform(-1.1, 1.1), r.uniform(-.25, .3), r.uniform(.45, 1.0)) for _ in range(nb)]
            cl.append((r.uniform(-3200, 5200), r.uniform(*ys), r.uniform(.6, 1.5)*sz*150, offs))
        F.append((k, cl))
    _CL['f'] = F; return F

def sky_world(G, fc, z, t):
    """Nen the gioi: anh nen goc G (1080p, toa do the gioi 0..1920 x 0..1080) + troi vo han phia tren (gradient xanh dam dan, may nhieu tang cuon thị sai).
    Goc nhin (fc, z) bat ky -> khi camera len cao, mat dat truot xuong khoi khung va chi con troi + may."""
    W_, H_ = 1920, 1080; c0, c1 = W_/2, H_/2; fx, fy = fc
    rows = (np.arange(H_, dtype=np.float32)-c1)/z+fy                  # toa do the gioi cua tung hang
    top = G[:8].mean(axis=(0, 1)); deep = np.array([.10, .30, .74], np.float32); vio = np.array([.20, .13, .52], np.float32)
    k1 = np.clip(-rows/2300, 0, 1)**.85; k2 = np.clip((-rows-2300)/2600, 0, 1)
    col = top[None]*(1-k1[:, None])+deep[None]*k1[:, None]; col = col*(1-k2[:, None])+vio[None]*k2[:, None]
    acc = np.repeat(col[:, None, :], W_, axis=1).astype(np.float32)
    sxn = c0+(1500-fx)*z*.12; syn = c1+(-900-fy)*z*.12
    if -400 < sxn < W_+400 and -400 < syn < H_+400:     # mat troi xa: quang cau + tia
        yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); d = np.sqrt((xx-sxn)**2+(yy-syn)**2)
        g = (np.exp(-d/220)*.55+np.exp(-d/60)*.8)[..., None]*np.array([1, .95, .75], np.float32)*np.clip(-fy/500, .0, 1)
        acc = np.clip(acc+g, 0, 1)
    # may nhieu tang (xa -> gan), kich thuoc/toc do cuon theo he so thi sai k
    for k, cl in _cloud_field():
        zz = z*(.45+.55*k); lay = np.zeros((H_, W_, 3), np.uint8); al = np.zeros((H_, W_), np.uint8); any_ = False
        for px, py, R, offs in cl:
            sx = c0+(px-fx)*z*k; sy = c1+(py-fy)*z*k; rr = R*zz
            if sx < -rr*2 or sx > W_+rr*2 or sy < -rr or sy > H_+rr: continue
            any_ = True
            for dx, dy, q in offs: cv2.circle(lay, (int(sx+dx*rr), int(sy+(dy+.18)*rr)), int(rr*q), (190, 205, 238), -1, cv2.LINE_AA)
            for dx, dy, q in offs: cv2.circle(lay, (int(sx+dx*rr), int(sy+dy*rr)), int(rr*q*.93), (255, 255, 255), -1, cv2.LINE_AA)
            for dx, dy, q in offs: cv2.circle(al, (int(sx+dx*rr), int(sy+(dy+.18)*rr)), int(rr*q), 255, -1, cv2.LINE_AA)
        if any_:
            a = (al.astype(np.float32)/255*(.4+.35*k))[..., None]; acc = acc*(1-a)+lay.astype(np.float32)/255*a
    # anh nen goc dat vao dung cho (toa do the gioi), mep tren hoa vao troi
    M = np.array([[z, 0, c0-fx*z], [0, z, c1-fy*z]], np.float32)
    Gs = cv2.warpAffine(G.astype(np.float32), M, (W_, H_), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = np.clip((rows-0)/90.0, 0, 1)[:, None, None]                     # world y<0 -> troi; 0..90 hoa dan
    # chi con cho G o hang tren cung: lam troi cua G va troi the gioi gan nhau
    return Gs*m+acc*(1-m)


class Action:
    def __init__(self):
        self.moves = {}; self.hops = {}; self.tilts = {}; self.poses = {}; self.knocks = {}
        self.hits = []; self.cams = []; self.fxs = []; self.screens = []; self.trails = []; self.sway = True; self.paths = {}

    # ---- chuyen dong
    def move(self, who, t0, t1, x0, x1, ease='io', pose=None, dy=0):
        """tu t0 den t1 di chuyen x0->x1 (sau do giu x1 cho den lenh move ke tiep). pose=None: tu chon dang chay."""
        self.moves.setdefault(who, []).append((t0, t1, x0, x1, EASE[ease], pose))
    def path(self, who, keys, spin=0.0, lean=.55):
        """bay/nhay theo duong cong muot qua cac moc (t, x, do_cao_so_voi_mat_dat); tu nghieng nguoi theo huong bay (lean), spin = xoay lien tuc (rad/giay).
        Sau moc cuoi giu nguyen vi tri (moc cuoi nen ve do_cao 0 neu ha canh)."""
        self.paths.setdefault(who, []).append(dict(keys=list(keys), spin=spin, lean=lean))
    def hop(self, who, t0, dur, h): self.hops.setdefault(who, []).append((t0, dur, h))
    def tilt(self, who, t0, t1, a0, a1): self.tilts.setdefault(who, []).append((t0, t1, a0, a1))
    def pose(self, who, t0, t1, name, **extra): self.poses.setdefault(who, []).append((t0, t1, name, extra))
    def knock(self, who, t0, t1, x0, x1, h=90, spin=-.45, pose='knocked'):
        """bi danh van: bay ra x0->x1 theo vong cung, nghieng nguoi, dang knocked"""
        self.move(who, t0, t1, x0, x1, 'out'); self.hop(who, t0, t1-t0, h); self.tilt(who, t0, t1, 0, spin); self.tilt(who, t1, t1+.35, spin, 0)
        self.pose(who, t0, t1+.3, pose)

    # ---- hieu ung
    def hit(self, t, x, y, text=None, kind='impact', dirn=1, shake=16, flash=.32, freeze=.10, size=1.0, dust=False, slash_ang=-.6,
            victim=None, react=(), crack=False, debris=0, wall=False, aberr=None, rblur=None):
        """victim: nan nhan (bi bop meo + dang dau); react: nguoi xem giat minh; crack: vet nut dat con lai; debris: so manh vang; wall: vet nut tuong con lai"""
        self.hits.append(dict(t=t, x=x, y=y, text=text, kind=kind, dirn=dirn, shake=shake, flash=flash, freeze=freeze, size=size, dust=dust, ang=slash_ang,
                              victim=victim, react=tuple(react), crack=crack, debris=debris, wall=wall,
                              aberr=(aberr if aberr is not None else 6*size), rblur=(rblur if rblur is not None else .035*size)))
    def trail(self, who, t0, t1, x0, x1, y=880):
        """bui bay theo duong lao (goi them khi muon bui; tu dong them cho moi move dai)"""
        self.trails.append((who, t0, t1, x0, x1, y))
    def bolt(self, t0, dur, p0, p1, size=1.0, col=(.75, .35, 1.0)):
        """dan nang luong bay tu p0 toi p1 (toa do the gioi); tai p1 nen goi them hit() de no"""
        self.fx(t0, dur, p0[0], p0[1], fx_bolt, 1.0, dx=p1[0]-p0[0], dy=p1[1]-p0[1], col=col, r=34*size)
    def bars(self, t0, t1, amount=1.0): self.screen(t0, t1, lambda cr, a, am=amount: fx_bars(cr, a, am))
    def tint(self, t0, t1, col=(.35, .1, .5), peak=.35): self.screen(t0, t1, lambda cr, a, c=col, p=peak: fx_tint(cr, a, c, p))
    def fx(self, t0, dur, x, y, fn, size=1.0, **kw): self.fxs.append((t0, dur, x, y, fn, size, kw))
    def screen(self, t0, t1, fn): self.screens.append((t0, t1, fn))   # fn(cr, a)
    def vspeed(self, t0, t1, direction=1): self.screen(t0, t1, lambda cr, a, d=direction: fx_vspeed(cr, a, d))
    def speed(self, t0, t1, direction=1): self.screen(t0, t1, lambda cr, a, d=direction: fx_speed(cr, a, d))

    # ---- camera
    def cam(self, t0, t1, f0, f1, z0, z1, ease='io'): self.cams.append((t0, t1, f0, f1, z0, z1, EASE[ease]))

    # ---- hit-stop: thoi gian dan canh dung lai freeze giay tai moi cu va cham (am thanh/loi thoai khong dung)
    def tc(self, t):
        """gio that -> gio bien dao (tau): dung hinh (hit-stop) dong bang tau trong luc khung hinh van chay"""
        sh = 0.0
        for h in sorted(self.hits, key=lambda h: h['t']):
            fz = h['freeze']
            if fz <= 0: continue
            start = h['t']+sh
            if t < start: break
            if t < start+fz: return h['t']
            sh += fz
        return t-sh
    def real(self, tau):
        """gio bien dao -> gio that (cong don cac lan dung hinh truoc do)"""
        return tau+sum(h['freeze'] for h in self.hits if h['freeze'] > 0 and h['t'] < tau)

    def _x(self, who, tc, default):
        x = default
        for t0, t1, x0, x1, ez, _ in sorted(self.moves.get(who, []), key=lambda m: m[0]):
            if tc >= t0: x = lerp(x0, x1, ez((tc-t0)/max(t1-t0, 1e-6)))
        return x

    def _pose_name(self, who, tc):
        chosen = None
        for t0, t1, name, extra in self.poses.get(who, []):
            if t0 <= tc <= t1: chosen = (name, extra)
        if chosen is None:
            for t0, t1, x0, x1, ez, ps in self.moves.get(who, []):
                if t0 <= tc <= t1 and abs(x1-x0) > 60: chosen = (ps or ('dash_r' if x1 > x0 else 'dash_l'), {}); break
        return chosen

    def _path_state(self, who, tc):
        ps = [p for p in self.paths.get(who, []) if tc >= p['keys'][0][0]]
        if not ps: return None
        p = max(ps, key=lambda q: q['keys'][0][0]); k = p['keys']; cur = path_at(k, tc)
        if cur is None: return None
        # chi uu tien path neu path bat dau sau lenh move gan nhat
        if any(m[0] > k[0][0] and tc >= m[0] for m in self.moves.get(who, [])): return None
        tilt = None
        if k[0][0] <= tc <= k[-1][0]+.35:
            a2 = path_at(k, min(tc+.03, k[-1][0])); a1 = path_at(k, max(tc-.03, k[0][0]))
            vx = (a2[0]-a1[0])/.06; vy = (a2[1]-a1[1])/.06; sp = math.hypot(vx, vy)
            if sp > 250 and tc <= k[-1][0]: tilt = max(-1.1, min(1.1, -math.atan2(vy, abs(vx)+1e-3)*math.copysign(1, vx or 1)*p['lean']))
            if p['spin']: tilt = (tilt or 0)+p['spin']*(tc-k[0][0])
        return dict(x=cur[0], up=cur[1], tilt=tilt, vx=(0 if tilt is None else 1))

    def apply(self, S, t, default_x=None):
        """dat toan bo trang thai cho thoi diem t len S (x, dy, base/pose/tilt, items, screen, shake, flash, zoom, focus)"""
        tc = self.tc(t); X = S.setdefault('x', {}); D = S['dy']; B = S['base']
        for who in set(self.moves)|set(self.hops)|set(self.tilts)|set(self.poses)|set(self.paths):
            if default_x and who in default_x: X.setdefault(who, default_x[who])
            if who in self.moves: X[who] = self._x(who, tc, X.get(who, 0))
            pa = self._path_state(who, tc)
            if pa:
                X[who] = pa['x']; D[who] = D.get(who, 0)-pa['up']
                if pa['tilt'] is not None: S.setdefault('ex', {}).setdefault(who, {}).update(tilt=pa['tilt'])
            b = B.setdefault(who, {}); dy = 0.0
            for t0, dur, h in self.hops.get(who, []):
                if t0 <= tc <= t0+dur: u = (tc-t0)/dur; dy -= h*4*u*(1-u)
            if dy: D[who] = D.get(who, 0)+dy
            for t0, t1, a0, a1 in self.tilts.get(who, []):
                if t0 <= tc <= t1: b['tilt'] = lerp(a0, a1, e_io((tc-t0)/max(t1-t0, 1e-6)))
            # dang: lenh pose ro rang > dang chay khi dang di chuyen; doi dang thi TRON mem (crossfade) thay vi giat
            cur = self._pose_name(who, tc)
            if cur:
                base_pose = b.get('pose', 'stand'); name = cur[0]; prev = None; ts = None
                for d in (.0, .02, .04, .06, .08, .10, .12):
                    pp = self._pose_name(who, tc-d-.02); pn = pp[0] if pp else base_pose
                    if pn != name: prev = pn; ts = tc-d; break
                b['pose'] = name; b.update(cur[1])
                if prev is not None:
                    u = e_out((tc-ts+.02)/.13); b['pose_mix'] = (prev, name, u)
        # bong mo (afterimage) + bop meo/keo dan khi lao + giat minh
        S.setdefault('ex', {}); S.setdefault('ghosts', {})
        for who, mv in self.moves.items():
            for t0, t1, x0, x1, ez, ps in mv:
                if abs(x1-x0) > 150 and t0 <= tc <= t1+.12:
                    cur = self._x(who, tc, x0); S['ghosts'][who] = [(self._x(who, max(t0, tc-lag), x0)-cur, al) for lag, al in ((.04, .34), (.08, .22), (.12, .12))]
                    sgn = 1 if x1 > x0 else -1; S['ex'].setdefault(who, {}).update(sx=1.10, sy=.93)
        for who, pl in self.paths.items():
            for p in pl:
                k = p['keys']
                if k[0][0] <= tc <= k[-1][0]+.1:
                    cur = path_at(k, min(tc, k[-1][0])); a1 = path_at(k, max(k[0][0], tc-.05)); sp = math.hypot(cur[0]-a1[0], cur[1]-a1[1])/.05
                    if sp > 420:
                        S['ghosts'][who] = [((lambda q: q[0]-cur[0])(path_at(k, max(k[0][0], tc-lag))), al, (lambda q: -(q[1]-cur[1]))(path_at(k, max(k[0][0], tc-lag)))) for lag, al in ((.035, .36), (.07, .24), (.105, .14))]
                        S['ex'].setdefault(who, {}).update(sx=1.06, sy=.97)
        for h in self.hits:
            age = t-self.real(h['t'])
            if h['victim'] and 0 <= age < .45:       # nan nhan: ep det roi bat lai
                k = math.exp(-age*8)*math.cos(age*22); S['ex'].setdefault(h['victim'], {}).update(sx=1+.22*k, sy=1-.20*k, eyes='x' if age < .22 else 'shock')
            for w in h['react']:
                if 0 <= age < .6:                    # nguoi xem: nay len + nghieng ra sau
                    D[w] = D.get(w, 0)-34*math.exp(-age*7)*abs(math.sin(age*14)); S['ex'].setdefault(w, {}).update(tilt=-.14*math.exp(-age*6)*math.cos(age*18)*h['dirn'], eyes='shock')
            if 0 <= age < .5 and h['aberr']: S['aberr'] = max(S.get('aberr', 0), h['aberr']*math.exp(-age*13))
            if 0 <= age < .25 and h['rblur']: S['rblur'] = (h['x'], h['y'], h['rblur']*math.exp(-age*14))
            if age >= 0 and h['crack']: S['items'].insert(0, (lambda cr, sx, sy, s, a=clamp(age/.35), h=h: fx_crack(cr, sx, sy, s, a, int(h['t']*100), h['size']), h['x']-h['dirn']*20, 880, 1.0))
            if age >= 0 and h['wall']: S['items'].insert(0, (lambda cr, sx, sy, s, a=clamp(age/.3), h=h: fx_wallcrack(cr, sx, sy, s, a, int(h['t']*97), h['size']), h['x']+h['dirn']*120, h['y']-40, 1.0))
            if h['debris'] and 0 <= age < 1.7:
                S['items'].append((lambda cr, sx, sy, s, ag=age, h=h: fx_debris(cr, sx, sy, s, ag, int(h['t']*91), h['debris'], .7+.3*h['size'], (880-h['y'])*s), h['x'], h['y'], 1.0))
        for who, t0, t1, x0, x1, y in self.trails + [(w, m[0], m[1], m[2], m[3], 880) for w, ms in self.moves.items() for m in ms if abs(m[3]-m[2]) > 150]:
            if t0 <= tc <= t1+.6:
                for i in range(7):
                    f = i/6; tt = t0+(t1-t0)*f; age = (tc-tt)/.6
                    if 0 <= age <= 1: S['items'].insert(0, (lambda cr, sx, sy, s, a=age, i=i: fx_puff(cr, sx, sy, s, a, r=26+i%3*8), x0+(x1-x0)*e_io(f), y, 1.0))
        # camera
        cam = None
        for t0, t1, f0, f1, z0, z1, ez in sorted(self.cams, key=lambda c: c[0]):
            if tc >= t0:
                u = ez((tc-t0)/max(t1-t0, 1e-6)); cam = (lerp(f0[0], f1[0], u), lerp(f0[1], f1[1], u), lerp(z0, z1, u))
                if tc > t1+getattr(self, 'cam_hold', 1e9): cam = None     # het cua so camera hanh dong: tra camera cho dao dien/auto
        if cam:
            sw = (3.2*math.sin(t*1.3)+1.6*math.sin(t*3.1), 2.2*math.sin(t*1.7)) if self.sway else (0, 0)    # may quay cam tay: rung nhe
            S['focus'] = (cam[0]+sw[0], cam[1]+sw[1]); S['zoom'] = cam[2]*(1+.004*math.sin(t*.9))
        # cu va cham: rung, nhay, chop sang, punch zoom, fx
        shake = 0.0; flash = 0.0; punch = 0.0
        for h in self.hits:
            age = t-self.real(h['t'])
            if age < -.001 or age > 1.6: continue
            shake = max(shake, h['shake']*math.exp(-max(age, 0)*7)); flash = max(flash, h['flash']*math.exp(-max(age, 0)*16)); punch += .10*h['size']*math.exp(-max(age, 0)*9)
            a = clamp(age/.5)
            if age <= .55:
                if h['kind'] == 'slash': S['items'].append((lambda cr, sx, sy, s, a=a, h=h: fx_slash(cr, sx, sy, s, clamp(a*1.11), h['ang'], 330*h['size'], h['dirn']), h['x'], h['y'], 1.0))
                S['items'].append((lambda cr, sx, sy, s, a=a, h=h: fx_star(cr, sx, sy, s*h['size'], a, rot=h['t']*37 % 1), h['x'], h['y'], 1.0))
                S['items'].append((lambda cr, sx, sy, s, a=a, h=h: fx_ring(cr, sx, sy, s*h['size'], a), h['x'], h['y']+60, 1.0))
            if h['dust'] and age <= 1.0:
                S['items'].append((lambda cr, sx, sy, s, a=clamp(age/1.0), h=h: fx_dust(cr, sx, sy, s, a, seed=int(h['t']*100)), h['x'], 880, 1.0))
            if h['text'] and age <= .9:
                S['items'].append((lambda cr, sx, sy, s, a=clamp(age/.9), h=h: fx_text(cr, sx, sy, s*h['size'], a, h['text']), h['x']-h['dirn']*40, h['y']-170, 1.0))
        for t0, dur, x, y, fn, size, kw in self.fxs:
            if t0 <= tc <= t0+dur: S['items'].append((lambda cr, sx, sy, s, a=(tc-t0)/dur, fn=fn, size=size, kw=kw: fn(cr, sx, sy, s*size, a, **kw), x, y, 1.0))
        for t0, t1, fn in self.screens:
            if t0 <= tc <= t1: S['screen'].append(lambda cr, a=(tc-t0)/(t1-t0), fn=fn: fn(cr, a))
        if getattr(self, 'sky', False): S['sky'] = True
        S['shake'] = max(S.get('shake', 0), shake); S['flash'] = max(S.get('flash', 0), flash); S['zoom'] = S['zoom']*(1+punch)
