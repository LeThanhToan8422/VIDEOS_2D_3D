"""Tập 13: moi đất cứu tháp nghiêng.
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
    ask = ('BẠN CÓ DÁM', 'MOI ĐẤT?')

    def _card(self, cr, s=1.0):
        chars.ell(cr, CX, CY, 450*s+1, 450*s+1); chars.col(cr, '#cfeaff', .98); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(12); cr.stroke()

    def _section(self, cr, t, deg, drill=True, holes=0):
        """mặt cắt: tháp trên nền đất, khoan ở phía cao (bên trái)"""
        cr.save(); chars.ell(cr, CX, CY, 444, 444); cr.clip()
        base = CY+150
        a = math.radians(deg); ox = CX+10
        def rot(x, y): return (ox+x*math.cos(a)+y*math.sin(a), base+x*math.sin(a)*1.0-y*math.cos(a))
        ground = [(CX-450, base-22), (CX-130, base-22-0), (CX+150, base+22), (CX+450, base+22), (CX+450, CY+450), (CX-450, CY+450)]
        poly(cr, ground, '#b9824a')
        for j in range(holes):
            x, y = CX-95-(j % 3)*34, base+40+(j//3)*30
            chars.ell(cr, x, y, 20, 12); chars.col(cr, '#3a2414'); cr.fill()
        poly(cr, [rot(-95, 0), rot(95, 0), rot(95, 450), rot(-95, 450)], '#f4efe2')
        for f in range(1, 7):
            chars.stroke_line(cr, [rot(-112, f*62), rot(112, f*62)], 13)
            for dx in (-62, -20, 22, 64): chars.stroke_line(cr, [rot(dx, f*62-46), rot(dx, f*62-12)], 14, '#8a7a60')
        poly(cr, [rot(-60, 450), rot(60, 450), rot(60, 505), rot(-60, 505)], '#f4efe2')
        if drill:
            x = CX-300; chars.stroke_line(cr, [(x, base-90), (CX-110, base+52)], 30); chars.stroke_line(cr, [(x, base-90), (CX-110, base+52)], 17, '#aeb8c6')
            poly(cr, [(x-95, base-130), (x+25, base-130), (x+25, base-55), (x-95, base-55)], '#ffb020')
            r = random.Random(int(t*11))
            for j in range(12):
                u = r.random(); px, py = CX-110-190*u+r.uniform(-14, 14), base+52-142*u-r.uniform(0, 30)
                chars.ell(cr, px, py, 9, 8); chars.col(cr, '#7a4a28'); cr.fill()
        cr.restore()

    def fx(self, cr, t, pr):
        i, k = P.seg(t)
        if i == 4:
            for a in P.actors(t):
                p = pr((a['pos'][0], a['pos'][1], a['h']*1.3))
                if p: kit.mark(cr, '!', p[0], p[1], 150, '#ff5a3c')
        if i == 5 and k > .3:                                      # phía nghiêng: cấm; phía cao: đào
            q = pr((3.4, -2.0, 1.2))
            if q:
                chars.stroke_line(cr, [(q[0]-60, q[1]-60), (q[0]+60, q[1]+60)], 34); chars.stroke_line(cr, [(q[0]+60, q[1]-60), (q[0]-60, q[1]+60)], 34)
                chars.stroke_line(cr, [(q[0]-60, q[1]-60), (q[0]+60, q[1]+60)], 18, '#e8453c'); chars.stroke_line(cr, [(q[0]+60, q[1]-60), (q[0]-60, q[1]+60)], 18, '#e8453c')
        if i == 6:
            self._card(cr, P.ease_out(k/.2))
            if k > .2:
                self._section(cr, t, 12.0, True, int(9*P.clamp((k-.35)/.6)))
                kit.mark(cr, 'PHÍA CAO', CX-270, CY+310, 58, '#ffd23f'); kit.mark(cr, 'PHÍA NGHIÊNG', CX+210, CY+310, 52, '#ffffff')
        if i == 7:
            self._card(cr); deg = P.lean(t); self._section(cr, t, deg, True, 9)
            if .15 < k < .9: kit.arrow(cr, (CX-240, CY-60), (CX-240, CY+60), '#ffd23f', 24, False); kit.arrow(cr, (CX+310, CY-280), (CX+180, CY-300), '#ff5a3c', 22, False)
        if i == 8:                                                 # bàn lệch
            self._card(cr)
            u = P.ease((k-.45)/.25); d = 90*(1-u)
            poly(cr, [(CX-270, CY+210), (CX+270, CY+210), (CX+270, CY+240), (CX-270, CY+240)], '#b9824a')
            yl, yr = CY-60-d, CY-60
            poly(cr, [(CX-260, yl-30), (CX+260, yr-30), (CX+260, yr+10), (CX-260, yl+10)], '#c98d55', 10)
            for x, y in ((CX+190, yr), (CX-190, yl+ d*.13)):
                poly(cr, [(x-24, y), (x+24, y), (x+24, CY+210), (x-24, CY+210)], '#8a5a34')
            if .2 < k < .6:
                chars.stroke_line(cr, [(CX-300, CY+120+8*math.sin(t*30)), (CX-90, CY+120-8*math.sin(t*30))], 18, '#aeb8c6')
                kit.mark(cr, 'GỌT', CX-200, CY+90, 62, '#ffffff')
        if i == 9 and k > .5:
            r = random.Random(int(t*8))
            for j in range(18): kit.burst(cr, r.uniform(80, 1000), r.uniform(150, 900), 26, ('#ffd23f', '#ff6f9c', '#6fd0ff')[j % 3], 5)

    def titles(self, img, t):
        i, k = P.seg(t)
        if i == 0 and k > .6: kit.text(img, 'MOI ĐẤT NGAY CHÂN THÁP?!', 180, 90, kit.YELLOW, 15)
        if i == 1 and k > .6: kit.text(img, '1990: ĐÓNG CỬA', 210, 120, kit.RED, 19)
        if i == 2 and k > .6: kit.text(img, 'CÁP + 870 TẤN CHÌ', 210, 100, kit.WHITE, 17)
        if i == 4 and k > .6: kit.text(img, 'ĐỔ LUÔN À?!', 200, 150, kit.RED, 21)
        if i == 7 and k > .55: kit.text(img, 'THÁP DỰNG LẠI!', 150, 100, kit.YELLOW, 17)
        if i == 9 and k > .25: kit.text(img, '2001: DỰNG LẠI 45 CM', 170, 90, kit.YELLOW, 16)

    def sounds(self, add, rng):
        SR = kit.SR
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        def ding(v, f, d=.6):
            tt, e = env(d, 6); return v*np.sin(2*np.pi*f*tt)*e
        def creak(v, d):
            tt = np.arange(int(d*SR))/SR; return v*np.sin(2*np.pi*95*tt+5*np.sin(2*np.pi*17*tt))*np.sin(np.pi*tt/d)
        def drill(v, d):
            tt = np.arange(int(d*SR))/SR; return v*(np.sign(np.sin(2*np.pi*70*tt))*.4+rng.standard_normal(len(tt))*.5)*np.sin(np.pi*tt/d)**.4
        add(P.at(0, .5), creak(.1, 1.0)); add(P.at(1, .1), creak(.12, 1.6))
        for j in range(5): add(P.at(2, .45+j*.08), ding(.09, 150, .25))
        add(P.at(4, .1), ding(.12, 330))
        add(P.at(6, .3), drill(.1, (P.SEG[7]-P.SEG[6])*.65)); add(P.at(7, .1), creak(.09, (P.SEG[8]-P.SEG[7])*.8))
        add(P.at(8, .25), drill(.06, .8)); add(P.at(8, .7), ding(.14, 620))
        for j, f in enumerate((523, 659, 784, 1046)): add(P.at(9, .5)+j*.1, ding(.09, f, .9))


if __name__ == '__main__':
    Ep(HERE, P, LINES).run(sys.argv[1:])
