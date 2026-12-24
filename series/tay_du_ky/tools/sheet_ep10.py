import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
import cairo
from characters import *
OUT = str(paths.work('tools_out'))
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2000, 1100); cr = cairo.Context(s)
cr.set_source_rgb(*H('#9A90D0')); cr.paint()
EX = [dict(eyes='open', mouth='smile'), dict(eyes='angry', mouth='vA'), dict(eyes='open', mouth='vO', sweat=1), dict(eyes='smug', mouth='smirk', pose='cross')]
rows = [(500, lambda x, e: ngochoang(cr, x, 510, 115, dict(e))), (1040, lambda x, e: thienvuong(cr, x, 1050, 115, dict(e)))]
for y0, fn in ((0, lambda x, e: ngochoang(cr, x, 510, 115, dict(e))), (0, None)):
    pass
for i, e in enumerate(EX):
    x = 160+i*250; ell(cr, x, 520, 90, 12); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); ngochoang(cr, x, 510, 115, dict(e))
    x2 = 1160+i*250; ell(cr, x2, 520, 90, 12); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); quanam(cr, x2, 510, 115, dict(e))
    ell(cr, x, 1060, 90, 12); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); thienvuong(cr, x, 1050, 115, dict(e))
    ell(cr, x2, 1060, 90, 12); cr.set_source_rgba(0, 0, 0, .25); cr.fill(); thienvuong(cr, x2, 1050, 105, dict(e), rank='binh')
s.write_to_png(OUT+'/ep10_sheet.png'); print(OUT)
