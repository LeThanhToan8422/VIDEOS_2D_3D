"""Vẽ thumbnail riêng cho từng tập bằng nhân vật + nền của series (không cắt từ video).
  python -X utf8 series/tay_du_ky/tools/thumb_art.py [ep01 ep02 ...]
Ra publish/thumbs/<id>.jpg (full 1280x720, short 1080x1920) - cùng tên với bản cắt khung nên thay thế trực tiếp.
SPEC mỗi tập: nền, danh sách nhân vật (hàm, x 0..1 theo bề ngang, cỡ, biểu cảm KINDS), câu móc ngắn."""
import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import paths
import cairo, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import characters as C
from acting import KINDS
import thumbs, publish

BGDIR = paths.SERIES_DIR/'assets'/'backgrounds'
OKEYS = ('eyes', 'mouth', 'brow', 'sweat', 'fang')

# (hàm nhân vật, x, cỡ R trên khung 720 cao, biểu cảm, lật?) ; nhân vật vẽ từ trái sang phải = từ sau ra trước
SPEC = {
 1: dict(bg='temple_morning', hook='XUYÊN KHÔNG?!', chars=[('system_orb', .80, 1.0, 'smug', 0), ('tang', .36, 1.0, 'shock', 0)]),
 2: dict(bg='ngu_hanh_son', hook='KHÔNG CẦN SƯ PHỤ', chars=[('tang', .22, .78, 'panic', 0), ('wukong', .68, 1.0, 'rage', 0)]),
 3: dict(bg='village', hook='TUYỂN NHÂN VIÊN', chars=[('tang', .16, .72, 'smug', 0), ('wukong', .36, .8, 'smug', 0), ('bajie', .72, 1.0, 'scheme', 0)]),
 4: dict(bg='riverbank', hook='CÚ ĐẬP LỊCH SỬ', chars=[('bajie', .2, .8, 'panic', 0), ('satang', .66, 1.0, 'shock', 0)]),
}


def draw_cairo(size, spec, vertical):
    W, H = size; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    base = H/720 if not vertical else H/1500            # cỡ nhân vật theo chiều cao khung
    fy = H*(.88 if not vertical else .74)
    for name, x, sc, kind, flip in spec['chars']:
        fn = getattr(C, name); R = 165*base*sc; e = {k: v for k, v in KINDS[kind].items() if k in OKEYS}
        cx = x*W; cr.save()
        if name == 'system_orb':
            cy = H*(.40 if not vertical else .34); cr.save(); cr.set_source_rgba(0, 0, 0, .0); cr.restore()
            fn(cr, cx, cy, R*.9, e)
        else:
            C.ell(cr, cx, fy+R*.08, R*1.1, R*.16); cr.set_source_rgba(0, 0, 0, .35); cr.fill()      # bóng dưới chân
            fn(cr, cx, fy, R, e)
        cr.restore()
    buf = s.get_data(); a = np.ndarray((H, W, 4), np.uint8, buf).copy()
    a = a[..., [2, 1, 0, 3]]                              # BGRA -> RGBA
    return Image.fromarray(a, 'RGBA')


def backdrop(name, size):
    im = Image.open(BGDIR/f'{name}.png').convert('RGB'); W, H = size
    k = max(W/im.width, H/im.height); im = im.resize((int(im.width*k)+1, int(im.height*k)+1), Image.LANCZOS)
    x0 = (im.width-W)//2; im = im.crop((x0, 0, x0+W, H)) if H == im.height or W/H < 1 else im.crop((0, (im.height-H)//2, W, (im.height-H)//2+H))
    return im.filter(ImageFilter.GaussianBlur(2.2 if W > H else 5))


def hook_text(im, text, vertical):
    d = ImageDraw.Draw(im); W, H = im.size; fs = int(H*(.075 if not vertical else .045)); f = ImageFont.truetype(thumbs.FONT, fs)
    lines = thumbs.wrap(d, text, f, W*.55 if not vertical else W*.85); y = int(H*.045) if not vertical else int(H*.1)
    for ln in lines:
        x = int(W*.035) if not vertical else (W-d.textlength(ln, font=f))/2
        d.text((x+4, y+5), ln, font=f, fill=(0, 0, 0), stroke_width=fs//9, stroke_fill=(0, 0, 0))
        d.text((x, y), ln, font=f, fill=(255, 255, 255), stroke_width=fs//9, stroke_fill=(190, 24, 52)); y += int(fs*1.15)


def art(n, big, k=1):
    sp = SPEC[n]; size = (1280, 720) if big else (1080, 1920)
    bg = backdrop(sp['bg'], size).convert('RGBA')
    ch = draw_cairo(size, sp, not big)
    dim = Image.new('RGBA', size, (14, 6, 30, 70)); bg = Image.alpha_composite(bg, dim)   # nền tối nhẹ cho nhân vật nổi
    im = Image.alpha_composite(bg, ch).convert('RGB'); hook_text(im, sp['hook'], not big)
    name = publish.ep_meta(n)[0]
    tag = f'TẬP {n}' + ('' if big else f' · PHẦN {k}')
    return thumbs.make(im, size, tag, name, big)


def main(eps):
    prev = '--preview' in eps; eps = [e for e in eps if e != '--preview']; od = pathlib.Path(r'C:\Users\as\tdk_work\rv\thumb_art') if prev else thumbs.OUT; od.mkdir(parents=True, exist_ok=True)
    for it in publish.items():
        if eps and it['ep'] not in eps: continue
        if it['n'] not in SPEC: continue
        out = art(it['n'], it['kind'] == 'long', it.get('k', 1)); p = od/f"{it['id']}.jpg"; out.save(p, quality=92); print('ok', p.name)


if __name__ == '__main__':
    main(sys.argv[1:])
