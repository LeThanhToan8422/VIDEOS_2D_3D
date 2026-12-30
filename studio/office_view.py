"""Mở văn phòng: chỉ xem, mọi nút ra lệnh bị từ chối. Ngoại lệ: khung chat với Sếp (core/chat.py) và các phiên Claude Code làm video
mà Sếp mở theo yêu cầu (core/maker.py), chạy khi văn phòng đang mở.
  python -X utf8 studio/office_view.py      rồi mở http://127.0.0.1:8791
"""
import http.server, json, pathlib, secrets, sys, threading, urllib.parse
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path[:0] = [str(_a/'engine'), str(_a)]; break
import office_state
from core import chat, maker

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = {f'/office/{n}': HERE/'office'/n for n in ('three.min.js', 'kit.js')}

PORT = 8791
TOKEN = secrets.token_urlsafe(24)       # mỗi lần mở một mã; chỉ trang do máy chủ này trả mới biết
CHAT = chat.Chat()


class Viewer(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def mine(self):
        """đúng địa chỉ của máy chủ này (chặn trang web khác trỏ tên miền về 127.0.0.1, hoặc gửi lệnh chéo trang)"""
        hosts = {f'{h}:{self.server.server_address[1]}' for h in ('127.0.0.1', 'localhost')}
        origin = self.headers.get('Origin')
        return self.headers.get('Host') in hosts and (origin is None or origin in {f'http://{h}' for h in hosts})

    def reply(self, body, ctype='application/json; charset=utf-8'):
        self.send_response(200); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body)))
        self.send_header('X-Frame-Options', 'DENY'); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)

    def allowed(self): return self.mine() and secrets.compare_digest(self.headers.get('X-Chill-Token', ''), TOKEN)

    def do_GET(self):
        if not self.mine(): return self.send_error(403)
        path = urllib.parse.urlparse(self.path).path
        if path in ('/', '/office3d'):
            tag = f'<script src="/chat.js" data-token="{TOKEN}"></script>\n</body>'
            return self.reply((HERE/'office3d.html').read_text('utf-8').replace('</body>', tag).encode(), 'text/html; charset=utf-8')
        if path == '/chat.js': return self.reply((HERE/'chat.js').read_bytes(), 'text/javascript; charset=utf-8')
        if path == '/meetings':
            if not self.allowed(): return self.send_error(403)
            return self.reply(json.dumps(CHAT.meetings(), ensure_ascii=False).encode())
        if path == '/chat':
            if not self.allowed(): return self.send_error(403)
            return self.reply(json.dumps(CHAT.view(), ensure_ascii=False).encode())
        if path in ASSETS: return self.reply(ASSETS[path].read_bytes(), 'text/javascript; charset=utf-8')
        if path == '/api/state': return self.reply(json.dumps(office_state.state(), ensure_ascii=False).encode())
        if path == '/api/work': return self.reply(json.dumps(office_state.work(), ensure_ascii=False).encode())
        self.send_error(404)

    def do_POST(self):
        try: size = int(self.headers.get('Content-Length', 0))
        except ValueError: return self.send_error(400)
        if not 0 <= size <= 64_000: return self.send_error(413)
        body = self.rfile.read(size)                 # đọc hết trước khi từ chối, không thì Windows cắt kết nối
        if urllib.parse.urlparse(self.path).path != '/chat' or not self.allowed() or self.headers.get('Content-Type') != 'application/json': return self.send_error(403)
        try:
            q = json.loads(body)
            error = (None if CHAT.reset() else 'Sếp đang trả lời') if q.get('reset') else CHAT.send(str(q.get('text', '')))
        except (ValueError, AttributeError): return self.send_error(400)
        self.reply(json.dumps(dict(CHAT.view(), error=error), ensure_ascii=False).encode())


if __name__ == '__main__':
    print(f'Văn phòng: http://127.0.0.1:{PORT}', flush=True)
    server = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), Viewer)      # cổng bận thì dừng ở đây, không mở thêm vòng làm video
    threading.Thread(target=maker.serve, args=(CHAT.db_path, lambda text: CHAT.say('sep', 'Phiên làm video: ' + text)), daemon=True).start()
    server.serve_forever()
