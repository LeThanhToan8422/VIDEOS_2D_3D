"""Đoạn mở đầu tập 1 đủ máy quay, chuyển cảnh, hiệu ứng (bước 4): python thu_may.py <thư mục nền phố to> [phim]"""
import sys, math, subprocess, time, wave, multiprocessing as mp
import pathlib
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[2])]
import numpy as np, cv2
from PIL import Image
import thu_dien as D
import may_quay as M
G, B = D.G, D.B
cv2.setNumThreads(1)
T1, a2, a3, a4, OUT = D.T1, D.a2, D.a3, D.a4, D.OUT
FPS = 30
K, m, n_ = M.May, M.muot, M.bat

MAY = {
    'rong': K([(0, 1075, 500, 2.05, -.05, 0, m), (.3, 990, 640, 1.26, 0, .42, n_), (1.2, 1030, 560, 1.28, .02, .22, n_), (1.85, 1110, 640, 1.24, 0, .45, m),
               (2.3, 800, 690, 1.3, -.02, .42, m)], [(1.25, 16), (1.9, 10)]),
    'me': K([(a2, 1150, 550, 1.12, 0, 0, m), (a2+.55, 1180, 580, 1.38, -.03, .2, n_), (a2+1.25, 1120, 550, 1.26, .02, .45, m), (a2+1.85, 1010, 470, 1.1, 0, .35, m),
             (a2+2.7, 1180, 550, 1.3, -.04, .18, n_), (a2+3.2, 1020, 400, 1.28, .025, .4, m)], [(a2+.6, 9), (a2+1.95, 12), (a2+2.85, 24)]),
    'khang': K([(a3, 900, 540, 1.3, .03, 0, m), (a3+.3, 930, 560, 1.06, 0, .34, n_), (a3+.95, 930, 530, 1.18, .045, .3, m),
                (a3+1.95, 890, 520, 1.34, -.04, 0, m), (a3+2.4, 890, 520, 1.22, .01, .18, n_)], [(a3+1.97, 11)]),
    'chen': K([(a3+1.3, 960, 540, 1.45, .06, 0, m), (a3+1.4, 950, 520, 1.6, .03, .5, m)]),
    'con': K([(a4, 960, 590, 1.0, 0, 0, m), (a4+.68, 1010, 580, 1.36, -.03, .18, n_), (a4+1.4, 960, 590, 1.02, .1, .35, m), (a4+2.6, 960, 610, 1.2, -.035, .7, m)],
              [(a4+.72, 30)]),
}
LA = {'rong': [(40, 40, 1.0), (1900, 20, .85)], 'me': [(1890, 40, .8)], 'khang': [(30, 1070, .9)], 'con': [(20, 1040, .9), (1920, 30, .7)]}
CHU = M.moc_chu(D.L, B.CLIPS[:4], B.SR)


def xung(T, at, d):
    """0..1..0 trong d giây kể từ at"""
    return math.sin(math.pi*(T-at)/d) if at <= T < at+d else 0.0


def chim(a, v, T):
    """bầy chim bay ngang trời cho nền có chuyển động"""
    import cairo
    def draw(cr):
        G.to_cairo(cr, v); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(4.5); cr.set_source_rgba(.13, .16, .28, .8)
        for i, (x0, y0, k) in enumerate(((150, 150, 1.0), (60, 205, .75), (-70, 120, .6), (1500, 90, .55))):
            x = x0+T*(62+9*i); y = y0+14*math.sin(T*1.7+i); f = math.sin(T*11+i*2)*13*k
            cr.move_to(x-24*k, y-f); cr.curve_to(x-13*k, y-10*k-f*.4, x-4*k, y-4*k, x, y)
            cr.curve_to(x+4*k, y-4*k, x+13*k, y-10*k-f*.4, x+24*k, y-f); cr.stroke()
    s = G.layer(draw); return G.over(a, s[..., :3], s[..., 3])


def canh(n, T, them=1.0):
    """một cảnh tại giây T, chưa có chữ"""
    g = D.gio(T) if n in ('con', 'rong') else 0.0
    v = MAY[n].ma_tran(T, them, 9*g)
    s = 'con' if n == 'chen' else n                       # 'chen' = chèn mặt thằng bé giữa cảnh cười
    bg, fr = D.ANH[s]
    a = G.compose(bg, fr, D.CU[s], T, D.actors(s, T), 'pho', may=v, mo=1.0 if s == 'rong' else .5)
    if s == 'con': a = D.wind(a, T, g)
    a = chim(a, v, T) if s != 'khang' else a
    a = np.asarray(G.to_image(a))
    a = M.tien_canh(a, v, T, LA.get(n, []))

    def ve(cr):
        if n == 'me':
            u = T-(a2+.55)
            if 0 <= u < 1.3: x, y = M.qua(v, 1400, 560); M.gian(cr, x, y, max(.05, M.bat(u/.2))*(1.15+.12*math.sin(T*19)))
            for at in (a2+1.9, a2+2.75):
                if xung(T, at, .5): M.tia_toc_do(cr, *M.qua(v, 1220, 700), xung(T, at, .5), T)
        if n == 'rong' and 1.25 <= T < 1.85: M.no(cr, *M.qua(v, 1085, 420), v[0][0]*.75*max(.05, M.bat((T-1.25)/.2)))
        if n == 'con':
            if xung(T, a4+.7, .55): M.tia_toc_do(cr, *M.qua(v, 990, 530), xung(T, a4+.7, .55), T)
    a = M.phu(a, ve)
    if n == 'me': a = M.loang(a, .75*max(xung(T, a2+.55, .9), xung(T, a2+1.9, .7), xung(T, a2+2.75, .7)), (205, 30, 25))
    return a


def frame(T):
    i = next((k for k, l in enumerate(D.L) if T < l['to']), 3); n = D.TEN[i]
    if n == 'khang' and a3+1.3 <= T < a3+1.95: n = 'chen'
    chuyen = True
    if abs(T-a2) < .11:                                            # lao xuyên từ cảnh rộng vào mẹ
        u = (T-a2)/.11
        a = canh('rong', T, 1+.9*(u+1)**2) if u < 0 else canh('me', T, 1+.55*(1-u)**2)
        a = M.nhoe_tam(a, 1-abs(u))
    elif abs(T-a3) < .09: a = M.lia(canh('me', T), canh('khang', T), (T-a3+.09)/.18, 'trai')
    elif abs(T-a4) < .09: a = M.lia(canh('khang', T), canh('con', T), (T-a4+.09)/.18, 'len')
    else: a = canh(n, T); chuyen = False
    f = max(.4*xung(T, a4+.68, .09), .3*xung(T, a2+2.82, .09))           # loé rất ngắn lúc va
    if f: a = (a+(255-a.astype(np.float32))*.8*f).astype(np.uint8)
    im = Image.fromarray(a)
    for at, x, y in ((a3+.45, 1560, 300), (a3+.8, 340, 400), (a3+2.05, 1590, 520), (a3+2.4, 330, 250)):
        if at <= T < a4-.09 and n == 'khang': M.chu_nay(im, 'HA HA', x, y-60*(T-at), 130, T-at, '#ffffff', 12 if x > 960 else -12, .3, .75)
    if a4+.7 <= T: M.chu_nay(im, '3 KG', 1570, 620, 210, T-(a4+.7), tu=.65, het=1.35)
    if not chuyen: M.phu_de(im, CHU, T)
    return np.asarray(im)


def tieng():
    """tiếng gốc của đoạn + tiếng động đúng lúc"""
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-t', str(T1), '-i', str(OUT/'ep01_FULL.mp4'), '-vn', '-ac', '1', '-ar', str(M.SR), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).copy()

    def add(at, s):
        i = max(0, int(at*M.SR)); s = s[:max(0, len(x)-i)]; x[i:i+len(s)] += s.astype(np.float32)
    for at in (.24, a2-.15, a3-.16, a4-.16): add(at, M.vut())
    add(1.22, M.bup(300, 1100)); add(1.9, M.boing())
    add(a2+.55, M.bup(500, 180, .2, .22)); add(a2+1.9, M.vut(.22, .16)); add(a2+2.85, M.thum())
    for at in (a3+.45, a3+.8, a3+2.05, a3+2.4): add(at, M.bup(420, 900))
    for k in range(int((T1-a2)*1.9)):                          # tiếng dép quật gió
        at = (int(a2*1.9)+k+1)/1.9
        if at < a3-.3: add(at, M.vut(.12, .07))
    add(a4+.7, M.thum(.55)); add(a4+.72, M.boing(.22)); add(a4+1.4, M.gio_hu(T1-a4-1.4)); add(a4+1.95, M.boing(.14))
    p = OUT/'thu_may.wav'
    with wave.open(str(p), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(M.SR); w.writeframes((np.clip(x, -1, 1)*32767).astype(np.int16).tobytes())
    return p


if __name__ == '__main__':
    if len(sys.argv) > 2:
        t0 = time.time(); wav = tieng()
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{G.W}x{G.H}', '-r', str(FPS), '-i', '-', '-i', str(wav),
                              '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-af', 'alimiter=limit=0.8:level=false', '-c:a', 'aac', '-b:a', '192k', '-shortest', str(OUT/'thu_may.mp4')], stdin=subprocess.PIPE)
        with mp.Pool(4) as pool:
            for a in pool.imap(frame, [f/FPS for f in range(int(T1*FPS))], chunksize=4): p.stdin.write(a.tobytes())
        p.stdin.close(); p.wait(); wav.unlink(); print('dai', round(T1, 1), 'giay ghep', round(time.time()-t0, 1), 'ma', p.returncode)
    else:
        T = (0, .2, .5, 1.35, 2.0, 2.6, a2-.08, a2+.05, a2+.8, a2+2.0, a2+2.85, a3-.02, a3+.6, a3+1.4, a3+2.1, a4-.02, a4+.5, a4+.85, a4+1.8, a4+3.2)
        s = Image.new('RGB', (480*4, 270*5))
        t0 = time.time()
        for i, t in enumerate(T): s.paste(Image.fromarray(frame(t)).resize((480, 270)), ((i % 4)*480, (i//4)*270))
        s.save(sys.argv[1]+'/may.jpg', quality=92); print('giay/khung', round((time.time()-t0)/len(T), 2))
