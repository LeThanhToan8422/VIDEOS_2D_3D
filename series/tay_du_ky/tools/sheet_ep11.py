import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import cairo
from characters import *
OUT = str(paths.work('tools_out'))
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2000, 560); cr = cairo.Context(s)
cr.set_source_rgb(*H('#7A5A4A')); cr.paint()
EX = [dict(eyes='open', mouth='smirk'), dict(eyes='angry', mouth='vA', pose='hips'), dict(eyes='shock', mouth='vO', sweat=1), dict(eyes='angry', mouth='grin', pose='cheer'), dict(eyes='happy', mouth='grin')]
for i, e in enumerate(EX):
    x = 200+i*370; ell(cr, x, 520, 90, 12); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); honghai(cr, x, 510, 100, dict(e), fire=1.0 if i in (1, 3) else 0, tm=i*.3)
s.write_to_png(OUT+'/ep11_honghai.png'); print(OUT)
