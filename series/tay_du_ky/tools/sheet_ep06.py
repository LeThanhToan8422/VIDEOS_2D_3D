import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import cairo
from characters import *
OUT = str(paths.work('tools_out'))
W, Hh = 2400, 1500
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, Hh); cr = cairo.Context(s)
cr.set_source_rgb(*H('#F0E2C8')); cr.paint()
EX = [dict(eyes='open', mouth='smile'), dict(eyes='open', mouth='smirk', brow=(.1, .5)), dict(eyes='angry', mouth='vA', brow=(0, 1.0)), dict(eyes='open', mouth='vO', brow=(.4, 0), sweat=1), dict(eyes='happy', mouth='grin', blush=True), dict(eyes='open', mouth='frown', brow=(.2, -.5))]
for i, e in enumerate(EX):
    x = 220+i*380; ell(cr, x, 530, 110, 14); cr.set_source_rgba(0, 0, 0, .2); cr.fill(); hacnha(cr, x, 520, 105, dict(e))
for i, e in enumerate(EX):
    x = 220+i*380; ell(cr, x, 1010, 110, 14); cr.set_source_rgba(0, 0, 0, .2); cr.fill(); bachcot(cr, x, 1000, 105, dict(e), cup=(i == 0))
for i, p in enumerate(['walk_a', 'run_a', 'pray', 'fall']):
    x = 1400+i*250; y = 1400; ell(cr, x, y+4, 80, 10); cr.set_source_rgba(0, 0, 0, .2); cr.fill(); hacnha(cr, x, y, 70, dict(eyes='open', mouth='vA', pose=p))
for i, p in enumerate(['walk_a', 'shrug', 'cross']):
    x = 200+i*230; y = 1400; ell(cr, x, y+4, 80, 10); cr.set_source_rgba(0, 0, 0, .2); cr.fill(); bachcot(cr, x, y, 70, dict(eyes='open', mouth='smile', pose=p))
s.write_to_png(OUT+'/ep06_sheet.png')
s2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1400, 500); c2 = cairo.Context(s2); c2.set_source_rgb(*H('#9FD0EE')); c2.paint()
drone(c2, 250, 250, 1.4, .3); drone(c2, 700, 250, 1.4, .3, dmg=1, tilt=.35); drone(c2, 1150, 250, .8, .6)
s2.write_to_png(OUT+'/ep06_drone.png'); print(OUT)
