import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import cairo
from characters import *
OUT = str(paths.work('tools_out'))
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1600, 600); cr = cairo.Context(s)
cr.set_source_rgb(*H('#8A7A6A')); cr.paint()
EX = [dict(eyes='open', mouth='flat'), dict(eyes='angry', mouth='vA'), dict(eyes='smug', mouth='smirk', pose='cross'), dict(eyes='shock', mouth='vO', sweat=1)]
for i, e in enumerate(EX):
    x = 220+i*370; ell(cr, x, 560, 110, 14); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); nguu(cr, x, 550, 120, dict(e))
s.write_to_png(OUT+'/ep12_nguu.png'); print(OUT)
