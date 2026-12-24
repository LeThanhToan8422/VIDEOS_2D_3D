import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import cairo
from characters import *
OUT = str(paths.work('tools_out'))
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2000, 700); cr = cairo.Context(s)
cr.set_source_rgb(*H('#3A5A4A')); cr.paint()
EX = [dict(eyes='open', mouth='smile'), dict(eyes='angry', mouth='vA', brow=(0, 1.0)), dict(eyes='open', mouth='vO', sweat=1), dict(eyes='happy', mouth='grin')]
for i, e in enumerate(EX):
    x = 200+i*260; ell(cr, x, 520, 90, 12); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); skeleton(cr, x, 510, 100, dict(e))
for i, e in enumerate(EX[:2]):
    x = 1300+i*260; ell(cr, x, 520, 90, 12); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); ghost_tang(cr, x, 510, 110, dict(e, pose='stand'))
x = 1850; ell(cr, x, 520, 90, 12); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); skeleton(cr, x, 510, 100, dict(eyes='open', mouth='smile', pose='run_a'))
s.write_to_png(OUT+'/ep07_sheet.png'); print(OUT)
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2200, 800); cr = cairo.Context(s); cr.set_source_rgb(*H('#D8C8A0')); cr.paint()
EX = [dict(eyes='open', mouth='smile'), dict(eyes='angry', mouth='vA'), dict(eyes='shock', mouth='vO'), dict(eyes='happy', mouth='grin'), dict(eyes='dots', mouth='flat'), dict(eyes='x', mouth='flat')]
for i, e in enumerate(EX):
    x = 190+i*330; ell(cr, x, 520, 100, 12); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); robot(cr, x, 510, 110, dict(e), core='red' if i == 1 else 'blue')
for i, p in enumerate(['walk_a', 'run_a', 'cheer', 'cross', 'fall']):
    x = 190+i*330; y = 760; ell(cr, x, y+4, 80, 10); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); robot(cr, x, y, 70, dict(eyes='open', mouth='smile', pose=p), core='off' if p == 'fall' else 'blue')
s.write_to_png(OUT+'/ep08_robot.png')
