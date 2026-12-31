"""Tập 14: bớt bếp dụ địch.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   khung xem thử        python build.py bia [giây]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import numpy as np, cairo
import plan as P, kit, chars
from lines import LINES, THUMB

CX, CY = 540, 690


def poly(cr, pts, fill, lw=8):
    cr.new_path(); cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.close_path(); cr.set_line_join(cairo.LINE_JOIN_ROUND); chars.col(cr, fill); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(lw); cr.stroke()


class Ep(kit.Episode):
    thumb = THUMB
    thumb_at = P.at(0, .3)
    ask = ('BẠN CÓ', 'ĐUỔI THEO?')

    def _card(self, cr, s=1.0):
        chars.ell(cr, CX, CY, 450*s+1, 450*s+1); chars.col(cr, '#fff0d2', .98); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(12); cr.stroke()

    def _cart(self, cr, p, h):
        """xe đẩy của Tôn Tẫn, che phần chân"""
        cr.save(); cr.translate(p[0], p[1]); u = h*p[3]/100; cr.scale(u, u)
        poly(cr, [(-27, -30), (27, -30), (23, -6), (-23, -6)], '#a8703c', 2.2)
        for y in (-23, -15): chars.stroke_line(cr, [(-25, y), (25, y)], 1.3)
        for x in (-25, 25):
            chars.ell(cr, x, -8, 13, 13); chars.col(cr, '#6b3f22'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(2.4); cr.stroke()
            for a in range(4):
                an = a*math.pi/4; chars.stroke_line(cr, [(x-12*math.cos(an), -8-12*math.sin(an)), (x+12*math.cos(an), -8+12*math.sin(an))], 1.4)
            chars.ell(cr, x, -8, 3.2, 3.2); chars.col(cr, '#ffd23f'); cr.fill()
        cr.restore()

    def _bowls(self, cr, n, show):
        for j in range(show):
            x, y = CX-270+(j % 4)*180, CY-90+(j//4)*200
            chars.ell(cr, x, y, 70, 58, 0, math.pi); cr.close_path(); chars.col(cr, '#ffffff' if j < n else '#ffd27a'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(8); cr.stroke()
            chars.ell(cr, x, y, 70, 17); chars.col(cr, '#f4efe2'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.stroke()
            chars.stroke_line(cr, [(x-45, y+26), (x+45, y+26)], 7, '#3d7fd0')

    def fx(self, cr, t, pr):
        i, k = P.seg(t)
        for a in P.actors(t):
            if a['who'] == 'quansu':
                p = pr(a['pos'])
                if p: self._cart(cr, p, a['h'])
        if i == 4:
            for a in P.actors(t):
                p = pr((a['pos'][0], a['pos'][1], a['h']*1.3))
                if p: kit.mark(cr, '?', p[0], p[1], 150, '#ffd23f')
        if i == 5 and k < .65:
            p = pr((1.0, -4.0, 1.6))
            if p: kit.mark(cr, str(1+int(k*22)), p[0], p[1], 150, '#ffffff')
        if i == 8:
            self._card(cr, P.ease_out(k/.2))
            if k > .2:
                n = min(5, int((k-.2)/.1)+1); self._bowls(cr, 5, n)
                if k > .65: kit.mark(cr, '5 BÁT = 5 MIỆNG ĂN', CX, CY+290, 60, '#ffd23f')
        if i == 9:
            self._card(cr); n = 5+min(3, int(P.clamp((k-.2)/.6)*4)); self._bowls(cr, 5, n)
            if k > .5: kit.mark(cr, 'BÀY SAO CHẲNG ĐƯỢC', CX, CY+290, 58, '#ffffff')

    def titles(self, img, t):
        i, k = P.seg(t); last = P.part(t)[0] == 11
        if i == 0 and k > .55: kit.text(img, 'BỚT BẾP LÀM GÌ?!', 200, 130, kit.YELLOW, 19)
        if i == 1 and k > .5: kit.text(img, 'QUÂN TỀ RÚT LUI', 210, 110, kit.WHITE, 17)
        if i == 2 and k > .45: kit.text(img, 'ĐÊM 1: 100.000 BẾP', 210, 105, kit.YELLOW, 17)
        if i == 3: kit.text(img, 'ĐÊM 2: 50.000 BẾP' if k < .5 else 'ĐÊM 3: 20.000 BẾP', 210, 105, kit.YELLOW if k < .5 else kit.RED, 17)
        if i == 6 and k > .4: kit.text(img, 'TRỐN HƠN NỬA?!', 210, 130, kit.RED, 19)
        if i == 7 and k > .5: kit.text(img, 'BỎ LẠI BỘ BINH', 210, 115, kit.WHITE, 17)
        if i == 10 and k > .6 and not last: kit.text(img, 'PHỤC KÍCH!', 210, 160, kit.RED, 21)

    def sounds(self, add, rng):
        SR = kit.SR
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        def ding(v, f, d=.6):
            tt, e = env(d, 6); return v*np.sin(2*np.pi*f*tt)*e
        def thud(v):
            tt, e = env(.3, 16); return v*(np.sin(2*np.pi*75*tt)+.3*rng.standard_normal(len(tt)))*e
        def crackle(v, d):
            x = rng.standard_normal(int(d*SR)); x *= (rng.random(len(x)) > .995)*3; return v*x
        add(P.at(0, .05), crackle(.12, P.SEG[1]-P.at(0, .05)))
        add(P.at(2, .1), crackle(.14, P.SEG[4]-P.at(2, .1)))
        add(P.at(0, .5), thud(.2)); add(P.at(3, .02), thud(.18)); add(P.at(3, .5), thud(.22))
        for j in range(8): add(P.at(7, .15)+j*.22, thud(.1))
        for j in range(5): add(P.at(8, .22+j*.1), ding(.1, 520+j*40, .4))
        for j in range(3): add(P.at(9, .35+j*.15), ding(.1, 760+j*60, .4))
        for j in range(6): add(P.at(10, .45)+j*.16, thud(.2))
        add(P.at(10, .6), ding(.14, 196, 1.2))


if __name__ == '__main__':
    Ep(HERE, P, LINES).run(sys.argv[1:])
