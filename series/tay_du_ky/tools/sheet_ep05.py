import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import cairo
from characters import *
OUT = str(paths.work('tools_out'))
W, Hh = 2400, 1500
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, Hh); cr = cairo.Context(s)
cr.set_source_rgb(*H('#F0E2C8')); cr.paint(); cr.select_font_face('Verdana', 0, 1)
EX = [dict(eyes='open', mouth='smile'), dict(eyes='open', mouth='smirk', brow=(.1, .5)), dict(eyes='angry', mouth='vA', brow=(0, 1.0)), dict(eyes='open', mouth='vO', brow=(.4, 0), sweat=1), dict(eyes='happy', mouth='grin', blush=True), dict(eyes='open', mouth='frown', brow=(.2, -.5))]
for i, e in enumerate(EX):
    x = 330+i*390; ell(cr, x-100, 530, 300, 20); cr.set_source_rgba(0, 0, 0, .2); cr.fill(); horse(cr, x, 520, 105, dict(e))
for i, p in enumerate(['walk_a', 'walk_b', 'run_a', 'kneel', 'fall']):
    x = 330+i*460; y = 980; ell(cr, x-70, y+6, 190, 14); cr.set_source_rgba(0, 0, 0, .2); cr.fill(); horse(cr, x, y, 80, dict(eyes='open', mouth='smile', pose=p), saddle=(i == 2))
    cr.set_font_size(18); cr.set_source_rgb(*INK); cr.move_to(x-60, 700); cr.show_text(p)
for i in range(3):
    x = 160+i*200; y = 1400; ell(cr, x, y+4, 70, 10); cr.set_source_rgba(0, 0, 0, .2); cr.fill()
    naga(cr, x, y, 62, dict(eyes=['open', 'angry', 'open'][i], mouth=['flat', 'vA', 'vO'][i], pose=['stand', 'walk_a', 'run_a'][i]), guard=True, spear=False)
for i in range(4):
    x = 900+i*260; y = 1400; ell(cr, x, y+4, 70, 10); cr.set_source_rgba(0, 0, 0, .2); cr.fill()
    tbkt(cr, x, y, 62+(i == 0)*6, dict(eyes=['open', 'open', 'angry', 'open'][i], mouth=['smile', 'vO', 'vA', 'flat'][i], pose=['stand', 'stand', 'stand', 'cross'][i]), elder=(i < 3))
tbkt(cr, 2000, 1400, 62, dict(eyes='open', mouth='flat'), elder=False, robe='#9FB4E8')
tbkt(cr, 2200, 1400, 62, dict(eyes='open', mouth='smile'), elder=False, robe='#9FB4E8')
s.write_to_png(OUT+'/ep05_sheet.png'); print(OUT)
s2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1400, 700); c2 = cairo.Context(s2); c2.set_source_rgb(*H('#6FB4D8')); c2.paint()
dragon_white(c2, 700, 520, 1.3, 0.3, 1.0)
s2.write_to_png(OUT+'/ep05_dragon.png')
