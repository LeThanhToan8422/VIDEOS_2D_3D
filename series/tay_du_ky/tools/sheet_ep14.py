import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import cairo
from characters import *
OUT = str(paths.work('tools_out'))
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1900, 600); cr = cairo.Context(s)
cr.set_source_rgb(*H('#8A9AB0')); cr.paint()
EX = [dict(eyes='open', mouth='flat'), dict(eyes='angry', mouth='vA'), dict(eyes='smug', mouth='smirk', pose='cross'), dict(eyes='shock', mouth='vO', sweat=1)]
for i, e in enumerate(EX[:3]):
    x = 150+i*300; ell(cr, x, 560, 110, 14); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); nhilang(cr, x, 550, 120, dict(e), eye3=1.0 if i != 0 else 0.0)
for i, e in enumerate(EX):
    x = 1150+i*380; ell(cr, x, 560, 110, 14); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); haotk(cr, x, 550, 110, dict(e, pose='stand'))
s.write_to_png(OUT+'/ep14_chars.png'); print(OUT)
