"""Mở văn phòng CHỈ ĐỂ XEM: không chạy việc tự động nào, mọi nút ra lệnh bị từ chối.
  python -X utf8 series/tay_du_ky/tools/office_view.py      rồi mở http://127.0.0.1:8791
(control.py là bản điều khiển đầy đủ: nó bật cả tự đăng, viết kịch bản, render.)"""
import http.server, pathlib, sys
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import control

PORT = 8791


class Viewer(control.Handler):
    def do_POST(self): self.send_error(403)


if __name__ == '__main__':
    print(f'Văn phòng (chỉ xem): http://127.0.0.1:{PORT}', flush=True)
    http.server.ThreadingHTTPServer(('127.0.0.1', PORT), Viewer).serve_forever()
