"""Tập 4: đua ngựa.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   khung xem thử        python build.py bia [giây]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import numpy as np, cairo
import plan as P, kit, chars
from lines import LINES, THUMB

GRADE = {'1': 'NHẤT', '2': 'NHÌ', '3': 'BÉT'}


class Ep(kit.Episode):
    thumb = THUMB
    thumb_at = P.at(0, .82)
    cover = False

    def run(self, args):
        self.cover = bool(args) and args[0] == 'bia'     # ảnh bìa: bỏ nhãn hạng ngựa, khỏi chui dưới tiêu đề
        super().run(args)

    def _tag(self, cr, pr, p, s, size=70, fill='#ffffff', box='#c8322b'):
        q = pr(p)
        if not q: return
        w = len(s)*size*.64
        x = min(max(q[0], w/2+24), P.W-w/2-24); y = q[1]
        chars.col(cr, box); cr.rectangle(x-w/2, y-size*.9, w, size*1.25); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(8); cr.stroke()
        kit.mark(cr, s, x, y, size, fill)

    def _horse_tag(self, cr, pr, t, name, extra=0.0):
        hs = P.horses(t)
        if name not in hs or self.cover: return
        x, y = hs[name][0], hs[name][1]
        self._tag(cr, pr, (x, y, 4.5*P.SCALE[name]+extra), GRADE[name[1]], 62, '#ffffff', '#c8322b' if name[0] == 'V' else '#2f62b0')

    def _score(self, cr, vua, ky):
        """bảng tỉ số trên đầu khung"""
        for x0, label, n, box in ((150, 'ĐIỀN KỴ', ky, '#2f62b0'), (600, 'VUA', vua, '#c8322b')):
            chars.col(cr, box); cr.rectangle(x0, 150, 330, 190); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(10); cr.stroke()
            kit.mark(cr, label, x0+165, 215, 52, '#ffffff'); kit.mark(cr, str(n), x0+165, 320, 110, '#ffd23f')

    def _card(self, cr, x, y, label, box, a):
        cr.save(); cr.translate(x, y); cr.rotate(a)
        chars.col(cr, '#fffaf0'); cr.rectangle(-130, -180, 260, 360); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(10); cr.stroke()
        chars.col(cr, box); cr.rectangle(-108, -158, 216, 316); cr.set_line_width(14); cr.stroke()
        kit.mark(cr, 'NGỰA', 0, -30, 58, '#ffffff'); kit.mark(cr, label, 0, 70, 86, '#ffd23f'); cr.restore()

    def fx(self, cr, t, pr):
        i, k = P.seg(t)
        hs = P.horses(t)
        for name, (x, y, yaw, run) in hs.items():                          # bụi sau vó
            if not run: continue
            r = random.Random(int(t*12)+ord(name[1]))
            for j in range(10):
                p = pr((x-math.cos(yaw)*r.uniform(1.2, 3.4), y-.3, r.uniform(.05, .7)))
                if p: cr.new_path(); cr.arc(p[0], p[1], p[3]*r.uniform(.1, .3), 0, 2*math.pi); cr.set_source_rgba(.93, .82, .64, .6); cr.fill()
        if i == 0:
            if k < .55: self._horse_tag(cr, pr, t, 'D3', .2)
            else:
                self._horse_tag(cr, pr, t, 'D3', .2); self._horse_tag(cr, pr, t, 'V1')
        if i == 1 and k > .35:
            x, y, z = P.gold(t)
            self._tag(cr, pr, (x, y, z+1.9), 'NGHÌN VÀNG', 66, '#ffd23f', '#1d1410')
        if i == 2:
            for j, d in enumerate(('D1', 'D2', 'D3')):
                if k < .25+j*.18: continue
                q = pr((P.LU, (j-1)*6.0, 2.6))
                if q: kit.burst(cr, q[0], q[1], 92, '#ffe14a', 11); kit.mark(cr, '<', q[0], q[1]+40, 120, '#c8322b')
        if i == 3 and k > .55:
            p = pr((P.PV-12+1.0, -.2, 4.3))
            if p: kit.burst(cr, p[0], p[1], 105, '#ffe14a', 13); kit.mark(cr, '!', p[0], p[1]+34, 110, '#c8322b')
        if i in (4, 5, 6, 7):
            d, v = P.RACES[i]
            if i == 4 or k < .5: self._horse_tag(cr, pr, t, v); self._horse_tag(cr, pr, t, d, .1)
            vua, ky = {4: (0, 0), 5: (int(k > .5), 0), 6: (1, int(k > .65)), 7: (1, 1+int(k > .65))}[i]
            self._score(cr, vua, ky)
        if i == 5 and k > .6:
            for j in range(4):
                u = (t*1.5+j/4) % 1
                p = pr((8.6+(-1.9, -1.4, 1.4, 1.9)[j], -3.6, 1.2+u*1.1))
                if p: kit.mark(cr, 'HA', p[0], p[1], 92-30*u, '#ffd23f')
        if i == 8 and k > .65:                                             # mũi tên ghép cặp mới
            for j in range(3):
                y = (j-1)*6.0
                a, b = pr((P.LU-.5, y, 2.4)), pr((P.LU+.5, y, 2.4))
                if a and b: kit.arrow(cr, a[:2], b[:2], '#ffd23f', 16)
            for j, d in enumerate(('D3', 'D1', 'D2')):
                self._horse_tag(cr, pr, t, d, -1.0); self._horse_tag(cr, pr, t, ('V1', 'V2', 'V3')[j], -1.0)
        if i == 9:
            s = P.ease_out(k/.25)
            self._card(cr, P.lerp(-200, 330, s), 560, 'BÉT', '#2f62b0', -.12)
            self._card(cr, P.lerp(P.W+200, 750, s), 560, 'NHẤT', '#c8322b', .12)
            if k > .5: kit.burst(cr, 540, 560, 90, '#ffe14a', 11); kit.mark(cr, 'VS', 540, 590, 84, '#c8322b')

    def titles(self, img, t):
        i, k = P.seg(t)
        if i == 2 and k > .75: kit.text(img, 'NGỰA VUA NHỈNH HƠN', 250, 100, kit.YELLOW, 15)
        if i == 5 and .55 < k: kit.text(img, 'THUA!', 420, int(220*(1+.3*max(0, 1-(k-.55)*10))), kit.RED, 20)
        if i == 6 and k > .66: kit.text(img, 'THẮNG!', 420, int(200*(1+.3*max(0, 1-(k-.66)*10))), kit.YELLOW, 20)
        if i == 7 and k > .66: kit.text(img, 'LẠI THẮNG!', 420, int(170*(1+.3*max(0, 1-(k-.66)*10))), kit.YELLOW, 20)
        if i == 8 and k > .2: kit.text(img, 'CHỈ ĐỔI THỨ TỰ', 230, 110, kit.YELLOW, 16)
        if i == 10:
            if k > .15: kit.text(img, 'THUA 1 VÁN', 240, 120, kit.RED, 16)
            if k > .55: kit.text(img, 'THẮNG 2 VÁN', 390, 130, kit.YELLOW, 16)
        if i == 11 and k > .55: kit.text(img, 'THẮNG CẢ CUỘC!', 250, 120, kit.YELLOW, 16)

    def sounds(self, add, rng):
        SR = kit.SR
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        def hoof(v, f):
            tt, e = env(.09, 55); return v*(np.sin(2*np.pi*f*tt)*e+.4*rng.standard_normal(len(tt))*e)
        def ding(v, f):
            tt, e = env(.8, 5); return v*(np.sin(2*np.pi*f*tt)+np.sin(2*np.pi*f*1.5*tt))*e
        for i, a, b in ((4, .12, .98), (5, 0, .55), (6, 0, .7), (7, 0, .7)):
            t = P.at(i, a); n = 0
            while t < P.at(i, b):
                add(t, hoof(.16, 120+rng.integers(0, 60))); t += (.09, .09, .2)[n % 3]; n += 1
        for i, k in ((6, .66), (7, .66), (11, .55)): add(P.at(i, k), ding(.12, 784))
        tt, e = env(.6, 6); add(P.at(5, .55), .2*np.sin(2*np.pi*np.cumsum(220-160*tt)/SR)*e)
        for j in range(12): add(P.at(11, .5)+j*.07, ding(.04, 1500+rng.integers(0, 700)))


if __name__ == '__main__':
    Ep(HERE, P, LINES).run(sys.argv[1:])
