"""Chuyển cảnh và hiệu ứng 2D dùng chung của series, vẽ lên khung đã dựng (PIL).
chuyen(truoc, sau, k, kieu): k chạy 0→1 quanh điểm cắt. vet_toc / va_cham / mo_hoi / so_bat: hiệu ứng trong cảnh."""
import math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

INK = (27, 19, 98)
DAI = .30                                                # độ dài một chuyển cảnh (giây)

def _np(im): return np.asarray(im.convert('RGB'))

def _nhoe(a, dai):
    dai = int(dai) | 1
    return cv2.blur(a, (dai, 1)) if dai > 1 else a

def _phong(a, z):
    h, w = a.shape[:2]
    return cv2.warpAffine(a, cv2.getRotationMatrix2D((w/2, h/2), 0, z), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def chuyen(truoc, sau, k, kieu='lia'):
    """truoc: khung cuối cảnh cũ, sau: khung đang chạy của cảnh mới"""
    k = max(0.0, min(1.0, k)); e = k*k*(3-2*k); m = math.sin(math.pi*k)
    a, b = _np(truoc), _np(sau); w, h = a.shape[1], a.shape[0]
    if kieu == 'lia':                                    # lia nhanh: cả hai trượt ngang, nhoè
        x = int(w*e); im = np.concatenate((a, b), axis=1)[:, x:x+w]
        return Image.fromarray(_nhoe(im, 190*m))
    if kieu == 'phong':                                  # phóng giật vào rồi bung ra cảnh mới
        im = _phong(a, 1+.7*e) if k < .5 else _phong(b, 1+.7*(1-e))
        return Image.fromarray(cv2.addWeighted(im, 1-.35*m, np.full_like(im, 255), .35*m, 0))
    if kieu == 'tron':                                   # khép tròn vào giữa rồi mở ra
        im = (a if k < .5 else b).copy(); r = int(math.hypot(w, h)/2*abs(1-2*k))
        che = np.zeros((h, w), np.uint8); cv2.circle(che, (w//2, h//2), r, 255, -1); im[che == 0] = INK
        return Image.fromarray(im)
    return Image.fromarray(b)

def vet_toc(im, k, tam=None, mau=(255, 255, 255), so=46):
    """vệt tốc độ hướng tâm: cú bay, cú bất ngờ"""
    d = ImageDraw.Draw(im, 'RGBA'); W, H = im.size; cx, cy = tam or (W/2, H/2); rnd = random.Random(int(k*24))
    R = math.hypot(W, H)
    for i in range(so):
        g = rnd.uniform(0, 2*math.pi); r0 = R*rnd.uniform(.34, .46); rong = rnd.uniform(.006, .016)
        d.polygon([(cx+math.cos(g)*r0, cy+math.sin(g)*r0), (cx+math.cos(g-rong)*R, cy+math.sin(g-rong)*R), (cx+math.cos(g+rong)*R, cy+math.sin(g+rong)*R)], fill=mau+(150,))
    return im

def va_cham(im, k, x, y, r=170):
    """ngôi sao va chạm nổ ra rồi tắt, kèm rung khung"""
    if not 0 <= k < 1: return im
    lac = int((1-k)*18); a = _np(im)
    if lac: a = np.roll(a, (int(math.sin(k*60)*lac), int(math.cos(k*47)*lac)), axis=(0, 1))
    im = Image.fromarray(a.copy()); d = ImageDraw.Draw(im); R = r*(.55+.6*min(1, k*3))*(1 if k < .6 else (1-k)/.4)
    if R > 8:
        pts = [(x+(R if i % 2 == 0 else R*.45)*math.cos(i*math.pi/10), y+(R if i % 2 == 0 else R*.45)*math.sin(i*math.pi/10)) for i in range(20)]
        d.polygon(pts, fill=(255, 225, 74), outline=INK, width=9)
    return im

def vi_tri_so(rong_khung):
    """chỗ bật số tăng/giảm: ngay dưới bảng số góc trên trái, không bao giờ đè lên mặt ở giữa khung"""
    return (237, 250) if rong_khung >= 1080 else (rong_khung*.22, 250)
