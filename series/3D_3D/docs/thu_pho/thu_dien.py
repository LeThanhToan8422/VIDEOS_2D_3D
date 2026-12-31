"""Đoạn mở đầu tập 1 có diễn xuất (bước 3): python thu_dien.py <thư mục nền phố> [phim]"""
import sys, math, json, random, pathlib, subprocess, time
HERE = pathlib.Path(__file__).resolve().parent; S3 = HERE.parents[1]
sys.path[:0] = [str(HERE), str(S3), str(S3/'ep01')]
import nhan_vat as NV, ghep as G, build as B
from dien import Vai
from PIL import Image, ImageDraw, ImageFont
BIG = ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf', 170)

BG = pathlib.Path(sys.argv[1]); OUT = S3/'output'
CU = json.loads((HERE/'goc.json').read_text())
L = B.LINES[:4]; T1 = L[3]['to']
a2, a3, a4 = (l['from'] for l in L[1:])
TEN = ('rong', 'me', 'khang', 'con')
ANH = {n: G.load(BG, n) for n in TEN}

K = lambda t, **kw: (t, kw)
# ---- thằng bé bám cột
CON = Vai([K(0, pose='bam', expr='so', turn=-.2, mieng='meu'), K(.55, expr='khoc'), K(1.25, expr='soc', mieng='het', manh=1.2), K(1.9, pose='tuot', expr='soc', manh=1.3), K(2.35, pose='bam', expr='khoc', mieng='meu'),
           K(a2, pose='bam', expr='so', mieng=None, look=(.6, -.8)), K(a2+1.2, expr='soc'), K(a2+2.2, expr='so', mieng='noi', turn=.3), K(a2+2.6, turn=-.4), K(a2+3.0, turn=.3), K(a2+3.4, turn=-.3, expr='khoc', mieng='meu'),
           K(a4, pose='bam', expr='so', turn=0.0, mieng=None, look=(0, 0)), K(a4+.8, expr='buon', look=(-.9, .3)), K(a4+1.55, expr='soc', look=(-1, 0), mieng='het', manh=1.3), K(a4+1.95, pose='tuot', expr='khoc', mieng='meu', look=None, manh=1.4),
           K(a4+2.75, pose='bam', expr='so', mieng=None, manh=1.3), K(a4+3.15, expr='khoc', mieng='meu')], 1)
# ---- mẹ cầm dép
ME = Vai([K(0, pose='dep', expr='gian', turn=-.5), K(.9, mieng='het'), K(1.7, pose='chongnanh', expr='gian', mieng=None), K(2.3, pose='dep', mieng='het'),
          K(a2, pose='chongnanh', expr='gian', turn=-.2, mieng=None, look=(0, 0)), K(a2+.55, pose='dep', expr='gian', turn=-.55, look=(-.5, -.7), manh=1.3), K(a2+1.25, pose='ngon', expr='ranh', mieng='noi'),
          K(a2+1.9, pose='vay_xuong', expr='gian', mieng='het'), K(a2+2.75, pose='nhay', expr='gian', mieng='het', manh=1.6), K(a2+3.15, pose='dep', mieng=None, manh=1.5), K(a2+3.5, pose='vay_xuong', mieng='het')], 2)
# ---- Khang quay phim
KHANG = Vai([K(0, pose='quay', expr='ranh', turn=.55), K(.8, expr='cuoito', mieng='cuoi'), K(2.0, pose='om_bung', expr='cuoito'),
             K(a3, pose='quay', expr='ranh', turn=.2, mieng=None, look=(0, 0)), K(a3+.45, expr='cuoito', turn=.55, mieng='cuoi'), K(a3+1.05, pose='chi_len', manh=1.3), K(a3+1.85, pose='om_bung', expr='cuoikhoc', manh=1.4),
             K(a3+2.45, pose='lau', expr='cuoikhoc', mieng='cuoi', manh=1.3)], 3)


def slipper(cr, hl, hr):
    cr.save(); cr.translate(*hr); cr.rotate(.55); cr.translate(0, 3); cr.scale(.86, .86)   # dép tông: mũi tròn to, eo thắt, gót nhỏ, quai chữ V đỏ
    def de(k):
        NV.path(cr, (0, 1*k), (-5*k, 1*k, -6*k, -7*k, -4.6*k, -13*k), (-3.6*k, -18*k, -10*k, -23*k, -9.5*k, -30*k), (-9*k, -39*k, 8*k, -40*k, 9.8*k, -31*k),
                (11*k, -24*k, 3.6*k, -18*k, 4.6*k, -12*k), (6*k, -6*k, 5*k, 1*k, 0, 1*k))
    de(1.08); NV.paint(cr, '#ffd23f', 2.4)
    cr.save(); cr.translate(0, -3.2); de(.78); NV.col(cr, '#ffeaa0'); cr.fill(); cr.restore()
    for a, b in ((-8.2, -22), (8.4, -22)):
        NV.line(cr, [(a, b), (a*.35, -29), (0, -33)], 5.0, curve=True); NV.line(cr, [(a, b), (a*.35, -29), (0, -33)], 3.0, '#e8342c', curve=True)
    NV.ell(cr, 0, -33, 2.0, 2.0); NV.col(cr, '#2a1712'); cr.fill()
    cr.restore(); NV.hand(cr, hr, -1.2, 'fist')


def phone_at(trai):
    def phone(cr, hl, hr):
        h = hl if trai else hr
        cr.save(); cr.translate(h[0]+(-3 if trai else 3), h[1]-3); cr.rotate(-.15 if trai else .12)
        NV.path(cr, (-6.5, -12), (6.5, -12), (6.5, 12), (-6.5, 12)); NV.paint(cr, '#2b2f3c', 2.0)
        NV.ell(cr, -2.5, -8, 2.2, 2.2); NV.paint(cr, '#5fd0ff', 1.0); NV.ell(cr, 3, -8, 1.3, 1.3); NV.col(cr, '#ff3b30'); cr.fill()
        cr.restore(); NV.hand(cr, h, 3.0 if not trai else .2, 'fist')
    return phone


def gio(T):
    """cơn gió ở câu cuối: 0..1"""
    u = T-(a4+1.45)
    return 0.0 if u < 0 else min(1.0, u/.3)*max(.25, 1-max(0.0, u-.9)/1.2)


def actors(n, T):
    g = gio(T)
    sway = .2*math.sin(T*3.4)+.07*math.sin(T*7.3)+g*(.85+.22*math.sin(T*17))
    k = CON.luc(T)
    kid = dict(k, who='be', pos=(.02, -.05, 3.72), h=2.45, neo=(31, -45), rot=math.pi-.55+sway, floor=(.7, 0, 0))
    me = dict(ME.luc(T), who='me', pos=((2.75 if n == 'me' else 2.5)+3.2*max(0.0, 1-T/.45), -.15, 0.0), h=2.85, flip=True, truoc=slipper)
    kq = KHANG.luc(T)
    me['look'] = (-.8, -.75); me['nod'] = me['nod']-.1            # mẹ ngước nhìn con
    nhay = abs(math.sin((T-a2)*math.pi*1.9)) if (a2+.55 < T < a3) else (.45*abs(math.sin(T*math.pi*1.3)) if T < a2 else 0.0)
    me['pos'] = (me['pos'][0], me['pos'][1], .32*nhay); me['floor'] = (me['pos'][0], -.15, 0.0); me['co'] = me['co']+.09*(nhay-.55)   # nhún và nhảy với
    cuoi = abs(math.sin(T*math.pi*2.6)) if (a3+.45 < T < a4 or .8 < T < a2) else 0.0
    kq['co'] = kq['co']+.08*(cuoi-.5); kq['nod'] = kq['nod']+.09*math.sin(T*16)*(cuoi > 0)     # cười rung người
    khang = dict(kq, who='khang', floor=(-2.55, -.45, 0.0), pos=(-2.55+.06*math.sin(T*8), -.45, .13*cuoi), h=2.55, truoc=phone_at(kq['pose'][1] in ('chi_len', 'om_bung')))
    return {'rong': [kid, me, khang], 'me': [kid, me], 'khang': [khang], 'con': [kid]}[n]


rnd = random.Random(3)
LEAVES = [(rnd.random(), rnd.random(), rnd.random(), rnd.choice(('#d99a2b', '#b8c232', '#e07a2a', '#ffd23f'))) for _ in range(34)]


def wind(im, T, g):
    import cairo
    def draw(cr):
        for a, b, c, col in LEAVES:
            x = ((a+T*(.25+c*.3)+g*.4) % 1.15-.07)*G.W; y = b*G.H*.95+math.sin(T*5+a*9)*40; r = 8+c*14
            cr.save(); cr.translate(x, y); cr.rotate(T*(5+c*6)+a*6); NV.ell(cr, 0, 0, r, r*.5); NV.paint(cr, col, 2.0); cr.restore()
        for i in range(11):
            a, b, c, _ = LEAVES[i]
            x = ((b+T*1.7) % 1.5-.25)*G.W; y = c*G.H
            cr.new_path(); cr.move_to(x, y); cr.curve_to(x+90, y-22, x+190, y+22, x+300, y-4); cr.set_source_rgba(1, 1, 1, .65*g); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    s = G.layer(draw); return G.over(im, s[..., :3], s[..., 3])


def frame(T):
    i = next((k for k, l in enumerate(L) if T < l['to']), 3); n = TEN[i]; l = L[i]
    u = min(1.0, max(0.0, (T-l['from'])/(l['to']-l['from'])))
    bg, fr = ANH[n]
    a = G.compose(bg, fr, CU[n], T, actors(n, T), 'pho')
    if n == 'con': a = wind(a, T, gio(T))
    im = G.to_image(a)
    z = 1.02+.08*u*u*(3-2*u); w, h = G.W/z, G.H/z
    cx, cy = G.W/2, G.H/2
    if n == 'rong': cy = G.H/2+(G.H-h)/2*(1-2*u)*.9
    if n == 'con': g = gio(T); cx += 9*g*math.sin(T*23); cy += 7*g*math.sin(T*31)
    cx, cy = min(G.W-w/2, max(w/2, cx)), min(G.H-h/2, max(h/2, cy))
    im = im.transform((G.W, G.H), Image.EXTENT, (cx-w/2, cy-h/2, cx+w/2, cy+h/2), Image.BICUBIC)
    v = T-(a4+.7)                                                   # chữ số cân: nảy vào đúng chữ "ba ký"
    if n == 'con' and v > 0:
        k = min(1.0, v/.3); c = 2.2; k = 1+(c+1)*(k-1)**3+c*(k-1)**2; sc = max(.05, k)
        lab = Image.new('RGBA', (900, 320)); d = ImageDraw.Draw(lab)
        d.text((450, 160), '3 KG', font=BIG, fill='#ffe21f', anchor='mm', stroke_width=16, stroke_fill='#2a1712')
        lab = lab.rotate(7+3*math.sin(T*6)*math.exp(-v), resample=Image.BICUBIC).resize((max(2, int(900*sc)), max(2, int(320*sc))), Image.BICUBIC)
        im.paste(lab, (int(1470-lab.width/2), int(850-lab.height/2)), lab)
    return im


if __name__ != '__main__':
    pass
elif len(sys.argv) > 2:
    fps = 30
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{G.W}x{G.H}', '-r', str(fps), '-i', '-',
                          '-t', str(T1), '-i', str(OUT/'ep01_FULL.mp4'), '-map', '0:v', '-map', '1:a',
                          '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', str(OUT/'thu_dien.mp4')], stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(int(T1*fps)): p.stdin.write(frame(f/fps).tobytes())
    p.stdin.close(); p.wait(); print('dai', round(T1, 1), 'giay ghep', round(time.time()-t0, 1))
else:
    # xem nhanh: mỗi câu sáu thời điểm
    tiles = []
    for l in L:
        for k in range(6): tiles.append(frame(l['from']+(l['to']-l['from'])*(k+.5)/6).resize((480, 270)))
    s = Image.new('RGB', (480*6, 270*4))
    for i, im in enumerate(tiles): s.paste(im, ((i % 6)*480, (i//6)*270))
    s.save(sys.argv[1]+'/dien.jpg', quality=92)
