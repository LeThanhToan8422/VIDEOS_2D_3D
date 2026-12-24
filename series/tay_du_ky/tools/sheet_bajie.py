import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import cairo
from characters import *
OUT = str(paths.work('tools_out'))
W, Hh = 2400, 1100
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, Hh); cr = cairo.Context(s)
cr.set_source_rgb(*H('#F0E2C8')); cr.paint(); cr.select_font_face('Verdana', 0, 1)
EX = [('open smile', dict(eyes='open', mouth='smile')), ('grin', dict(eyes='happy', mouth='grin', blush=True)), ('rage', dict(eyes='angry', mouth='grin', brow=(0, 1.0))), ('shock', dict(eyes='open', mouth='o', brow=(.4, 0), sweat=1)), ('sad', dict(eyes='open', mouth='frown', brow=(.2, -.5))), ('smug', dict(eyes='open', mouth='smirk', brow=(.1, .3)))]
for i, (n, e) in enumerate(EX):
    x = 200+i*370; ell(cr, x, 540, 130, 18); cr.set_source_rgba(0, 0, 0, .2); cr.fill(); bajie(cr, x, 530, 120, dict(e), rake=(i == 0))
    cr.set_font_size(22); cr.set_source_rgb(*INK); cr.move_to(x-60, 30); cr.show_text(n)
for i, p in enumerate(['stand', 'walk_a', 'run_a', 'sit', 'kneel', 'point', 'cross', 'cheer', 'shrug', 'hips', 'fall', 'tantrum']):
    x = 130+i*190; y = 900; ell(cr, x, y+4, 70, 10); cr.set_source_rgba(0, 0, 0, .2); cr.fill()
    bajie(cr, x, y, 58, dict(eyes='open', mouth='smile', pose=p), rake=False)
    cr.set_font_size(16); cr.set_source_rgb(*INK); cr.move_to(x-30, 660); cr.show_text(p)
s.write_to_png(OUT+'/bajie_sheet.png'); print(OUT)
