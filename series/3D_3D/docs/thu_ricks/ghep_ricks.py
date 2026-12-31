import sys, math, types, subprocess, pathlib
sys.path[:0] = ['d:/Projects/VIDEOS_2D_3D/series/2D_3D', 'd:/Projects/VIDEOS_2D_3D/series/3D_3D/ep01', 'd:/Projects/VIDEOS_2D_3D/engine']
import numpy as np, cairo
from PIL import Image
import chars, kit
import build as B
S = pathlib.Path(sys.argv[1]); W, H = 1920, 1080
import json
CU = json.loads((pathlib.Path(__file__).parent/'goc.json').read_text())
chars.STYLE['be'] = ('#ff9a1f', '#2f4a7a', '#e8453c', 'tuft'); chars.HAIR['be'] = '#3a2416'; chars.SHAPE['be'] = (1.08, 1.04, 1.0, .9)
chars.STYLE['mebe'] = ('#2fb59a', '#6b4a8a', '#d2493c', 'tocdai'); chars.HAIR['mebe'] = '#3a2416'; chars.SHAPE['mebe'] = (1.0, 1.0, 1.0, 1.05)

def sub(a, b): return tuple(x-y for x, y in zip(a, b))
def unit(v): n = math.sqrt(sum(x*x for x in v)); return tuple(x/n for x in v)
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def project(p, eye, tgt, fov):
    f = unit(sub(tgt, eye)); r = unit(cross(f, (0, 0, 1))); u = cross(r, f); d = sub(p, eye)
    z = sum(a*b for a, b in zip(d, f)); focal = (H/2)/math.tan(math.radians(fov)/2)
    return (W/2+focal*sum(a*b for a, b in zip(d, r))/z, H/2-focal*sum(a*b for a, b in zip(d, u))/z, z, focal/z)

line = next(l for l in B.LINES if l['shot'] == 'bua')
DAI = line['to']-line['from']; CAT = (0.0, 1.45, 2.8, DAI); TEN = ('rong', 'vua', 'mat')
def cu(t): return next(n for n, b in zip(TEN, CAT[1:]) if t < b or n == 'mat')
def actors(t):
    base = dict(turn=0.0, lean=0.0, talk=False, phase=0.0, mouth=None, lump=0.0, air=True, flip=False)
    n = cu(t)
    return [dict(base, who='be', pos=(-2.05, .45, 0.0), h=2.4, act='idle', expr={'rong': 'flat', 'vua': 'flat', 'mat': 'shock'}[n], turn=.5),
            dict(base, who='mebe', pos=(2.05, .25, 0.0), h=2.75, act='point', expr='happy' if n != 'vua' else 'smug', turn=.6, flip=True, lean=-.03, talk=n != 'mat', phase=.3)]

class Gia:
    P = types.SimpleNamespace(W=W, H=H, actors=staticmethod(actors), project=staticmethod(project))
    say = None
    def tint(self, t): return (.92, .97, 1.06)
    def mouth_of(self, t): return ('open', 'half', 'flat', 'half')[int(t*9) % 4]

def lop(ve):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); ve(cr); s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4).astype(np.float32)
    al = a[..., 3:4]; rgb = np.where(al > 0, a[..., 2::-1]*255/np.maximum(al, 1), 0)
    return Image.fromarray(np.concatenate((rgb, al), axis=2).clip(0, 255).astype(np.uint8), 'RGBA')

def dua(cr, t, eye, tgt, fov):
    a = actors(t)[1]; x, y, z, ppm = project(a['pos'], eye, tgt, fov); k = a['h']*ppm/100
    s = k*.72
    hx, hy = x-36*k, y+(-50+math.sin(t*9)*2)*k
    mx, my = hx-24*s, hy+6*s+math.sin(t*3)*1.5*s
    for d in (-1.6, 1.6):
        for w, c in ((2.6*s, chars.INK), (1.4*s, '#d9a866')):
            cr.new_path(); cr.move_to(hx+3*k, hy+d*k*.4); cr.line_to(mx, my+d*k); chars.col(cr, c); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke()
    cr.save(); cr.translate(mx, my); cr.scale(1.25, 1); cr.new_path(); cr.arc(0, 0, 4.0*s, 0, 2*math.pi); cr.restore()
    chars.col(cr, '#8a4a2a'); cr.fill_preserve(); chars.col(cr, chars.INK); cr.set_line_width(1.2*s); cr.stroke()

def bong(cr, t, eye, tgt, fov):
    for a in actors(t):
        x, y, z, ppm = project(a['pos'], eye, tgt, fov)
        cr.save(); cr.translate(x+.08*ppm, y); cr.scale(.55*ppm, .14*ppm)
        p = cairo.RadialGradient(0, 0, 0, 0, 0, 1); p.add_color_stop_rgba(0, .12, .05, .12, .6); p.add_color_stop_rgba(.6, .12, .05, .12, .35); p.add_color_stop_rgba(1, .12, .05, .12, 0)
        cr.set_source(p); cr.arc(0, 0, 1, 0, 2*math.pi); cr.fill(); cr.restore()

ANH = {n: (Image.open(S/'ricks'/(n+'.jpg')).convert('RGBA'), Image.open(S/'ricks'/(n+'_ban.png')).convert('RGBA')) for n in TEN}
def khung(t):
    n = cu(t); eye, tgt, lens, _ = CU[n]; fov = math.degrees(2*math.atan(10.125/lens))
    im = ANH[n][0].copy()
    im.alpha_composite(lop(lambda cr: bong(cr, t, eye, tgt, fov)))
    im.alpha_composite(lop(lambda cr: kit.Episode.actors_layer(Gia(), cr, t, eye, tgt, fov)))
    im.alpha_composite(ANH[n][1])
    im.alpha_composite(lop(lambda cr: dua(cr, t, eye, tgt, fov)))
    i = TEN.index(n); k = (t-CAT[i])/(CAT[i+1]-CAT[i]); z = 1.0+.07*k*k*(3-2*k)
    w, h = W/z, H/z
    return im.convert('RGB').transform((W, H), Image.EXTENT, ((W-w)/2, (H-h)/2, (W+w)/2, (H+h)/2), Image.BICUBIC)

out = pathlib.Path('d:/Projects/VIDEOS_2D_3D/series/3D_3D/output')
ks = [khung(.7), khung(2.0), khung(3.3)]
for n, k in zip(TEN, ks): k.save(out/f'thu_ricks_{n}.jpg', quality=93)
fps = 30
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                      '-ss', str(line['from']), '-t', str(DAI), '-i', str(out/'ep01_FULL.mp4'), '-map', '0:v', '-map', '1:a',
                      '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', str(out/'thu_ricks.mp4')], stdin=subprocess.PIPE)
import time; t0 = time.time()
for f in range(int(DAI*fps)): p.stdin.write(khung(f/fps).tobytes())
p.stdin.close(); p.wait(); print('dai', round(DAI, 1), 'giay ghep', round(time.time()-t0, 1))
