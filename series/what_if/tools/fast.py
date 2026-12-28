"""Faster compositor for What If only (same picture as engine/stage.py): each character is drawn and lit inside its own
bounding box instead of the full 1920x1080 frame, and the final post uses a quarter-size bloom + cached vignette/grain.
Import once, after lighting/play:  import fast; fast.install()"""
import math
import numpy as np, cv2, cairo
import stage, play, bg as bgmod

W, HH = 1920, 1080
_post_cache = {}


def post(rgb, bloom=.4, thr=.7, vig=.5, grain=.018, seed=3, **_):
    br = np.clip((rgb-thr)/(1-thr), 0, 1)
    small = cv2.resize(br, (W//4, HH//4), interpolation=cv2.INTER_AREA)
    if bloom and small.max() > 0:
        bl = cv2.GaussianBlur(small, (0, 0), 9.5)*.8+cv2.GaussianBlur(small, (0, 0), 3)*.6
        rgb = np.clip(rgb+cv2.resize(bl, (W, HH), interpolation=cv2.INTER_LINEAR)*bloom, 0, 1)
    key = (vig, grain, seed)
    if key not in _post_cache:
        yy, xx = np.mgrid[0:HH, 0:W].astype(np.float32)
        d = np.sqrt(((xx-W/2)/(W*.62))**2+((yy-HH/2)/(HH*.68))**2)
        v = (1-vig*np.clip(d-.35, 0, 1)**1.6)[..., None].astype(np.float32)
        g = np.random.default_rng(seed).normal(0, grain, (HH, W)).astype(np.float32)[..., None]
        _post_cache[key] = (v, g)
    v, g = _post_cache[key]
    return np.clip(rgb*v+g, 0, 1)


def _render(fn, x, fy, R, e, kw, x0, y0, w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); cr = cairo.Context(s); cr.translate(-x0, -y0)
    fn(cr, x, fy, R, e, **kw); s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(h, w, 4).astype(np.float32)/255
    al = a[..., 3]; rgb = np.where(al[..., None] > 1e-4, a[..., [2, 1, 0]]/np.maximum(al[..., None], 1e-4), 0)
    return np.clip(rgb, 0, 1).astype(np.float32), al.astype(np.float32)


def _light(rgb, al, R, cfg, kw, cx, cy):
    """stage.light_char on a crop; cx, cy are relative to the crop"""
    rgb = bgmod.grade(rgb, **kw)
    tc, ta = cfg['tint']; rgb = rgb*(1-ta)+rgb*np.array(tc, np.float32)*ta
    h, w = al.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d0 = cfg['lights'][0][0]; t = np.clip(((xx-cx)*d0[0]+(yy-cy)*d0[1])/(R*2.0), -1, 1).astype(np.float32)
    rgb = rgb*(1+.10*t)[..., None]
    k = max(2.0, R*.05)
    for d, col, st in cfg['lights']:
        n = math.hypot(*d); dx, dy = d[0]/n, d[1]/n
        s2 = cv2.warpAffine(al, np.array([[1, 0, -dx*k], [0, 1, -dy*k]], np.float32), (w, h), borderMode=cv2.BORDER_CONSTANT)
        rim = np.clip(al-s2, 0, 1)*al
        rim = np.clip(cv2.GaussianBlur(rim, (0, 0), max(1.0, k*.35))*1.5, 0, 1)[..., None]*st*.7
        rgb = 1-(1-rgb)*(1-rim*np.array(col, np.float32))
    rgb = np.clip(rgb, 0, 1.5); m = rgb.max(-1, keepdims=True); k_ = np.where(m > .8, .8+.2*np.tanh((m-.8)/.2), m)
    return np.clip(rgb*(k_/np.maximum(m, 1e-4)), 0, 1)


def shot(scene, chars, zoom=1.0, focus=None, pan=0.0, out=None, feet=None, post_fx=True, occlude=(), mirror=None, bgimg=None):
    L, meta = stage.load(scene); cfg = stage.LIGHT[scene]; kw = meta['kw']
    feet = feet or cfg['feet']; fx, fy = focus or (960, 540); c = (W/2, HH/2)
    acc = np.zeros((HH, W, 3), np.float32)
    for n in stage.ORDER:
        if n not in L: continue
        d = stage.DEPTH[n]; zl = 1+(zoom-1)*d
        lx = 960*(1-1/max(zl, 1.0001)); ly = 540*(1-1/max(zl, 1.0001))
        fxl = 960+max(-lx, min(lx, fx-960)); fyl = 540+max(-ly, min(ly, fy-540)) if zoom >= 1 else fy
        pm = stage.warp(L[n], zl, (fxl+pan*d, fyl), c, opaque=(n == 'far'))
        if n in ('ground', 'props'): pm = stage.warp(L[n], zoom, (fx+pan, fy), c, opaque=(n == 'ground' and zoom < 1))
        if n == 'far': acc = pm[..., :3].copy()
        else:                                    # composite only where the layer has pixels
            x, y, w, h = cv2.boundingRect((pm[..., 3] > 0).astype(np.uint8))
            if w and h:
                sl = (slice(y, y+h), slice(x, x+w)); acc[sl] = pm[sl][..., :3]+acc[sl]*(1-pm[sl][..., 3:4])
    for fn, wx, R, e, ckw in chars:
        ckw = dict(ckw); _dy = ckw.pop('_dy', 0); _ns = ckw.pop('_ns', False); _a = ckw.pop('_alpha', 1.0)
        sx, sy = (wx-fx-pan)*zoom+c[0], (feet+_dy-fy)*zoom+c[1]; Rz = R*zoom
        gy = (feet-fy)*zoom+c[1]
        x0, x1 = max(0, int(sx-Rz*4.2)), min(W, int(sx+Rz*4.2))
        y0, y1 = max(0, int(sy-Rz*6.8)), min(HH, int(max(sy, gy)+Rz*1.0))
        if x1-x0 < 4 or y1-y0 < 4: continue
        w, h = x1-x0, y1-y0; sl = (slice(y0, y1), slice(x0, x1))
        rgb, al = _render(fn, sx, sy, Rz, e, ckw, x0, y0, w, h)
        d0 = cfg['lights'][0][0]; n0 = math.hypot(*d0); region = acc[sl]
        if not _ns:
            sh = np.zeros((h, w), np.float32); kh = 1/(1+max(0.0, -_dy)*zoom/(Rz*2.2))
            cv2.ellipse(sh, (int(sx-d0[0]/n0*Rz*.5)-x0, int(gy+Rz*.04)-y0), (max(1, int(Rz*1.35*kh)), max(1, int(Rz*.2*kh))), 0, 0, 360, 1.0, -1)
            sh = cv2.GaussianBlur(sh, (0, 0), Rz*.12)*.5*(.4+.6*kh); region = region*(1-sh[..., None])
        mode, strength, rad = cfg['halo']
        if strength > 0 and not _ns:
            hw, hh2 = max(1, w//3), max(1, h//3)        # soft halo: third resolution is visually identical
            small = cv2.resize(al, (hw, hh2), interpolation=cv2.INTER_AREA)
            small = cv2.dilate(small, np.ones((3, 3), np.uint8), iterations=int(max(1, Rz*.12/3)))
            halo = cv2.resize(cv2.GaussianBlur(small, (0, 0), Rz*rad*.45/3), (w, h), interpolation=cv2.INTER_LINEAR)
            region = region*(1-strength*np.clip(halo*1.4, 0, 1)[..., None])
        lit = _light(rgb, al, Rz, cfg, kw, sx-x0, sy-Rz*2.2-y0)*cfg.get('cap', 1.0)
        al = al*_a; acc[sl] = lit*al[..., None]+region*(1-al[..., None])
    if 'fg' in L:
        acc = stage.over(acc, stage.warp(L['fg'], 1+(zoom-1)*stage.DEPTH['fg'], (fx+pan*stage.DEPTH['fg'], fy), c))
    acc = np.clip(acc, 0, 1)
    if post_fx: acc = post(acc, **kw)
    return acc


def install():
    cv2.setNumThreads(1)                     # one core per worker process, no thread thrashing
    stage.shot = shot; play.shot = shot
