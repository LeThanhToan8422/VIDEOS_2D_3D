"""Thử cảnh cột đèn mở đầu tập 1: python thu_cot_den.py <thư mục nền> [phim]"""
import sys, math, json, random, pathlib, subprocess, time
HERE = pathlib.Path(__file__).resolve().parent; S3 = HERE.parents[1]
sys.path[:0] = [str(S3), str(S3/'ep01')]
from PIL import Image, ImageDraw, ImageFont
import nhan_vat as NV, ghep as G, build as B

BG = pathlib.Path(sys.argv[1]); OUT = S3/'output'
CU = json.loads((HERE/'goc.json').read_text())
L = [next(l for l in B.LINES if l['shot'] == s) for s in ('den', 'den2', 'den3', 'den4')]
T0, T1 = L[0]['from'], L[3]['to']
TEN = ('rong', 'me', 'khang', 'con')
ANH = {n: G.load(BG, n) for n in TEN}


def slipper(cr, hl, hr):
    cr.save(); cr.translate(hr[0]+2, hr[1]-6); cr.rotate(.45)
    NV.ell(cr, 0, 0, 7.5, 14); NV.paint(cr, '#ff6fa0', 1.9)
    NV.ell(cr, 0, 1.5, 4.6, 10); NV.paint(cr, '#ffa8c6', 1.0)
    NV.line(cr, [(-6, -4), (0, 3), (6, -4)], 3.2); NV.line(cr, [(-6, -4), (0, 3), (6, -4)], 1.8, '#3fb8ff')
    cr.restore(); NV.hand(cr, hr, -1.2, 'fist')


def phone(cr, hl, hr):
    cr.save(); cr.translate(hr[0]+3, hr[1]-3); cr.rotate(.12)
    NV.path(cr, (-6.5, -12), (6.5, -12), (6.5, 12), (-6.5, 12)); NV.paint(cr, '#2b2f3c', 2.0)
    NV.ell(cr, -2.5, -8, 2.2, 2.2); NV.paint(cr, '#5fd0ff', 1.0); NV.ell(cr, 3, -8, 1.3, 1.3); NV.col(cr, '#ff3b30'); cr.fill()
    cr.restore(); NV.hand(cr, hr, 3.0, 'fist')


def actors(n, t):
    sway = .13*math.sin(t*2.7)+.05*math.sin(t*6.1)
    gio = n == 'con'
    kid = dict(who='be', pos=(.02, -.05, 4.05), h=2.45, pose='bam', neo=(31, -45), rot=math.pi-.28+sway*(1.6 if gio else 1), floor=(.7, 0, 0),
               expr='khoc' if n in ('rong', 'khang') else 'so' if gio else 'soc', turn=-.15)
    me = dict(who='me', pos=(1.9, -.15, 0.0), h=2.85, flip=True, pose='dep', expr='gian', turn=-.5, truoc=slipper, phase=.3)
    khang = dict(who='khang', pos=(-2.55, -.45, 0.0), h=2.55, pose='quay', expr='cuoito', turn=.55, truoc=phone, phase=.6)
    return {'rong': [kid, me, khang], 'me': [kid, me], 'khang': [khang], 'con': [kid]}[n]


rnd = random.Random(3)
LEAVES = [(rnd.random(), rnd.random(), rnd.random(), rnd.choice(('#d99a2b', '#b8c232', '#e07a2a', '#ffd23f'))) for _ in range(34)]


def wind(im, t):
    """gió: lá bay ngang và vệt gió"""
    import cairo
    def draw(cr):
        for a, b, c, col in LEAVES:
            x = ((a+t*(.5+c*.5)) % 1.15-.07)*G.W; y = b*G.H*.95+math.sin(t*5+a*9)*40; r = 8+c*14
            cr.save(); cr.translate(x, y); cr.rotate(t*(5+c*6)+a*6); NV.ell(cr, 0, 0, r, r*.5); NV.paint(cr, col, 2.0); cr.restore()
        for i in range(9):
            a, b, c, _ = LEAVES[i]
            x = ((b+t*1.5) % 1.5-.25)*G.W; y = c*G.H
            cr.new_path(); cr.move_to(x, y); cr.curve_to(x+90, y-22, x+190, y+22, x+300, y-4); cr.set_source_rgba(1, 1, 1, .5); cr.set_line_width(4); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    s = G.layer(draw); return G.over(im, s[..., :3], s[..., 3])


BIG = ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf', 170)


def frame(t):
    T = T0+t
    i = next((k for k, l in enumerate(L) if T < l['to']), 3); n = TEN[i]; l = L[i]
    u = min(1.0, max(0.0, (T-l['from'])/(l['to']-l['from'])))
    bg, fr = ANH[n]
    a = G.compose(bg, fr, CU[n], t, actors(n, t), 'pho')
    if n == 'con': a = wind(a, t)
    im = G.to_image(a)
    z = 1.02+.08*u*u*(3-2*u); w, h = G.W/z, G.H/z
    cx, cy = G.W/2, G.H/2
    if n == 'rong': cy = G.H/2+(G.H-h)/2*(1-2*u)*.9                      # máy lia từ dưới lên chỗ thằng bé
    if n == 'con': cx += 7*math.sin(t*23); cy += 5*math.sin(t*31)
    cx, cy = min(G.W-w/2, max(w/2, cx)), min(G.H-h/2, max(h/2, cy))
    im = im.transform((G.W, G.H), Image.EXTENT, (cx-w/2, cy-h/2, cx+w/2, cy+h/2), Image.BICUBIC)
    if n == 'con' and u > .12:
        k = min(1.0, (u-.12)/.12); s = 1+.6*(1-k)**2
        lab = Image.new('RGBA', (900, 320)); d = ImageDraw.Draw(lab)
        d.text((450, 160), '3 KG', font=BIG, fill='#ffe21f', anchor='mm', stroke_width=16, stroke_fill='#2a1712')
        lab = lab.rotate(7, resample=Image.BICUBIC).resize((int(900*s), int(320*s)), Image.BICUBIC)
        im.paste(lab, (int(1420-lab.width/2), int(800-lab.height/2)), lab)
    return im


for name, k in zip(TEN, range(4)): frame(L[k]['from']-T0+(L[k]['to']-L[k]['from'])*.6).save(OUT/f'thu_pho_{name}.jpg', quality=93)
if len(sys.argv) > 2:
    fps = 30; dai = T1-T0
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{G.W}x{G.H}', '-r', str(fps), '-i', '-',
                          '-ss', str(T0), '-t', str(dai), '-i', str(OUT/'ep01_FULL.mp4'), '-map', '0:v', '-map', '1:a',
                          '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', str(OUT/'thu_pho.mp4')], stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(int(dai*fps)): p.stdin.write(frame(f/fps).tobytes())
    p.stdin.close(); p.wait(); print('dai', round(dai, 1), 'giay ghep', round(time.time()-t0, 1))
