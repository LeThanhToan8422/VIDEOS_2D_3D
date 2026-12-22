import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
OUT = str(paths.work('tools_out'))
import cairo
from characters import *
vis=[('nghỉ','smile'),('A','vA'),('E','vE'),('O','vO'),('U','vU'),('M','vM')]
W,Hh=2300,1180
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,Hh); cr=cairo.Context(s)
cr.set_source_rgb(*H('#F0E2C8')); cr.paint(); cr.select_font_face('Verdana',0,1)
rows=[('Lê Minh',minh,dict(mug=False),dict(brow=(0,0))),('Đường Tăng',tang,dict(staff=False),dict(brow=(.05,0))),('Tiểu hòa thượng',little_monk,dict(bao=False),dict()),('Ngộ Không',wukong,dict(staff=False),dict(brow=(0,.8)))]
for r,(n,fn,kw,e0) in enumerate(rows):
    y=r*250+230; cr.set_font_size(20); cr.set_source_rgb(*INK); cr.move_to(8,y-190); cr.show_text(n)
    for i,(lab,m) in enumerate(vis+[('chớp','smile')]):
        x=120+i*150; e=dict(e0); e['mouth']=m; e['eyes']='closed' if lab=='chớp' else 'open'; e['mop']=.5
        R=46 if fn is not little_monk else 40
        fn(cr,x,y,R,e,**kw)
        if r==0: cr.set_font_size(15); cr.move_to(x-20,22); cr.show_text(lab)
# system orb row
for i,m in enumerate(['flat','talk','talk','smile']):
    system_orb(cr,120+i*200,1030,50,dict(eyes='open',mouth=m,mop=[.1,.9,.4,.5][i]))
# lying pose big
for j,(fn,kw,xx) in enumerate(((minh,dict(mug=False),1330),(tang,dict(staff=False),1750))):
    fn(cr,xx-240,1000,95,dict(eyes='x',mouth='o',pose='fall'),**kw)
s.write_to_png(OUT+'/vis.png')
