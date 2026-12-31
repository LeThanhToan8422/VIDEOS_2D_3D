"""Tập 8: đàn ong ôm ong bắp cày.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   khung xem thử        python build.py bia [giây]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import numpy as np, cairo
import plan as P, kit, chars
from lines import LINES, THUMB


def fib(n):
    """n điểm trải đều trên mặt cầu"""
    out = []
    for j in range(n):
        z = 1-2*(j+.5)/n; r = math.sqrt(1-z*z); a = j*2.39996
        out.append((r*math.cos(a), r*math.sin(a), z))
    return out
SPHERE = fib(64)


def bug(cr, x, y, s, t, hornet=False, expr='flat', face=1, mouth='flat', flap=True, rot=0.0, phase=0.0, chew=False):
    """côn trùng có mặt: gốc giữa ngực, rộng ~120 đơn vị; face = -1 quay sang trái"""
    body, stripe, headc = ('#f08a1c', '#2b1d14', '#ffb52e') if hornet else ('#ffcf3a', '#6b3f1c', '#ffe27a')
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s*face, s)
    def disc(cx, cy, rx, ry, fill, lw=2.6):
        chars.ell(cr, cx, cy, rx, ry); chars.col(cr, fill); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(lw); cr.stroke()
    w = math.sin(t*60+phase*7)*.45 if flap else .1
    for dx, a in ((-14, -.9), (2, -.45)):
        cr.save(); cr.translate(dx, -12); cr.rotate(a+w)
        chars.ell(cr, -4, -24, 13, 28); cr.set_source_rgba(.86, .94, 1, .72); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(2.2); cr.stroke(); cr.restore()
    for k in (-1, 0, 1): chars.stroke_line(cr, [(k*8, 14), (k*15, 29), (k*19, 37)], 3.6)
    disc(-38, 8, 34, 25 if not hornet else 23, body)
    cr.save(); chars.ell(cr, -38, 8, 33, 24 if not hornet else 22); cr.clip()
    for k in (-1, 0, 1):
        cr.rectangle(-38+k*19-5, -30, 10, 70); chars.col(cr, stripe); cr.fill()
    cr.restore()
    cr.new_path(); cr.move_to(-70, 4); cr.line_to(-84, 14); cr.line_to(-68, 17); cr.close_path(); chars.col(cr, chars.INK); cr.fill()
    disc(0, 2, 19, 18, '#4a2c1a' if hornet else '#e0a51f')
    for sg in (-1, 1): chars.stroke_line(cr, [(28+sg*9, -22), (32+sg*17, -40), (40+sg*20, -44)], 3.0); disc(40+sg*20, -44, 3.6, 3.6, chars.INK, 1)
    disc(30, -2, 27, 26, headc)
    if hornet:
        g = 5+4*abs(math.sin(t*13)) if chew else 4
        for sg in (-1, 1):
            cr.new_path(); cr.move_to(30+sg*9, 20); cr.curve_to(30+sg*(14+g), 30, 30+sg*(6+g), 40, 30+sg*g*.4, 34); cr.line_to(30+sg*6, 27); cr.close_path()
            chars.col(cr, '#b5482a'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(2.2); cr.stroke()
    cr.save(); cr.translate(30, -3); chars.face(cr, 0, 0, expr, mouth, (t+phase*3) % 3.1 < .1); cr.restore()
    cr.restore()


class Ep(kit.Episode):
    thumb = THUMB
    thumb_at = P.at(3, .6)
    ask = ('TO XÁC', 'HAY ĐÔNG?')

    def _bee(self, cr, pr, p, t, size=1.0, **kw):
        q = pr(p)
        if q: bug(cr, q[0], q[1], q[3]*.0085*size, t, **kw)

    def _guards(self, cr, pr, t, i, k):
        """đàn ong quanh tổ (trước khi ôm)"""
        h = P.hornet(t); r = random.Random(4)
        for j in range(14):
            sg = 1 if j % 2 else -1
            home = (sg*r.uniform(1.6, 3.2), r.uniform(-1.6, .2), r.uniform(1.4, 6.2))
            x, y, z = home
            if i == 0:
                u = P.ease((k-.45-.02*j)/.35); x, y, z = P.vlerp(home, P.add(h, (sg*(1.1+.08*j), -.4+.06*j, math.sin(j*2.1)*1.2)), u)
            p = (x+.12*math.sin(t*7+j), y, z+.14*math.sin(t*9+j*2))
            expr = {0: 'angry', 1: 'shock', 2: 'angry', 3: 'angry'}[i]
            self._bee(cr, pr, p, t, .85, expr=expr, face=-sg, phase=j*.13)

    def _ball(self, cr, pr, t, i, k):
        h = P.hornet(t); u = P.ball(t)
        c = P.NEST; R = 1.45
        jit = .06 if i in (5, 6, 7) else .025
        bees = []
        for j, (dx, dy, dz) in enumerate(SPHERE):
            d = min(1.0, max(0.0, u*1.5-(j % 16)/32))
            if i == 10: d = u
            spread = P.lerp(3.6 if i != 10 else 3.2, R, d)
            p = (c[0]+dx*spread+jit*math.sin(t*41+j), c[1]+dy*spread*.6, c[2]+dz*spread+jit*math.sin(t*53+j*3))
            bees.append((dy, j, p, dx, dz))
        hot = i in (7, 8, 9)
        def one(dy, j, p, dx, dz):
            expr = 'happy' if i == 10 and k > .5 else ('strain' if u > .8 else 'angry')
            self._bee(cr, pr, p, t, .8, expr=expr, face=-1 if dx > 0 else 1, flap=u < .9 or i == 10, rot=(dz*.5 if u > .8 else 0), phase=j*.07)
        for b in sorted(bees, key=lambda b: -b[0]):
            if b[0] > -.15: one(*b)
        if i != 10:
            q = pr(P.add(h, (-.5, -.3, 0)))
            if q: bug(cr, q[0], q[1], q[3]*.0150, t, hornet=True, expr='shock' if i == 4 and k < .7 else ('worry' if i < 8 else 'strain'), mouth='open' if i in (5, 7) else 'flat')
        front = [b for b in bees if b[0] <= -.15]
        for b in sorted(front, key=lambda b: -b[0]):
            if i != 10 and u > .5 and abs(b[3]) < .5 and abs(b[4]) < .5: continue      # chừa mặt ong bắp cày
            one(*b)
        if hot:
            q = pr(c)
            if q:
                g = cairo.RadialGradient(q[0], q[1], 0, q[0], q[1], q[3]*2.4)
                g.add_color_stop_rgba(0, 1, .25, .05, .32); g.add_color_stop_rgba(1, 1, .25, .05, 0)
                cr.set_source(g); cr.arc(q[0], q[1], q[3]*2.4, 0, 2*math.pi); cr.fill()

    def _thermo(self, cr, v, x=935, y=520):
        cr.save(); cr.new_path(); cr.rectangle(x-42, y, 84, 520); chars.col(cr, '#ffffff'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(10); cr.stroke()
        f = P.clamp((v-25)/25)
        cr.rectangle(x-20, y+500-480*f, 40, 480*f); chars.col(cr, '#e8453c'); cr.fill()
        cr.arc(x, y+540, 62, 0, 2*math.pi); chars.col(cr, '#e8453c'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.stroke()
        cr.restore()
        kit.mark(cr, f'{v:.0f}°', x-20, y-30, 100, '#ffd23f')

    def fx(self, cr, t, pr):
        i, k = P.seg(t)
        if i <= 3:
            self._guards(cr, pr, t, i, k)
            h = P.hornet(t)
            q = pr(h)
            if q:
                expr, mouth, chew, rot = 'angry', 'flat', False, 0.0
                if i == 1: expr, chew = 'angry', True
                if i == 2: expr = 'smug'
                if i == 3: expr, mouth = ('smug' if k < .6 else 'joy'), ('open' if k < .6 else 'flat')
                bug(cr, q[0], q[1], q[3]*.0170, t, hornet=True, expr=expr, face=-1 if i == 0 else 1, mouth=mouth, chew=chew, rot=rot)
            if i == 1:                                             # một con ong bị cắn văng ra, hoa mắt
                u = P.clamp((k-.45)/.5)
                if u < .05: p = (h[0]+1.3-.6*P.clamp(k/.45), h[1]-.5, h[2]-.2)
                else: p = (h[0]+.7+2.2*u, h[1]-.5, h[2]-.2-2.6*u*u)
                self._bee(cr, pr, p, t, 1.0, expr='shock' if u > 0 else 'angry', face=-1, rot=u*9, flap=u == 0)
                q = pr((h[0]+.9, h[1]-.6, h[2]))
                if q and .43 < k < .62: kit.burst(cr, q[0], q[1], 120, '#ffe14a', 11)
            if i == 2:                                             # chích không thủng
                for n, a in enumerate((.18, .45, .72)):
                    u = (k-a)/.16
                    if -1.2 < u < 1.6:
                        d = 1.0-u*.9 if u < .55 else .5+(u-.55)*2
                        self._bee(cr, pr, (h[0]-d-.1, h[1]-.9, h[2]+.8-n*.75), t, 1.35, expr='strain' if u < .55 else 'shock', face=1)
                    if 0 < u-.45 < .5:
                        q = pr((h[0]-.45, h[1]-1.0, h[2]+.7-n*.75))
                        if q: kit.burst(cr, q[0], q[1], 80, '#ffffff', 9); kit.mark(cr, 'CẠCH', q[0]-40, q[1]-80, 70, '#ffffff')
        elif i != 6:
            self._ball(cr, pr, t, i, k)
            if i == 10:
                q = pr(P.hornet(t))
                if q:
                    u = P.clamp((k-.25)/.45)
                    bug(cr, q[0], q[1], q[3]*.0150, t, hornet=True, expr='strain', flap=False, rot=u*2.9)
                    if u >= 1:
                        for j in range(4):
                            a = t*4+j*1.57; kit.burst(cr, q[0]+110*math.cos(a), q[1]-120+30*math.sin(a), 26, '#ffd23f', 5)
        if i == 5:
            r = random.Random(int(t*8))
            q = pr(P.NEST)
            if q:
                for j in range(5):
                    a = r.uniform(0, 6.28); kit.mark(cr, 'RÙ', q[0]+390*math.cos(a), q[1]+470*math.sin(a)*.8, 76, '#ffd23f')
        if i == 7: self._thermo(cr, P.temp(t))
        if i == 8:
            q0 = pr(P.NEST)
            if q0:
                for j in range(10):
                    u = (t*.55+j/10) % 1; x = q0[0]+(j-4.5)*78; y = q0[1]+240-u*600
                    cr.new_path(); cr.arc(x, y, 46, 0, 2*math.pi); cr.set_source_rgba(.75, .8, .88, .75*(1-u*.6)); cr.fill_preserve(); chars.col(cr, chars.INK, 1-u*.6); cr.set_line_width(5); cr.stroke()
                    cr.select_font_face('Arial', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(34)
                    chars.col(cr, chars.INK, 1-u*.6); cr.move_to(x-34, y+12); cr.show_text('CO₂')
        if i == 9:                                                 # hai cột chịu nóng
            for n, (name, v, col, a) in enumerate((('BẮP CÀY', 46, '#f08a1c', .12), ('ONG MẬT', 50, '#ffcf3a', .42))):
                u = P.ease_out((k-a)/.25)
                if u <= 0: continue
                x = 260+n*560; hpx = (v-34)*40*u
                cr.rectangle(x-95, 1300-hpx, 190, hpx); chars.col(cr, col); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(10); cr.stroke()
                kit.mark(cr, f'{v}°', x, 1270-hpx, 120, '#ffffff'); kit.mark(cr, name, x, 1370, 62, '#ffffff')

    def titles(self, img, t):
        i, k = P.seg(t)
        if i == 0 and k > .7: kit.text(img, 'ÔM NÓ?!', 260, 170, kit.YELLOW, 20)
        if i == 4 and k > .6: kit.text(img, 'QUẢ CẦU ONG', 250, 120, kit.YELLOW, 18)
        if i == 5 and k > .4: kit.text(img, 'RUNG CƠ, KHÔNG ĐẬP CÁNH', 240, 74, kit.WHITE, 13)
        if i == 6: kit.text(img, 'RUN = SINH NHIỆT', 260, 100, kit.WHITE, 16)
        if i == 9: kit.text(img, 'CHỊU NÓNG (khi nhiều CO2)', 230, 74, kit.WHITE, 13)
        if i == 10 and P.part(t)[0] == 10 and k > .7: kit.text(img, 'BỊCH!', 260, 200, kit.RED, 22)

    def sounds(self, add, rng):
        SR = kit.SR
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        def buzz(v, f, d):
            tt = np.arange(int(d*SR))/SR; e = np.sin(np.pi*tt/d)**.5
            ph = 2*np.pi*f*tt+2.5*np.sin(2*np.pi*13*tt)
            return v*(np.sin(ph)+.5*np.sin(2*ph)+.33*np.sin(3*ph))*e
        def hit(v, f, d=.3):
            tt, e = env(d, 14); return v*(np.sin(2*np.pi*f*tt)+.4*rng.standard_normal(len(tt))*np.exp(-tt*30))*e
        add(P.at(0, 0), buzz(.05, 110, P.SEG[1]*.9))
        add(P.at(1, .45), hit(.45, 90))
        for a in (.18, .45, .72): add(P.at(2, a+.07), hit(.22, 1400, .2))
        for j in range(7): add(P.at(4, j*.1), buzz(.03+.004*j, 220+j*8, .35))
        add(P.at(5, 0), buzz(.06, 175, P.SEG[6]-P.SEG[5]))
        add(P.at(7, 0), buzz(.035, 190, P.SEG[8]-P.SEG[7]))
        for j in range(8): add(P.at(7, .08+j*.09), hit(.08, 500+j*70, .15))
        for j in range(6): add(P.at(8, .1+j*.14), hit(.06, 300+j*30, .2))
        add(P.at(10, .7), hit(.7, 60, .6))


if __name__ == '__main__':
    Ep(HERE, P, LINES).run(sys.argv[1:])
