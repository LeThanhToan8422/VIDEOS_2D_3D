import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
OUT = str(paths.work('tools_out'))
import cairo
from characters import *
names=['stand','walk_a','run_a','sit','type','kneel','point','cross','headhold','cheer','shrug','fall','tantrum','pray']
W,Hh=2800,1330
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,Hh); cr=cairo.Context(s)
cr.set_source_rgb(*H('#F0E2C8')); cr.paint(); cr.select_font_face('Verdana',0,1)
rows=[('Lê Minh',minh,dict(mug=False),dict(eyes='open',mouth='smile')),('Đường Tăng',tang,dict(staff=False,pack=True),dict(eyes='open',mouth='open',brow=(.2,-.4))),
('Tiểu hòa thượng',little_monk,dict(bao=False),dict(eyes='open',mouth='smile')),('Ngộ Không',wukong,dict(staff=False),dict(eyes='angry',mouth='grin',brow=(0,1.0)))]
for r,(n,fn,kw,e0) in enumerate(rows):
    y=r*330+300
    cr.set_font_size(24); cr.set_source_rgb(*INK); cr.move_to(10,y-250); cr.show_text(n)
    for i,p in enumerate(names):
        x=110+i*195+(60 if p in ('fall',) else 0)
        ell(cr,x,y+4,70,10); cr.set_source_rgba(0,0,0,.2); cr.fill()
        e=dict(e0); e['pose']=p
        R=58 if fn is not little_monk else 50
        fy=y if p not in('fall',) else y
        fn(cr,x,fy,R,e,**kw)
        if r==0: cr.set_font_size(16); cr.set_source_rgb(*INK); cr.move_to(x-30,25); cr.show_text(p)
s.write_to_png(OUT+'/poses.png')
