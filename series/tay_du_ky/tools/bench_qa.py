"""Chấm người kiểm hình bằng 4 bộ khung mẫu ep10 đã biết kết quả (3 bản còn lỗi, 1 bản đạt). TỐN 4 lượt gọi Claude.
  python -X utf8 series/tay_du_ky/tools/bench_qa.py"""
import json, pathlib, re, sys
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path[:0] = [str(_a/'engine'), str(_a)]; break
import paths, preview, visual
from PIL import Image
from core import bench, db

SETS = {'ep10_truoc_sua': False, 'ep10_sua_lan1': False, 'ep10_sua_lan2': False, 'ep10': True}


def judge(folder):
    pages = [Image.open(f).convert('RGB') for f in sorted(folder.glob('*.jpg'))]
    if not pages: raise FileNotFoundError(f'không có ảnh trong {folder}')
    out = json.loads(re.search(r'\{.*\}', visual.send(visual.RULES + preview.NOTE, pages), re.S)[0])
    return out['diem'] >= visual.PASS and not any(x.get('muc_do') == 'nang' for x in out['loi'])


if __name__ == '__main__':
    root = paths.WORK.parent/'khung_mau'
    r = bench.run(db.connect(), 'qa.visual', visual.MODEL, [(n, root/n, ok) for n, ok in SETS.items()], judge)
    print(f"đúng {r['score']*100:.0f}% | lỗi {r['errors']} | {r['verdict']}"); [print(' ', d) for d in r['detail']]
