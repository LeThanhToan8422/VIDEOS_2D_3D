"""Đăng các series lên YouTube + Facebook + TikTok (chung một kênh). Phần lõi ở core/publishing/; cấu hình kênh ở series/kenh.json,
lịch theo thứ ở series/lich_dang.json, nội dung từng series ở khối "dang" trong series.json.

Luồng: máy bạn `push` (video -> GitHub Release, ghi publish/manifest.json) -> GitHub Actions chạy `run --one-ep --go` mỗi ngày.
Khóa (git bỏ qua): secrets/youtube.json, secrets/buffer.json, secrets/github.json. Trên Actions được ghi từ GitHub Secrets.

  python -X utf8 series/tay_du_ky/tools/publish.py plan                    # tập/Shorts đã render + trạng thái từng nền tảng
  python -X utf8 series/tay_du_ky/tools/publish.py push                    # tải video lên Release (chạy lại được)
  python -X utf8 series/tay_du_ky/tools/publish.py auth                    # cấp quyền YouTube (mở trình duyệt; CHỌN ĐÚNG KÊNH)
  python -X utf8 series/tay_du_ky/tools/publish.py run --one-ep [--go]     # không có --go = chạy thử, không gửi gì
"""
import sys, pathlib, argparse
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path[:0] = [str(_a/'engine'), str(_a)]; break
import paths
from core.publishing import channel as _ch, media as _media, youtube as _yt, buffer as _buffer, engine as _engine
from core.publishing.channel import VN, jload, jsave, secret, series_of, all_series, week, last_day, booked_day, pending, first_free, order, when, START_DAY
from core.publishing.media import REPO, TAG, gh, asset_name, asset_url
from core.publishing.youtube import token as yt_token, check_channel as yt_check

# các tên dưới đây là của series đang chạy (các công cụ khác dùng)
PUB = paths.SERIES_DIR/'publish'; PUB.mkdir(exist_ok=True)
STATE = PUB/'state.json'; MANIFEST = PUB/'manifest.json'


def ep_meta(n, se=None): return _ch.ep_meta(n, se or series_of())
def items(se=None): return _ch.items(se or series_of())
def manifest(se=None): return (se or series_of()).manifest()
def local(rel, se=None): return (se or series_of()).dir/rel
def ensure(rel, se=None): return _media.ensure(rel, se or series_of())


def cmd_plan(a):
    for se in all_series():
        st = se.state(); man = se.manifest(); its = _ch.items(se)
        print(f"== {se.name} ({'được tự đăng' if se.ok else 'CHƯA duyệt, không đăng'}), {len(its)} bài")
        for it in its:
            s = st.get(it['id'], {}); ok = local(it['file'], se).exists(); inm = it['file'] in man
            print(f"{it['id']:10} {it['kind']:5} file={'có' if ok else '-'} release={'có' if inm else '-'}  " + ' '.join(f"{p}={s.get(p, {}).get('state', '-')}" for p in ('youtube', 'facebook', 'tiktok')) + f"  {it['title'][:60]}")


def cmd_push(a):
    """chỉ đẩy tập đã qua hard gate kỹ thuật; không chỉ rõ tập thì mọi tập còn file đều được kiểm"""
    from core import db, pipeline
    se = series_of(a.series); eps = a.ep or sorted({f.name[:4] for f in (se.dir/'output').glob('ep??_FULL.mp4')})
    con = db.connect()
    try: results = {ep: pipeline.gate(con, se.id, ep) for ep in eps}
    finally: con.close()
    good = [ep for ep, bad in results.items() if not bad]
    if good: _media.push(se, good, a.dry)
    failed = [x for bad in results.values() for x in bad]
    if failed: sys.exit('KHÔNG đẩy (chưa qua kiểm tra kỹ thuật):\n' + '\n'.join(failed))


def cmd_run(a): _engine.run(a.platforms, go=a.go, one_day_ahead=a.one_ep, at=a.at, local_ok=a.local)


def cmd_thumbs(a):
    """đặt thumbnail cho các video đã tải lên YouTube"""
    se = series_of(a.series); st = se.state(); tok = yt_token()
    for it in _ch.items(se):
        y = st.get(it['id'], {}).get('youtube', {})
        if y.get('id') and (not a.ep or it['ep'] in a.ep):
            y['thumb'] = _yt.thumb(tok, y['id'], it['id'], se); print(it['id'], y['thumb'])
    se.save('state.json', st)


def cmd_check(a):
    bad = []
    for se in all_series():
        if se.state(): bad += _buffer.check(se)
    if bad: sys.exit('BÀI CHƯA LÊN:\n' + '\n'.join(bad))


def cmd_auth(a):
    import http.server, urllib.parse, webbrowser, requests
    s = secret('youtube'); got = {}; channel = _ch.CFG['youtube_channel']
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            got.update({k: v[0] for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).items()})
            self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.end_headers(); self.wfile.write('Xong, quay lại cửa sổ lệnh.'.encode())
        def log_message(self, *x): pass
    srv = http.server.HTTPServer(('127.0.0.1', 8765), H)
    url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode({'client_id': s['client_id'], 'redirect_uri': 'http://127.0.0.1:8765', 'response_type': 'code',
          'access_type': 'offline', 'prompt': 'consent', 'scope': 'https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/yt-analytics.readonly https://www.googleapis.com/auth/youtube.force-ssl'})
    print(f'Mở trình duyệt; CHỌN ĐÚNG KÊNH "{channel}".'); webbrowser.open(url)
    while 'code' not in got and 'error' not in got: srv.handle_request()
    if 'error' in got: raise SystemExit('Google trả lỗi: ' + got['error'])
    r = requests.post('https://oauth2.googleapis.com/token', data={'code': got['code'], 'client_id': s['client_id'], 'client_secret': s['client_secret'],
                      'redirect_uri': 'http://127.0.0.1:8765', 'grant_type': 'authorization_code'}, timeout=60); r.raise_for_status()
    j = r.json(); yt_check(j['access_token'])   # sai kênh thì dừng TRƯỚC khi ghi đè token đang dùng
    s['refresh_token'] = j['refresh_token']; jsave(_ch.SEC/'youtube.json', s); print('Đã lưu refresh_token.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('plan'); sp.add_parser('auth'); sp.add_parser('check'); p = sp.add_parser('push'); p.add_argument('--dry', action='store_true'); p.add_argument('--ep', nargs='*', help='chỉ các tập này, vd ep01'); p.add_argument('--series', help='mã series')
    th = sp.add_parser('thumbs'); th.add_argument('--ep', nargs='*'); th.add_argument('--series')
    r = sp.add_parser('run'); r.add_argument('--one-ep', action='store_true'); r.add_argument('--go', action='store_true'); r.add_argument('--local', action='store_true', help='cho phép --go ngoài GitHub Actions')
    r.add_argument('--at', help='ép giờ đăng (giờ VN), vd 2026-12-24T16:00, cho mọi bài của lượt chạy này'); r.add_argument('--platforms', nargs='+', default=['youtube', 'facebook', 'tiktok'])
    a = ap.parse_args(); {'plan': cmd_plan, 'push': cmd_push, 'auth': cmd_auth, 'run': cmd_run, 'thumbs': cmd_thumbs, 'check': cmd_check}[a.cmd](a)
