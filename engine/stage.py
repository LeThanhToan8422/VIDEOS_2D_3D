"""Stage compositor: layered backgrounds + characters with scene lighting + camera zoom/pan with parallax."""
import json, math, numpy as np, cv2, cairo
from PIL import Image
from bg import grade, post, W, HH
import paths

DEPTH = {'far': .22, 'mid': .6, 'ground': 1.0, 'props': 1.0, 'fg': 1.55}
ORDER = ['far', 'mid', 'ground', 'props']          # drawn before characters; 'fg' after
# per-series lighting presets live in series/<name>/lighting.py and register here
LIGHT = {}

_cache = {}
def extend_down(a):
    """kéo hàng đặc cuối cùng của lớp nền xa xuống tới đáy: zoom làm các lớp trôi khác tốc độ, không có phần này sẽ hở khe đen"""
    solid = a[..., 3] > .99; h, w = solid.shape
    last = np.where(solid.any(0), h-1-np.argmax(solid[::-1], axis=0), h-1)
    return a[np.minimum(np.arange(h)[:, None], last[None, :]), np.arange(w)[None, :]]


def load(scene):
    if scene in _cache: return _cache[scene]
    meta = json.load(open(f'{paths.BG_DIR}/layers/{scene}.json'))
    L = {n: np.asarray(Image.open(f'{paths.BG_DIR}/layers/{scene}_{n}.png').convert('RGBA'), np.float32)/255 for n in meta['layers']}
    if 'far' in L: L['far'] = extend_down(L['far'])
    _cache[scene] = (L, meta); return L, meta

def warp(rgba, z, f, c, opaque=False):
    """scale about focus f so that f maps to c"""
    a = rgba[..., 3:4]; pm = np.concatenate([rgba[..., :3]*a, a], -1)
    M = np.array([[z, 0, c[0]-f[0]*z], [0, z, c[1]-f[1]*z]], np.float32)
    out = cv2.warpAffine(pm, M, (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if opaque else cv2.BORDER_CONSTANT)
    return out

def over(dst, src_pm):
    """chỉ tính trong vùng lớp có điểm ảnh"""
    x, y, w, h = cv2.boundingRect((src_pm[..., 3] > 0).astype(np.uint8))
    out = dst.copy()
    if w and h:
        s = src_pm[y:y+h, x:x+w]; out[y:y+h, x:x+w] = s[..., :3]+dst[y:y+h, x:x+w]*(1-s[..., 3:4])
    return out


def _draw(fn, x, fy, R, e, kw):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH); cr = cairo.Context(s)
    fn(cr, x, fy, R, e, **kw); s.flush()
    return s, np.frombuffer(s.get_data(), np.uint8).reshape(HH, W, 4)

def _split(a):
    a = a.astype(np.float32)/255; al = a[..., 3]
    rgb = np.where(al[..., None] > 1e-4, a[..., [2, 1, 0]]/np.maximum(al[..., None], 1e-4), 0)
    return np.clip(rgb, 0, 1).astype(np.float32), al

def render_char(fn, x, fy, R, e, kw):
    s, a = _draw(fn, x, fy, R, e, kw)
    return _split(a)

def box_of(x0, y0, x1, y1, pad):
    """hình chữ nhật nới thêm pad, cắt theo mép khung"""
    return slice(max(0, y0-pad), min(HH, y1+pad)), slice(max(0, x0-pad), min(W, x1+pad))

def soft_blur(a, sigma):
    """làm mờ rộng ở ảnh thu nhỏ: mắt thường không phân biệt được, nhanh hơn nhiều lần"""
    k = int(max(1, min(4, sigma/3)))
    if k == 1: return cv2.GaussianBlur(a, (0, 0), sigma)
    h, w = a.shape; small = cv2.resize(a, (max(1, w//k), max(1, h//k)), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(small, (0, 0), sigma/k), (w, h), interpolation=cv2.INTER_LINEAR)

def shift(a, dx, dy):
    return cv2.warpAffine(a, np.array([[1, 0, dx], [0, 1, dy]], np.float32), (W, HH), borderMode=cv2.BORDER_CONSTANT)

def light_char(rgb, al, R, cfg, meta_kw, cx, cy):
    """rgb, al có thể chỉ là vùng quanh nhân vật; cx, cy tính theo góc trên trái của vùng đó"""
    h_, w_ = al.shape
    rgb = grade(rgb, **meta_kw)
    tc, ta = cfg['tint']; rgb = rgb*(1-ta)+rgb*np.array(tc, np.float32)*ta
    # directional shading across the body (light side brighter, far side darker)
    yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32)
    d0 = cfg['lights'][0][0]; t = np.clip(((xx-cx)*d0[0]+(yy-cy)*d0[1])/(R*2.0), -1, 1)
    rgb = rgb*(1+.10*t)[..., None]
    # rim lights (screen blend)
    k = max(2.0, R*.05)
    for d, col, st in cfg['lights']:
        n = math.hypot(*d); dx, dy = d[0]/n, d[1]/n
        s2 = cv2.warpAffine(al, np.array([[1, 0, -dx*k], [0, 1, -dy*k]], np.float32), (w_, h_), borderMode=cv2.BORDER_CONSTANT)
        rim = np.clip(al-s2, 0, 1)*al
        rim = cv2.GaussianBlur(rim, (0, 0), max(1.0, k*.35))*1.5
        rim = np.clip(rim, 0, 1)[..., None]*st*.7
        rgb = 1-(1-rgb)*(1-rim*np.array(col, np.float32))
    # highlight roll-off so faces never clip to white
    rgb = np.clip(rgb, 0, 1.5); m = rgb.max(-1, keepdims=True); k_ = np.where(m > .8, .8+(1-.8)*np.tanh((m-.8)/.2), m)
    rgb = rgb*(k_/np.maximum(m, 1e-4))
    return np.clip(rgb, 0, 1)

RIM = dict(ngu_hanh_son=((1.0, .62, .26), 1, .55), mountain_road=((1.0, .95, .72), -1, .4), foothill=((1.0, .95, .72), -1, .4), forest=((.85, 1.0, .6), -1, .35), forest_deep=((.8, 1.0, .6), -1, .3),
           village=((1.0, .92, .7), -1, .4), riverbank=((1.0, .95, .75), -1, .4), lake=((1.0, .95, .75), -1, .4), cave=((.45, .72, 1.0), 1, .35), ancient_cave=((.45, .72, 1.0), 1, .35), bone_cave=((.5, .8, .9), 1, .3))
def shot(scene, chars, zoom=1.0, focus=None, pan=0.0, out=None, feet=None, post_fx=True, occlude=(), mirror=None, bgimg=None):
    """chars: list of (fn, world_x, R, expr_dict, kwargs). zoom>1 = camera pushes in. Returns float RGB."""
    L, meta = load(scene); cfg = LIGHT[scene]; kw = meta['kw']
    feet = feet or cfg['feet']
    fx, fy = focus or (960, 540)
    c = (W/2, HH/2)
    acc = np.zeros((HH, W, 3), np.float32) if bgimg is None else bgimg.astype(np.float32).copy()
    for n in (ORDER if bgimg is None else ()):
        if n not in L: continue
        d = DEPTH[n]; zl = 1+(zoom-1)*d
        lx = 960*(1-1/max(zl, 1.0001)); ly = 540*(1-1/max(zl, 1.0001))          # tang nen xa zoom it hon -> han che tam nhin de khong lo mep (het vet keo dan o mep)
        fxl = 960+max(-lx, min(lx, fx-960)); fyl = 540+max(-ly, min(ly, fy-540)) if zoom >= 1 else fy
        pm = warp(L[n], zl, (fxl+pan*d, fyl), c, opaque=(n == 'far'))
        if n in ('ground', 'props'): pm = warp(L[n], zoom, (fx+pan, fy), c, opaque=(n == 'ground' and zoom < 1))
        acc = over(acc, pm) if n != 'far' else pm[..., :3]
    # characters (back-to-front by x order given)
    for fn, wx, R, e, ckw in chars:
        ckw = dict(ckw); _dy = ckw.pop('_dy', 0); _ns = ckw.pop('_ns', False); _a = ckw.pop('_alpha', 1.0); _gy = ckw.pop('_gy', 0)      # _gy: vach dat rieng (hang sau)
        sx, sy = (wx-fx-pan)*zoom+c[0], (feet+_dy-fy)*zoom+c[1]; Rz = R*zoom
        surf, raw = _draw(fn, sx, sy, Rz, e, ckw)
        d0 = cfg['lights'][0][0]; n0 = math.hypot(*d0)
        gy = (feet+_gy-fy)*zoom+c[1]; hh_ = max(0.0, _gy-_dy)*zoom; kh = 1/(1+hh_/(Rz*2.2))      # bong luon nam tren mat dat; bay cang cao cang nho/nhat
        if not _ns:                                                   # contact + cast shadow (away from the main light)
            ex, ey = int(sx-d0[0]/n0*Rz*.5), int(gy+Rz*.04); ax, ay = max(1, int(Rz*1.35*kh)), max(1, int(Rz*.2*kh))
            ys, xs = box_of(ex-ax, ey-ay, ex+ax+1, ey+ay+1, int(Rz*.48)+2)
            if ys.stop > ys.start and xs.stop > xs.start:
                sh = np.zeros((ys.stop-ys.start, xs.stop-xs.start), np.float32)
                cv2.ellipse(sh, (ex-xs.start, ey-ys.start), (ax, ay), 0, 0, 360, 1.0, -1)
                sh = soft_blur(sh, Rz*.12)*.5*(.4+.6*kh)
                acc[ys, xs] *= (1-sh)[..., None]
        bx, by, bw, bh = cv2.boundingRect(raw[..., 3])
        if not bw: continue
        mode, strength, rad = cfg['halo']
        halo_on = strength > 0 and not _ns
        it = int(max(1, Rz*.12)); hs = Rz*rad*.45
        ys, xs = box_of(bx, by, bx+bw, by+bh, (it+int(hs*4) if halo_on else int(Rz*.1))+8)
        rgb, al = _split(raw[ys, xs]); region = acc[ys, xs]
        if halo_on:                                                   # dark/light halo behind the character so it pops from the background
            h = soft_blur(cv2.dilate(al, np.ones((3, 3), np.uint8), iterations=it), hs)
            region = region*(1-strength*np.clip(h*1.4, 0, 1)[..., None])
        lit = light_char(rgb, al, Rz, cfg, kw, sx-xs.start, sy-Rz*2.2-ys.start)*cfg.get('cap', 1.0)
        rm = RIM.get(scene)
        if rm and not _ns:    # rim-light: vien sang mau nguon sang o phia ngoai nguoi, dinh nhan vat vao nen
            col, dx_, st_ = rm; kk = max(2, int(Rz*.03)); band = np.clip(al*(1-np.roll(al, -kk*dx_, axis=1)), 0, 1); band = cv2.GaussianBlur(band, (0, 0), max(1.0, kk*.7))
            lit = np.clip(lit+band[..., None]*np.array(col, np.float32)*st_*.55, 0, 1)
        al = al*_a; acc[ys, xs] = lit*al[..., None]+region*(1-al[..., None])
    if mirror:   # reflection inside a round mirror: (wx, wy, r, fn, e, kw)
        mwx, mwy, mr, mfn, me, mkw = mirror
        mx_, my_ = (mwx-fx-pan)*zoom+c[0], (mwy-fy)*zoom+c[1]; rz = mr*zoom; Rm = rz*.52
        rgb, al = render_char(mfn, mx_, my_+Rm*2.52-Rm*.1, Rm, me, mkw)
        yy, xx = np.mgrid[0:HH, 0:W].astype(np.float32); d = np.sqrt((xx-mx_)**2+(yy-my_)**2)
        msk = np.clip((rz*.9-d)/2.0, 0, 1)
        gl = grade(rgb, **kw)*np.array([.88, .95, 1.05], np.float32)
        bgm = np.array([.55, .62, .66], np.float32)
        inner = gl*al[..., None]+bgm*(1-al[..., None])
        stripe = np.clip(1-np.abs((xx-mx_)*.7+(yy-my_)*.7+rz*.35)/(rz*.10), 0, 1)*.18
        inner = np.clip(inner+stripe[..., None], 0, 1)
        acc = inner*msk[..., None]+acc*(1-msk[..., None])
    for lname, (x0, y0, x1, y1) in occlude:   # draw part of a background layer back over the characters (desk in front of seated actor)
        d = DEPTH[lname]; zl = 1+(zoom-1)*d if lname not in ('ground', 'props') else zoom
        fxx = fx+pan*d if lname not in ('ground', 'props') else fx+pan
        pm = warp(L[lname], zl, (fxx, fy), c)
        m = np.zeros((HH, W, 1), np.float32); m[y0:y1, x0:x1] = 1
        mw = warp(np.concatenate([np.ones((HH, W, 3), np.float32), m], -1), zl, (fxx, fy), c)[..., 3:4]
        pm = pm*mw; acc = over(acc, pm)
    if 'fg' in L:
        zl = 1+(zoom-1)*DEPTH['fg']; acc = over(acc, warp(L['fg'], zl, (fx+pan*DEPTH['fg'], fy), c))
    acc = np.clip(acc, 0, 1)
    if post_fx: acc = post(acc, **kw)
    if out: Image.fromarray((acc*255).astype(np.uint8)).save(out)
    return acc
