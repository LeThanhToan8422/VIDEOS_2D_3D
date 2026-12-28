"""Thu vien CANH DANH cap cao: vu khi + ky nang/chieu thuc + dan canh tu dong + camera tu bam theo (xay tren action.Action).

  F = fightfx.Fight(cast_R=dict(wukong=125, hacphong=125), by=('ngaoliet',))
  F.start('wukong', 700); F.start('hacphong', 1400)
  F.weapon('wukong', 'staff', foe='hacphong')               # vu khi cam tren tay, tu quay theo dang/cu danh
  t = F.rush('wukong', 'hacphong', 5.0, kind='swing', text='BOP!')    # lao toi + dap -> tra ve gio ranh ke tiep
  t = F.skill_giant_staff('wukong', 'hacphong', t+.3)                 # chieu: Nhu Y Kim Co Bong
  t = F.sky('wukong', 'hacphong', t+.2, dur=4.5)                      # bay len troi danh nhau, da xuong dat
  F.autocam(5.0, t)                                                    # camera tu bam theo hai nguoi
  ... trong stage():  F.apply(S, t)

Quy uoc toa do: x the gioi; 'up' = do cao tren mat dat (px); tam nguoi ~ y = 730-up; guc cao 1080 -> mat dat y=880.
"""
import math, random
import cairo, numpy as np
import action as AC
from action import (Action, clamp, lerp, e_out, e_in, e_io, e_back, fx_star, fx_ring, fx_slash, fx_dust, fx_puff, fx_aura, fx_lightning, fx_bolt)
from chibi import H, ell, poly, fs, INK

GROUND = 880
# ---------------------------------------------------------------------------------------------- VU KHI
ANG = dict(stand=.28, guard=1.40, punch_r=1.55, punch_l=1.55, windup_r=-1.0, windup_l=-1.0, kick_r=.5, kick_l=.5, dash_r=2.0, dash_l=2.0,
           knocked=2.7, fall=2.7, cheer=-.2, point=1.2, hips=.2, cross=.3)
LEN = dict(punch_r=1.18, punch_l=1.18)

def _line(cr, x0, y0, x1, y1, w, col, outline=None):
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    if outline: cr.move_to(x0, y0); cr.line_to(x1, y1); cr.set_source_rgb(*INK); cr.set_line_width(w+outline*2); cr.stroke()
    cr.move_to(x0, y0); cr.line_to(x1, y1); cr.set_source_rgb(*col); cr.set_line_width(w); cr.stroke()

def draw_weapon(cr, kind, R, grow=1.0, glow=0.0, t=0.0):
    """ve vu khi theo truc +x, goc toa do = ban tay (cr da tinh tien/xoay/scale)."""
    L = R*3.0*grow; w = R*.10
    red = H('#C8232C'); gold = H('#F5C842'); gold_d = H('#C98F1B'); steel = H('#D8DEE6'); wood = H('#8A5A2B')
    if kind == 'staff':
        a, b = -.3*L, .7*L
        if glow > 0:
            for k, al in ((3.4, .16), (2.2, .26)):
                _line(cr, a, 0, b, 0, w*k*(1+glow*.4), (1, .85, .3)); cr.new_path()
            cr.set_source_rgba(1, .85, .3, .2*glow)
        _line(cr, a, 0, b, 0, w*(1+.25*(grow > 1.3)), red, outline=R*.03)
        for x0, x1 in ((a, a+.1*L), (b-.1*L, b)): _line(cr, x0, 0, x1, 0, w*1.25*(1+.25*(grow > 1.3)), gold, outline=R*.03)
        for fx in (.12, .5): _line(cr, lerp(a, b, fx), -w*.62, lerp(a, b, fx), w*.62, R*.035, gold_d)
    elif kind == 'rake':       # Cuu Xi Dinh Ba
        a, b = -.25*L, .62*L
        _line(cr, a, 0, b, 0, w*.75, wood, outline=R*.03); _line(cr, b-R*.05, -R*.55, b-R*.05, R*.55, w*.8, steel, outline=R*.03)
        for i in range(5): y = -R*.5+i*R*.25; _line(cr, b-R*.05, y, b+R*.5, y, w*.5, steel, outline=R*.025)
    elif kind == 'shovel':     # Bao Truong cua Sa Tang
        a, b = -.3*L, .7*L
        _line(cr, a, 0, b, 0, w*.8, H('#7A5E3A'), outline=R*.03)
        cr.save(); cr.translate(b, 0); cr.new_path(); cr.arc(R*.05, 0, R*.5, -2.2, 2.2); cr.set_source_rgb(*INK); cr.set_line_width(R*.22); cr.stroke_preserve(); cr.set_source_rgb(*steel); cr.set_line_width(R*.13); cr.stroke(); cr.restore()
        poly(cr, [(a-R*.1, -R*.22), (a-R*.55, 0), (a-R*.1, R*.22)], steel, R*.03)
    elif kind == 'spear':      # Tam Tien Luong Nhan Dao cua Nhi Lang
        a, b = -.35*L, .75*L
        _line(cr, a, 0, b, 0, w*.7, H('#3C4A63'), outline=R*.03)
        poly(cr, [(b, -R*.12), (b+R*.9, 0), (b, R*.12)], steel, R*.03)
        for s in (-1, 1): poly(cr, [(b-R*.1, s*R*.1), (b+R*.35, s*R*.42), (b+R*.1, s*R*.08)], steel, R*.025)
    elif kind == 'flame':      # Hoa Tien Thuong cua Hong Hai Nhi
        a, b = -.3*L, .7*L
        _line(cr, a, 0, b, 0, w*.7, H('#7C1D1D'), outline=R*.03)
        poly(cr, [(b, -R*.14), (b+R*.8, 0), (b, R*.14)], H('#FF9A2E'), R*.03)
        for i in range(3):
            ph = t*18+i*2.1; ell(cr, b+R*(.2+.25*i)+math.sin(ph)*R*.04, math.sin(ph*1.3)*R*.07, R*(.22-.05*i), R*(.13-.02*i)); cr.set_source_rgba(1, .85-.2*i, .2, .7); cr.fill()

def fx_skillname(cr, a, text, col=(1, .86, .12), sub=None):
    """banner ten chieu: dai cheo cat ngang man hinh, chu to co vien, truot vao - giu - truot ra"""
    u = e_out(a/.18) if a < .18 else (1.0 if a < .8 else 1-e_in((a-.8)/.2))
    if u <= .01: return
    cr.save(); cr.translate(960, 240); cr.rotate(-.07)
    cr.rectangle(-1400*u, -92, 2800*u, 184); cr.set_source_rgba(.04, .02, .1, .72); cr.fill()
    cr.rectangle(-1400*u, -98, 2800*u, 8); cr.set_source_rgba(*col, .95); cr.fill(); cr.rectangle(-1400*u, 90, 2800*u, 8); cr.fill()
    cr.translate((1-u)*-900, 0); cr.select_font_face('Verdana', 0, 1); cr.set_font_size(104); ex = cr.text_extents(text)
    cr.move_to(-ex.width/2, 34); cr.text_path(text); cr.set_source_rgba(.1, .02, .02, 1); cr.set_line_width(20); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    g = cairo.LinearGradient(0, -50, 0, 40); g.add_color_stop_rgb(0, 1, 1, .85); g.add_color_stop_rgb(1, *col); cr.set_source(g); cr.fill()
    cr.restore()

def fx_beam(cr, sx, sy, s, a, dx=0, dy=0, col=(.4, .8, 1.0), r=60, charge=.45):
    """chuong/tia nang luong: 0..charge = tu khi (qua cau to dan + tia vao tam); sau do = tia khoet thang toi (sx+dx*s, sy+dy*s)"""
    if a < charge:
        k = a/charge; rr = r*s*(.25+k*.95)
        for i in range(10):
            th = i*.63+a*14; d = (1-k)*r*3.2*s+rr; x, y = sx+math.cos(th)*d, sy+math.sin(th)*d
            cr.move_to(x, y); cr.line_to(sx+math.cos(th)*(d-rr*.5), sy+math.sin(th)*(d-rr*.5)); cr.set_source_rgba(*col, .7); cr.set_line_width(5*s); cr.stroke()
        ell(cr, sx, sy, rr*1.7, rr*1.7); cr.set_source_rgba(*col, .25); cr.fill(); ell(cr, sx, sy, rr, rr); cr.set_source_rgba(*col, .8); cr.fill(); ell(cr, sx, sy, rr*.55, rr*.55); cr.set_source_rgba(1, 1, 1, 1); cr.fill(); return
    k = (a-charge)/(1-charge); w = r*s*(1.0 if k < .6 else 1-(k-.6)/.4)
    ex, ey = sx+dx*s, sy+dy*s; cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for ww, al, c in ((2.8, .22, col), (1.8, .4, col), (1.0, .85, col), (.45, 1, (1, 1, 1))):
        cr.move_to(sx, sy); cr.line_to(ex, ey); cr.set_source_rgba(*c, al); cr.set_line_width(max(1, w*ww*(1+.08*math.sin(a*90)))); cr.stroke()
    ell(cr, sx, sy, w*1.6, w*1.6); cr.set_source_rgba(*col, .5); cr.fill(); ell(cr, ex, ey, w*2.2, w*2.2); cr.set_source_rgba(1, 1, 1, .6); cr.fill()

def fx_dragon(cr, sx, sy, s, a, dx=0, dy=0, col=(.35, .75, 1.0), r=40):
    """rong nuoc xoan: than ran cong theo duong tu (sx,sy) toi (sx+dx*s, sy+dy*s), dau di truoc"""
    a = clamp(a); L = math.hypot(dx, dy)*s+1e-3; ux, uy = dx*s/L, dy*s/L; nx, ny = -uy, ux; n = 26; head = a
    pts = []
    for i in range(n+1):
        u = i/n*head; amp = r*s*2.2*math.sin(u*math.pi)*(.5+.5*u)
        wv = math.sin(u*13-a*18)*amp; pts.append((sx+ux*L*u+nx*wv, sy+uy*L*u+ny*wv))
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for ww, c, al in ((1.5, (.1, .35, .7), 1), (1.15, col, 1), (.5, (.9, .98, 1), .9)):
        for i in range(n):
            tail = i/n; cr.move_to(*pts[i]); cr.line_to(*pts[i+1]); cr.set_source_rgba(*c, al); cr.set_line_width(r*s*ww*(.25+.75*tail)); cr.stroke()
    hx, hy = pts[-1]; ell(cr, hx, hy, r*s*1.5, r*s*1.2); fs(cr, col, 4*s)
    for sg in (-1, 1): ell(cr, hx+ux*r*s*.5+nx*sg*r*s*.45, hy+uy*r*s*.5+ny*sg*r*s*.45, r*s*.22, r*s*.22); cr.set_source_rgb(1, 1, 1); cr.fill()

def fx_strike(cr, sx, sy, s, a, top=-1700, col=(.85, .7, 1.0), w=1.0):
    """set danh tu troi xuong diem (sx,sy)"""
    rnd = random.Random(int(a*20)+3); al = 1.0 if a < .7 else 1-(a-.7)/.3
    for k in range(3):
        x, y = sx+rnd.uniform(-20, 20)*s, top*s+sy; cr.move_to(x, y); n = 9
        for i in range(n):
            f = (i+1)/n; x = sx+rnd.uniform(-160, 160)*s*(1-f); y = (top*(1-f))*s+sy; cr.line_to(x, y)
        cr.line_to(sx, sy)
        for ww, aa in ((34*w, .25), (14*w, .6), (5.5*w, 1.0)): cr.set_source_rgba(*col, aa*al); cr.set_line_width(ww*s); cr.stroke_preserve()
        cr.new_path()
    ell(cr, sx, sy, 90*s*al, 90*s*al); cr.set_source_rgba(1, 1, 1, .6*al); cr.fill()

def fx_tornado(cr, sx, sy, s, a, h=420, col=(1, 1, 1), n=7):
    """lo xoay quanh nguoi (neo o chan)"""
    for i in range(n):
        f = i/(n-1); y = sy-f*h*s; rx = (50+f*140)*s; ry = rx*.22; ph = a*30+f*3
        cr.save(); cr.translate(sx, y); cr.scale(1, ry/rx); cr.new_path(); cr.arc(0, 0, rx, ph, ph+4.2); cr.restore()
        cr.set_source_rgba(*col, .55*(1-f*.5)); cr.set_line_width((10-f*5)*s); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()

def fx_cloud(cr, sx, sy, s, a, col=(1, .95, .6)):
    """may Can Dau Van duoi chan (neo tai chan nguoi)"""
    for dx, dy, r in ((-70, 14, 46), (-22, 4, 58), (35, 10, 52), (80, 18, 40), (0, 26, 50)):
        ell(cr, sx+dx*s, sy+(dy+6*math.sin(a*30+dx))*s, r*s, r*s*.62); cr.set_source_rgba(1, 1, 1, .96); cr.fill()
        ell(cr, sx+dx*s, sy+(dy+16)*s, r*s*.85, r*s*.35); cr.set_source_rgba(*col, .55); cr.fill()

def fx_cracklong(cr, sx, sy, s, a, dx=700, seed=3):
    """vet nut chay doc mat dat tu (sx,sy) di dx (dx am = sang trai) kem da bat len"""
    rnd = random.Random(seed); L = abs(dx)*s*e_out(a*1.6); d = 1 if dx > 0 else -1; x = sx; y = sy
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.new_path(); cr.move_to(x, y); steps = 16
    for i in range(steps):
        f = (i+1)/steps
        if f*abs(dx)*s > L: break
        x = sx+d*f*abs(dx)*s; y = sy+rnd.uniform(-10, 10)*s; cr.line_to(x, y)
    cr.set_source_rgba(.08, .04, .02, .95); cr.set_line_width(12*s); cr.stroke_preserve(); cr.set_source_rgba(1, .8, .3, .7*(1-a*.5)); cr.set_line_width(4*s); cr.stroke()
    for i in range(10):
        f = i/9; px = sx+d*f*abs(dx)*s
        if f*abs(dx)*s > L: break
        age = clamp(a*1.3-f*.5)
        if age > 0 and age < 1: ell(cr, px, y-age*180*s*(.6+rnd.random()), 12*s, 12*s); cr.set_source_rgba(.45, .36, .28, 1-age); cr.fill()

# ---------------------------------------------------------------------------------------------- DAN CANH
class Fight(Action):
    def __init__(self, cast_R=None, by=(), **kw):
        super().__init__(**kw)
        self.R = dict(cast_R or {}); self.by = tuple(by); self.pos = {}; self.wp = {}; self.swings = {}; self.attach_ = []; self.mounts = []; self.clones_ = []
        self.cam_hold = .5; self.quiet_w = []; self.maxup = 0; self.names = []; self.pos0 = {}
        self.tracked = []

    # ------------------------------------------------------------ co ban
    def start(self, who, x, up=0.0):
        self.pos[who] = [float(x), float(up)]; self.pos0[who] = float(x)
        if who not in self.tracked: self.tracked.append(who)
    def weapon(self, who, kind, foe=None, R=None): self.wp[who] = dict(kind=kind, foe=foe, R=R or self.R.get(who, 125))
    def swing(self, who, t, dur=.26, a0=-1.0, a1=2.2, grow=1.0, glow=0.0): self.swings.setdefault(who, []).append((t, dur, a0, a1, grow, glow))
    def quiet(self, t0, t1): self.quiet_w.append((t0, t1))
    def attach(self, who, t0, dur, fn, dx=0.0, dy=-170.0, size=1.0, **kw): self.attach_.append((who, t0, dur, fn, dx, dy, size, kw))
    def mount(self, who, t0, t1): self.mounts.append((who, t0, t1))
    ARENA = (480, 1440)      # vung camera theo kip duoc (nen 1920px, zoom~1.05 -> tam nhin 490..1430)
    def _cl(self, x): return min(max(x, self.ARENA[0]), self.ARENA[1])
    def _bys(self, up): return self.by if up < 260 else ()
    def _d(self, a, b): return 1 if self.pos[b][0] >= self.pos[a][0] else -1
    def _name(self, t, text, col=(1, .86, .12), dur=1.05, bars=True):
        self.screen(t, t+dur, lambda cr, a, tx=text, c=col: fx_skillname(cr, a, tx, c))
        if bars: self.bars(t, t+dur+.2, .6)
    def _go(self, who, t, keys, **kw):
        keys = [(t, *self.pos[who])]+[k for k in keys if k[0] > t]
        self.path(who, keys, **kw); self.pos[who] = [keys[-1][1], keys[-1][2]]; self.maxup = max(self.maxup, max(k[2] for k in keys))
    def _range(self, who, foe, t, dist=560, dur=.4):
        """chieu danh xa: lui ra xa muc tieu 'dist' px truoc khi tung chieu (tranh dinh chum vao nhau)"""
        ax, au = self.pos[who]; fx_ = self.pos[foe][0]; d = self._d(who, foe); nx = self._cl(fx_-d*dist)
        if abs(nx-ax) > 60: self._go(who, t, [(t+dur, nx, au)], lean=.3); self.pose(who, t, t+dur, 'dash_'+('l' if nx < ax else 'r'))
    def stand(self, who, t, dur=.2, pose='guard'): self.pose(who, t, t+dur, pose)

    # ------------------------------------------------------------ don co ban
    def rush(self, att, vic, t, dur=.32, kind='punch', text='BỐP!', push=300, arc=110, gap=175, heavy=False, slash=False):
        """att lao toi vic va danh (punch|kick|swing); vic van ra. Tra ve gio ranh ke tiep"""
        ax, au = self.pos[att]; vx, vu = self.pos[vic]; d = self._d(att, vic); tx = vx-d*gap; ht = t+dur; sd = 'r' if d > 0 else 'l'
        self._go(att, t, [(t+dur*.5, (ax+tx)/2, max(au, vu)+arc*.6), (ht, tx, vu)], lean=.5)
        self.pose(att, t-.16, t, 'windup_'+sd); self.pose(att, t, ht-.02, 'dash_'+sd)
        self.pose(att, ht-.02, ht+.24, ('kick_' if kind == 'kick' else 'punch_')+sd)
        if kind == 'swing' or att in self.wp: self.swing(att, ht-.13, .28, -1.0, 2.2, 1.0, 0)
        if self.wp.get(att, {}).get('kind') == 'staff' and heavy: self.swing(att, ht-.18, .34, -1.1, 2.3, 1.5, .6)
        hy = 730-vu-120
        self.hit(ht, (tx+vx)/2+d*40, hy, text=text, kind='slash' if (slash or kind == 'swing') else 'star', dirn=d, shake=22 if heavy else 14, flash=.38 if heavy else .26,
                 freeze=.09 if heavy else .05, size=1.35 if heavy else 1.1, victim=vic, react=self._bys(vu), dust=vu < 100, aberr=9 if heavy else 5, slash_ang=-.5+.4*d)
        nx = self._cl(vx+d*push)
        self.pose(vic, ht, ht+.42, 'knocked')
        self._go(vic, ht, [(ht+.2, (vx+nx)/2, vu+arc), (ht+.45, nx, max(0, vu-60) if vu < 200 else vu)], lean=.8)
        self.pose(vic, ht+.45, ht+.7, 'guard')
        return ht+.55

    def dodge(self, who, foe, t, dur=.4, dist=240, h=150):
        x, u = self.pos[who]; d = -self._d(who, foe); nx = self._cl(x+d*dist)
        self._go(who, t, [(t+dur*.5, (x+nx)/2, u+h), (t+dur, nx, u)], lean=.5); self.pose(who, t, t+dur, 'flip'); return t+dur+.05

    def trade(self, a, b, t, n=4, gap=230, step=.17):
        """doi don tai cho: hai ben luan phien vung vu khi, 'keng' va nhau, tia lua"""
        ax, au = self.pos[a]; bx, bu = self.pos[b]; mx = (ax+bx)/2; my = 650-(au+bu)/2; d = 1 if bx >= ax else -1
        self._go(a, t, [(t+.14, mx-d*gap/2, (au+bu)/2)], lean=.3); self._go(b, t, [(t+.14, mx+d*gap/2, (au+bu)/2)], lean=.3)
        tt = t+.18; names = ['CHOANG!', 'CHÁT!', 'KENG!', 'BỐP!']
        for i in range(n):
            who, foe, dd = (a, b, d) if i % 2 == 0 else (b, a, -d)
            sd = 'r' if dd > 0 else 'l'
            self.pose(who, tt-.02, tt+step-.02, ('punch_' if i % 3 else 'kick_')+sd); self.pose(foe, tt-.02, tt+step-.02, 'guard')
            self.swing(who, tt-.05, step+.04, -1.0+.3*(i % 2), 1.9, 1.0)
            self.hit(tt, mx+(i % 2*2-1)*20, my-20-(i%3)*18, text=names[i % 4] if i in (0, n-1) else None, kind='slash' if i % 2 else 'star', dirn=dd, shake=10+i*2, flash=.2, freeze=.03, size=.9+.08*i,
                     react=self._bys((au+bu)/2), aberr=4, slash_ang=-.6+.3*i, dust=(au+bu)/2 < 100)
            tt += step
        return tt+.1

    # ------------------------------------------------------------ bay len troi + dai chien tren may + da xuong dat
    def sky(self, a, b, t, dur=4.6, alt=1500, land_x=None, names=('CHÁT!', 'BỐP!', 'CHOANG!', 'KENG!')):
        """a duoi b len troi, vai hiep tren may doi cho/ban nang luong, a bay cao hon roi da bo xuong -> b roi dap dat. Tra ve gio sau khi ha canh."""
        ax, au = self.pos[a]; bx, bu = self.pos[b]; d = self._d(a, b); mid = (ax+bx)/2
        t1 = t+.9; self.vspeed(t+.1, t1+.1, 1)
        self.mount(a, t, t1+dur); self.mount(b, t+.05, t1+dur)
        self._go(b, t, [(t+.4, bx+d*80, alt*.5), (t1, mid+d*160, alt)], lean=.5); self.pose(b, t, t1, 'dash_'+('r' if d > 0 else 'l'))
        self._go(a, t, [(t+.45, ax+d*160, alt*.45), (t1+.1, mid-d*60, alt*.97)], lean=.6); self.pose(a, t, t1+.1, 'dash_'+('r' if d > 0 else 'l'))
        self.hit(t1+.12, mid+d*50, 730-alt-90, text=names[0], kind='slash', dirn=d, shake=18, flash=.4, freeze=.06, size=1.3, aberr=7, slash_ang=-.4)
        self.swing(a, t1+.0, .26, -1.0, 2.2)
        tt = t1+.2; end_air = t+dur-1.1; i = 1; sw = 1
        while tt+.7 < end_air:
            amid = mid+sw*d*320; bmid = mid-sw*d*320; ya = alt+(i%2)*160; yb = alt-(i%2)*120
            self._go(a, tt, [(tt+.3, amid, ya+120), (tt+.62, bmid+sw*d*160, ya)], lean=.6); self._go(b, tt, [(tt+.3, bmid, yb+60), (tt+.62, amid-sw*d*160, yb)], lean=.6)
            sdr = 'r' if sw*d > 0 else 'l'
            if i % 2: self.bolt(tt+.05, .35, (self.pos[b][0], 730-self.pos[b][1]), (self.pos[a][0], 730-self.pos[a][1]-60))
            self.pose(a, tt, tt+.3, 'flip'); self.pose(a, tt+.3, tt+.75, 'kick_'+sdr if i % 2 else 'punch_'+sdr); self.pose(b, tt+.3, tt+.75, 'punch_'+('l' if sdr == 'r' else 'r'))
            self.swing(a, tt+.34, .3, -1.0, 2.2); self.swing(b, tt+.42, .3, -1.0, 2.2)
            self.hit(tt+.62, (self.pos[a][0]+self.pos[b][0])/2, 730-(ya+yb)/2-70, text=names[i % 4], kind='slash' if i % 2 == 0 else 'star', dirn=sw*d, shake=15, flash=.32, freeze=.05, size=1.2, aberr=6, slash_ang=-.9+.5*i)
            tt += .7; sw = -sw; i += 1
        # a bay vut len cao roi da bo xuong
        hx = self.pos[b][0]; top = max(self.pos[a][1], self.pos[b][1])+520
        self._go(a, tt, [(tt+.3, hx+d*90, top)], lean=.2); self.pose(a, tt, tt+.35, 'windup_'+('r' if d > 0 else 'l')); self.swing(a, tt+.05, .35, -1.0, -.1, 1.5, .6)
        self.pose(b, tt, tt+.4, 'guard'); self.vspeed(tt+.35, tt+.7, -1)
        td = tt+.38; by_ = self.pos[b][1]; lx = land_x if land_x else min(max(hx-d*380, 200), 1720)
        self._go(a, td, [(td+.3, hx+d*20, by_+40)], lean=.8); self.pose(a, td, td+.35, 'kick_'+('l' if d > 0 else 'r'))
        self.hit(td+.3, hx, 650-by_, text='RẦM!', kind='slash', dirn=d, shake=28, flash=.55, freeze=.1, size=1.7, victim=b, aberr=10, slash_ang=-1.0)
        tl = td+.3; ts = tl+.95
        self._go(b, tl, [(tl+.45, (hx+lx)/2, by_*.45), (ts, lx, 0)], lean=.9); self.pose(b, tl, ts+.2, 'knocked')
        self._go(a, tl, [(tl+.5, (hx+lx)/2+d*80, by_*.5), (ts+.05, lx-d*220, 0)], lean=.7); self.pose(a, tl, ts+.2, 'dash_'+('r' if d > 0 else 'l'))
        self.vspeed(tl, ts, -1)
        self.hit(ts, lx, 800, text='UỲNH!!', dirn=d, shake=34, flash=.6, freeze=.14, size=1.8, dust=True, crack=True, debris=16, wall=False, victim=b, react=self.by, aberr=12)
        self.pose(a, ts+.2, ts+.6, 'guard'); self.pose(b, ts+.2, ts+.8, 'knocked')
        return ts+.6

    # ------------------------------------------------------------ KY NANG / CHIEU THUC
    def skill_giant_staff(self, who, foe, t, name='NHƯ Ý KIM CÔ BỔNG!'):
        """gay phong to khong lo, vung len troi roi dap xuong dat. ~1.3s"""
        self._name(t, name)
        ax, au = self.pos[who]; fx_, fu = self.pos[foe]; d = self._d(who, foe); sd = 'r' if d > 0 else 'l'
        self.pose(who, t, t+.7, 'windup_'+sd); self.swing(who, t, .75, -1.0, -.1, 3.4, 1.0)
        self._go(who, t, [(t+.7, fx_-d*240, fu)], lean=.2)
        self.pose(who, t+.7, t+1.1, 'punch_'+sd); self.swing(who, t+.72, .32, -.1, 2.1, 3.4, 1.0)
        ht = t+1.02
        self.hit(ht, fx_-d*40, 650-fu, text='RẦM!!', kind='slash', dirn=d, shake=36, flash=.6, freeze=.15, size=2.0, dust=fu < 100, crack=fu < 100, debris=18 if fu < 100 else 0, wall=False, victim=foe, react=self._bys(fu), aberr=13, rblur=.07, slash_ang=-1.3)
        nx = self._cl(fx_+d*420); self.pose(foe, ht, ht+.6, 'knocked'); self._go(foe, ht, [(ht+.3, (fx_+nx)/2, fu+200), (ht+.7, nx, 0 if fu < 300 else fu)], lean=.9)
        self.pose(who, ht+.45, ht+.9, 'guard'); return ht+.8

    def skill_clones(self, who, foe, t, n=5, name='PHÂN THÂN BẢY MƯƠI HAI BIẾN!'):
        """hoa nhieu phan than vay quanh dich roi dong loat lao vao chem (~1.5s)"""
        self._name(t, name, col=(.6, 1, .8))
        fx_, fu = self.pos[foe]; ax, au = self.pos[who]; self.clones_.append((who, t, t+1.5, n, foe))
        d = self._d(who, foe); sd = 'r' if d > 0 else 'l'
        self._go(who, t+.2, [(t+.55, fx_-d*420, fu+60)], lean=.4); self.pose(who, t+.2, t+.9, 'flip')
        tt = t+.95
        for i in range(6):
            ang = -.9+i*.5; self.pose(who, tt+i*.09-.03, tt+i*.09+.12, ('kick_' if i % 2 else 'punch_')+('r' if i % 2 == 0 else 'l'))
            self.swing(who, tt+i*.09-.04, .14, -1.0, 2.0)
            self.hit(tt+i*.09, fx_+(i-3)*22, 650-fu-40+(i%3)*30, text=None if i < 5 else 'CHÁT!', kind='slash', dirn=1 if i % 2 else -1, shake=9+i*2, flash=.18, freeze=0, size=.85+.12*i, aberr=3, slash_ang=ang, victim=foe if i == 5 else None)
        self.pose(foe, tt+.5, tt+1.0, 'knocked'); nx = self._cl(fx_+d*380); self._go(foe, tt+.5, [(tt+.75, (fx_+nx)/2, fu+140), (tt+1.15, nx, 0 if fu < 300 else fu)], lean=.8)
        self.pose(who, tt+.6, tt+1.0, 'guard'); self._go(who, tt+.5, [(tt+.8, fx_-d*200, fu)], lean=.3)
        return tt+1.2

    def skill_beam(self, who, foe, t, name='THIÊN CƯƠNG CHƯỞNG!', col=(.4, .8, 1.0), charge=.8, dur_beam=.6):
        """tu khi -> phong tia nang luong lon (~1.6s)"""
        self._name(t, name, col=col)
        self._range(who, foe, t, 650)
        ax, au = self.pos[who]; fx_, fu = self.pos[foe]; d = self._d(who, foe); sd = 'r' if d > 0 else 'l'
        R = self.R.get(who, 125)
        self.pose(who, t, t+charge, 'windup_'+sd); self.pose(who, t+charge, t+charge+dur_beam+.2, 'punch_'+sd)
        hx = ax+d*R*1.2; hy = 730-au-R*.6
        tot = charge+dur_beam; self.fx(t, tot, hx, hy, fx_beam, 1.0, dx=fx_-hx-d*60, dy=(650-fu)-hy, col=col, r=62, charge=charge/tot)
        self.fx(t, charge, ax, 880-au, fx_aura, 1.0, col=col, height=420, w=130)
        ht = t+charge+.12
        self.hit(ht, fx_, 650-fu, text='ẦM!!', kind='star', dirn=d, shake=34, flash=.7, freeze=.13, size=2.1, victim=foe, react=self._bys(fu), dust=fu < 100, crack=fu < 100, debris=14 if fu < 100 else 0, aberr=14, rblur=.08)
        nx = self._cl(fx_+d*520); self.pose(foe, ht, ht+.7, 'knocked'); self._go(foe, ht, [(ht+.35, (fx_+nx)/2, fu+160), (ht+.85, nx, 0 if fu < 300 else fu)], lean=.9)
        self.tint(t, t+tot+.3, col, .22)
        return ht+.8

    def skill_whirl(self, who, foe, t, name='LONG QUYỂN TRẢM!', col=(1, 1, 1), n=3):
        """quay vu khi nhu bao: lo xoay quanh nguoi + vet chem vong tron, quet bay dich (~1.4s)"""
        self._name(t, name, col=(.85, .9, 1))
        ax, au = self.pos[who]; fx_, fu = self.pos[foe]; d = self._d(who, foe)
        self._go(who, t, [(t+.45, fx_-d*190, fu), (t+1.1, fx_-d*190, fu)], lean=.2)
        self.swing(who, t+.45, .7, 0, 2*math.pi*n, 1.35, .6)
        self.attach(who, t+.4, .8, fx_tornado, dx=0, dy=60, size=1.0, h=360, col=col)
        self.pose(who, t+.4, t+1.2, 'flip')
        for i in range(4): self.hit(t+.62+i*.13, fx_-d*30+i*d*5, 650-fu-30+(i%2)*40, text='CHÁT!' if i == 3 else None, kind='slash', dirn=d, shake=10+i*3, flash=.2, freeze=.02, size=1.0+.12*i, aberr=4, slash_ang=-1.2+i*.7, victim=foe if i == 3 else None)
        ht = t+1.15; nx = self._cl(fx_+d*430); self.pose(foe, ht, ht+.6, 'knocked'); self._go(foe, ht, [(ht+.3, (fx_+nx)/2, fu+220), (ht+.75, nx, 0 if fu < 300 else fu)], lean=1.0, spin=-5)
        self.pose(who, ht+.1, ht+.6, 'guard'); return ht+.75

    def skill_quake(self, who, foe, t, name='ĐỊA LIỆT TRẢM!'):
        """dap vu khi xuong dat: vet nut chay doc mat dat toi cho dich, da vang len, dich bi hat tung (~1.5s)"""
        self._name(t, name, col=(1, .75, .3))
        ax, au = self.pos[who]; fx_, fu = self.pos[foe]; d = self._d(who, foe); sd = 'r' if d > 0 else 'l'
        self.pose(who, t, t+.5, 'windup_'+sd); self.swing(who, t, .5, -1.0, -.1, 1.8, .5)
        self.pose(who, t+.5, t+.9, 'punch_'+sd); self.swing(who, t+.5, .28, -.1, 2.0, 1.8, .5)
        self.hit(t+.74, ax+d*230, 790, text='RẦM!', kind='star', dirn=d, shake=22, flash=.35, freeze=.07, size=1.4, dust=True, crack=True, debris=10, react=self.by, aberr=7)
        self.fx(t+.74, .7, ax+d*200, 880, fx_cracklong, 1.0, dx=(fx_-ax-d*200)*1.0+d*40, seed=int(t*10))
        ht = t+1.12
        self.hit(ht, fx_, 650-fu, text='UỲNH!', kind='star', dirn=d, shake=30, flash=.5, freeze=.1, size=1.8, victim=foe, dust=True, crack=True, debris=14, react=self.by, aberr=11)
        self.pose(foe, ht, ht+.8, 'knocked'); self._go(foe, ht, [(ht+.4, fx_+d*60, 520), (ht+.95, fx_+d*190, 0)], lean=1.0, spin=-4)
        self.pose(who, ht+.2, ht+.8, 'guard'); return ht+1.0

    def skill_fire(self, who, foe, t, name='TAM MUỘI CHÂN HỎA!', n=3):
        """loat cau lua bay toi dich + lua boc quanh nguoi (~1.4s)"""
        self._name(t, name, col=(1, .5, .15))
        self._range(who, foe, t, 600)
        ax, au = self.pos[who]; fx_, fu = self.pos[foe]; d = self._d(who, foe); sd = 'r' if d > 0 else 'l'; R = self.R.get(who, 125)
        self.fx(t, .6, ax, 880-au, fx_aura, 1.0, col=(1, .45, .1), height=460, w=140)
        self.pose(who, t, t+.5, 'windup_'+sd)
        for i in range(n):
            ts = t+.5+i*.2; self.pose(who, ts-.02, ts+.2, 'punch_'+sd)
            sy = 730-au-R*.7+(i-1)*50; ty = 650-fu+(i-1)*30
            self.bolt(ts, .38, (ax+d*R*1.1, sy), (fx_, ty), size=1.25, col=(1, .5+.1*i, .15))
            self.hit(ts+.38, fx_-d*30, ty, text='BÙNG!' if i == n-1 else None, kind='star', dirn=d, shake=14+i*5, flash=.3, freeze=.04, size=1.1+.2*i, victim=foe if i == n-1 else None, react=self._bys(fu), aberr=6)
        ht = t+.5+n*.2+.38; nx = self._cl(fx_+d*340); self.pose(foe, ht, ht+.6, 'knocked'); self._go(foe, ht, [(ht+.3, (fx_+nx)/2, fu+140), (ht+.7, nx, 0 if fu < 300 else fu)], lean=.8)
        self.pose(who, ht, ht+.5, 'guard'); self.tint(t, ht+.3, (1, .4, .1), .2)
        return ht+.7

    def skill_water(self, who, foe, t, name='THỦY LONG ĐẢ!'):
        """rong nuoc xoan lao toi dich (~1.2s)"""
        self._name(t, name, col=(.45, .8, 1))
        self._range(who, foe, t, 600)
        ax, au = self.pos[who]; fx_, fu = self.pos[foe]; d = self._d(who, foe); sd = 'r' if d > 0 else 'l'; R = self.R.get(who, 125)
        self.pose(who, t, t+.4, 'windup_'+sd); self.pose(who, t+.4, t+.9, 'punch_'+sd)
        sx0 = ax+d*R*1.1; sy0 = 730-au-R*.6; ex, ey = fx_-sx0, 650-fu-sy0
        self.fx(t+.35, .7, sx0, sy0, fx_dragon, 1.0, dx=ex, dy=ey, r=42)
        ht = t+.35+.7*.92
        self.hit(ht, fx_, 650-fu, text='ÀO!!', kind='star', dirn=d, shake=26, flash=.5, freeze=.1, size=1.8, victim=foe, react=self._bys(fu), dust=False, aberr=10, rblur=.06)
        nx = self._cl(fx_+d*400); self.pose(foe, ht, ht+.6, 'knocked'); self._go(foe, ht, [(ht+.3, (fx_+nx)/2, fu+170), (ht+.75, nx, 0 if fu < 300 else fu)], lean=.9)
        self.pose(who, ht, ht+.5, 'guard'); self.tint(t+.3, ht+.3, (.3, .6, 1), .2); return ht+.8

    def skill_lightning(self, who, foe, t, name='LÔI ĐÌNH TRẢM!'):
        """trieu set tu troi danh xuong dich (~1.3s)"""
        self._name(t, name, col=(.85, .7, 1))
        self._range(who, foe, t, 560)
        ax, au = self.pos[who]; fx_, fu = self.pos[foe]; d = self._d(who, foe); sd = 'r' if d > 0 else 'l'
        self.pose(who, t, t+.6, 'cheer'); self.fx(t, .6, ax, 880-au, fx_aura, 1.0, col=(.7, .3, 1), height=480, w=150)
        self.tint(t+.3, t+1.2, (.3, .15, .6), .35)
        for k in range(3): self.fx(t+.5+k*.14, .42, fx_+(k-1)*70, 650-fu+130, fx_strike, 1.0, top=-1700-fu, w=1.7)
        self.screen(t+.5, t+.95, lambda cr, a: (cr.set_source_rgba(1, 1, 1, .45*(1-a)**2), cr.rectangle(0, 0, 1920, 1080), cr.fill()))
        ht = t+.72
        self.hit(ht, fx_, 650-fu, text='ẦM!!', kind='star', dirn=d, shake=34, flash=.75, freeze=.12, size=2.0, victim=foe, react=self._bys(fu), dust=fu < 100, crack=fu < 100, debris=10 if fu < 100 else 0, aberr=13, rblur=.06)
        self.pose(foe, ht, ht+.7, 'knocked'); self._go(foe, ht, [(ht+.3, fx_-d*40, fu+120), (ht+.7, fx_-d*60, 0 if fu < 300 else fu)], lean=.5)
        self.pose(who, ht+.2, ht+.8, 'guard'); return ht+.9


    # ------------------------------------------------------------ dan canh TU DONG lap day khoang thoi gian
    def brawl(self, a, foes, t0, t1, skills=(), sky=False, counter=True, cam=True, bysky=None):
        """lap day [t0,t1] bang cac don: lao danh -> ne -> phan don -> doi don -> chieu ... (a chu dong, foes la 1 hoac nhieu doi thu).
        skills: danh sach ('ten', {kw}) vi du ('giant_staff', {}) , ('beam', dict(col=(1,.5,.2))). sky=True: chen 1 hiep bay len troi (neu du gio).
        Tra ve gio ket thuc; tu dat camera bam theo (autocam)."""
        foes = list(foes) if isinstance(foes, (list, tuple)) else [foes]
        for w in [a]+foes:
            if w not in self.pos: raise KeyError(w+' chua F.start()')
        for w in foes[:3]:       # moi dich buoc vao san dau truoc khi danh (de camera theo kip, khong danh sat mep man hinh)
            wx, wu = self.pos[w]
            if wx != self._cl(wx):
                self._go(w, max(0.0, t0-.5), [(t0, self._cl(wx), wu)], lean=.2); self.pose(w, max(0.0, t0-.5), t0, 'dash_'+('l' if wx > 960 else 'r'))
        ax0, au0 = self.pos[a]
        if ax0 != self._cl(ax0): self._go(a, max(0.0, t0-.5), [(t0, self._cl(ax0), au0)], lean=.2)
        t = t0; k = 0; fi = 0; sk = list(skills); si = 0; did_sky = False
        plan = ['rush', 'rush', 'counter', 'skill', 'trade', 'rush', 'counter', 'skill', 'rush', 'trade']
        self.quiet(t0, t1)
        while True:
            budget = t1-t-.5
            if budget < 1.0: break
            kind = plan[k % len(plan)]; k += 1
            if sky and not did_sky and t-t0 > (t1-t0)*.25 and budget > 5.4: kind = 'sky'
            foe = foes[fi % len(foes)]
            if kind == 'sky' and budget > 5.4:
                t = self.sky(a, foes[0], t+.1, dur=min(4.8, budget-.7)); did_sky = True
            elif kind == 'skill' and sk and budget > 2.7:
                nm, kw = sk[si % len(sk)]; si += 1; t = getattr(self, 'skill_'+nm)(a, foe, t+.1, **kw)
            elif kind == 'trade' and budget > 1.6 and foe in self.wp and a in self.wp:
                t = self.trade(a, foe, t+.05, n=4)
            elif kind == 'counter' and counter and budget > 2.0 and (foe in self.wp or foe == foes[0]):
                t = self.dodge(a, foe, t+.05); t = self.rush(foe, a, t, text=None, push=240); fi += 1
                t += .15
            else:
                t = self.rush(a, foe, t+.1, kind=('kick' if k % 4 == 0 else 'swing' if a in self.wp else 'punch'), heavy=(k % 3 == 0), text=['BỐP!', 'CHÁT!', 'RẦM!', 'ẦM!'][k % 4]); fi += 1
        if cam: self.autocam(t0, t+.4, who=[a]+foes[:2])
        return t

    # ------------------------------------------------------------ camera tu bam theo
    def where(self, who, tc):
        ps = self._path_state(who, tc)
        if ps: return ps['x'], ps['up']
        return self._x(who, tc, self.pos0.get(who, self.pos[who][0])), 0.0
    def autocam(self, t0, t1, who=None, step=.22, base=(1.08, 640), tight=1.0):
        """tao camera bam theo cac nhan vat dang danh (trung diem + do cao), zoom theo khoang cach/do cao. goi SAU khi dan canh xong."""
        who = who or self.tracked; pts = []; n = int((t1-t0)/step)+1
        for i in range(n+1):
            tc = min(t0+i*step, t1); xs = []; ups = []
            for w in who: x, u = self.where(w, tc); xs.append(x); ups.append(u)
            mx = sum(xs)/len(xs); mu = sum(ups)/len(ups); sp = max(max(xs)-min(xs), (max(ups)-min(ups))*1.1)
            z = clamp(1.26-sp/1400-mu/5200, .72, 1.25)*tight
            if mu < 150: z = max(z, 1.02)    # o mat dat khong lui xa qua mep nen (tranh vet keo dan)
            fy = (base[1]-60)-mu*1.0 if mu > 150 else base[1]-mu*.5
            if mu > 150: fy = 730-mu-40
            pts.append((tc, mx, fy, z))
        sm = []
        for i, p in enumerate(pts):   # lam muot
            a = pts[max(0, i-1)]; b = pts[min(len(pts)-1, i+1)]; sm.append((p[0], (a[1]+2*p[1]+b[1])/4, (a[2]+2*p[2]+b[2])/4, (a[3]+2*p[3]+b[3])/4))
        for i in range(len(sm)-1):
            p, q = sm[i], sm[i+1]; self.cam(p[0], q[0], (p[1], p[2]), (q[1], q[2]), p[3], q[3], 'lin')
        if self.maxup > 450: self.sky = True

    def finish(self):
        pass

    # ------------------------------------------------------------ ap dung moi khung
    def apply(self, S, t, default_x=None):
        super().apply(S, t, default_x)
        tc = self.tc(t); X = S.setdefault('x', {}); D = S['dy']
        if any(a-.3 <= tc <= b+.3 for a, b in self.quiet_w): S['no_fx'] = set(S.get('no_fx', set())) | set(self.tracked)   # khong hien dau '?' trong luc danh
        if any(a-.3 <= tc <= b+.3 for a, b in self.quiet_w):      # dang danh: bo bo cuc dong nguoi cho cac vo si (ti le/hang/do cao)
            for w in self.tracked:
                S.setdefault('rs', {})[w] = 1.0; S.setdefault('depth', {})[w] = 1
                if w in S.get('crowd_dy', {}): D[w] = D.get(w, 0)-S['crowd_dy'][w]
        # phan than (ghosts)
        for who, t0, t1, n, foe in self.clones_:
            if t0 <= tc <= t1:
                u = clamp((tc-t0)/.9); fxx = X.get(foe, 900); wx = X.get(who, 700); gh = []
                for i in range(n):
                    ang = i/n*6.283+tc*2.4; dx = fxx-wx+math.cos(ang)*(380-140*u); dd = -math.sin(ang)*70*(1-.3*u)
                    gh.append((dx, .62*math.sin(math.pi*clamp((tc-t0)/(t1-t0)))+.1, dd))
                S.setdefault('ghosts', {}).setdefault(who, []).extend(gh)
        items = S['items']
        for who, t0, t1 in self.mounts:       # may Can Dau Van duoi chan
            if t0 <= tc <= t1 and who in X:
                up = -D.get(who, 0); a = clamp((tc-t0)/(t1-t0))
                if up > 80: items.append((lambda cr, sx, sy, s, a=a: fx_cloud(cr, sx, sy, s*.9, a), X[who], GROUND-up+20, 1.0))
        for who, t0, dur, fn, dx, dy, size, kw in self.attach_:
            if t0 <= tc <= t0+dur and who in X:
                up = -D.get(who, 0); items.append((lambda cr, sx, sy, s, a=(tc-t0)/dur, fn=fn, size=size, kw=kw: fn(cr, sx, sy, s*size, a, **kw), X[who]+dx, GROUND-up+dy+170, 1.0))
        # vu khi
        for who, wp in self.wp.items():
            if who not in X or who not in S['show']: continue
            R = wp['R']; foe = wp['foe']; fo = X.get(foe, X[who]+1)
            f = 1 if fo >= X[who] else -1
            def state(tt):
                nm = self._pose_name(who, tt); nm = nm[0] if nm else 'stand'
                if nm == 'flip': ang = tt*17; ln = 1.0
                else: ang = ANG.get(nm, .28); ln = LEN.get(nm, 1.0)
                gr = 1.0; gl = 0.0
                for (s0, dur, a0, a1, grow, glow) in self.swings.get(who, []):
                    if s0 <= tt <= s0+dur:
                        u = (tt-s0)/dur; ang = lerp(a0, a1, e_out(u) if abs(a1-a0) < 4 else u); gr = lerp(1, grow, math.sin(math.pi*u)**.6 if grow > 1 else 1); gl = glow*math.sin(math.pi*u)
                        if a1 < -.05 and grow > 3: gr = lerp(1, grow, e_out(u))
                return ang, ln*gr, gl
            ang, ln, gl = state(tc)
            up = -D.get(who, 0); hx = X[who]+f*R*1.25; hy = GROUND-up-R*1.7
            if S['base'].get(who, {}).get('pose') == 'knocked' or self._pose_name(who, tc) and self._pose_name(who, tc)[0] in ('knocked', 'fall'): hx = X[who]+f*R*.5; hy = GROUND-up-R*.7
            trail = []
            for k in (.035, .07, .105, .14):
                a2, l2, _ = state(tc-k); trail.append((a2, l2))
            kind = wp['kind']
            def drw(cr, sx, sy, s, ang=ang, ln=ln, gl=gl, f=f, R=R, kind=kind, trail=trail, tc=tc):
                cr.save(); cr.translate(sx, sy); cr.scale(s, s)
                # vet quet (hinh quat) khi vung manh
                sp = abs(ang-trail[1][0]) if trail else 0
                if sp > .35:
                    for i, (a2, l2) in enumerate(trail):
                        a_ = ang if i == 0 else trail[i-1][0]
                        Lx = R*3.0*ln*.7; cr.new_path(); cr.move_to(0, 0)
                        cr.line_to(f*math.sin(a_)*Lx, -math.cos(a_)*Lx); cr.line_to(f*math.sin(a2)*Lx, -math.cos(a2)*Lx); cr.close_path()
                        cr.set_source_rgba(1, .95, .7, .34-.07*i); cr.fill()
                dx_, dy_ = f*math.sin(ang), -math.cos(ang); cr.rotate(math.atan2(dy_, dx_))
                draw_weapon(cr, kind, R, ln, gl, tc); cr.restore()
            items.insert(0, (drw, hx, hy, 1.0))     # duoi chu/hieu ung: chu 'UYNH!!' khong bi vu khi che
        return S


def hook(S, t, TL, make):
    """goi o cuoi stage() cua canh: tao Fight mot lan (make(TL) dung TL.SCHED de lay gio cau thoai) roi ap dung moi khung."""
    F = getattr(TL, '_F', None)
    if F is None: F = TL._F = make(TL)
    F.apply(S, t); return F
