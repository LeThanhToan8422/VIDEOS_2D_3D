"""Tự khởi động cùng Windows: một file .bat trong thư mục Startup. Chỉ `on` mới tạo; `off` chỉ xoá file do chính mình tạo.
Khi bật, máy sẽ tự chạy: vòng điều phối (đăng nhập vào là chạy, gồm việc định kỳ), vòng render, và văn phòng chỉ xem."""
import os, pathlib, sys

NAME = 'minchill_2.bat'
MARK = 'rem MIN CHILL 2.0 autostart'
ROOT = pathlib.Path(__file__).resolve().parents[1]


def folder(): return pathlib.Path(os.environ['APPDATA'])/'Microsoft/Windows/Start Menu/Programs/Startup'


def script(root=ROOT, python=sys.executable):
    run = lambda title, args: f'start "{title}" /min "{python}" -X utf8 {args}'
    return '\r\n'.join(['@echo off', MARK, f'cd /d "{root}"', run('minchill-dieu-phoi', '-m core.cli run'),
                        run('minchill-render', r'series\tay_du_ky\tools\render_queue.py'), run('minchill-van-phong', r'series\tay_du_ky\tools\office_view.py'), ''])


def on(where=None):
    f = pathlib.Path(where or folder())/NAME; f.write_bytes(script().encode('utf-8')); return f


def off(where=None):
    f = pathlib.Path(where or folder())/NAME
    if f.exists() and MARK in f.read_text('utf-8', 'replace'): f.unlink(); return True
    return False


def status(where=None): return (pathlib.Path(where or folder())/NAME).exists()
