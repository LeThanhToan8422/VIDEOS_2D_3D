import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths, cairo
from characters import *
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2000, 520); cr = cairo.Context(s); cr.set_source_rgb(*H('#F0E2C8')); cr.paint()
items = [(villager, dict(shirt='#7BA05B'), dict(eyes='open', mouth='smile')), (villager, dict(shirt='#B8604A', hat=False), dict(eyes='open', mouth='frown', brow=(.3, -.4), sweat=1)),
         (villager, dict(shirt='#6A5A9A', granny=True, hat=False), dict(eyes='open', mouth='smile')), (imp, dict(), dict(eyes='angry', mouth='grin', brow=(0, 1))),
         (imp, dict(boss=True), dict(eyes='angry', mouth='grin', brow=(0, 1))), (imp, dict(), dict(eyes='x', mouth='o'))]
for i, (fn, kw, e) in enumerate(items):
    x = 170+i*320; ell(cr, x, 440, 100, 14); cr.set_source_rgba(0, 0, 0, .2); cr.fill(); fn(cr, x, 430, 100, dict(e), **kw)
s.write_to_png(str(paths.work('tools_out'))+'/extras.png')
