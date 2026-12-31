"""Tập 12: chở nước đá sang xứ nóng.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   khung xem thử        python build.py bia [giây]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import numpy as np, cairo
import plan as P, kit, chars
from lines import LINES, THUMB

CX, CY = 540, 700


def block(cr, x, y, w, h, t):
    cr.rectangle(x-w/2, y-h/2, w, h); chars.col(cr, '#bfeaff'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(8); cr.stroke()
    chars.stroke_line(cr, [(x-w*.34, y-h*.1), (x-w*.34, y-h*.34), (x-w*.08, y-h*.34)], 9, '#ffffff')


def arrow_in(cr, a, b, col='#ff5a3c'):
    kit.arrow(cr, a, b, col, 18, False)


class Ep(kit.Episode):
    thumb = THUMB
    thumb_at = P.at(0, .75)
    ask = ('BẠN DÁM', 'GÓP VỐN?')

    def tint(self, t):
        i, k = P.seg(t)
        return (.9, .98, 1.08) if i in (1, 3, 9) else (1.0, 1.0, 1.0)

    def _card(self, cr, s=1.0):
        chars.ell(cr, CX, CY, 440*s+1, 440*s+1); chars.col(cr, '#fff3d6', .97); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(12); cr.stroke()

    def _dust(self, cr, x0, y0, w, h, n=520):
        cr.rectangle(x0, y0, w, h); chars.col(cr, '#d9a85a'); cr.fill()
        r = random.Random(4)
        for _ in range(n):
            x, y = x0+r.uniform(8, w-8), y0+r.uniform(8, h-8); a = r.uniform(0, 3.1)
            chars.stroke_line(cr, [(x, y), (x+14*math.cos(a), y+14*math.sin(a))], 6, ('#f2cf85', '#a8743a', '#e8bd6a')[_ % 3])

    def _crate(self, cr, t, fill=1.0):
        """thùng đá cắt ngang: mùn cưa bao quanh các khối đá xếp khít"""
        x0, y0, w, h = CX-290, CY-250, 580, 500
        if fill > 0:
            cr.save(); cr.rectangle(x0, y0+h*(1-fill), w, h*fill); cr.clip(); self._dust(cr, x0, y0, w, h); cr.restore()
        for r in range(2):
            for c in range(3): block(cr, CX+(c-1)*134, CY+(r-.5)*134, 130, 130, t)
        cr.rectangle(x0, y0, w, h); chars.col(cr, '#7a4a28'); cr.set_line_width(30); cr.stroke()
        cr.rectangle(x0-15, y0-15, w+30, h+30); chars.col(cr, chars.INK); cr.set_line_width(8); cr.stroke()

    def fx(self, cr, t, pr):
        i, k = P.seg(t)
        if i == 1:                                                 # nắng gắt
            for j in range(3):
                p = pr((P.HOT-2.6+j*2.6, -4.6, 3.6))
                if p: kit.mark(cr, 'NÓNG', p[0], p[1]-20*math.sin(t*4+j*2), 90, '#ff8a3c')
        if i == 2:                                                 # tờ báo
            s = P.ease_out(k/.2)
            cr.save(); cr.translate(CX, CY); cr.rotate(-.05+.3*(1-s)); cr.scale(s+.01, s+.01)
            cr.rectangle(-390, -330, 780, 640); chars.col(cr, '#f6f0dc'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(12); cr.stroke()
            kit.mark(cr, 'BOSTON GAZETTE', 0, -235, 68, '#ffffff')
            chars.stroke_line(cr, [(-350, -200), (350, -200)], 8)
            for j, s_ in enumerate(('MONG CHUYẾN NÀY', 'ĐỪNG TRƠN', 'TUỘT MẤT!')): kit.mark(cr, s_, 0, -100+j*105, 80, ('#ffffff', '#ffd23f', '#ffd23f')[j])
            for j in range(3): chars.stroke_line(cr, [(-330, 210+j*32), (330 if j < 2 else 90, 210+j*32)], 10, '#9a9384')
            cr.restore()
        if i == 3:                                                 # nước đá chảy
            r = random.Random(8); x = P.ship_x(t)
            for j in range(34):
                u = (t*1.3+r.random()) % 1
                p = pr((x+r.uniform(-2.8, 2.8), 3.4, 2.4-u*2.3))
                if p: chars.ell(cr, p[0], p[1], p[3]*.05, p[3]*.11); chars.col(cr, '#6fd0ff', 1-u*.5); cr.fill()
        if i == 5:                                                 # đống mùn cưa
            p = pr((.6, -3.0, 0))
            if p:
                x, y, s = p[0], p[1], p[3]
                cr.new_path(); cr.move_to(x-s*1.5, y); cr.curve_to(x-s*.8, y-s*1.6, x+s*.5, y-s*1.7, x+s*1.4, y); cr.close_path()
                chars.col(cr, '#e8bd6a'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(8); cr.stroke()
                r = random.Random(int(t*7))
                for j in range(40):
                    a, b = x+r.uniform(-1.0, 1.0)*s, y-r.uniform(.05, .9)*s
                    chars.stroke_line(cr, [(a, b), (a+12, b-6)], 6, '#a8743a')
                kit.mark(cr, 'MÙN CƯA', x, y-s*1.9, 66, '#ffd23f')
        if i == 6:
            self._card(cr, P.ease_out(k/.2))
            if k > .15: self._crate(cr, t, P.ease((k-.3)/.55))
        if i == 7:
            self._card(cr); self._crate(cr, t)
            for j, (a, b) in enumerate((((CX-430, CY-60), (CX-305, CY-60)), ((CX+430, CY+90), (CX+305, CY+90)), ((CX+90, CY-400), (CX+90, CY-280)))):
                d = 14*math.sin(t*11+j*2)
                arrow_in(cr, (a[0]+d*(1 if a[0] < CX else -1), a[1]), b)
            if k > .35: kit.mark(cr, 'KHÔNG KHÍ KẸT LẠI', CX, CY+330, 56, '#ffd23f'); kit.mark(cr, 'NÓNG', CX-330, CY-110, 52, '#ff8a7a')
        if i == 8:                                                 # thùng kem ủ chăn
            self._card(cr)
            cr.rectangle(CX-190, CY-150, 380, 330); chars.col(cr, '#d23a34'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(14); cr.stroke()
            for dx in (-120, 0, 120): chars.stroke_line(cr, [(CX+dx, CY-140), (CX+dx, CY+170)], 22, '#f4a03c')
            chars.stroke_line(cr, [(CX-180, CY-20), (CX+180, CY-20)], 22, '#f4a03c')
            cr.rectangle(CX-150, CY-225, 300, 75); chars.col(cr, '#8a5a34'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(10); cr.stroke()
            kit.mark(cr, 'KEM', CX, CY+90, 130, '#ffffff'); kit.mark(cr, 'CHĂN BÔNG', CX, CY+290, 66, '#ffd23f')
            for sg in (-1, 1):
                d = 16*math.sin(t*10+sg)
                arrow_in(cr, (CX+sg*(410+d), CY), (CX+sg*215, CY))
        if i == 9 and k > .6:
            p = pr((P.IND, .4, 5.9))
            if p: kit.mark(cr, '180 TẤN → CÒN 100 TẤN', CX, 450, 66, '#ffffff')
        if i in (10, 11):                                          # vương miện
            p = pr((0, -5.0, 3.2*1.17))
            if p:
                x, y, s = p[0], p[1]+6*math.sin(t*5), p[3]*.5
                cr.new_path(); cr.move_to(x-s, y); cr.line_to(x-s*1.15, y-s*1.1); cr.line_to(x-s*.45, y-s*.55); cr.line_to(x, y-s*1.35); cr.line_to(x+s*.45, y-s*.55); cr.line_to(x+s*1.15, y-s*1.1); cr.line_to(x+s, y); cr.close_path()
                chars.col(cr, '#bfeaff'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(9); cr.stroke()
                for j in range(5):
                    a = t*2+j*1.26; kit.burst(cr, x+260*math.cos(a), y-40+120*math.sin(a), 22, '#ffffff', 4)

    def titles(self, img, t):
        i, k = P.seg(t)
        if i == 0 and k > .6: kit.text(img, 'CHỞ ĐÁ ĐI BÁN?!', 220, 110, kit.WHITE, 17)
        if i == 1 and k > .55: kit.text(img, 'CHƯA TỪNG THẤY ĐÁ', 210, 90, kit.YELLOW, 15)
        if i == 3 and k > .55: kit.text(img, 'LỖ NẶNG!', 230, 180, kit.RED, 22)
        if i == 4 and k > .55: kit.text(img, 'KHÔNG BỎ!', 250, 170, kit.YELLOW, 22)
        if i == 9 and k > .2: kit.text(img, '1833: ĐẾN ẤN ĐỘ', 210, 104, kit.YELLOW, 17)
        if i == 10 and k > .4 and P.part(t)[0] == 10: kit.text(img, 'VUA NƯỚC ĐÁ', 210, 130, kit.WHITE, 19)

    def sounds(self, add, rng):
        SR = kit.SR
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        def ding(v, f, d=.6):
            tt, e = env(d, 6); return v*(np.sin(2*np.pi*f*tt)+.3*np.sin(4*np.pi*f*tt))*e
        def drip(v, f):
            tt, e = env(.09, 35); return v*np.sin(2*np.pi*(f+f*3*tt)*tt)*e
        def wash(v, d):
            tt = np.arange(int(d*SR))/SR; return v*np.convolve(rng.standard_normal(len(tt)), np.ones(40)/40, mode='same')*np.sin(np.pi*tt/d)**2
        def rustle(v):
            tt, e = env(.2, 14); return v*np.diff(rng.standard_normal(len(tt)+1))*e
        add(P.at(0, 0), wash(.4, 2.6)); add(P.at(2, .05), rustle(.12))
        for j in range(20): add(P.at(3, .08)+j*.12, drip(.11, 600+(j*137) % 500))
        add(P.at(3, .55), ding(.14, 180))
        add(P.at(4, .55), ding(.1, 520))
        for j in range(10): add(P.at(6, .3)+j*.11, rustle(.07))
        add(P.at(9, 0), wash(.4, 2.6))
        for j, f in enumerate((523, 659, 784, 1046)): add(P.at(10, .35)+j*.11, ding(.09, f, .9))


if __name__ == '__main__':
    Ep(HERE, P, LINES).run(sys.argv[1:])
