"""Tập 2: vì sao nắp cống hình tròn.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   khung xem thử        python build.py bia [giây]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import numpy as np, cairo
import plan as P, kit, chars
from lines import LINES, THUMB


class Ep(kit.Episode):
    thumb = THUMB
    thumb_at = P.BONK+.3

    def tint(self, t):
        i, _ = P.seg(t)
        return (.9, .98, 1.06) if i in (4,) and t > P.BONK else (1.0, 1.0, 1.0)

    def _measure(self, cr, pr, a, b, fill, label, k, up=-40):
        pa, pb = pr(a), pr(b)
        if not (pa and pb) or k <= 0: return
        m = ((pa[0]+pb[0])/2, (pa[1]+pb[1])/2)
        u = P.ease_out(k)
        kit.arrow(cr, (m[0]+(pa[0]-m[0])*u, m[1]+(pa[1]-m[1])*u), (m[0]+(pb[0]-m[0])*u, m[1]+(pb[1]-m[1])*u), fill)
        if k > .7: kit.mark(cr, label, m[0], m[1]+up, 86, fill)

    def fx(self, cr, t, pr):
        i, k = P.seg(t)
        if i == 0 and 0 <= t-P.KICK-.3 < .5:                        # nắp đổ rầm: bụi bung hai bên
            u = (t-P.KICK-.3)/.5; r = random.Random(3)
            for j in range(16):
                p = pr((2.0+r.uniform(-1.3, 1.3)*(1+u), r.uniform(-.5, .6), .12+r.uniform(0, .5)*u))
                if p:
                    cr.new_path(); cr.arc(p[0], p[1], p[3]*r.uniform(.12, .3)*(.5+u), 0, 2*math.pi); cr.set_source_rgba(.97, .9, .76, .7*(1-u)); cr.fill()
        if i == 1:                                                  # ba lời rao bật lần lượt
            for j, (s, c) in enumerate((('RẺ!', '#8cf05a'), ('GỌN!', '#6fd6ff'), ('SANG!', '#ffd23f'))):
                u = (t-P.at(1, .2+.22*j))/.2
                if u < 0: continue
                x, y = (175, 540, 905)[j], (370, 220, 370)[j]
                r = 140*(.4+.6*P.ease_out(u))
                kit.burst(cr, x, y, r, c, 14); kit.mark(cr, s, x, y+28, r*.55, '#ffffff')
        if i == 3 and k > .55:                                      # sếp ở đáy thấy nguy
            p = pr((.35, P.CY+.2, P.FLOOR+2.9))
            if p: kit.mark(cr, '?!', p[0], p[1], p[3]*.8)
        if i == 4:
            if t < P.BONK:                                          # vệt rơi
                z = P.fall_lid(t)
                if z:
                    for dx in (-.8, 0, .8):
                        a, b = pr((.1+dx, P.CY+.3, z[0]+1.3)), pr((.1+dx, P.CY+.3, z[0]+2.6-abs(dx)*.5))
                        if a and b:
                            cr.new_path(); cr.move_to(a[0], a[1]); cr.line_to(b[0], b[1]); cr.set_source_rgba(1, 1, 1, .8); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
            elif t-P.BONK < .5:
                p = pr((.15, P.CY, P.FLOOR+2.35))
                if p: kit.burst(cr, p[0], p[1], p[3]*(.8+1.6*(t-P.BONK)), '#fff1b8', 13, 1-(t-P.BONK)/.5)
            if t > P.BONK+.15:                                      # sao quay quanh đầu
                for j in range(4):
                    a = t*7+j*1.571
                    p = pr((.15+.75*math.cos(a), P.CY+.2+.4*math.sin(a), P.FLOOR+2.35+.18*math.sin(a)))
                    if p: kit.burst(cr, p[0], p[1], p[3]*.17, '#ffd23f', 5)
        if i == 5:
            x, y = P.SQ; r = P.HOLE; z = .12
            self._measure(cr, pr, (x-r, y-r-.35, z), (x+r, y-r-.35, z), '#6fd6ff', 'CẠNH: 1', (k-.2)/.2, -22)
            self._measure(cr, pr, (x-r, y-r, z), (x+r, y+r, z), '#ff5a3c', 'CHÉO: 1,41', (k-.55)/.2, -125)
        if i == 6:
            x, y = P.RD; r = P.ROLL_R+.13; z = .2+1.0*max(0.0, math.sin(min(1.0, k*1.5)*math.pi))
            for j in range(3):
                u = (k-.2-.18*j)/.16
                if u <= 0: continue
                a = .2+j*1.05
                self._measure(cr, pr, (x-r*math.cos(a), y-r*math.sin(a), z), (x+r*math.cos(a), y+r*math.sin(a), z), ('#ffd23f', '#6fd6ff', '#8cf05a')[j], '=', u, -20)
        if i == 7 and k > .55:                                      # chỉ vào gờ
            for sg in (-1, 1):
                p = pr((sg*(P.SHAFT-.11), P.CY-.05, -.3))
                if p:
                    d = 18*math.sin(t*9)
                    kit.arrow(cr, (p[0]+sg*30, p[1]+250+d), (p[0], p[1]+46+d), '#ff3b2f', 22, False)
            p = pr((0, P.CY, -1.5))
            if p: kit.mark(cr, 'GỜ ĐỠ', p[0], p[1]+80, 90)
        if i == 9 and k > .55:                                      # con dấu đóng xuống
            u = (t-P.at(9, .55))/.16
            s = 1+1.2*max(0.0, 1-u)
            cr.save(); cr.translate(W2, 560); cr.rotate(-.12); cr.scale(s, s)
            cr.rectangle(-330, -88, 660, 176); cr.set_source_rgba(1, 1, 1, .92); cr.fill_preserve(); chars.col(cr, '#d62c22'); cr.set_line_width(20); cr.stroke()
            kit.mark(cr, 'NẮP TRÒN!', 0, 30, 88, '#ff3b2f'); cr.restore()

    def titles(self, img, t):
        i, k = P.seg(t)
        if 0 <= t-P.BONK < .9: kit.text(img, 'CỐP!', 320, int(250*(1+.35*max(0, 1-(t-P.BONK)/.15))), kit.RED, 20)
        if i == 6 and k > .7: kit.text(img, 'BẰNG NHAU!', 150, 130, kit.YELLOW, 16)
        if i == 10 and k > .45: kit.text(img, '...VUÔNG?!', 310, 160, kit.RED, 18)

    def sounds(self, add, rng):
        SR = kit.SR
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        def thump(v, f=68):
            tt, e = env(.18, 26); return v*np.sin(2*np.pi*f*tt)*e
        def clang(v, f):
            tt, e = env(.8, 6); return v*(np.sin(2*np.pi*f*tt)+.6*np.sin(2*np.pi*f*2.76*tt)+.3*np.sin(2*np.pi*f*5.4*tt))*e
        add(P.KICK, thump(.5, 90)); add(P.KICK+.32, clang(.3, 240)); add(P.KICK+.32, thump(.5))
        for j in range(3): add(P.at(1, .2+.22*j), clang(.07, 660*(1.25**j)))
        for j in range(9): add(P.at(2, .2)+j*.25, clang(.035, 520))       # bước thang
        tt = np.arange(int((P.BONK-P.FALL0)*SR))/SR                       # tiếng rơi vút xuống
        add(P.FALL0, .09*np.sin(2*np.pi*(1500*tt-650*tt*tt/max(.1, P.BONK-P.FALL0))))
        add(P.BONK, clang(.3, 210)); add(P.BONK, thump(.7))
        tt, e = env(.5, 9); add(P.BONK+.55, .2*rng.standard_normal(len(tt))*e)
        add(P.at(5, .55), clang(.08, 440)); add(P.at(7, .5), clang(.22, 260)); add(P.at(7, .5), thump(.4))
        tt = np.arange(int((P.ROLL1-P.ROLL0)*SR))/SR                      # nắp lăn ầm ầm
        add(P.ROLL0, .16*np.convolve(rng.standard_normal(len(tt)), np.ones(90)/90, mode='same')*(1+np.sin(2*np.pi*3*tt)))
        add(P.at(9, .55), thump(.8, 55)); add(P.at(10, .3), clang(.2, 180))

W2 = P.W/2
kit_w = P.W

if __name__ == '__main__':
    Ep(HERE, P, LINES).run(sys.argv[1:])
