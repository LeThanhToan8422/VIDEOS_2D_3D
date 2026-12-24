import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import cairo
from characters import *
OUT = str(paths.work('tools_out'))
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2000, 560); cr = cairo.Context(s)
cr.set_source_rgb(*H('#C8B090')); cr.paint()
EX = [dict(eyes='open', mouth='smile'), dict(eyes='smug', mouth='smirk', pose='cross'), dict(eyes='angry', mouth='vA'), dict(eyes='happy', mouth='grin', pose='cheer')]
for i, e in enumerate(EX):
    x = 220+i*330; ell(cr, x, 520, 100, 12); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); cuuvi(cr, x, 510, 115, dict(e), tails=1.0 if i == 1 else 0)
s.write_to_png(OUT+'/ep09_cuuvi.png'); print(OUT)
