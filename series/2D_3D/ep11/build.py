"""Tập 11: tấm da bò của Dido.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   khung xem thử        python build.py bia [giây]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import numpy as np, cairo
import plan as P, kit, chars
from lines import LINES, THUMB

CX, CY = 540, 700
HIDE = ((-250, -290), (-170, -215), (0, -250), (170, -215), (250, -290), (300, -215), (215, -140), (240, 0), (215, 140), (300, 215), (250, 290), (170, 215),
        (0, 250), (-170, 215), (-250, 290), (-300, 215), (-215, 140), (-240, 0), (-215, -140), (-300, -215))


def hide(cr, x, y, s):
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.new_path(); cr.move_to(*HIDE[0])
    for p in HIDE[1:]: cr.line_to(*p)
    cr.close_path(); cr.set_line_join(cairo.LINE_JOIN_ROUND); chars.col(cr, '#c98d55'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(11); cr.stroke()
    for px, py, rx, ry in ((-90, -90, 70, 52), (100, 40, 84, 60), (-60, 130, 46, 34)):
        chars.ell(cr, px, py, rx, ry); chars.col(cr, '#7a4a28'); cr.fill()
    cr.restore()


def coil(u, R=215):
    """đường cắt xoắn từ mép vào giữa"""
    a = -math.pi/2+u*math.pi*11; r = R*(1-.92*u)
    return CX+r*math.cos(a), CY+r*math.sin(a)


class Ep(kit.Episode):
    thumb = THUMB
    thumb_at = P.at(0, .3)
    ask = ('CHỊU THUA', 'HAY CÃI?')

    def _card(self, cr, s=1.0):
        chars.ell(cr, CX, CY, 440*s+1, 440*s+1); chars.col(cr, '#fff3d6', .97); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(12); cr.stroke()

    def _knife(self, cr, x, y, a):
        cr.save(); cr.translate(x, y); cr.rotate(a)
        chars.stroke_line(cr, [(60, 0), (150, 0)], 44); chars.stroke_line(cr, [(64, 0), (146, 0)], 30, '#7a3d22')
        cr.new_path(); cr.move_to(0, 0); cr.line_to(68, -24); cr.line_to(68, 18); cr.close_path(); chars.col(cr, '#e6edf6'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(7); cr.stroke()
        cr.restore()

    def _cut(self, cr, u):
        cr.save(); cr.set_dash([22, 16]); cr.set_line_width(9); chars.col(cr, '#ffffff'); cr.new_path(); cr.move_to(*coil(0))
        for j in range(1, 241): cr.line_to(*coil(u*j/240))
        if u > 0: cr.stroke()
        cr.restore()

    def fx(self, cr, t, pr):
        i, k = P.seg(t)
        if i in (0, 3, 4):                                         # tấm da trải trước mặt
            q = pr((.3, -5.4, .05))
            if q:
                cr.save(); cr.translate(q[0], q[1]); cr.scale(1, .34); hide(cr, 0, 0, q[3]*.0042); cr.restore()
        if i == 5:
            self._card(cr, P.ease_out(k/.2))
            if k > .15:
                hide(cr, CX, CY, 1.0)
                u = P.clamp((k-.2)/.8)*.45; self._cut(cr, u)
                x, y = coil(u); self._knife(cr, x, y, -.7+.12*math.sin(t*22))
        if i == 6:
            self._card(cr)
            u = P.ease(k/.75)
            hide(cr, CX, CY, 1.0-.62*u)
            # sợi da tuôn ra thành vòng
            cr.new_path(); n = int(40+560*u)
            for j in range(n):
                v = j/600; a = v*math.pi*17; r = 105+v*300+8*math.sin(j*.21)
                (cr.move_to if j == 0 else cr.line_to)(CX+r*math.cos(a), CY+r*math.sin(a)*.92)
            cr.set_line_join(cairo.LINE_JOIN_ROUND); chars.col(cr, chars.INK); cr.set_line_width(15); cr.stroke_preserve(); chars.col(cr, '#c98d55'); cr.set_line_width(8); cr.stroke()
        if i == 8:                                                 # gọt vỏ cam
            self._card(cr)
            u = P.ease((k-.1)/.7)
            chars.ell(cr, CX, CY-150, 170, 165); chars.col(cr, '#ff9a1f'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(11); cr.stroke()
            cr.save(); chars.ell(cr, CX, CY-150, 165, 160); cr.clip()
            cr.rectangle(CX-200, CY-330, 400, 340*u); chars.col(cr, '#ffd9a0'); cr.fill(); cr.restore()
            chars.stroke_line(cr, [(CX-10, CY-312), (CX+25, CY-355)], 14, '#3f8a2c')
            y0 = CY-320+330*u
            pts = [(CX+170, y0)]+[(CX+170-370*(j/80)+95*math.sin(j*.55)*(1 if j > 4 else j/4), y0+(CY+290-y0)*(j/80)) for j in range(1, int(80*u)+1)]
            if len(pts) > 1:
                chars.stroke_line(cr, pts, 46); chars.stroke_line(cr, pts, 30, '#ff9a1f')
            self._knife(cr, CX+168, y0, -.5)
        if i == 9:                                                 # cùng một tấm da: viền ngắn, viền dài
            self._card(cr)
            hide(cr, CX-230, CY-190, .34); kit.mark(cr, 'VIỀN NGẮN', CX-230, CY-45, 44, '#ffffff')
            u = P.ease((k-.25)/.55)
            cr.new_path(); cr.arc(CX+60, CY+140, 245, -math.pi/2, -math.pi/2+2*math.pi*u+.001)
            chars.col(cr, chars.INK); cr.set_line_width(24); cr.stroke_preserve(); chars.col(cr, '#c98d55'); cr.set_line_width(13); cr.stroke()
            if u > .9: kit.mark(cr, 'VIỀN DÀI', CX+60, CY+160, 66, '#ffd23f')
        if i == 10 and k > .25:
            q = pr((0, -.1, .9))
            if q: kit.mark(cr, 'ĐẤT CỦA NÀNG', q[0], q[1], 76, '#ffd23f')

    def titles(self, img, t):
        i, k = P.seg(t)
        if i == 0 and k > .6: kit.text(img, 'CHỈ MỘT TẤM DA ĐẤT?!', 200, 96, kit.YELLOW, 16)
        if i == 4 and k > .65: kit.text(img, 'BÁN!', 260, 240, kit.RED, 22)
        if i == 6 and k > .5: kit.text(img, 'MỘT SỢI DÂY THẬT DÀI', 180, 82, kit.WHITE, 14)
        if i == 7 and k > .55: kit.text(img, 'VÂY CẢ QUẢ ĐỒI!', 240, 120, kit.YELLOW, 18)
        if i == 9 and k > .2: kit.text(img, 'CÙNG MỘT TẤM DA', 180, 90, kit.WHITE, 15)

    def sounds(self, add, rng):
        SR = kit.SR
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        def snip(v):
            tt, e = env(.09, 40); return v*np.diff(rng.standard_normal(len(tt)+1))*e
        def ding(v, f, d=.6):
            tt, e = env(d, 6); return v*(np.sin(2*np.pi*f*tt)+.3*np.sin(4*np.pi*f*tt))*e
        def wash(v, d):
            tt = np.arange(int(d*SR))/SR; return v*np.convolve(rng.standard_normal(len(tt)), np.ones(40)/40, mode='same')*np.sin(np.pi*tt/d)**2
        add(P.at(1, 0), wash(.5, 2.4))
        add(P.at(4, .65), ding(.14, 660))
        for j in range(10): add(P.at(5, .25+j*.07), snip(.12))
        for j in range(14): add(P.at(6, .05+j*.05), snip(.07))
        for j, f in enumerate((440, 523, 659, 880)): add(P.at(7, .55)+j*.1, ding(.09, f, .8))
        for j in range(12): add(P.at(8, .15+j*.055), snip(.06))
        add(P.at(10, .25), ding(.12, 990, .9))


if __name__ == '__main__':
    Ep(HERE, P, LINES).run(sys.argv[1:])
