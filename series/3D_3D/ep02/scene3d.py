"""Nền 3D của tập 1 bên 2D_3D, thêm nhân vật 3D đứng đúng chỗ nhân vật 2D (chạy trong Blender, cùng tham số)."""
import sys, pathlib, runpy
HERE = pathlib.Path(__file__).resolve().parent
TWO = HERE.parent.parent/'2D_3D'/'ep01'
sys.path[:0] = [str(HERE), str(HERE.parent), str(TWO)]
import plan as P
import actors3d
P.HOOKS = [actors3d.update]
runpy.run_path(str(TWO/'scene3d.py'), run_name='__main__')
