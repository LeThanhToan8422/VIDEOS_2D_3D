"""Máy quay, chuyển cảnh, hiệu ứng, phụ đề và tiếng động cho cảnh nhân vật 2D trên nền 3D.

Toạ độ "khung gốc" là khung 1920x1080 khi máy đứng yên; May cho ma trận đưa khung gốc ra khung hình."""
import math, random
import numpy as np, cairo, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
SR = 48000


def muot(k): k = min(1.0, max(0.0, k)); return k*k*(3-2*k)


def bat(k):
    """lao tới, quá đà một chút rồi về"""
    k = min(1.0, max(0.0, k)); c = 1.4
    return 1+(c+1)*(k-1)**3+c*(k-1)**2


class May:
    """khoa = [(giây, fx, fy, phóng, nghiêng, giây chuyển, muot|bat)]; rung = [(giây, biên độ)]"""
    def __init__(self, khoa, rung=()):
        self.k, self.rung = khoa, rung

    def _o(self, t):
        t = max(t, self.k[0][0]); cu = self.k[0][1:5]; tau = d = 0.0            # lia sang cảnh mới có thể hỏi trước mốc đầu
        for i, (a, fx, fy, z, r, d, how) in enumerate(self.k):
            if a > t: break
            u = how((t-a)/d) if d else 1.0
            tu = cu if not i else self._o(a-1e-4)
            cu = tuple(p+(q-p)*u for p, q in zip(tu, (fx, fy, z, r)))
            tau = t-a
        fx, fy, z, r = cu
        return fx, fy, z*(1+.014*min(3.0, max(0.0, tau-d))), r                # giữ khuôn vẫn nhích vào

    def ma_tran(self, t, them=1.0, lac=0.0):
        fx, fy, z, r = self._o(t)
        z = max(z*them, 1.0+1.9*abs(r))
        dx = 2.4*math.sin(t*2.1)+1.2*math.sin(t*5.3); dy = 1.8*math.sin(t*2.7+1)      # cầm tay rất nhẹ
        amp = lac+sum(v*math.exp(-7*(t-a)) for a, v in self.rung if 0 <= t-a < .7)
        dx += amp*math.sin(t*71); dy += amp*math.sin(t*89+2)
        c, s = math.cos(r), math.sin(r)
        hw, hh = (W*abs(c)+H*abs(s))/(2*z), (W*abs(s)+H*abs(c))/(2*z)
        fx = min(W-hw, max(hw, fx+dx)); fy = min(H-hh, max(hh, fy+dy))
        return ((z*c, -z*s, W/2-z*(c*fx-s*fy)), (z*s, z*c, H/2-z*(s*fx+c*fy)))


def qua(m, x, y):
    return m[0][0]*x+m[0][1]*y+m[0][2], m[1][0]*x+m[1][1]*y+m[1][2]


# ---------- chuyển cảnh (ảnh uint8 HxWx3)
def nhoe_tam(a, muc):
    """nhoè toả tâm: muc 0..1"""
    if muc <= .02: return a
    acc = a.astype(np.float32)
    for i in range(1, 6):
        s = 1+muc*.028*i
        acc += cv2.warpAffine(a, np.float64([[s, 0, W/2*(1-s)], [0, s, H/2*(1-s)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return (acc/6).astype(np.uint8)


def lia(cu, moi, u, huong):
    """lia máy nhanh từ cảnh cu sang cảnh moi; huong: 'trai' | 'len'; u 0..1"""
    e = muot(u); v = int(20+260*math.sin(math.pi*u))
    if huong == 'trai':
        dai = np.concatenate((moi, cu), axis=1); x = int((1-e)*W)
        return cv2.blur(dai[:, x:x+W], (v, 1))
    dai = np.concatenate((moi, cu), axis=0); y = int((1-e)*H)
    return cv2.blur(dai[y:y+H], (1, v))


# ---------- hiệu ứng vẽ đè
def phu(a, draw):
    """vẽ cairo đè lên ảnh uint8 RGB"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); draw(cr); s.flush()
    px = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)
    if not px[..., 3].any(): return a
    al = px[..., 3:4].astype(np.uint16)
    return np.minimum(255, px[..., [2, 1, 0]].astype(np.uint16)+a.astype(np.uint16)*(255-al)//255).astype(np.uint8)


def tia_toc_do(cr, cx, cy, muc, t):
    r = random.Random(int(t*15))
    for _ in range(70):
        g = r.uniform(0, 2*math.pi); r0 = r.uniform(620, 860); r1 = 1500; d = r.uniform(.006, .018)
        cr.move_to(cx+r0*math.cos(g), cy+r0*.62*math.sin(g))
        for dg in (-d, d): cr.line_to(cx+r1*math.cos(g+dg), cy+r1*.62*math.sin(g+dg))
        cr.close_path(); cr.set_source_rgba(1, 1, 1, .8*muc); cr.fill()


def gian(cr, x, y, k):
    """dấu gân giận, bốn móc đỏ"""
    cr.save(); cr.translate(x, y); cr.scale(k, k); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((17, (.16, .05, .05)), (9, (1, .22, .16))):
        for i in range(4):
            cr.save(); cr.rotate(i*math.pi/2); cr.move_to(12, 40); cr.curve_to(14, 16, 18, 12, 42, 10)
            cr.set_source_rgb(*col); cr.set_line_width(w); cr.stroke(); cr.restore()
    cr.restore()


def no(cr, x, y, k):
    """chùm gạch giật mình"""
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((20, (.16, .08, .05)), (11, (1, .9, .15))):
        for g in (-2.5, -1.95, -1.2, -.65):
            cr.move_to(x+90*k*math.cos(g), y+90*k*math.sin(g)); cr.line_to(x+165*k*math.cos(g), y+165*k*math.sin(g))
            cr.set_source_rgb(*col); cr.set_line_width(w*k); cr.stroke()


def loang(a, muc, mau):
    """ửng màu ở rìa khung (giận: đỏ)"""
    if muc <= .01: return a
    y, x = _LUOI
    r = np.clip((((x-W/2)/(W*.55))**2+((y-H/2)/(H*.55))**2-.45), 0, 1)[..., None]*muc
    return (a*(1-r)+np.array(mau, np.float32)*r).astype(np.uint8)


_LUOI = np.mgrid[0:H, 0:W].astype(np.float32)


def _la_mo():
    """vài cụm lá nhoè làm tiền cảnh, cho cảm giác máy di chuyển có chiều sâu"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 520, 420); cr = cairo.Context(s); r = random.Random(11)
    for _ in range(46):
        cr.save(); cr.translate(260+r.gauss(0, 80), 210+r.gauss(0, 62)); cr.rotate(r.uniform(0, 6.3)); cr.scale(r.uniform(34, 58), r.uniform(16, 27))
        cr.arc(0, 0, 1, 0, 6.3); cr.set_source_rgba(*r.choice(((.09, .30, .13), (.15, .42, .16), (.25, .52, .18))), 1); cr.fill(); cr.restore()
    s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(420, 520, 4)[..., [2, 1, 0, 3]].astype(np.float32)
    return cv2.GaussianBlur(a, (0, 0), 9)


LA = _la_mo()


def tien_canh(a, may, t, cho):
    """cho = [(x, y, cỡ)] theo khung gốc; lá trôi nhanh hơn nền khi máy di chuyển"""
    z = math.hypot(may[0][0], may[1][0])
    for x, y, co in cho:
        sx, sy = qua(may, x, y)
        sx += (sx-W/2)*.45; sy += (sy-H/2)*.45
        s = co*z**1.6; g = .05*math.sin(t*1.9+x)
        m = np.float64([[s*math.cos(g), -s*math.sin(g), 0], [s*math.sin(g), s*math.cos(g), 0]])
        m[:, 2] = (sx, sy)-m[:, :2] @ (260, 210)
        p = cv2.warpAffine(LA, m, (W, H))
        al = p[..., 3:4]/255
        a = (p[..., :3]+a*(1-al)).astype(np.uint8)
    return a


# ---------- chữ
_F = {}


def font(c):
    if c not in _F: _F[c] = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', c)
    return _F[c]


def chu_nay(im, s, x, y, co, u, mau='#ffe21f', goc=7, tu=0.0, het=None):
    """chữ lớn nảy ra; u = giây từ lúc hiện"""
    if u < 0: return
    k = max(.05, tu+(1-tu)*bat(u/.26))
    if het and u > het-.18: k *= max(.05, (het-u)/.18)            # thu nhỏ rồi biến
    if het and u > het: return
    w = int(font(co).getlength(s))+80; h = int(co*1.6)
    lab = Image.new('RGBA', (w, h)); ImageDraw.Draw(lab).text((w/2, h/2), s, font=font(co), fill=mau, anchor='mm', stroke_width=max(6, co//11), stroke_fill='#2a1712')
    lab = lab.rotate(goc+3*math.sin(u*14)*math.exp(-3*u), resample=Image.BICUBIC, expand=True)
    lab = lab.resize((max(2, int(lab.width*k)), max(2, int(lab.height*k))), Image.BICUBIC)
    im.paste(lab, (int(x-lab.width/2), int(y-lab.height/2)), lab)


def moc_chu(lines, clips, sr):
    """giờ của từng chữ: chia theo độ dài chữ trên phần có tiếng của câu đọc; gom cụm tối đa 4 chữ, ngắt ở dấu câu"""
    out = []
    for l, c in zip(lines, clips):
        b = sr//100
        rms = np.sqrt((c[:len(c)//b*b].reshape(-1, b)**2).mean(axis=1))
        co = np.where(rms > max(.012, rms.max()*.06))[0]/100+l['say']
        words = l['text'].split(); tong = sum(len(w)+1 for w in words); dem = 0; moc = []
        for w in words:
            i = int(dem/tong*(len(co)-1)); dem += len(w)+1
            moc.append((w, float(co[i])))
        cum = []
        for n, (w, at) in enumerate(moc):
            cum.append((w, at))
            con = len(moc)-n-1
            if con == 0 or w[-1] in '.?!,' or (len(cum) >= 4 and con != 1): out.append(cum); cum = []
    return out


def phu_de(im, cums, t):
    i = next((i for i in range(len(cums)-1, -1, -1) if cums[i][0][1]-.06 <= t), None)
    if i is None: return
    cum = cums[i]
    if i+1 == len(cums) and t > cum[-1][1]+.8: return
    f = font(84); d = ImageDraw.Draw(im); words = [w.strip('.,') for w, _ in cum]
    rong = [f.getlength(w) for w in words]; cach = f.getlength(' ')*1.15
    x = W/2-(sum(rong)+cach*(len(words)-1))/2
    dang = max((j for j, (_, at) in enumerate(cum) if at <= t+.02), default=0)
    y = 996-10*max(0.0, 1-(t-cum[0][1]+.06)/.14)
    for j, (w, r) in enumerate(zip(words, rong)):
        d.text((x, y), w, font=f, fill='#ffd21f' if j == dang else 'white', anchor='lm', stroke_width=10, stroke_fill='#1c1218')
        x += r+cach


# ---------- tiếng động (tự tổng hợp)
def _t(d): return np.arange(int(d*SR))/SR


def vut(d=.32, v=.22):
    """tiếng vụt: nhiễu lọc quét từ trầm lên cao"""
    t = _t(d); x = np.random.default_rng(5).standard_normal(len(t)); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        a = .03+.45*math.sin(math.pi*min(1, i/len(x)*.9))**2; s += a*(x[i]-s); y[i] = s
    return v*y*np.sin(math.pi*t/d)**2*1.6


def bup(f0=260, f1=880, d=.14, v=.16):
    t = _t(d); return v*np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/(2*d)))*np.exp(-t*18)


def thum(v=.45, d=.35):
    t = _t(d); return v*np.sin(2*np.pi*(95*t-90*t*t))*np.exp(-t*12)


def boing(v=.18, d=.55):
    t = _t(d); return v*np.sin(2*np.pi*(180*t+22*np.sin(2*np.pi*11*t)*np.exp(-t*4)))*np.exp(-t*5)


def gio_hu(d, v=.16):
    t = _t(d); x = np.random.default_rng(9).standard_normal(len(t))
    k = np.ones(90)/90; x = np.convolve(x, k, 'same')*6
    return v*x*np.sin(math.pi*t/d)*(.75+.25*np.sin(2*np.pi*3.1*t))
