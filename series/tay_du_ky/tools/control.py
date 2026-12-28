"""Trung tâm điều khiển trên máy: bấm start.bat -> chạy hàng chờ render + trang web theo dõi/duyệt tại http://127.0.0.1:8770

  python -X utf8 series/tay_du_ky/tools/control.py [--no-render] [--no-browser]
Không gọi AI. Chỉ đăng khi bạn bấm "Duyệt & đăng". Hàng chờ render chạy ở cửa sổ riêng nên đóng trung tâm không làm hỏng render.
"""
import sys, pathlib, os, json, html, re, time, shutil, argparse, subprocess, threading, secrets, tempfile, webbrowser, collections, urllib.parse
import http.server
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths, dashboard, weekly, autopub, writer

ROOT = paths.ROOT; SD = paths.SERIES_DIR; TOOLS = SD/'tools'; PUB = SD/'publish'; WORK = paths.WORK.parent
PORT = 8770; TOKEN = secrets.token_hex(16); LOG = collections.deque(maxlen=40); JOB = {'name': None}; LOCK = threading.Lock()


# ---------------------------------------------------------------- render
def rendering():
    r = subprocess.run(['powershell', '-NoProfile', '-Command', "@(Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | "
                        "Where-Object {$_.CommandLine -match 'render_queue\\.py|run_ep\\.py'}).Count"], capture_output=True, text=True)
    return r.stdout.strip() not in ('', '0')


def render_start():
    (WORK/'queue.stop').unlink(missing_ok=True)
    if rendering(): return 'Render đang chạy sẵn, không mở thêm.'
    if not (WORK/'render_queue.py').exists(): return f'Không thấy {WORK/"render_queue.py"}.'
    subprocess.Popen([sys.executable, str(WORK/'render_queue.py')], cwd=str(WORK), creationflags=subprocess.CREATE_NEW_CONSOLE)
    return 'Đã mở hàng chờ render (cửa sổ riêng).'


def render_stop():
    (WORK/'queue.stop').write_text('stop'); return 'Sẽ dừng sau khi render xong tập đang làm.'


NOAUTO = WORK/'noauto.flag'; RESTARTS = collections.deque(maxlen=3)


def queue_left():
    def read(n): return (WORK/n).read_text().split() if (WORK/n).exists() else []
    done = set(read('render_queue.done'))
    return [e for e in read('render_queue.txt') if e not in done]


def watchdog_once():
    """render tat ngang (con tap trong hang cho, khong ai bam dung) thi mo lai; toi da 3 lan/gio de khong lap vo han"""
    if NOAUTO.exists() or (WORK/'queue.stop').exists() or not queue_left() or rendering(): return None
    if len(RESTARTS) == 3 and time.time() - RESTARTS[0] < 3600: return 'Render tắt 3 lần trong 1 giờ, ngừng tự mở lại. Cần xem log.'
    RESTARTS.append(time.time()); return 'Render tắt ngang, tự mở lại: ' + render_start()


def watchdog():
    last = None
    while True:
        time.sleep(120)
        try: msg = watchdog_once()
        except Exception as e:  # noqa
            msg = f'Lỗi bộ tự động: {e}'
        if msg and msg != last: LOG.append(msg)
        last = msg


ANALYZING = threading.Lock(); TRIED = {'day': None}


def analyze():
    if not ANALYZING.acquire(blocking=False): return
    try:
        LOG.append('Phân tích tuần: đang hỏi Claude…'); weekly.run(); LOG.append('Phân tích tuần: xong.')
    except Exception as e:  # noqa
        LOG.append(f'Phân tích tuần lỗi: {e}')
    finally:
        ANALYZING.release()


def analyze_start():
    threading.Thread(target=analyze, daemon=True).start()


def weekly_loop():
    """qua 7 ngay thi phan tich; loi thi hom sau moi thu lai (khong goi Claude lien tuc)"""
    while True:
        time.sleep(90)
        if TRIED['day'] != time.strftime('%F') and weekly.due(): TRIED['day'] = time.strftime('%F'); analyze()
        time.sleep(3600)


AUTOPUB = WORK/'autopublish.flag'; HELD = {}; WRITING = threading.Lock(); WTRIED = {'day': None}


def autopublish_once():
    """bat tu dang: tap nho nhat dang cho duyet ma qua kiem tra may thi duyet luon; tap loi giu lai cho nguoi xem"""
    if not AUTOPUB.exists() or JOB['name']: return
    for ep in state()['waiting']:
        if ep in HELD: continue
        bad = autopub.problems(ep)
        if bad: HELD[ep] = '; '.join(bad)[:200]; LOG.append(f'{ep}: KHÔNG tự đăng – {HELD[ep]}'); continue
        LOG.append(f'{ep}: qua kiểm tra máy, tự đăng.'); approve_start(ep); return


def autopublish_loop():
    while True:
        time.sleep(180)
        try: autopublish_once()
        except Exception as e:  # noqa
            LOG.append(f'Tự đăng lỗi: {e}')


def write_script():
    if not WRITING.acquire(blocking=False): return
    try: writer.run(LOG.append)
    except Exception as e:  # noqa
        LOG.append(f'Viết kịch bản lỗi: {e}')
    finally:
        WRITING.release()


def writer_loop():
    while True:
        time.sleep(300)
        if WTRIED['day'] != time.strftime('%F') and writer.due(): WTRIED['day'] = time.strftime('%F'); write_script()
        time.sleep(3600)


def disks():
    return {d: round(shutil.disk_usage(d + ':/').free / 1e9, 1) for d in sorted({ROOT.drive[0], WORK.drive[0]})}


# ---------------------------------------------------------------- duyet & dang
def run(args, env=None, data=None):
    r = subprocess.run(args, cwd=str(ROOT), capture_output=True, text=True, encoding='utf-8', errors='replace', input=data,
                       env={**os.environ, 'PYTHONUTF8': '1', 'GIT_TERMINAL_PROMPT': '0', **(env or {})})
    if r.returncode: raise RuntimeError(f'{pathlib.Path(args[1]).name}: {(r.stderr or r.stdout).strip()[-300:]}')
    return r.stdout.strip()


def publish_commit(ep, push=True):
    """Commit manifest/baked/thumbnail cua RIENG tap da duyet thang len origin/master, khong dung toi file dang sua o may."""
    rel = f'series/{paths.SERIES}/publish'
    run(['git', 'fetch', '-q'])
    with tempfile.TemporaryDirectory() as tmp:
        env = {'GIT_INDEX_FILE': str(pathlib.Path(tmp)/'index')}
        run(['git', 'read-tree', 'origin/master'], env)
        files = {}
        for name in ('manifest.json', 'baked.json'):
            merged = json.loads(run(['git', 'show', f'origin/master:{rel}/{name}']))
            loc = json.loads((PUB/name).read_text(encoding='utf-8'))
            merged.update({k: v for k, v in loc.items() if f'/{ep}_' in k})
            f = pathlib.Path(tmp)/name; f.write_text(json.dumps(merged, ensure_ascii=False, indent=1), encoding='utf-8'); files[name] = f
        files.update({f'thumbs/{f.name}': f for f in (PUB/'thumbs').glob(f'{ep}-*.jpg')})
        for name, f in files.items():
            sha = run(['git', 'hash-object', '-w', str(f)])
            run(['git', 'update-index', '--add', '--cacheinfo', f'100644,{sha},{rel}/{name}'], env)
        tree = run(['git', 'write-tree'], env)
    sha = run(['git', 'commit-tree', tree, '-p', 'origin/master', '-m', f'publish: duyet {ep}'])
    if push: run(['git', 'push', '-q', 'origin', f'{sha}:refs/heads/master'])
    return sha


def approve(ep):
    py = [sys.executable, '-X', 'utf8']
    try:
        if not list((PUB/'thumbs').glob(f'{ep}-*.jpg')): LOG.append(f'{ep}: vẽ thumbnail'); run(py+[str(TOOLS/'thumb_art.py'), ep])
        LOG.append(f'{ep}: chèn ảnh bìa'); run(py+[str(TOOLS/'bake_thumb.py'), ep])
        LOG.append(f'{ep}: tải video lên GitHub Release (vài phút)'); run(py+[str(TOOLS/'publish.py'), 'push', '--ep', ep])
        man = json.loads((PUB/'manifest.json').read_text(encoding='utf-8'))
        if f'output/{ep}_FULL.mp4' not in man: raise RuntimeError('chưa có video full trên Release')
        LOG.append(f'{ep}: báo cho GitHub'); publish_commit(ep)
        LOG.append(f'{ep}: XONG, sẽ đăng theo lịch 08:30 hằng ngày')
    except Exception as e:  # noqa
        LOG.append(f'{ep}: LỖI – {e}')
    finally:
        JOB['name'] = None


def approve_start(ep):
    with LOCK:
        if JOB['name']: return f'Đang đăng {JOB["name"]}, đợi xong đã.'
        JOB['name'] = ep
    threading.Thread(target=approve, args=(ep,), daemon=True).start()
    return f'Bắt đầu đưa {ep} lên.'


# ---------------------------------------------------------------- web
def button(act, label, ep='', ask='', cls=''):
    q = f' onsubmit="return confirm(\'{ask}\')"' if ask else ''
    return (f'<form method="post" action="/{act}"{q}><input type="hidden" name="token" value="{TOKEN}">'
            f'<input type="hidden" name="ep" value="{ep}"><button class="{cls}">{label}</button></form> ')


def render_card():
    on = rendering(); stopping = (WORK/'queue.stop').exists()
    files = sorted(WORK.glob(f'{paths.SERIES}/../run_ep*.status.txt'), key=lambda f: f.stat().st_mtime)
    detail = ''; pct = 0
    if files:
        last = files[-1].read_text(encoding='utf-8', errors='replace').strip().splitlines()[-1]
        ep = int(files[-1].name[6:8]); m = re.search(r'scene(\d+)', last)
        if m: n = int(m.group(1)); detail = f'Tập {ep} · cảnh {n}/8'; pct = int((n-1)/8*100)
        else: detail = f'Tập {ep} · đang ghép hoặc đã xong'; pct = 100
    title = ('Đang render' + (' · sẽ dừng sau tập này' if stopping else '')) if on else 'Render đang dừng'
    act = button('render-stop', 'Dừng sau tập này') if on and not stopping else button('render-start', 'Chạy render', cls='primary')
    return f'<div class="card"><div class="row"><div><b>{title}</b><div class="mute">{detail}</div></div>{act}</div><div class="bar"><i style="width:{pct}%"></i></div></div>'


def panel(waiting):
    h = '<h2 id="sanxuat">Sản xuất</h2>' + render_card()
    if waiting or JOB['name']:
        h += '<h2 id="duyet">Chờ bạn duyệt</h2><div class="grid">'
        for ep in waiting:
            busy = JOB['name'] == ep
            h += f'<div class="card"><b>Tập {int(ep[2:])}</b><p>' + button('view', 'Xem full', ep) + button('view-shorts', 'Xem Shorts', ep) + '</p>'
            h += ('<span class="pill run">Đang tải lên…</span>' if busy else button('approve', 'Duyệt & đăng', ep, f'Đăng công khai {ep} lên YouTube, Facebook, TikTok theo lịch?', 'primary')) + '</div>'
        h += '</div>'
    if LOG: h += '<h2>Nhật ký</h2><pre>' + html.escape('\n'.join(list(LOG)[-8:])) + '</pre>'
    return h


SNAP = {'t': 0.0}; SNAP_LOCK = threading.Lock()


def state():
    """trang thai gon cho van phong 3D (hoi 5 giay/lan; build() co git fetch nen chi tinh lai moi 20 giay)"""
    with SNAP_LOCK:
        if time.time()-SNAP['t'] > 20:
            on = rendering(); dashboard.build(panel=panel, live=dict(render=on, upload=JOB['name']))
            SNAP.update(t=time.time(), data=dict(dashboard.STATE, render=on))
        d = dict(SNAP['data'], upload=JOB['name'])
    free = disks()
    alerts = [f'Ổ {k}: chỉ còn {v} GB trống' for k, v in free.items() if v < 8] + [f'Bài {k} đã tới ngày mà chưa công khai trên YouTube' for k in d.get('late', [])] + d.get('errors', []) + [f'{k} bị giữ lại, không tự đăng: {v}' for k, v in HELD.items() if k in d.get('waiting', [])]
    return dict(d, token=TOKEN, alerts=alerts, disks=free, log=list(LOG)[-6:], auto=not NOAUTO.exists(), autopub=AUTOPUB.exists(), held=dict(HELD), drafts=writer.drafts(), writing=WRITING.locked(), analyzing=ANALYZING.locked(), analysis=dashboard.jread(PUB/'analysis'/'latest.json', None), queue=queue_left(), stopping=(WORK/'queue.stop').exists())


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def local(self): return self.headers.get('Host', '').split(':')[0] in ('127.0.0.1', 'localhost')

    def do_GET(self):
        if not self.local(): return self.send_error(403)
        path = urllib.parse.urlparse(self.path).path
        if path == '/':
            live = dict(render=rendering(), upload=JOB['name'])
            body = dashboard.build(panel=panel, live=live).read_bytes().replace(b'href="../', b'href="/file/').replace(b'src="../', b'src="/file/')
            ctype = 'text/html; charset=utf-8'
        elif path == '/office3d':
            body = (TOOLS/'office3d.html').read_bytes(); ctype = 'text/html; charset=utf-8'
        elif path == '/api/state':
            body = json.dumps(state(), ensure_ascii=False).encode('utf-8'); ctype = 'application/json; charset=utf-8'
        elif path.startswith('/file/'):
            f = (SD/urllib.parse.unquote(path[6:])).resolve()
            if not (f.is_relative_to(SD/'docs') or f.is_relative_to(PUB) or f.is_relative_to(SD/'TAY_DU_KY_MUA_1')) or not f.exists(): return self.send_error(404)
            body = ('\n'.join(x.name for x in sorted(f.iterdir())).encode('utf-8') if f.is_dir() else f.read_bytes()); ctype = {'.png': 'image/png', '.js': 'text/javascript'}.get(f.suffix, 'text/plain; charset=utf-8')
        else: return self.send_error(404)
        self.send_response(200); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)

    def do_POST(self):
        q = {k: v[0] for k, v in urllib.parse.parse_qs(self.rfile.read(int(self.headers.get('Content-Length', 0))).decode()).items()}
        if not self.local() or q.get('token') != TOKEN: return self.send_error(403)
        act = self.path.strip('/'); ep = q.get('ep', '')
        if ep and not (len(ep) == 4 and ep.startswith('ep') and ep[2:].isdigit()): return self.send_error(400)
        if act == 'render-start': LOG.append(render_start())
        elif act == 'render-stop': LOG.append(render_stop())
        elif act == 'analyze': analyze_start()
        elif act == 'write': threading.Thread(target=write_script, daemon=True).start()
        elif act in ('script-ok', 'script-no') and re.fullmatch(r'TAP_\d\d_nhap', q.get('name', '')): LOG.append(writer.decide(q['name'], act == 'script-ok', q.get('reason', '').strip()[:300]))
        elif act == 'autopub-on': AUTOPUB.write_text('1'); HELD.clear(); LOG.append('Đã BẬT tự đăng.')
        elif act == 'autopub-off': AUTOPUB.unlink(missing_ok=True); LOG.append('Đã TẮT tự đăng.')
        elif act == 'auto-on': NOAUTO.unlink(missing_ok=True); LOG.append('Đã bật tự mở lại render.')
        elif act == 'auto-off': NOAUTO.write_text('1'); LOG.append('Đã tắt tự mở lại render.')
        elif act == 'approve' and ep: LOG.append(approve_start(ep))
        elif act in ('view', 'view-shorts') and ep:
            f = SD/'output'/(f'{ep}_FULL.mp4' if act == 'view' else f'shorts/{ep}_short_1.mp4')
            if f.exists(): os.startfile(f if act == 'view' else f.parent)
            else: LOG.append(f'{ep}: không còn file trên máy.')
        SNAP['t'] = 0
        self.send_response(303); self.send_header('Location', '/'); self.end_headers()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--no-render', action='store_true'); ap.add_argument('--no-browser', action='store_true'); a = ap.parse_args()
    url = f'http://127.0.0.1:{PORT}/'
    try: srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    except OSError:
        webbrowser.open(url); sys.exit('Trung tâm đã chạy sẵn.')
    if not a.no_render and not (WORK/'queue.stop').exists(): LOG.append(render_start())
    threading.Thread(target=watchdog, daemon=True).start()
    threading.Thread(target=weekly_loop, daemon=True).start()
    threading.Thread(target=autopublish_loop, daemon=True).start()
    threading.Thread(target=writer_loop, daemon=True).start()
    print('Trung tâm điều khiển:', url, '- đóng cửa sổ này để tắt.')
    if not a.no_browser: webbrowser.open(url)
    srv.serve_forever()
