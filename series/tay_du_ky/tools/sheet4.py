import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths
OUT = str(paths.work('tools_out'))
import cairo
from characters import *
W,Hh=2700,1750
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,Hh); cr=cairo.Context(s)
cr.set_source_rgb(*H('#F0E2C8')); cr.paint(); cr.select_font_face('Verdana',0,1)
def label(x,y,t,sz=26,c=INK):
    cr.set_font_size(sz); cr.set_source_rgb(*c); cr.move_to(x,y); cr.show_text(t)
def shadow(x,y,r):
    ell(cr,x,y,r,r*.16); cr.set_source_rgba(0,0,0,.2); cr.fill()
fy=830; R=118
xs=[330,860,1320,1850,2400]
shadow(xs[0],fy,170); minh(cr,xs[0],fy,R,dict(eyes='open',mouth='wavy',brow=(0,-.35),sweat=1,ht=.06),'down')
shadow(xs[1],fy,170); tang(cr,xs[1],fy,R,dict(eyes='open',mouth='smile',ht=-.05))
shadow(xs[2],fy,120); little_monk(cr,xs[2],fy,R*.8,dict(eyes='open',mouth='smile',ht=.05))
shadow(xs[3],fy,190); wukong(cr,xs[3],fy,R,dict(eyes='angry',mouth='grin',brow=(0,1.1),fang=True,tilt=-.04,ht=.08),'down')
system_orb(cr,xs[4],fy-380,R*.95,dict(eyes='open',mouth='flat'))
hud_panel2(cr,xs[4]-150,fy-170,300,110,'CẢNH BÁO',['XÁC SUẤT BỊ BẮT: 97.8%'],15,warn=True)
for x,n in zip(xs,['LÊ MINH','ĐƯỜNG TĂNG','TIỂU HÒA THƯỢNG','TÔN NGỘ KHÔNG','WESTWARD SYSTEM']): label(x-len(n)*9,fy+70,n,28)
label(40,1010,'Lê Minh – biểu cảm',30)
ex=[('sốc',dict(eyes='shock',mouth='scream',brow=(.35,-.5),sweat=2,tilt=-.05,ht=.12),'up'),
('hoảng',dict(eyes='shock',mouth='open',brow=(.3,-.7),sweat=2,ht=-.1,tilt=.06),'wide'),
('cáu',dict(eyes='angry',mouth='grin',brow=(0,1.1),fang=True,ht=.05),'hips'),
('láu cá',dict(eyes='smug',mouth='grin',brow=(.05,.9),ht=-.1),'cross'),
('bất lực',dict(eyes='dots',mouth='flat',brow=(0,0),sweat=1),'down'),
('tự tin',dict(eyes='open',mouth='smirk',brow=(.05,.4),ht=.06,tilt=.03),'hips'),
('cười đểu',dict(eyes='happy',mouth='grin',brow=(.1,0),blush=True,ht=.08),'up')]
for i,(n,e,b) in enumerate(ex):
    x=190+i*375; shadow(x,1600,110); minh(cr,x,1600,85,e,b,mug=False); label(x-len(n)*8,1665,n,22)
s.write_to_png(OUT+'/sheet4.png')
