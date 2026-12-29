"""Biên kịch cho vòng điều phối: kho kịch bản dưới mức thì viết thêm một tập, biên tập tự duyệt.
Thoát 0 = xong (hoặc chưa cần), 75 = hết hạn mức, để sau."""
import sys, pathlib
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path[:0] = [str(_a/'engine'), str(_a)]; break
import quota, writer

if __name__ == '__main__':
    try:
        writer.settle()                     # nháp còn dở từ lần trước
        if writer.due(): writer.run(); writer.settle()
        else: print('chưa cần viết thêm')
    except quota.Paused as e: print(e); sys.exit(75)
