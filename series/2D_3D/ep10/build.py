"""Tập 10: đốt lúa cứu làng.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   khung xem thử        python build.py bia [giây]"""
import sys, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import numpy as np, cairo
import plan as P, kit, chars
from lines import LINES, THUMB


class Ep(kit.Episode):
    thumb = THUMB
    thumb_at = P.at(0, .7)
    ask = ('BẠN CÓ DÁM', 'ĐỐT KHÔNG?')

    def tint(self, t):
        i, k = P.seg(t)
        if i == 12: return (1.0, 1.0, 1.0)
        if P.fire(t) > .2 and i != 10: return (.8, .93, 1.12)
        return (1.14, .92, .82)

    def _torch(self, cr, pr, t):
        i, k = P.seg(t)
        if i not in (0, 4, 5) or (i == 4 and k < .12): return
        a = next((a for a in P.actors(t) if a['who'] == 'hama'), None)
        if not a: return
        x, y, z = a['pos']; h = a['h']
        base, tip = pr((x-.3*h, y-.05, z+.32*h)), pr((x-.42*h, y-.05, z+.76*h))
        if not base or not tip: return
        chars.stroke_line(cr, [base[:2], tip[:2]], tip[3]*.16); chars.stroke_line(cr, [base[:2], tip[:2]], tip[3]*.09, '#8a5a30')
        s = tip[3]*.34*(1+.12*math.sin(t*31))
        for r, c in ((1.0, '#ff5a14'), (.62, '#ffb020'), (.3, '#fff3a0')):
            cr.new_path(); cr.move_to(tip[0], tip[1]-s*2.0*r)
            cr.curve_to(tip[0]+s*r, tip[1]-s*.7*r, tip[0]+s*.8*r, tip[1]+s*.4, tip[0], tip[1]+s*.4)
            cr.curve_to(tip[0]-s*.8*r, tip[1]+s*.4, tip[0]-s*r, tip[1]-s*.7*r, tip[0], tip[1]-s*2.0*r)
            chars.col(cr, c); cr.fill()

    def fx(self, cr, t, pr):
        i, k = P.seg(t)
        self._torch(cr, pr, t)
        f = P.fire(t)
        if f > 0 and i != 0 or i == 0:                            # tàn lửa
            r = random.Random(6)
            for j in range(int(46*f)):
                u = (t*.45+r.random()) % 1; sx, sy = P.STACKS[j % 3]
                p = pr((sx+r.uniform(-1, 1)+u*r.uniform(-1.5, 1.5), sy-.6, P.TOP+2+u*5))
                if p: cr.arc(p[0], p[1], max(2, p[3]*.035*(1-u)), 0, 2*math.pi); cr.set_source_rgba(1, .75, .2, 1-u); cr.fill()
        if i in (3,):
            for a in P.actors(t):
                p = pr((a['pos'][0], a['pos'][1], a['pos'][2]+a['h']*1.25+.1*math.sin(t*5+a['phase']*9)))
                if p: kit.mark(cr, '?', p[0], p[1], 110, '#ffffff')
        if i == 2 and k > .35:                                      # biển rút xa: cảnh báo
            a, b = pr((-4.5, 0, 1.4)), pr((-9.5, 0, 1.0))
            if a and b: kit.arrow(cr, a[:2], b[:2], '#6fd0ff', 16, False)
        if i == 10:
            r = random.Random(int(t*12))
            x = P.wave_x(t)
            for j in range(30):
                p = pr((x+r.uniform(-.6, 1.2), r.uniform(-6, 3), r.uniform(1.0, 3.6)))
                if p: cr.arc(p[0], p[1], r.uniform(5, 16), 0, 2*math.pi); cr.set_source_rgba(.9, .96, 1, .85); cr.fill()

    def titles(self, img, t):
        i, k = P.seg(t)
        if i == 1 and k > .35: kit.text(img, 'ĐỘNG ĐẤT!', 260, 170, kit.RED, 20)
        if i == 2 and k > .5: kit.text(img, 'SÓNG THẦN SẮP TỚI', 230, 100, kit.WHITE, 16)
        if i == 5 and k > .4: kit.text(img, 'ÔNG ĐIÊN RỒI!', 230, 130, kit.RED, 20)
        if i == 7 and k > .4: kit.text(img, 'CHÁY! CHÁY!', 230, 140, kit.YELLOW, 20)
        if i == 9 and k > .3:
            kit.text(img, 'CÒI BÁO ĐỘNG', 200, 110, kit.RED, 17); kit.text(img, '+ ĐÈN CHỈ ĐƯỜNG', 330, 96, kit.YELLOW, 16)
        if i == 10 and k > .45: kit.text(img, 'ẦM!!!', 260, 220, kit.WHITE, 24)
        if i == 12 and P.part(t)[0] == 12 and k > .3: kit.text(img, 'ĐẮP ĐÊ CHẮN SÓNG', 250, 96, kit.YELLOW, 16)

    def sounds(self, add, rng):
        SR = kit.SR
        def env(d, k): tt = np.arange(int(d*SR))/SR; return tt, np.exp(-tt*k)
        def rumble(v, d):
            tt = np.arange(int(d*SR))/SR; n = np.convolve(rng.standard_normal(len(tt)), np.ones(90)/90, mode='same')
            return v*(n*5+np.sin(2*np.pi*38*tt)*.6)*np.sin(np.pi*tt/d)
        def crackle(v, d):
            n = int(d*SR); x = np.zeros(n)
            for j in rng.integers(0, max(1, n-400), int(d*26)): x[j:j+300] += rng.standard_normal(300)*np.exp(-np.arange(300)/60)
            return v*x
        def ding(v, f, d=.6):
            tt, e = env(d, 6); return v*np.sin(2*np.pi*f*tt)*e
        add(P.at(0, 0), crackle(.12, P.SEG[1]))
        add(P.at(1, .3), rumble(.5, (P.SEG[2]-P.SEG[1])*.65))
        add(P.at(2, .4), rumble(.12, 2.0))
        add(P.at(5, .55), crackle(.14, P.SEG[8]-P.at(5, .55)))
        add(P.at(9, .1), crackle(.1, P.SEG[10]-P.SEG[9]))
        add(P.at(10, 0), rumble(.75, P.SEG[11]-P.SEG[10]+.3))
        for j, f in enumerate((440, 554, 659)): add(P.at(12, .2)+j*.12, ding(.08, f, .9))


if __name__ == '__main__':
    Ep(HERE, P, LINES).run(sys.argv[1:])
