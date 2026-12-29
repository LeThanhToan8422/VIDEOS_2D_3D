"""Khung mẫu một tập: vài khung rải đều mỗi cảnh cho Claude xem trước khi render cả tập.
  python -X utf8 series/tay_du_ky/tools/preview.py ep10      # mã 0 = đã chấm, 75 = hết hạn mức
Ảnh ghép được giữ ở tdk_work/khung_mau/<tập>/ để xem lại."""
import os, sys, pathlib, subprocess, tempfile, shutil, re, json
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path[:0] = [str(_a/'engine'), str(_a)]; break
import paths, visual, quota
from PIL import Image, ImageDraw, ImageFont
from core import config, db, preview

PER_SCENE = 4; SIZE = (640, 360); COLS, ROWS = 3, 3
NOTE = """
Lần này KHÔNG phải video: đây là các khung mẫu rải đều từng cảnh, trích trước khi render. Góc trên trái ghi cảnh và số khung.
Chấm như sẽ đăng đúng những khung này. Khung đầu cảnh đang mờ từ đen lên thì không tính là lỗi."""


def picks(total, k=PER_SCENE):
    """k số khung rải đều, tránh khung đầu và cuối"""
    return sorted({min(total - 1, int(total*(i + .5)/k)) for i in range(k)})


def scene_frames(ep, sc, work):
    d = paths.EPISODES/ep/sc; env = dict(os.environ, TDK_WORK=str(work), PYTHONUTF8='1')
    def build(*a):
        r = subprocess.run([sys.executable, '-X', 'utf8', 'build.py', *a], cwd=d, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=1800,
                           creationflags=getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0))
        if r.returncode: raise RuntimeError(f'{ep} {sc}: build.py {" ".join(a)}: {r.stderr[-300:]}')
        return r.stdout
    total = int(re.match(r'\s*[\d.]+\s+(\d+)', build('info'))[1])
    for n in picks(total):
        build(str(n), str(n + 1))
        got = list(pathlib.Path(work).rglob(f'{sc}/frames/{n:05d}.png'))
        if not got: raise RuntimeError(f'{ep} {sc}: không có khung {n}')
        im = Image.open(got[0]).convert('RGB').resize(SIZE); g = ImageDraw.Draw(im); tag = f'{sc} #{n}'
        g.rectangle([0, 0, 9*len(tag) + 10, 20], fill=(0, 0, 0)); g.text((5, 2), tag, fill=(255, 230, 0), font=ImageFont.load_default(size=15))
        yield im


def pages(images):
    w, h = SIZE
    for i in range(0, len(images), COLS*ROWS):
        page = Image.new('RGB', (w*COLS + 4*(COLS - 1), h*ROWS + 4*(ROWS - 1)), (255, 0, 255))
        for k, im in enumerate(images[i:i + COLS*ROWS]): page.paste(im, ((k % COLS)*(w + 4), (k // COLS)*(h + 4)))
        yield page


def main(ep):
    quota.guard()
    pipe = preview.settings(paths.ROOT, paths.SERIES); mark = preview.stamp(paths.ROOT, pipe['preview_inputs'], ep)
    scenes = sorted(f.parent.name for f in (paths.EPISODES/ep).glob('scene*/build.py'))
    if not scenes: raise RuntimeError(f'{ep}: chưa có cảnh')
    keep = paths.WORK.parent/'khung_mau'/ep; shutil.rmtree(keep, ignore_errors=True); keep.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=paths.WORK.parent, ignore_cleanup_errors=True) as work:     # không trộn vào khung của lượt render thật
        images = [im for sc in scenes for im in scene_frames(ep, sc, work)]
    sheets = list(pages(images))
    for i, p in enumerate(sheets, 1): p.save(keep/f'{i}.jpg', quality=88)
    out = visual.send(visual.RULES + NOTE, sheets); found = re.search(r'\{.*\}', out, re.S)
    j = json.loads(found[0]) if found else {}
    if not isinstance(j.get('diem'), (int, float)): raise RuntimeError(f'Claude không chấm được: {out[-200:]}')
    loi = j.get('loi') or []; con = db.connect()
    ok = j['diem'] >= config.get(con, 'quality.pass') and not any(x.get('muc_do') == 'nang' for x in loi)
    preview.record(con, f'{paths.SERIES}:{ep}', mark, ok, j['diem'], loi, visual.MODEL)
    print(ep, f'{len(images)} khung, điểm {j["diem"]}', 'ĐẠT' if ok else 'KHÔNG ĐẠT')
    for x in loi: print('  ', x.get('muc_do'), x.get('khung'), '-', x.get('mo_ta'))


if __name__ == '__main__':
    try: main(sys.argv[1])
    except quota.Paused as e: print(e); sys.exit(75)
