"""Bản thử: tập 1 của 2D_3D (nền, máy quay, lời, giọng, hiệu ứng, phụ đề) với nhân vật 3D thay nhân vật 2D.
python build.py            dựng cả video        python build.py xem 1.5 7 ...   xuất khung xem thử        python build.py bia
python build.py nhap       bản nháp cả video, ghi ở thư mục làm việc (không phải output)"""
import sys, pathlib, importlib.util
HERE = pathlib.Path(__file__).resolve().parent
TWO = HERE.parent.parent/'2D_3D'/'ep01'
sys.path[:0] = [str(TWO), str(TWO.parent)]
spec = importlib.util.spec_from_file_location('build2d', TWO/'build.py'); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)

WORK = pathlib.Path.home()/'tdk_work'/'3D_3D'/'ep02'; WORK.mkdir(parents=True, exist_ok=True)
B.HERE = HERE                                   # scene3d.py của thư mục này: nền cũ + nhân vật 3D
B.P.WORK, B.BG = WORK, WORK/'bg'                 # giọng đã nạp xong từ tập gốc; khung và file tạm để riêng
B.OUT = HERE.parent/'output'/'ep02_FULL.mp4'; B.OUT.parent.mkdir(exist_ok=True)
B.actors_layer = lambda *a: None
B.depth = lambda bg, t: bg                       # không làm mờ phần trên: sẽ mờ mất đầu nhân vật

if __name__ == '__main__':
    if sys.argv[1:] == ['nhap']:
        B.OUT = WORK/'nhap_3D.mp4'; del sys.argv[1:]
    B.main()
