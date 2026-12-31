"""Tập 6: chặt dây thang máy.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   khung xem thử        python build.py bia [giây]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import numpy as np, cairo
import plan as P, kit, chars
from lines import LINES, THUMB


class Ep(kit.Episode):
    thumb = THUMB
    thumb_at = P.at(0, .3)

    def _tag(self, cr, pr, p, s, size=64, fill='#ffffff', box='#1d1410'):
        q = pr(p)
        if not q: return
        w = len(s)*size*.64
        x = min(max(q[0], w/2+24), P.W-w/2-24); y = q[1]
        chars.col(cr, box); cr.rectangle(x-w/2, y-size*.9, w, size*1.25); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(8); cr.stroke()
        kit.mark(cr, s, x, y, size, fill)

    def _axe(self, cr, pr, t):
        i, k = P.seg(t)
        if i == 0: u = 0.0 if k < .7 else P.ease_out((k-.7)/.2)*.45
        elif i == 5: u = P.clamp((k-(P.CUT-.07))/.07)
        else: return
        hand, blade = pr((P.SIDE+.75, -.35, 2.0)), pr((P.SIDE+.05, -.35, P.SIDE_Z))
        if not hand or not blade: return
        up = math.atan2(-1.0, -.15); down = math.atan2(blade[1]-hand[1], blade[0]-hand[0])
        a = up+(down-up)*u; L = math.dist(hand[:2], blade[:2])
        end = (hand[0]+L*math.cos(a), hand[1]+L*math.sin(a))
        chars.stroke_line(cr, [hand[:2], end], hand[3]*.17); chars.stroke_line(cr, [hand[:2], end], hand[3]*.1, '#a8653a')
        cr.save(); cr.translate(*end); cr.rotate(a); s = hand[3]*.01
        cr.new_path(); cr.move_to(-26*s, -6*s); cr.line_to(16*s, -10*s); cr.line_to(28*s, -44*s); cr.curve_to(-6*s, -56*s, -40*s, -46*s, -46*s, -34*s); cr.close_path()
        chars.col(cr, '#c9d2de'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(6); cr.stroke(); cr.restore()

    def fx(self, cr, t, pr):
        i, k = P.seg(t)
        self._axe(cr, pr, t)
        if i == 1 and k > .62:                                     # hàng vỡ tung
            u = P.clamp((k-.62)/.3); r = random.Random(3)
            for j in range(24):
                p = pr((P.OLD+r.uniform(-1.5, 1.5)*(1+u*1.6), -1.0, .2+r.uniform(.4, 2.6)*math.sin(min(1, u*1.2)*math.pi*.8)))
                if p:
                    cr.save(); cr.translate(p[0], p[1]); cr.rotate(r.uniform(0, 6)+u*5); cr.rectangle(-p[3]*.14, -p[3]*.04, p[3]*.28, p[3]*.08)
                    chars.col(cr, '#c9914f'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(4); cr.stroke(); cr.restore()
        if i == 3 and k > .15:
            for j in range(5):
                u = (t*1.4+j/5) % 1
                p = pr((-1.9+j*.6, -3.0, 3.2+u*.9))
                if p: kit.mark(cr, 'HA', p[0], p[1], 150-45*u, '#ffd23f')
        if i == 5 and P.CUT <= k < P.CUT+.14:
            p = pr((P.SIDE, -.3, P.SIDE_Z))
            if p: kit.burst(cr, p[0], p[1], 190, '#ffe14a', 13)
        if i == 7 and k > .45:
            z = P.lift(t)
            self._tag(cr, pr, (0, 0, z+4.75), 'LÒ XO', 104, '#8fc4ff')
            for sg in (-1, 1): self._tag(cr, pr, (sg*1.0, 0, z+2.35), 'CHỐT', 92, '#ff8a7a')
        if i in (8, 9):
            z = P.lift(t)
            if i == 8:
                a, b = pr((0, -.3, z+4.3)), pr((0, -.3, z+4.8))
                if a and b: kit.arrow(cr, a[:2], b[:2], '#ffd23f', 18, False)
                for sg in (-1, 1):
                    a, b = pr((sg*1.55, -.3, z+2.55)), pr((sg*.75, -.3, z+2.55))
                    if a and b and k > .45: kit.arrow(cr, a[:2], b[:2], '#ffd23f', 16, False)
            elif k > .36:
                for sg in (-1, 1):
                    p = pr((sg*1.55, -.2, z+3.05))
                    if p and k < .62: kit.burst(cr, p[0], p[1], 90, '#ffe14a', 11)
                    a, b = pr((sg*.55, -.3, z+2.45)), pr((sg*1.45, -.3, z+2.45))
                    if a and b: kit.arrow(cr, a[:2], b[:2], '#ff5a3c', 16, False)
        if i == 10:                                                # then cửa tự sập
            s = P.ease_out(k/.2); u = P.ease_out((k-.45)/.12)
            cr.save(); cr.translate(610, 560); cr.scale(1.4*s, 1.4*s)
            chars.col(cr, '#fff7de'); cr.rectangle(-300, -200, 600, 400); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(12); cr.stroke()
            chars.col(cr, '#a8653a'); cr.rectangle(-270, -170, 230, 340); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(8); cr.stroke()
            chars.col(cr, '#6b3a28'); cr.rectangle(150, -170, 120, 340); cr.fill_preserve(); chars.col(cr, chars.INK); cr.stroke()
            x = -130+u*175
            chars.col(cr, '#e8453c'); cr.rectangle(x, -30, 160, 60); cr.fill_preserve(); chars.col(cr, chars.INK); cr.stroke()
            for dx in (-150, -60): chars.col(cr, '#4a4f5c'); cr.rectangle(dx, -46, 26, 92); cr.fill_preserve(); chars.col(cr, chars.INK); cr.stroke()
            if u < 1: kit.arrow(cr, (-40, -110), (90, -110), '#ffd23f', 18, False)
            else: kit.mark(cr, 'CẠCH!', 40, -80, 90, '#ffd23f')
            cr.restore()

    def titles(self, img, t):
        i, k = P.seg(t)
        if i == 1 and k > .62: kit.text(img, 'RẦM!', 320, int(190*(1+.3*max(0, 1-(k-.62)*9))), kit.RED, 20)
        if i == 5 and k > P.CUT: kit.text(img, 'PHẬP!', 300, int(220*(1+.3*max(0, 1-(k-P.CUT)*9))), kit.RED, 20)
        if i == 6 and k > .62: kit.text(img, 'AN TOÀN!', 280, int(170*(1+.3*max(0, 1-(k-.62)*9))), kit.YELLOW, 20)
        if i == 8 and k > .2: kit.text(img, 'DÂY CĂNG: CHỐT THỤT', 250, 90, kit.WHITE, 15)
        if i == 9 and k > .3: kit.text(img, 'DÂY ĐỨT: CHỐT BẬT', 250, 92, kit.YELLOW, 15)
        if i == 2 and k > .5: kit.text(img, 'ĐỨT DÂY CŨNG KHÔNG RƠI?', 260, 80, kit.YELLOW, 14)

    def sounds(self, add, rng):
        SR = kit.SR
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        def thud(v, f=60, d=.5):
            tt, e = env(d, 9); return v*(np.sin(2*np.pi*f*tt)+.35*rng.standard_normal(len(tt))*np.exp(-tt*25))*e
        def clank(v, f):
            tt, e = env(.35, 14); return v*(np.sin(2*np.pi*f*tt)+.6*np.sin(2*np.pi*f*2.7*tt))*e
        def creak(v):
            tt, e = env(.14, 25); return v*np.sin(2*np.pi*(180+rng.integers(0, 80))*tt+3*np.sin(2*np.pi*40*tt))*e
        add(P.at(1, .62), thud(.7, 55, .7))
        for j in range(12): add(P.at(4, .05)+j*(P.SEG[5]-P.SEG[4])*.07, creak(.12))
        add(P.at(5, P.CUT), clank(.35, 620)); add(P.at(5, P.CUT+.14), thud(.5)); add(P.at(5, P.CUT+.1), clank(.3, 330))
        add(P.at(9, .2), clank(.3, 900)); add(P.at(9, .36), clank(.35, 300)); add(P.at(10, .55), clank(.3, 480))
        tt, e = env(.9, 4)
        for j, f in enumerate((660, 830, 990)): add(P.at(6, .62)+j*.09, .08*np.sin(2*np.pi*f*tt)*e)
        for j in range(6): add(P.at(11, .05)+j*.14, thud(.25, 80+j*8, .25))


if __name__ == '__main__':
    Ep(HERE, P, LINES).run(sys.argv[1:])
