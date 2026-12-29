"""Đường dẫn chung và sys.path cho các script trong studio/. File tạm nặng ghi ra WORK/<series mặc định>, ngoài repo."""
import os, sys, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
SERIES = json.loads((ROOT/'series'/'kenh.json').read_text('utf-8'))['default_series']
WORK = pathlib.Path(os.environ.get('STUDIO_WORK', str(pathlib.Path.home()/'tdk_work')))/SERIES   # frames, scratch
if str(ROOT/'engine') not in sys.path: sys.path.insert(0, str(ROOT/'engine'))
