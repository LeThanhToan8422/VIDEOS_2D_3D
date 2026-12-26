"""Character sheets for review: cast line-up, expressions + visemes, poses, in-room integration test.
Usage: python series/what_if/tools/sheet.py"""
import os, sys, pathlib
os.environ['TDK_SERIES'] = 'what_if'
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]/'engine'))
import paths
import cairo
from chibi import *
from characters import CAST

OUT = paths.OUTPUT/'sheets'; OUT.mkdir(parents=True, exist_ok=True)

def canvas(w, h, bg='#E9E4EE'):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); cr = cairo.Context(s)
    cr.set_source_rgb(*H(bg)); cr.paint(); return s, cr

def text(cr, x, y, t, size=30, col=INK):
    cr.select_font_face('Segoe UI', 0, 1); cr.set_font_size(size); cr.set_source_rgb(*col)
    cr.move_to(x-cr.text_extents(t).width/2, y); cr.show_text(t)

def shadow(cr, x, y, R):
    ell(cr, x, y, R*.95, R*.13); cr.set_source_rgba(.1, .05, .1, .22); cr.fill()

def draw(cr, fn, x, y, R, e, body='down'):
    shadow(cr, x, y+R*.02, R); fn(cr, x, y, R, dict(e), body)

E = EXPR

# 1. line-up
s, cr = canvas(2000, 1300)
for i, (name, fn) in enumerate(CAST):
    x, y = 200+(i % 5)*400, 590+(i//5)*640
    draw(cr, fn, x, y, 100, E['smug'] if name == 'MAIN' else E['neutral'])
    text(cr, x, y+48, name, 28)
s.write_to_png(str(OUT/'cast.png'))

# 2. expressions + visemes (heads and shoulders)
cols = [(k, E[k]) for k in ('neutral', 'happy', 'shock', 'rage', 'smug', 'deadpan', 'worried', 'cry')]
cols += [(v, dict(eyes='open', mouth=v)) for v in ('vM', 'vA', 'vO', 'vE', 'vU')]
cw, ch, R = 230, 320, 72
s, cr = canvas(120+cw*len(cols), 40+ch*len(CAST))
for j, (name, fn) in enumerate(CAST):
    for i, (k, e) in enumerate(cols):
        x, y = 120+cw*i+cw/2, 40+ch*j
        cr.save(); cr.rectangle(x-cw/2+3, y+3, cw-6, ch-6); cr.set_source_rgb(*H('#F6F3F8')); cr.fill_preserve(); cr.clip()
        fn(cr, x, y+R*5.6, R, dict(e), 'down'); cr.restore()
    text(cr, 62, 40+ch*j+ch/2, name, 19)
for i, (k, _) in enumerate(cols):
    text(cr, 120+cw*i+cw/2, 30, k, 24)
s.write_to_png(str(OUT/'expressions.png'))

# 3. poses
poses = ['walk_a', 'run_a', 'sit', 'point', 'cross', 'headhold', 'cheer_w', 'shrug']
cw, ch, R = 330, 500, 78
s, cr = canvas(cw*len(poses), 40+ch*len(CAST))
for j, (name, fn) in enumerate(CAST):
    for i, p in enumerate(poses):
        draw(cr, fn, cw*i+cw/2, 40+ch*j+ch-40, R, dict(E['neutral'], pose=p))
    text(cr, 70, 40+ch*j+30, name, 24)
for i, p in enumerate(poses):
    text(cr, cw*i+cw/2, 30, p, 26)
s.write_to_png(str(OUT/'poses.png'))

# 4. integration test at video size (living room), characters at dialogue scale
def room(cr):
    g = cairo.LinearGradient(0, 0, 0, 760); g.add_color_stop_rgb(0, *H('#C9B7C9')); g.add_color_stop_rgb(1, *H('#E8D6CC'))
    cr.rectangle(0, 0, 1920, 780); cr.set_source(g); cr.fill()
    cr.rectangle(0, 780, 1920, 300); cr.set_source_rgb(*H('#A87A58')); cr.fill()
    for i in range(1, 6):
        limb(cr, (0, 780+i*i*9), (1920, 780+i*i*9), 3, H('#8C6246'))
    rrect(cr, 140, 130, 420, 380, 14); fs(cr, H('#FFF3D6'), 14)
    limb(cr, (350, 130), (350, 510), 12, H('#8C6246')); limb(cr, (140, 320), (560, 320), 12, H('#8C6246'))
    rrect(cr, 1320, 560, 520, 240, 60); fs(cr, H('#8E7BA6'), 7)
    rrect(cr, 1290, 690, 580, 140, 45); fs(cr, H('#A08DB8'), 7)
    for x, c in ((800, '#F7F2E8'), (1010, '#E6C7B0')):
        rrect(cr, x, 200, 150, 190, 8); fs(cr, H(c), 8)

for name, group in (('room1', (0, 1, 2, 3, 4)), ('room2', (5, 6, 7, 8, 9))):
    s, cr = canvas(1920, 1080); room(cr)
    for n, i in enumerate(group):
        draw(cr, CAST[i][1], 240+n*360, 960, 125, E['smug'] if i == 0 else E['neutral' if n % 2 else 'happy'])
    s.write_to_png(str(OUT/(name+'.png')))
print(OUT)
