"""Chấm mù: trộn khung của mình với khung kênh mẫu, người chấm không biết khung nào của ai.
Đạt khi điểm trung bình của mình bằng hoặc cao hơn kênh mẫu. Dùng cho mọi series.

  python engine/blind.py to <thư mục ra> --mau <thư mục khung nguồn 1> <nguồn 2> <nguồn 3> --minh <thư mục khung>
  python engine/blind.py chot <khoa.json> <diem.json>      diem.json = [[điểm người 1...], [điểm người 2...]]

Mỗi thư mục chỉ chứa khung CÓ NHÂN VẬT (ảnh .jpg/.png, đã cắt đúng một khung). Phụ đề xóa bằng --phu-de-mau y0:y1,
--phu-de-minh y0:y1 (tỉ lệ chiều cao)."""
import argparse, json, pathlib, random, sys

MIN_SOURCES, MIN_FRAMES, MIN_RATERS = 3, 12, 2
CELL, CELL_WIDE = (240, 426), (426, 240)          # ô khung dọc và ô khung ngang


def frames(folder):
    return sorted(p for p in pathlib.Path(folder).iterdir() if p.suffix.lower() in ('.jpg', '.png'))


def spread(items, n):
    """n phần tử rải đều, không lựa tay"""
    return [items[round(i*(len(items)-1)/max(1, n-1))] for i in range(min(n, len(items)))]


def _clean(path, band, size):
    import numpy as np, cv2
    from PIL import Image
    im = Image.open(path).convert('RGB').resize(size, Image.LANCZOS)
    if not band: return im
    a = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR); m = np.zeros(a.shape[:2], np.uint8)
    w, h = size; y0, y1 = int(band[0]*h), int(band[1]*h); x0, x1 = w//8, w-w//8
    m[y0:y1, x0:x1] = (a[y0:y1, x0:x1].min(axis=2) > 205).astype(np.uint8)*255
    a = cv2.inpaint(a, cv2.dilate(m, np.ones((7, 7), np.uint8)), 5, cv2.INPAINT_TELEA)
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))


def sheet(out, ref_dirs, our_dir, ref_band=None, our_band=None, seed=None, n=21):
    from PIL import Image, ImageDraw, ImageFont
    if len(ref_dirs) < MIN_SOURCES: raise SystemExit(f'cần khung từ ít nhất {MIN_SOURCES} video mẫu')
    ours = frames(our_dir)
    per = -(-n//len(ref_dirs))
    ref = [p for d in ref_dirs for p in spread(frames(d), per)]
    n = min(n, len(ours), len(ref))
    if n < MIN_FRAMES: raise SystemExit(f'mỗi bên cần ít nhất {MIN_FRAMES} khung, đang có {n}')
    items = [('mau', p) for p in spread(ref, n)]+[('minh', p) for p in spread(ours, n)]
    random.Random(seed).shuffle(items)
    wide = {Image.open(p).width > Image.open(p).height for _, p in items}      # theo khung thật, không ép méo
    if len(wide) > 1: raise SystemExit('khung ngang và khung dọc lẫn nhau: hai bên phải cùng một chiều')
    cell = CELL_WIDE if wide.pop() else CELL
    cols = 4 if cell == CELL_WIDE else 7; rows = (len(items)+cols-1)//cols; cw, ch = cell
    img = Image.new('RGB', (cols*(cw+8), rows*(ch+40))); d = ImageDraw.Draw(img); font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 28)
    for i, (who, p) in enumerate(items):
        x, y = (i % cols)*(cw+8), (i//cols)*(ch+40)
        d.text((x+100, y+4), str(i+1), font=font, fill=(255, 255, 255))
        img.paste(_clean(p, ref_band if who == 'mau' else our_band, cell), (x, y+40))
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    img.save(out/'sheet.jpg', quality=93)
    key = out.parent/(out.name+'.khoa.json')                  # khóa nằm ngoài thư mục đưa cho người chấm
    key.write_text(json.dumps([[w, str(p)] for w, p in items]), 'utf-8')
    return out/'sheet.jpg', key


def verdict(key, scores):
    """key: [[ai, khung]], scores: mỗi người chấm một danh sách điểm theo thứ tự khung"""
    who = [k[0] for k in key]
    if len(scores) < MIN_RATERS: raise ValueError(f'cần ít nhất {MIN_RATERS} người chấm')
    for s in scores:
        if len(s) != len(who) or not all(isinstance(v, (int, float)) and 0 <= v <= 10 for v in s):
            raise ValueError('bảng điểm sai số khung hoặc điểm ngoài 0..10')
    if min(who.count('mau'), who.count('minh')) < MIN_FRAMES: raise ValueError('thiếu khung để so')
    mean = {g: sum(s[i] for s in scores for i, w in enumerate(who) if w == g)/(len(scores)*who.count(g)) for g in ('mau', 'minh')}
    return dict(minh=round(mean['minh'], 2), mau=round(mean['mau'], 2), dat=mean['minh'] >= mean['mau'], nguoi_cham=len(scores), khung=who.count('minh'))


def main(argv=None):
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('to'); a.add_argument('out'); a.add_argument('--mau', nargs='+', required=True); a.add_argument('--minh', required=True)
    a.add_argument('--phu-de-mau'); a.add_argument('--phu-de-minh'); a.add_argument('--hat', type=int)
    b = sub.add_parser('chot'); b.add_argument('khoa'); b.add_argument('diem')
    x = ap.parse_args(argv)
    if x.cmd == 'to':
        band = lambda s: tuple(float(v) for v in s.split(':')) if s else None
        print(*sheet(x.out, x.mau, x.minh, band(x.phu_de_mau), band(x.phu_de_minh), x.hat), sep='\n')
        return 0
    v = verdict(json.loads(pathlib.Path(x.khoa).read_text('utf-8')), json.loads(pathlib.Path(x.diem).read_text('utf-8')))
    print(json.dumps(v, ensure_ascii=False))
    return 0 if v['dat'] else 1


if __name__ == '__main__': sys.exit(main())
