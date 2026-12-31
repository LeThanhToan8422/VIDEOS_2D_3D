"""Tập 3: cân voi.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   khung xem thử        python build.py bia [giây]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import numpy as np, cairo
import plan as P, kit, chars
from lines import LINES, THUMB

# chữ hiện khi khác chữ đọc
SHOW = {}


class Ep(kit.Episode):
    thumb = THUMB
    thumb_at = P.at(5, .4)

    def _tag(self, cr, pr, p, s, size=80, fill='#ffffff', box='#c8322b', a=1.0):
        q = pr(p)
        if not q: return
        x, y = q[0], q[1]; w = len(s)*size*.62
        x = min(max(x, w/2+30), P.W-w/2-30)
        chars.col(cr, box); cr.rectangle(x-w/2, y-size*.9, w, size*1.25); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(8); cr.stroke()
        kit.mark(cr, s, x, y, size, fill)

    def fx(self, cr, t, pr):
        i, k = P.seg(t)
        if i == 0 and k > .72:                                      # nước bắn khi voi đặt chân
            u = (k-.72)/.28; r = random.Random(4)
            for j in range(26):
                p = pr((P.BX+r.uniform(-4.2, 4.2), -2.0, r.uniform(.1, 1.2)*math.sin(min(1, u*1.3)*math.pi)))
                if p: cr.new_path(); cr.arc(p[0], p[1], p[3]*r.uniform(.05, .13), 0, 2*math.pi); cr.set_source_rgba(.85, .96, 1, .9*(1-u*.6)); cr.fill()
        if i == 2:
            if k < .52:
                for j, x in enumerate((-1.55, 0, 1.5)):
                    u = P.clamp((k-.08*j)/.12)
                    p = pr((P.CT+x, (-.6, .9, -.7)[j], 2.9))
                    if p and u > 0: kit.mark(cr, '...', p[0], p[1], 100*u, '#ffffff')
            else: self._tag(cr, pr, (P.CT-3.3, 4.4, 3.9), 'TỐI ĐA: 1 TẠ', 72)
        if i == 3 and k > .5:
            p = pr((P.CT-.2, -1.8, 3.35))
            if p: kit.burst(cr, p[0], p[1], 120*P.ease_out((k-.5)/.2), '#ffe14a', 13); kit.mark(cr, '!', p[0], p[1]+34, 110, '#c8322b')
        if i == 4 and k < .55:
            for j in range(3):
                u = (t*1.6+j/3) % 1
                p = pr((P.CT-.7+(j-1)*1.0, -1.6, 3.0+u*.7))
                if p: kit.mark(cr, 'HA', p[0], p[1], 90-30*u, '#ffd23f')
        if i == 5 and k > .66:                                      # vạch mực nước
            self._tag(cr, pr, (P.BX-1.0, -1.9, .95), 'VẠCH!', 96)
            a, b = pr((P.BX-1.0, -1.9, .65)), pr((P.BX-1.0, -1.9, .1))
            if a and b: kit.arrow(cr, a[:2], b[:2], '#ff3b2f', 20, False)
        if i == 6 and k > .65:                                      # vạch trồi lên khỏi nước
            self._tag(cr, pr, (P.BX-1.0, -1.9, 1.3), 'VẠCH NỔI LÊN', 70)
        if i == 9:
            for j, x in enumerate((-1.45, 1.45)):
                if k < .5: continue
                a, b = pr((P.DM+x, -1.05, .3)), pr((P.DM+x, -1.05, (-.3, -.82)[j]))
                if a and b: kit.arrow(cr, a[:2], b[:2], '#ffd23f', 16)
        if i == 10:
            if k > .25:
                p = pr((0, P.SO+1.2, .8))
                if p: kit.mark(cr, '=', p[0], p[1], 260*(.6+.4*P.ease_out((k-.25)/.2)), '#ffd23f')
        if i == 11:
            n = 1+int(k*9)
            self._tag(cr, pr, (-8.4, 1.0, P.PIER+4.1), f'HÒN THỨ {n}', 78)
        if i == 12 and k < .65:
            p = pr((P.lerp(-6.6, -8.6, P.ease(k/.65))+.2, -2.2, P.PIER+3.2))
            if p: kit.mark(cr, 'HỰ!', p[0], p[1], 100+8*math.sin(t*14), '#ff5a3c')

    def titles(self, img, t):
        i, k = P.seg(t)
        if i == 1 and k > .55: kit.text(img, 'CÂN CON VOI?', 250, 120, kit.YELLOW, 16)
        if i == 8 and .48 < k: kit.text(img, 'DỪNG!', 300, int(230*(1+.3*max(0, 1-(k-.48)*12))), kit.RED, 20)
        if i == 9 and k > .45: kit.text(img, 'NẶNG HƠN → LÚN SÂU HƠN', 330, 86, kit.YELLOW, 14)
        if i == 10 and k > .5: kit.text(img, 'NẶNG BẰNG NHAU', 250, 110, kit.YELLOW, 16)

    def sounds(self, add, rng):
        SR = kit.SR
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        def thump(v, f=68):
            tt, e = env(.18, 26); return v*np.sin(2*np.pi*f*tt)*e
        def trumpet(v):
            tt = np.arange(int(.7*SR))/SR; f = 330+260*np.sin(np.pi*tt/.7)**2+14*np.sin(2*np.pi*22*tt)
            ph = 2*np.pi*np.cumsum(f)/SR; e = np.sin(np.pi*tt/.7)**.6
            return v*(np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3*ph))*e
        def splash(v):
            tt, e = env(.7, 6); return v*np.convolve(rng.standard_normal(len(tt)), np.ones(6)/6, mode='same')*e
        add(P.at(0, .1), trumpet(.09)); add(P.at(0, .72), splash(.3)); add(P.at(5, .1), splash(.22))
        for j in range(7): add(P.at(0, .1)+j*.28, thump(.25, 52)); add(P.at(6, .15)+j*.3, thump(.25, 52))
        for j in range(14): add(P.at(7, .05)+j*.21, thump(.45, 95+rng.integers(0, 50)))
        for j in range(6): add(P.at(8, .05)+j*.2, thump(.45, 95+rng.integers(0, 50)))
        add(P.at(8, .5), thump(.8, 55))
        for j in range(3): add(P.at(9, .2)+j*.55*(P.SEG[10]-P.SEG[9])/3, splash(.12))
        tt, e = env(.9, 5); add(P.at(5, .62), .12*(np.sin(2*np.pi*880*tt)+np.sin(2*np.pi*1320*tt))*e)
        add(P.at(10, .28), .12*(np.sin(2*np.pi*784*tt)+np.sin(2*np.pi*1175*tt))*e)
        for j in range(9): add(P.at(11, j/9), thump(.3, 130))
        add(P.at(12, .6), trumpet(.07))


if __name__ == '__main__':
    Ep(HERE, P, LINES, SHOW).run(sys.argv[1:])
