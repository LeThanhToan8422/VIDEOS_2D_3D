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
def load(scene):
    if scene in _cache: return _cache[scene]
    meta = json.load(open(f'{paths.BG_DIR}/layers/{scene}.json'))
    L = {n: np.asarray(Image.open(f'{paths.BG_DIR}/layers/{scene}_{n}.png').convert('RGBA'), np.float32)/255 for n in meta['layers']}
    _cache[scene] = (L, meta); return L, meta

def warp(rgba, z, f, c, opaque=False):
    """scale about focus f so that f maps to c"""
    a = rgba[..., 3:4]; pm = np.concatenate([rgba[..., :3]*a, a], -1)
    M = np.array([[z, 0, c[0]-f[0]*z], [0, z, c[1]-f[1]*z]], np.float32)
    out = cv2.warpAffine(pm, M, (W, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if opaque else cv2.BORDER_CONSTANT)
    return out

def over(dst, src_pm):
    return src_pm[..., :3]+dst*(1-src_pm[..., 3:4])

def render_char(fn, x, fy, R, e, kw):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH); cr = cairo.Context(s)
    fn(cr, x, fy, R, e, **kw)
    a = np.frombuffer(s.get_data(), np.uint8).reshape(HH, W, 4).astype(np.float32)/255
    al = a[..., 3]; rgb = np.where(al[..., None] > 1e-4, a[..., [2, 1, 0]]/np.maximum(al[..., None], 1e-4), 0)
    return np.clip(rgb, 0, 1), al

def shift(a, dx, dy):
    return cv2.warpAffine(a, np.array([[1, 0, dx], [0, 1, dy]], np.float32), (W, HH), borderMode=cv2.BORDER_CONSTANT)

def light_char(rgb, al, R, cfg, meta_kw, cx, cy):
    rgb = grade(rgb, **meta_kw)
    tc, ta = cfg['tint']; rgb = rgb*(1-ta)+rgb*np.array(tc, np.float32)*ta
    # directional shading across the body (light side brighter, far side darker)
    yy, xx = np.mgrid[0:HH, 0:W].astype(np.float32)
    d0 = cfg['lights'][0][0]; t = np.clip(((xx-cx)*d0[0]+(yy-cy)*d0[1])/(R*2.0), -1, 1)
    rgb = rgb*(1+.10*t)[..., None]
    # rim lights (screen blend)
    k = max(2.0, R*.05)
    for d, col, st in cfg['lights']:
        n = math.hypot(*d); dx, dy = d[0]/n, d[1]/n
        s2 = shift(al, -dx*k, -dy*k)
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
        rgb, al = render_char(fn, sx, sy, Rz, e, ckw)
        # contact + cast shadow (away from the main light)
        d0 = cfg['lights'][0][0]; n0 = math.hypot(*d0)
        sh = np.zeros((HH, W), np.float32)
        gy = (feet+_gy-fy)*zoom+c[1]; hh_ = max(0.0, _gy-_dy)*zoom; kh = 1/(1+hh_/(Rz*2.2))      # bong luon nam tren mat dat; bay cang cao cang nho/nhat
        if not _ns: cv2.ellipse(sh, (int(sx-d0[0]/n0*Rz*.5), int(gy+Rz*.04)), (max(1, int(Rz*1.35*kh)), max(1, int(Rz*.2*kh))), 0, 0, 360, 1.0, -1)
        sh = cv2.GaussianBlur(sh, (0, 0), Rz*.12)*.5*(.4+.6*kh)
        acc = acc*(1-sh[..., None]) if not _ns else acc
        # dark/light halo behind the character so it pops from the background
        mode, strength, rad = cfg['halo']
        if strength > 0 and not _ns:
            h = cv2.GaussianBlur(cv2.dilate(al, np.ones((3, 3), np.uint8), iterations=int(max(1, Rz*.12))), (0, 0), Rz*rad*.45)
            h = np.clip(h*1.4, 0, 1)
            acc = acc*(1-strength*h[..., None])
        lit = light_char(rgb, al, Rz, cfg, kw, sx, sy-Rz*2.2)*cfg.get('cap', 1.0)
        rm = RIM.get(scene)
        if rm and not _ns:    # rim-light: vien sang mau nguon sang o phia ngoai nguoi, dinh nhan vat vao nen
            col, dx_, st_ = rm; kk = max(2, int(Rz*.03)); band = np.clip(al*(1-np.roll(al, -kk*dx_, axis=1)), 0, 1); band = cv2.GaussianBlur(band, (0, 0), max(1.0, kk*.7))
            lit = np.clip(lit+band[..., None]*np.array(col, np.float32)*st_*(.55+.45*al[..., None]*0+.0), 0, 1)
        al = al*_a; acc = lit*al[..., None]+acc*(1-al[..., None])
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
