"""Bảng dáng, góc quay và ánh sáng của dàn nhân vật: python thu_dang.py <thư mục nền phố>"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; S3 = HERE.parents[1]; sys.path.insert(0, str(S3))
import cairo, json
import nhan_vat as NV, ghep as G

OUT = S3/'output'


def sheet(name, cols, items, cw=300, ch=420):
    rows = (len(items)+cols-1)//cols
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, cw*cols, ch*rows); cr = cairo.Context(s); cr.set_source_rgb(.55, .80, .93); cr.paint()
    for i, (label, who, kw) in enumerate(items):
        x, y = (i % cols)*cw, (i//cols)*ch
        cr.save(); cr.translate(x+cw/2, y+ch-48); cr.scale(3.0, 3.0); NV.draw(cr, who, kw.pop('t', 1.0), **kw); cr.restore()
        cr.set_source_rgb(.1, .07, .1); cr.select_font_face('Arial', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(24)
        e = cr.text_extents(label); cr.move_to(x+cw/2-e.width/2, y+ch-14); cr.show_text(label)
    s.write_to_png(str(OUT/name))


sheet('thu_nv_dang.png', 6, [(l, w, dict(pose=p, turn=tn, expr=e, t=tm)) for l, w, p, tn, e, tm in (
    ('đứng', 'be', 'dung', 0, 'vui', 1.0), ('quay 3/4 phải', 'be', 'dung', .8, 'vui', 1.0), ('quay 3/4 trái', 'be', 'dung', -.8, 'ranh', 1.0), ('ngồi', 'be', 'ngoi', 0, 'buon', 1.0), ('đi', 'be', 'di', .8, 'vui', .25), ('chạy', 'be', 'chay', .8, 'so', .16),
    ('mẹ đứng', 'me', 'dung', 0, 'thuong', 1.0), ('mẹ quay', 'me', 'dung', -.8, 'thuong', 1.0), ('Khang đi', 'khang', 'di', -.8, 'ranh', .7), ('Na chạy', 'na', 'chay', .8, 'cuoito', .4), ('cô giáo chỉ', 'co', 'chi', .6, 'vui', 1.0), ('mừng', 'na', 'mung', 0, 'cuoito', 1.2))])

# cùng một người dưới bốn ánh sáng, trên cùng một nền phố
if len(sys.argv) > 1:
    from PIL import Image, ImageDraw
    cu = json.loads((HERE/'goc.json').read_text()); bg, fr = G.load(sys.argv[1], 'rong'); tiles = []
    for anh, tint in (('bep', (1, 1, 1)), ('pho', (1, 1, 1)), ('chieu', (1.0, .80, .72)), ('dem', (.34, .42, .72))):
        b = bg*G.np.array(tint, G.np.float32)
        a = G.compose(b, fr, cu['rong'], 1.0, [dict(who='be', pos=(1.5, -1.6, 0), h=2.5, pose='dung', expr='vui'), dict(who='me', pos=(-1.6, -1.6, 0), h=2.9, pose='dung', expr='thuong', turn=.5)], anh)
        tiles.append(G.to_image(a).crop((300, 300, 1620, 1080)).resize((660, 390)))
    out = Image.new('RGB', (1320, 780))
    for i, im in enumerate(tiles):
        d = ImageDraw.Draw(im); d.rectangle((0, 0, 90, 26), fill=(0, 0, 0)); d.text((10, 7), ('bep', 'pho', 'chieu', 'dem')[i], fill=(255, 255, 255))
        out.paste(im, ((i % 2)*660, (i//2)*390))
    out.save(OUT/'thu_nv_anhsang.jpg', quality=93)
