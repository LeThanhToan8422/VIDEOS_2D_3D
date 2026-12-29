"""Tạo thumbnail cho từng video đã render: lấy 1 khung từ chính video + dải tên tập.
  python -X utf8 series/tay_du_ky/tools/thumbs.py [ep01 ep02 ...]   (không đối số = mọi tập đã render)
Ra: series/tay_du_ky/publish/thumbs/<id>.jpg  (full 1280x720; short 1080x1920). Id trùng id trong publish.py (ep01-full, ep01-s1 ...)."""
import sys, pathlib, re
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import paths
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import publish

OUT = publish.PUB / 'thumbs'; OUT.mkdir(parents=True, exist_ok=True)
FONT = r'C:\Windows\Fonts\verdanab.ttf'
FRAC = {'ep02-full': .6}   # khung riêng khi khung mặc định bị che (HUD...)


def pick_frame(path, frac):
    """lấy khung quanh frac của video; trong vài khung lân cận chọn khung nhiều chi tiết/màu nhất (tránh khung đen/mờ)"""
    cap = cv2.VideoCapture(str(path)); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); best, bs = None, -1
    for d in (-.02, -.01, 0, .01, .02):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * min(.95, max(.02, frac + d)))); ok, f = cap.read()
        if not ok: continue
        sc = cv2.Laplacian(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var() + f.std() * 5
        if sc > bs: best, bs = f, sc
    cap.release()
    return Image.fromarray(cv2.cvtColor(best, cv2.COLOR_BGR2RGB))


def wrap(d, text, font, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]


def balanced(d, text, font, maxw):
    """như wrap nhưng các dòng dài gần bằng nhau, không rớt một chữ xuống dòng riêng"""
    lines = wrap(d, text, font, maxw)
    w = maxw
    while len(lines) > 1 and w > maxw * .5:
        w -= maxw * .02; narrower = wrap(d, text, font, w)
        if len(narrower) != len(lines) or any(d.textlength(ln, font=font) > maxw for ln in narrower): break
        lines = narrower
    return lines


def make(im, size, tag, title, big):
    W, H = size; im = im.resize(size, Image.LANCZOS).convert('RGBA')
    band_h = int(H * (.34 if big else .22)); ov = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(band_h):                                      # dải tối chuyển dần từ dưới lên
        a = int(235 * min(1, (y / band_h) * 1.6)) if False else int(235 * (1 - (y / band_h) ** 2.2))
        d.line([(0, H - y), (W, H - y)], fill=(18, 6, 32, a))
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    fs = int(H * (.095 if big else .042)); f = ImageFont.truetype(FONT, fs); fm = ImageFont.truetype(FONT, int(fs * .55))
    lines = wrap(d, title.upper(), f, W * .9)[:3]
    while len(lines) * fs * 1.12 > band_h * .8 and fs > 20:
        fs = int(fs * .9); f = ImageFont.truetype(FONT, fs); lines = wrap(d, title.upper(), f, W * .9)[:3]
    if len(lines) < 3: lines = balanced(d, title.upper(), f, W * .9)
    y = H - int(H * .04) - len(lines) * int(fs * 1.12)
    for ln in lines:
        x = (W - d.textlength(ln, font=f)) / 2
        d.text((x, y), ln, font=f, fill=(255, 214, 61), stroke_width=max(3, fs // 12), stroke_fill=(30, 8, 20)); y += int(fs * 1.12)
    tw = d.textlength(tag, font=fm); pad = int(fm.size * .5); bx, by = int(W - tw - 2 * pad - W * .03), int(H * .04)   # nhãn "TẬP n" góc trái trên
    d.rounded_rectangle([bx, by, bx + tw + 2 * pad, by + fm.size + pad], radius=pad, fill=(214, 40, 70))
    d.text((bx + pad, by + pad // 2 - 2), tag, font=fm, fill=(255, 255, 255))
    return im.convert('RGB')


def main(eps):
    for it in publish.items():
        if eps and it['ep'] not in eps: continue
        f = publish.local(it['file'])
        if not f.exists(): continue
        name = publish.ep_meta(it['n'])[0]; big = it['kind'] == 'long'
        im = pick_frame(f, FRAC.get(it['id'], .2 if big else .5))
        out = make(im, (1280, 720) if big else (1080, 1920), f"TẬP {it['n']}" + ('' if big else f" · PHẦN {it['k']}"), name, big)
        p = OUT / f"{it['id']}.jpg"; out.save(p, quality=90); print('ok', p.name, p.stat().st_size // 1000, 'KB')


if __name__ == '__main__':
    main(sys.argv[1:])
