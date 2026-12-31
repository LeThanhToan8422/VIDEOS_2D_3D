"""Tập 5: người rơm đi xin tên.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   khung xem thử        python build.py bia [giây]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import numpy as np, cairo
import plan as P, kit, chars
from lines import LINES, THUMB


class Ep(kit.Episode):
    thumb = THUMB
    thumb_at = P.at(5, .97)

    def tint(self, t):
        if P.day(t): return (1.0, 1.0, 1.0)
        return (.96, 1.0, 1.06) if (P.seg(t)[0] == 11) else (1.1, .97, .9)

    def _flight(self, cr, pr, t, n, p0, p1, arc, seed, t0, dur):
        """n mũi tên bay theo cung từ quanh p0 tới quanh p1"""
        r = random.Random(seed)
        for j in range(n):
            a = (p0[0]+r.uniform(-3, 3), p0[1]+r.uniform(-2, 2), p0[2]+r.uniform(-.5, .8))
            b = (p1[0]+r.uniform(-6, 6), p1[1], p1[2]+r.uniform(-2.2, 2.0))
            u = ((t-t0)/dur-j/n*.9) % 1.0 if t > t0+j/n*dur*.9 else -1
            if u < 0: continue
            def pos(u): q = P.vlerp(a, b, u); return (q[0], q[1], q[2]+arc*math.sin(math.pi*u))
            s, e = pr(pos(max(0, u-.07))), pr(pos(u))
            if s and e and e[2] > 3: kit.arrow(cr, s[:2], e[:2], '#ffe0a0', max(6, min(14, e[3]*.09)), False)

    def fx(self, cr, t, pr):
        i, k = P.seg(t)
        T, C = P.TOP, P.CAMP
        if i == 0 and k > .45:
            p = pr((-.2, 1.2, T+3.6))
            if p: kit.mark(cr, '1.000', p[0], p[1], 130*P.ease_out((k-.45)/.2), '#ffd23f')
        if i == 2 and k > .5:
            kit.mark(cr, 'BỆN RƠM!', 540, 420, 120, '#ffd23f')
        if i == 3:
            for x, y in ((-1.3, .9), (1.4, 1.1)):
                p = pr((x, y, T+3.2))
                if p and k > .15: kit.mark(cr, '??', p[0], p[1], 120+10*math.sin(t*9+x), '#ffd23f')
        if i == 4:
            if k < .46:
                for j, (x, y) in enumerate(((-3.0, .8), (2.6, .6), (-1.6, 3.0), (1.6, 3.2))):     # cung
                    q = pr((C+x+.75, y, 1.15))
                    if not q: continue
                    r = q[3]*.62
                    for w, c in ((16, chars.INK), (8, '#a8653a')):
                        cr.new_path(); cr.arc(q[0]-r*.55, q[1], r, -1.0, 1.0); chars.col(cr, c); cr.set_line_width(w); cr.stroke()
                self._flight(cr, pr, t, 14, (C, 1.0, 1.8), (C, -16.0, 9.0), 3.0, 3, P.at(4, .1), .7)
            else:
                self._flight(cr, pr, t, 34, (2.0, -20.0, 1.5), (0, -.9, 4.0), 4.5, 5, P.at(4, .46), .55)
        if i == 5 and k < .5 and k > .15:
            for j, x in enumerate((-3.6, .4, 4.2)):
                p = pr((x, -.6, 6.6+.3*math.sin(t*5+j)))
                if p: kit.burst(cr, p[0], p[1], 62, '#ffe14a', 10)
        if i == 8:
            if k > .7:
                for j, (x, y) in enumerate(((-.4, -1.4), (-2.7, .6), (2.4, .9))):
                    u = (t*.9+j*.33) % 1
                    p = pr((C+x+.4+u*.8, y, 2.6+u*1.2))
                    if p: kit.mark(cr, 'Z', p[0], p[1], 60+60*u, '#bfe4ff')
            elif k > .2:
                p = pr((C-.4, -1.4, 3.9))
                if p: kit.mark(cr, 'LẠI RƠM!', p[0], p[1], 120, '#ffffff')
        if i == 10 and k > .45:                                        # địch nghĩ: toàn rơm
            s = 1.3*P.ease_out((k-.45)/.2); x, y = 780, 620
            for dx, dy, r in ((-170, 190, 22), (-130, 140, 34)):
                cr.new_path(); cr.arc(x+dx, y+dy, r*s, 0, 2*math.pi); chars.col(cr, '#ffffff'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(6); cr.stroke()
            cr.save(); cr.translate(x, y); cr.scale(s, s)
            chars.ell(cr, 0, 0, 190, 150); chars.col(cr, '#ffffff'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(9); cr.stroke()
            cr.rectangle(-36, -20, 72, 90); chars.col(cr, '#1c1a24'); cr.fill()
            cr.new_path(); cr.arc(0, -55, 38, 0, 2*math.pi); chars.col(cr, '#e2b84e'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(5); cr.stroke()
            kit.mark(cr, 'RƠM?', 0, 126, 56, '#ffd23f'); cr.restore()
        if i == 11:
            r = random.Random(int(t*15))
            for j in range(46):
                p = pr((C+r.uniform(-8, 8), r.uniform(1, 9), r.uniform(.5, 7)))
                if p: cr.new_path(); cr.arc(p[0], p[1], r.uniform(3, 8), 0, 2*math.pi); cr.set_source_rgba(1, r.uniform(.55, .85), .2, .85); cr.fill()

    def titles(self, img, t):
        i, k = P.seg(t)
        if i == 1 and k > .55: kit.text(img, 'SẮP HẾT TÊN!', 260, 130, kit.RED, 18)
        if i == 5 and k > .55: kit.text(img, 'TÊN ĐẦY NGƯỜI!', 250, 120, kit.YELLOW, 18)
        if i == 6 and k > .45: kit.text(img, 'BIẾU TÊN!', 300, int(180*(1+.25*max(0, 1-(k-.45)*8))), kit.RED, 20)
        if i == 9 and k > .35: kit.text(img, 'NGƯỜI THẬT!', 250, int(150*(1+.3*max(0, 1-(k-.35)*9))), kit.YELLOW, 20)
        if i == 10 and k > .55: kit.text(img, 'BẪY LÀ Ở CHỖ TIN CHẮC', 250, 84, kit.YELLOW, 14)
        if i == 11 and k > .15: kit.text(img, 'CHÁY TRẠI!', 270, int(170*(1+.3*max(0, 1-(k-.15)*9))), kit.RED, 20)

    def sounds(self, add, rng):
        SR = kit.SR
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        def whoosh(v):
            tt = np.arange(int(.22*SR))/SR; return v*np.convolve(rng.standard_normal(len(tt)), np.ones(10)/10, mode='same')*np.sin(np.pi*tt/.22)**2
        def thock(v):
            tt, e = env(.1, 40); return v*(np.sin(2*np.pi*(150+rng.integers(0, 90))*tt)+.3*rng.standard_normal(len(tt)))*e
        for j in range(16): add(P.at(4, .12)+j*.055, whoosh(.3))
        for j in range(26): add(P.at(4, .55)+j*.045, thock(.22))
        def drum(v):
            tt, e = env(.5, 9); return v*np.sin(2*np.pi*62*tt)*e
        for i, a in ((0, .05), (7, .05), (11, .02)): add(P.at(i, a), drum(.5))
        for j in range(3):
            tt = np.arange(int(.6*SR))/SR; add(P.at(8, .72)+j*.55, .05*np.sin(2*np.pi*90*tt)*np.sin(np.pi*tt/.6)**2*(1+np.sin(2*np.pi*28*tt)))
        span = P.TOTAL-P.SEG[11]
        for j in range(int(span/.035)):
            tt, e = env(.03, 120); add(P.SEG[11]+j*.035, float(rng.uniform(.02, .16))*rng.standard_normal(len(tt))*e)


if __name__ == '__main__':
    Ep(HERE, P, LINES).run(sys.argv[1:])
