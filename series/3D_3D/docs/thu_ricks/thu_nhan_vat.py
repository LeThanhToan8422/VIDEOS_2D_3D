"""Thử dàn nhân vật 2D trên bếp: python thu_nhan_vat.py <thư mục nền> — ra bảng nhân vật, bảng biểu cảm, ba khung cảnh và đoạn phim."""
import sys, math, json, pathlib, subprocess, time
HERE = pathlib.Path(__file__).resolve().parent; S3 = HERE.parents[1]
sys.path.insert(0, str(S3))
import cairo
from PIL import Image
import nhan_vat as NV, ghep as G

BG = pathlib.Path(sys.argv[1]); OUT = S3/'output'
CU = json.loads((HERE/'goc.json').read_text())


def sheet(name, cols, rows, items, cw=360, ch=430):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, cw*cols, ch*rows); cr = cairo.Context(s)
    cr.set_source_rgb(.55, .80, .93); cr.paint()
    for i, (label, who, kw) in enumerate(items):
        x, y = (i % cols)*cw, (i//cols)*ch
        cr.save(); cr.translate(x+cw/2, y+ch-52); cr.scale(3.1, 3.1); NV.draw(cr, who, 1.0, **kw); cr.restore()
        cr.set_source_rgb(.1, .07, .1); cr.select_font_face('Arial', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(26)
        e = cr.text_extents(label); cr.move_to(x+cw/2-e.width/2, y+ch-14); cr.show_text(label)
    s.write_to_png(str(OUT/name))


sheet('thu_nv_dan.png', 5, 1, [(n, w, dict(expr=e, pose=p)) for n, w, e, p in (
    ('Bạn', 'be', 'vui', 'dung'), ('Mẹ', 'me', 'thuong', 'chongnanh'), ('Khang', 'khang', 'ranh', 'khoanh'), ('Na', 'na', 'cuoito', 'vay'), ('Cô giáo', 'co', 'vui', 'chi'))])
sheet('thu_nv_bieucam.png', 5, 2, [(e, 'be', dict(expr=e, pose=p)) for e, p in (
    ('vui', 'dung'), ('cuoito', 'mung'), ('thuong', 'om'), ('ranh', 'giau'), ('soc', 'hoang'), ('so', 'om'), ('buon', 'dung'), ('gian', 'chongnanh'), ('nghi', 'cam'), ('khoc', 'dung'))])


def chopsticks(cr, hl, hr):
    mx, my = hr[0]+17, hr[1]+4
    for d in (-1.6, 1.6):
        NV.line(cr, [(hr[0]-3, hr[1]+d*.4), (mx, my+d*.5)], 2.4); NV.line(cr, [(hr[0]-3, hr[1]+d*.4), (mx, my+d*.5)], 1.3, '#d9a866')
    NV.ell(cr, mx+1.5, my, 3.8, 3.0); NV.paint(cr, '#9a4a20', 1.3)
    NV.hand(cr, hr, 0.0, 'fist')


TALK = ('noi1', 'noi3', 'noi2', 'noi1', 'noi3', None)
DAI = 6.0; CAT = (0.0, 2.2, 4.2, DAI); TEN = ('rong', 'vua', 'mat')


def scene(t):
    i = 0 if t < CAT[1] else 1 if t < CAT[2] else 2; n = TEN[i]
    talk = TALK[int(t*9) % len(TALK)]
    me = dict(who='me', pos=(2.15, .25, 0.0), h=2.75, flip=True, pose='gap', expr='thuong', turn=-.55, mouth=talk if 2.2 < t < 4.0 else None, tren=chopsticks, phase=.3)
    be = dict(who='be', pos=(-2.05, .45, .3), h=2.45, pose='dung', expr='thuong', turn=.55)
    if n == 'rong': be.update(expr='nghi', pose='cam')
    if n == 'vua': be.update(expr='vui', pose='om'); me.update(expr='cuoito' if t > 3.4 else 'thuong')
    if n == 'mat':
        be.update(expr='soc' if t < 5.2 else 'buon', pose='hoang' if t < 5.2 else 'om', turn=.2)
    return i, n, [be, me]


ANH = {n: G.load(BG, n) for n in TEN}


def frame(t):
    i, n, actors = scene(t); bg, fr = ANH[n]
    im = G.to_image(G.compose(bg, fr, CU[n], t, actors))
    k = (t-CAT[i])/(CAT[i+1]-CAT[i]); z = 1+.07*k*k*(3-2*k); w, h = G.W/z, G.H/z
    return im.transform((G.W, G.H), Image.EXTENT, ((G.W-w)/2, (G.H-h)/2, (G.W+w)/2, (G.H+h)/2), Image.BICUBIC)


for name, t in (('rong', .9), ('vua', 3.7), ('mat', 4.6)): frame(t).save(OUT/f'thu_nv_{name}.jpg', quality=93)
if len(sys.argv) > 2:
    fps = 30
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{G.W}x{G.H}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', str(OUT/'thu_nv.mp4')], stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(int(DAI*fps)): p.stdin.write(frame(f/fps).tobytes())
    p.stdin.close(); p.wait(); print('giay ghep', round(time.time()-t0, 1))
