"""Ghép nhân vật 2D (nhan_vat) lên nền 3D (nen_*.py): chiếu theo góc máy, ăn nắng của cảnh (viền sáng phía cửa sổ,
bóng khối phía kia, hắt ấm từ sàn), bóng chân và bóng đổ trên sàn, rồi đè lớp đồ phía trước."""
import math, pathlib
import numpy as np, cairo
from PIL import Image, ImageFilter
import nhan_vat as NV

W, H = 1920, 1080


def _sub(a, b): return tuple(x-y for x, y in zip(a, b))
def _unit(v): n = math.sqrt(sum(x*x for x in v)); return tuple(x/n for x in v)
def _cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def _dot(a, b): return sum(x*y for x, y in zip(a, b))


def project(p, cam):
    """cam = [mắt, điểm nhìn, tiêu cự, khẩu] như goc.json -> (x, y, điểm ảnh mỗi mét)"""
    eye, tgt, lens = cam[0], cam[1], cam[2]
    f = _unit(_sub(tgt, eye)); r = _unit(_cross(f, (0, 0, 1))); u = _cross(r, f); d = _sub(p, eye)
    z = _dot(d, f); focal = W*lens/36.0
    return W/2+focal*_dot(d, r)/z, H/2-focal*_dot(d, u)/z, focal/z


def layer(draw):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); draw(cr); s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)[..., [2, 1, 0, 3]].astype(np.float32)/255     # rgb nhân sẵn alpha


def _shift(a, dx, dy):
    out = np.zeros_like(a); h, w = a.shape
    out[max(0, dy):min(h, h+dy), max(0, dx):min(w, w+dx)] = a[max(0, -dy):min(h, h-dy), max(0, -dx):min(w, w-dx)]
    return out


def over(base, rgb_pre, alpha):
    return rgb_pre+base*(1-alpha[..., None])


# ánh sáng từng cảnh: hướng nắng (-1 từ trái, 1 từ phải), màu viền, nhân vào mảng khuất, phủ cả người, hắt từ sàn
ANH_SANG = {
    'bep':   dict(huong=-1, vien=(.55, .42, .18), khuat=(.72, .66, .86), phu=(1.0, .99, .97), san=(1.0, .55, .15)),
    'pho':   dict(huong=1,  vien=(.62, .46, .16), khuat=(.66, .68, .90), phu=(1.0, .98, .95), san=(1.0, .60, .25)),
    'chieu': dict(huong=1,  vien=(.75, .30, .05), khuat=(.62, .48, .74), phu=(1.0, .86, .74), san=(.9, .35, .2)),
    'dem':   dict(huong=-1, vien=(.20, .35, .75), khuat=(.45, .48, .80), phu=(.56, .62, .92), san=(1.0, .65, .25)),
}


def light_actor(px, k, anh='bep'):
    """px: rgba nhân sẵn của một nhân vật (đã cắt khung), k = điểm ảnh mỗi đơn vị người"""
    rgb, a = px[..., :3].copy(), px[..., 3]
    lum = rgb.mean(axis=2)
    skin = np.clip((lum-.16)*5, 0, 1)                       # không tô viền mực
    d = max(2, int(3.4*k))
    s = ANH_SANG[anh]; h = -s['huong']
    rim = np.clip(a-_shift(a, d*h, int(d*.6)), 0, 1)*a*skin   # mép quay về phía nắng
    core = np.clip(a-_shift(a, -int(d*1.9)*h, -d), 0, 1)*a    # mép khuất
    soft = lambda m, r: np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)/255
    rim = soft(rim, max(.8, .35*k))*a; core = soft(core, max(1.0, 1.1*k))*a
    rgb *= 1-core[..., None]*(1-np.array(s['khuat'], np.float32))
    rgb *= np.array(s['phu'], np.float32)
    rgb += rim[..., None]*np.array(s['vien'], np.float32)
    ys = np.where(a.max(axis=1) > .5)[0]
    if len(ys):
        top, bot = ys[0], ys[-1]
        g = np.clip((np.arange(a.shape[0])-(top+(bot-top)*.55))/max(1, (bot-top)*.45), 0, 1).astype(np.float32)[:, None]
        rgb *= 1-(g*a*.16)[..., None]
        rgb += (g*a*.05)[..., None]*np.array(s['san'], np.float32)            # sàn hắt ấm
    return np.clip(rgb, 0, a[..., None]), a


def view(a, may):
    """đưa một lớp ảnh nền (cỡ bất kỳ, 16:9) qua máy quay: may = ma trận 2x3 từ toạ độ khung gốc sang khung ra"""
    s = W/a.shape[1]
    if may is None and s == 1: return a
    import cv2
    m = np.array(may if may is not None else ((1, 0, 0), (0, 1, 0)), np.float64); m[:, :2] *= s
    return cv2.warpAffine(a, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def to_cairo(cr, may):
    if may is not None: cr.transform(cairo.Matrix(may[0][0], may[1][0], may[0][1], may[1][1], may[0][2], may[1][2]))


def diu(a, muc):
    """nền lùi lại cho nhân vật nổi: bớt nét, bớt màu"""
    if not muc: return a
    import cv2
    a = cv2.GaussianBlur(a, (0, 0), 1.3*muc)
    lum = (a @ np.array([.299, .587, .114], np.float32))[..., None]
    return lum+(a-lum)*(1-.2*muc)


def compose(bg, front, cam, t, actors, anh='bep', may=None, mo=0.0):
    """bg, front: mảng float 0..1 (front có alpha). actors = [dict(who=, pos=(x,y,z), h=mét, flip=, **tham số draw)]"""
    im = diu(view(bg, may), mo).copy(); front = view(front, may)
    z = 1.0 if may is None else math.hypot(may[0][0], may[1][0])
    later = []
    seen = sorted(((project(a['pos'], cam), a) for a in actors), key=lambda s: s[0][2])
    for (x, y, ppm), a in seen:
        k = a['h']*ppm/100.0

        under = project(a['floor'], cam) if a.get('floor') else (x, y, ppm)

        cao = max(0.0, a['pos'][2]-a['floor'][2]) if a.get('floor') else 0.0
        nhat = max(.35, 1-cao*.28)
        def shadow(cr, x=under[0], y=under[1], k=a['h']*under[2]/100.0*(.55+.45*nhat), nhat=nhat):
            to_cairo(cr, may); cr.save(); cr.translate(x+6*k, y+1*k); cr.scale(30*k, 6.5*k)
            p = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
            for at, al in ((0, .68), (.55, .45), (1, 0)): p.add_color_stop_rgba(at, .12, .04, .1, al*nhat)
            cr.set_source(p); cr.arc(0, 0, 1, 0, 2*math.pi); cr.fill(); cr.restore()
        s = layer(shadow); im = over(im, s[..., :3], s[..., 3])

        def body(cr, a=a, x=x, y=y, k=k):
            # pos là chỗ của điểm neo (mặc định giữa hai chân); rot xoay cả người quanh neo
            to_cairo(cr, may); cr.translate(x, y); cr.rotate(a.get('rot', 0.0)); cr.scale(-k if a.get('flip') else k, k)
            if a.get('neo'): cr.translate(-a['neo'][0], -a['neo'][1]*NV.CAST[a['who']]['tall'])
            kw = {n: a[n] for n in ('pose', 'expr', 'mouth', 'turn', 'look', 'phase', 'sau', 'truoc', 'co', 'nod', 'troi') if n in a}
            if a.get('neo'): kw['tam'] = a['neo']
            if a.get('flip'):
                kw['turn'] = -kw.get('turn', 0.0)
                if kw.get('look'): kw['look'] = (-kw['look'][0], kw['look'][1])
            if a.get('tren'):                                   # đạo cụ cầm tay phải nằm TRÊN lớp đồ phía trước
                old = kw.get('truoc')
                def keep(cr, hl, hr, old=old, a=a):
                    later.append((a['tren'], cr.get_matrix(), hl, hr))
                    if old: old(cr, hl, hr)
                kw['truoc'] = keep
            if a['who'] != 'meo': kw['song'] = a.get('song', False)
            NV.draw(cr, a['who'], t, grav=a.get('rot', 0.0), **kw)
        full = layer(body)
        k *= z
        ry, rx = np.where(full[..., 3] > .02)
        if not len(rx): continue
        m = int(8*k)+4
        x0, x1 = max(0, rx.min()-m), min(W, rx.max()+m); y0, y1 = max(0, ry.min()-m), min(H, ry.max()+m)
        rgb, al = light_actor(full[y0:y1, x0:x1], k, anh)
        # bóng đổ lệch sau-phải, mờ: cho người tách khỏi nền
        sh = np.asarray(Image.fromarray((_shift(al, -int(7*k)*ANH_SANG[anh]['huong'], int(1*k))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(1, 2.2*k))), np.float32)/255
        im[y0:y1, x0:x1] *= (1-sh*.26*(1-al))[..., None]
        im[y0:y1, x0:x1] = over(im[y0:y1, x0:x1], rgb, al)
    im = im*(1-front[..., 3:4])+front[..., :3]*front[..., 3:4]
    for fn, m, hl, hr in later:
        def top(cr, fn=fn, m=m, hl=hl, hr=hr): cr.set_matrix(m); fn(cr, hl, hr)
        s = layer(top); im = over(im, s[..., :3], s[..., 3])
    return im


_VIG = None


def grade(im):
    """chỉnh màu chung cho nền lẫn nhân vật: loá chỗ sáng, ấm vùng sáng, lạnh vùng tối, đậm nhẹ, tối bốn góc"""
    global _VIG
    small = Image.fromarray((np.clip((im-.8)*3.2, 0, 1)*im*255).astype(np.uint8)).resize((W//4, H//4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(7))
    glow = np.asarray(small.resize((W, H), Image.BILINEAR), np.float32)/255
    im = 1-(1-np.clip(im, 0, 1))*(1-glow*.38)
    lum = (im @ np.array([.299, .587, .114], np.float32))[..., None]
    im = lum+(im-lum)*1.07
    im = im+(1-lum)**2*np.array([-.012, -.004, .030], np.float32)+lum**2*np.array([.022, .006, -.022], np.float32)
    im = im+.22*(im*im*(3-2*im)-im)
    if _VIG is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = ((x-W/2)/(W*.62))**2+((y-H/2)/(H*.66))**2
        _VIG = (1-.24*np.clip(r-.35, 0, 1))[..., None]
    return np.clip(im*_VIG, 0, 1).astype(np.float32)


def load(folder, name):
    """(nền, lớp trước) của một góc máy"""
    f = pathlib.Path(folder)
    bg = np.asarray(Image.open(f/(name+'.png')).convert('RGB'), np.float32)/255
    fr = np.asarray(Image.open(f/(name+'_ban.png')).convert('RGBA'), np.float32)/255
    return bg, fr


def to_image(a, mau=True): return Image.fromarray((np.clip(grade(a) if mau else a, 0, 1)*255+.5).astype(np.uint8), 'RGB')
