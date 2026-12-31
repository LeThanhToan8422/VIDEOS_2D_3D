"""Tập 7: ba cánh cửa.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   khung xem thử        python build.py bia [giây]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import numpy as np
import plan as P, kit, chars
from lines import LINES, THUMB


class Ep(kit.Episode):
    thumb = THUMB
    ask = ('BẠN ĐỔI', 'HAY GIỮ?')
    thumb_at = P.at(3, .5)

    def _tag(self, cr, pr, p, s, size=64, fill='#ffffff', box='#1d1410'):
        q = pr(p)
        if not q: return
        w = len(s)*size*.64+20
        x = min(max(q[0], w/2+24), P.W-w/2-24); y = q[1]
        chars.col(cr, box); cr.rectangle(x-w/2, y-size*.95, w, size*1.3); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(8); cr.stroke()
        kit.mark(cr, s, x, y, size, fill)

    def _mail(self, cr, t):
        """thư chê bay tới"""
        r = random.Random(5)
        for j in range(16):
            u = (t*.55+j/16) % 1; sg = 1 if j % 2 else -1
            x = P.W/2+sg*(620-u*r.uniform(230, 470)); y = r.uniform(330, 900)+u*r.uniform(-80, 160)
            cr.save(); cr.translate(x, y); cr.rotate(math.sin(u*9+j)*.5)
            cr.rectangle(-62, -40, 124, 80); chars.col(cr, '#fff7de'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(6); cr.stroke()
            chars.stroke_line(cr, [(-62, -40), (0, 8), (62, -40)], 5)
            if j % 3 == 0: kit.mark(cr, 'SAI!', 0, 30, 46, '#ff5a3c')
            cr.restore()

    def fx(self, cr, t, pr):
        i, k = P.seg(t)
        if i == 0: self._mail(cr, t)
        if i in (1, 2, 3, 4, 5, 9, 10):
            for j, x in enumerate(P.DOORS):
                self._tag(cr, pr, (x, -.25, 4.15), str(j+1), 60, '#ffffff', '#c8322b')
        pick = (i == 2 and k > .12) or i in (3, 5, 10)
        if pick and not (i == 10 and k > .6): self._tag(cr, pr, (P.DOORS[0], -.3, 3.3), 'BẠN CHỌN', 62, '#ffd23f')
        if i == 3 and k > .35:
            a, b = pr((P.DOORS[0]+.3, -.3, 2.4)), pr((P.DOORS[1], -.3, 2.4))
            if a and b:
                kit.arrow(cr, a[:2], b[:2], '#ffd23f', 18, False); kit.mark(cr, '?', b[0], b[1]-60, 190, '#ffffff')
        if i in (7, 8):
            for n, s, col in ((P.MINE, 'BẠN', '#ffd23f'), (P.OTHER, '?', '#ffffff')):
                x, _, z = P.cell(n)
                if i == 8: s, col = ('1%', '#ff8a7a') if n == P.MINE else ('99%', '#7dff8a')
                if i == 8 or k > .12: self._tag(cr, pr, (x, -.4, z+.95), s, 72, col)
        if i == 9 and k > .35:
            self._tag(cr, pr, (P.DOORS[0], -.3, 2.6), '1/3', 96, '#ff8a7a')
            if k > .68: self._tag(cr, pr, (P.DOORS[1], -.3, 2.6), '2/3', 96, '#7dff8a')
        if i == 11:
            (x, y, z), _ = P.goat(0, t)
            for j in range(5):
                u = (t*.9+j/5) % 1
                p = pr((x-.8+j*.45, y-.6, z+2.2+u*1.3))
                if p:
                    s = 34*(1-u*.5); cr.save(); cr.translate(p[0], p[1]); cr.new_path(); cr.move_to(0, s)
                    cr.curve_to(-s*1.8, -s*.2, -s*.7, -s*1.4, 0, -s*.4); cr.curve_to(s*.7, -s*1.4, s*1.8, -s*.2, 0, s); cr.close_path()
                    chars.col(cr, '#ff5a7a'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(6); cr.stroke(); cr.restore()

    def titles(self, img, t):
        i, k = P.seg(t)
        if i == 0 and k > .62: kit.text(img, 'HÃY ĐỔI CỬA', 250, 130, kit.YELLOW, 18)
        if i == 1 and k > .55: kit.text(img, '1 Ô TÔ  •  2 CON DÊ', 250, 92, kit.WHITE, 15)
        if i == 4 and k > .45: kit.text(img, '50 : 50 ?', 260, 190, kit.WHITE, 20)
        if i == 6 and k > .4: kit.text(img, '100 CỬA', 200, 180, kit.YELLOW, 20)
        if i == 7 and k > .6: kit.text(img, 'MỞ 98 CỬA DÊ', 200, 110, kit.WHITE, 16)
        if i == 9 and k > .2: kit.text(img, 'ĐỔI = TĂNG GẤP ĐÔI', 250, 96, kit.YELLOW, 16)
        if i == 10 and k > .62: kit.text(img, 'DÊ!', 260, int(250*(1+.3*max(0, 1-(k-.62)*9))), kit.RED, 22)

    def sounds(self, add, rng):
        SR = kit.SR
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        def creak(v, f):
            tt, e = env(.35, 7); return v*np.sin(2*np.pi*f*tt+4*np.sin(2*np.pi*23*tt))*e
        def ding(v, f):
            tt, e = env(.7, 6); return v*np.sin(2*np.pi*f*tt)*e
        def baa(v):
            tt = np.arange(int(.6*SR))/SR; e = np.sin(np.pi*tt/.6)**.5*(.7+.3*np.sin(2*np.pi*11*tt))
            ph = 2*np.pi*430*tt+1.2*np.sin(2*np.pi*11*tt)
            return v*(np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3*ph))*e
        for j in range(8): add(P.at(0, .08)+j*.11, ding(.05, 500+j*40))
        for j in range(3): add(P.at(1, .22+j*.1), creak(.1, 210+j*30))
        add(P.at(2, .68), creak(.14, 200)); add(P.at(2, .8), baa(.14))
        add(P.at(4, .45), ding(.12, 440))
        for j in range(24): add(P.at(7, .42+j*.0145), ding(.04, 600+(j*97) % 500))
        add(P.at(9, .35), ding(.1, 520)); add(P.at(9, .68), ding(.14, 780))
        add(P.at(10, .55), creak(.14, 190)); add(P.at(10, .68), baa(.18))
        add(P.at(11, .15), baa(.13)); add(P.at(11, .62), baa(.13))


if __name__ == '__main__':
    Ep(HERE, P, LINES).run(sys.argv[1:])
