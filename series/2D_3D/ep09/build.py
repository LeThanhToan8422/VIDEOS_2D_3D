"""Tập 9: xâu chỉ qua vỏ ốc.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   khung xem thử        python build.py bia [giây]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import numpy as np, cairo
import plan as P, kit, chars
from lines import LINES, THUMB

CX, CY = 540, 700
def spiral(u, R=360):
    """đường ruột ốc: u=0 ở miệng ốc (ngoài), u=1 ở đỉnh ốc (giữa)"""
    a = math.pi*.75+u*math.pi*4.3; r = R*(1-.86*u)
    return CX+r*math.cos(a), CY+r*math.sin(a)


def ant(cr, x, y, s, t, ang=0.0, expr='happy', thread=False):
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s)
    def disc(cx, cy, rx, ry, fill):
        chars.ell(cr, cx, cy, rx, ry); chars.col(cr, fill); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(3); cr.stroke()
    for n, k in enumerate((-22, -2, 16)):
        w = 7*math.sin(t*16+n*2)
        for sg in (-1, 1): chars.stroke_line(cr, [(k*.5, 0), (k+w*sg, sg*24), (k+w*sg+8, sg*36)], 4.4)
    disc(-42, 0, 28, 22, '#a8452a'); disc(-6, 0, 16, 13, '#c4573a')
    if thread:
        for sg in (0, 7): chars.stroke_line(cr, [(-22+sg, -15), (-22+sg, 15)], 5.5, '#ff3b30')
    for sg in (-1, 1): chars.stroke_line(cr, [(42, sg*14), (58, sg*30), (70, sg*32)], 3.4)
    disc(30, 0, 27, 26, '#d96a47')
    cr.save(); cr.translate(30, -3); cr.rotate(-ang); chars.face(cr, 0, 0, expr, 'flat', (t % 2.7) < .1); cr.restore()
    cr.restore()


class Ep(kit.Episode):
    thumb = THUMB
    thumb_at = P.at(0, .7)
    ask = ('BẠN SẼ', 'XÂU KIỂU GÌ?')

    def _tag(self, cr, x, y, s, size=56, fill='#ffffff'):
        cr.select_font_face('Arial', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
        w = cr.text_extents(s).x_advance+40
        chars.col(cr, '#1d1410'); cr.rectangle(x-w/2, y-size*.95, w, size*1.3); cr.fill()
        kit.mark(cr, s, x, y, size, fill)

    def _diagram(self, cr, t, u, paper=False, grease=False, bug=True, poke=False):
        """mặt cắt vỏ ốc: ống xoắn, sợi chỉ, con kiến"""
        cr.save(); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        chars.ell(cr, CX, CY, 440, 440); chars.col(cr, '#fff3d6', .96); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(12); cr.stroke()
        def path(a, b, n=90):
            cr.new_path(); cr.move_to(*spiral(a))
            for j in range(1, n+1): cr.line_to(*spiral(a+(b-a)*j/n))
        for w, c in ((104, chars.INK), (90, '#b9845a'), (66, '#f7e4c4')):
            path(0, 1); chars.col(cr, c); cr.set_line_width(w); cr.stroke()
        mx, my = spiral(0); ax, ay = spiral(1)
        # sợi chỉ: phần ngoài miệng ốc và phần đã vào trong
        chars.stroke_line(cr, [(mx-130, my+150), (mx-60, my+110), (mx, my)], 9, '#e8332b')
        if u > 0:
            path(0, u); chars.col(cr, '#e8332b'); cr.set_line_width(9); cr.stroke()
        if poke:
            x, y = spiral(u)
            zig = [(x, y), (x+34, y-26), (x-6, y-46), (x+40, y-64)]
            chars.stroke_line(cr, zig, 9, '#e8332b')
        if grease:
            for dx, dy, r in ((0, 0, 40), (30, -18, 22), (-28, 16, 20)):
                chars.ell(cr, ax+dx, ay+dy, r, r*.85); chars.col(cr, '#ffe77a'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(5); cr.stroke()
        if paper:
            cr.save(); cr.translate(mx, my); cr.rotate(-.75); cr.rectangle(-58, -20, 116, 40); chars.col(cr, '#ffffff'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(7); cr.stroke(); cr.restore()
        cr.restore()
        if bug:
            x, y = spiral(u); x2, y2 = spiral(min(1.0, u+.004)); x1, y1 = spiral(max(0.0, u-.004))
            ant(cr, x, y, 1.5, t, math.atan2(y2-y1, x2-x1), 'happy' if u < .9 else 'joy' if False else 'happy', thread=True)

    def fx(self, cr, t, pr):
        i, k = P.seg(t)
        if i == 0:                                                 # con kiến phóng to trên tay cậu bé
            s = P.ease_out(k/.25)
            chars.ell(cr, 800, 560, 190*s+1, 190*s+1); chars.col(cr, '#fff3d6'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(10); cr.stroke()
            ant(cr, 812, 560+8*math.sin(t*8), 2.0*s+.01, t, -.25)
        if i == 2:
            self._diagram(cr, t, 0.0, bug=False)
            kit.mark(cr, '?', CX, CY+55, int(190*(1+.12*math.sin(t*9))), '#ffd23f')
            x, y = spiral(0); self._tag(cr, x+40, y+215, 'CHỈ', 60, '#ff8a7a')
        if i == 3:
            self._diagram(cr, t, P.thread(t), bug=False, poke=k > .4)
            if k < .55:
                x, y = spiral(0)
                for j in range(4):
                    v = (t*2+j/4) % 1
                    chars.stroke_line(cr, [(x-220+v*130, y-40+j*38), (x-160+v*130, y-46+j*38)], 9, '#ffffff')
                kit.mark(cr, 'PHÙ PHÙ', x-20, y-110, 62, '#ffffff')
        if i == 5:                                                 # nốt nhạc
            r = random.Random(2)
            for j in range(9):
                v = (t*.6+j/9) % 1; x = 140+r.uniform(0, 800)+30*math.sin(v*7+j); y = 800-v*420
                cr.save(); cr.translate(x, y); cr.rotate(.2*math.sin(v*9))
                chars.stroke_line(cr, [(20, 0), (20, -70), (48, -56)], 11)
                chars.ell(cr, 2, 0, 22, 17); chars.col(cr, ('#ffd23f', '#ff6f9c', '#6fd0ff')[j % 3]); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(7); cr.stroke(); cr.restore()
        if i == 6:
            s = P.ease_out(k/.25)
            chars.ell(cr, CX, CY, 420*s+1, 420*s+1); chars.col(cr, '#fff3d6', .96); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(12); cr.stroke()
            if s > .9:
                chars.stroke_line(cr, [(CX-360, CY+190), (CX-220, CY+60), (CX-75, CY+35)], 10, '#e8332b')
                ant(cr, CX+30, CY, 4.0, t*.5, -.06, 'joy', thread=True)
                a, b = (CX-150, CY-230), (CX-65, CY-70)
                kit.arrow(cr, a, b, '#ffd23f', 18, False); self._tag(cr, CX-140, CY-265, 'BUỘC NGANG LƯNG', 58, '#ffd23f')
        if i == 7:
            self._diagram(cr, t, 0.0, paper=k > .25, grease=k > .55)
            x, y = spiral(0)
            if k > .25: self._tag(cr, x+70, y+215, 'BỊT GIẤY', 56)
            if k > .55:
                ax, ay = spiral(1); kit.arrow(cr, (ax+180, ay-230), (ax+30, ay-45), '#ffd23f', 18, False); self._tag(cr, ax+200, ay-260, 'BÔI MỠ', 62, '#ffd23f')
        if i == 8:
            u = P.thread(t); self._diagram(cr, t, u, paper=True, grease=True)
            ax, ay = spiral(1)
            for j in range(3):                                     # mùi mỡ bay ra
                v = (t*.8+j/3) % 1
                chars.stroke_line(cr, [(ax+10+j*26, ay-50-v*120), (ax+28+j*26, ay-75-v*120), (ax+10+j*26, ay-100-v*120)], 8, '#e0a51f')
        if i == 9:
            self._diagram(cr, t, 1.0, grease=True, bug=False)
            v = P.ease_out(k/.3); ax, ay = spiral(1)
            ant(cr, ax+90*v, ay-150*v, 1.2, t, -.9, 'joy' if False else 'happy', thread=True)
            chars.stroke_line(cr, [(ax, ay), (ax+55*v, ay-95*v)], 9, '#e8332b')
            r = random.Random(int(t*9))
            for j in range(16):
                x, y = r.uniform(80, 1000), r.uniform(180, 1100)
                kit.burst(cr, x, y, 26, ('#ffd23f', '#ff6f9c', '#6fd0ff')[j % 3], 5)
        if i == 10:
            self._diagram(cr, t, P.ease((k*1.2) % 1.0), grease=True)
        if i == 11:                                                # kiến ăn mỡ
            x, y = 770, 640
            for dx, dy, r in ((0, 40, 120), (90, 10, 66), (-80, 70, 60)):
                chars.ell(cr, x+dx, y+dy, r, r*.7); chars.col(cr, '#ffe77a'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(8); cr.stroke()
            ant(cr, x-30, y-40+10*math.sin(t*11), 2.2, t, .5, 'happy', thread=True)
            if P.part(t)[0] == 11: kit.mark(cr, 'NHOÁP NHOÁP', x-20, y-230, 58, '#ffd23f')

    def titles(self, img, t):
        i, k = P.seg(t)
        if i == 0 and k > .65: kit.text(img, '1 CON KIẾN?!', 200, 120, kit.YELLOW, 18)
        if i == 2: kit.text(img, 'XÂU CHỈ QUA RUỘT ỐC', 170, 82, kit.WHITE, 14)
        if i == 3 and k > .5: kit.text(img, 'THẤT BẠI!', 170, 140, kit.RED, 20)
        if i == 4 and k > .5: kit.text(img, 'TRẠNG NGUYÊN 13 TUỔI', 260, 82, kit.YELLOW, 14)
        if i == 5 and k > .5: kit.text(img, '"BẮT CON KIẾN CÀNG..."', 200, 80, kit.WHITE, 14)
        if i == 9 and k > .35: kit.text(img, 'XÂU ĐƯỢC RỒI!', 170, 120, kit.YELLOW, 18)
        if i == 10 and k > .4: kit.text(img, 'ĐỂ NÓ TỰ TÌM ĐƯỜNG', 170, 84, kit.WHITE, 14)

    def sounds(self, add, rng):
        SR = kit.SR
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        def ding(v, f, d=.6):
            tt, e = env(d, 6); return v*(np.sin(2*np.pi*f*tt)+.3*np.sin(4*np.pi*f*tt))*e
        def puff(v):
            tt = np.arange(int(.3*SR))/SR; return v*np.convolve(rng.standard_normal(len(tt)), np.ones(12)/12, mode='same')*np.sin(np.pi*tt/.3)**2
        def tick(v):
            tt, e = env(.05, 80); return v*np.sin(2*np.pi*1900*tt)*e
        add(P.at(0, .08), ding(.1, 880))
        add(P.at(2, .1), ding(.09, 330))
        for j in range(3): add(P.at(3, .05+j*.16), puff(.7))
        add(P.at(3, .5), ding(.14, 160))
        for j, f in enumerate((523, 587, 659, 587, 659, 784, 659)): add(P.at(5, .06+j*.13), ding(.05, f, .3))
        for j in range(30): add(P.at(8, .05+j*.03), tick(.09))
        for j, f in enumerate((660, 830, 990, 1320)): add(P.at(9, .1)+j*.09, ding(.09, f, .8))
        for j in range(6): add(P.at(11, .1+j*.14), puff(.35))


if __name__ == '__main__':
    Ep(HERE, P, LINES).run(sys.argv[1:])
