"""Trung tâm điều khiển trên máy: bấm start.bat -> chạy hàng chờ render + trang web theo dõi/duyệt tại http://127.0.0.1:8770

  python -X utf8 series/tay_du_ky/tools/control.py [--no-render] [--no-browser]
Không gọi AI. Chỉ đăng khi bạn bấm "Duyệt & đăng". Hàng chờ render chạy ở cửa sổ riêng nên đóng trung tâm không làm hỏng render.
"""
import sys, pathlib, os, json, html, re, time, shutil, ctypes, argparse, subprocess, threading, secrets, tempfile, webbrowser, collections, urllib.parse
import http.server
for _a in pathlib.Path(__file__).resolve().parents:
    if (_a/'engine'/'paths.py').exists(): sys.path.insert(0, str(_a/'engine')); break
import paths, dashboard, weekly, autopub, writer, boss, catalog, renderq, rules, work, meeting, quota, auto_build, cleanup, visual

ROOT = paths.ROOT; SD = paths.SERIES_DIR; TOOLS = SD/'tools'; PUB = SD/'publish'; WORK = paths.WORK.parent
PORT = 8770; TOKEN = secrets.token_hex(16); LOG = collections.deque(maxlen=40); JOB = {'name': None}; LOCK = threading.Lock()


# ---------------------------------------------------------------- render
def rendering():
    r = subprocess.run(['powershell', '-NoProfile', '-Command', "@(Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | "
                        "Where-Object {$_.CommandLine -match 'render_queue\\.py|run_ep\\.py|queue_all\\.py'}).Count"], capture_output=True, text=True)
    return r.stdout.strip() not in ('', '0')


def render_start():
    (WORK/'queue.stop').unlink(missing_ok=True)
    if rendering(): return 'Render đang chạy sẵn, không mở thêm.'
    subprocess.Popen([sys.executable, '-X', 'utf8', str(TOOLS/'render_queue.py')], cwd=str(ROOT), creationflags=subprocess.CREATE_NEW_CONSOLE)
    return 'Đã mở hàng chờ render (cửa sổ riêng).'


def render_stop():
    (WORK/'queue.stop').write_text('stop'); return 'Sẽ dừng sau khi render xong tập đang làm.'


NOAUTO = WORK/'noauto.flag'; RESTARTS = collections.deque(maxlen=3)


def queue_left():
    """tap Tay Du Ky con cho render (cac phan dang bai/bang dieu khien chi quan tam series nay)"""
    return renderq.pending(renderq.TDK)


def old_runner():
    r = subprocess.run(['powershell', '-NoProfile', '-Command', "@(Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | "
                        "Where-Object {$_.CommandLine -match 'tdk_work.{1,2}render_queue\\.py'}).Count"], capture_output=True, text=True)
    return r.stdout.strip() not in ('', '0')


def job_name(e):
    sid, ep = renderq.split(e); short = catalog.jread(catalog.ALL/sid/'series.json', {}).get('short', sid)
    return f'{short}, tập {int(ep[2:])}'


def jobs():
    now = renderq.current(); bad = renderq.failed()
    return [dict(e=e, name=job_name(e), now=e == now) for e in renderq.pending()] + [dict(e=e, name=job_name(e), bad=True) for e in bad]


def job(e, what):
    """them / dua len dau / bo mot tap trong hang doi chung"""
    if what == 'remove':
        if e == renderq.current() and rendering(): return f'{job_name(e)} đang render, không bỏ giữa chừng được.'
        if e not in renderq.pending() + renderq.failed(): return 'Tập này không còn trong hàng đợi.'
        renderq.remove(e); return f'Đã bỏ {job_name(e)} khỏi hàng đợi.'
    if e not in renderq.pending() + renderq.failed() + [r['e'] for r in catalog.renderable()]: return 'Tập này chưa render được (thiếu kịch bản hoặc giọng đọc).'
    if renderq.split(e)[0] != renderq.TDK and old_runner(): return 'Cửa sổ render bản cũ đang mở: đợi nó xong tập hiện tại, đóng lại rồi thêm.'
    if renderq.published(e): return f'{job_name(e)} đã đăng hoặc đã hẹn lịch: không render lại (đăng lại sẽ trùng).'
    if renderq.full(e).exists(): return f'{job_name(e)} đã có video full: giữ nguyên, không render lại.'
    renderq.add(e, top=what == 'top')
    return f'Đã {"đưa " + job_name(e) + " lên đầu hàng đợi" if what == "top" else "thêm " + job_name(e) + " vào hàng đợi"}. ' + (render_start() if what == 'add' else '')


def watchdog_once():
    """render tat ngang (con tap trong hang cho, khong ai bam dung) thi mo lai; toi da 3 lan/gio de khong lap vo han"""
    if NOAUTO.exists() or (WORK/'queue.stop').exists() or not renderq.pending() or rendering(): return None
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
        if TRIED['day'] != time.strftime('%F') and not quota.until() and weekly.due(): TRIED['day'] = time.strftime('%F'); analyze()
        time.sleep(3600)


def push_titles():
    """tiêu đề mới cho tập đã nằm trên kho (đã duyệt, chưa hẹn lịch) phải lên GitHub thì máy đăng mới thấy"""
    new = dashboard.jread(PUB/'titles.json', {})
    def build(rel, tmp):
        try: have = json.loads(run(['git', 'show', f'origin/master:{rel}/titles.json']))
        except Exception: have = {}  # noqa  (chua co tren GitHub)
        man = json.loads(run(['git', 'show', f'origin/master:{rel}/manifest.json']))
        add = {e: t for e, t in new.items() if f'output/{e}_FULL.mp4' in man and e not in have}
        if not add: raise LookupError
        f = tmp/'titles.json'; f.write_text(json.dumps({**have, **add}, ensure_ascii=False, indent=1), encoding='utf-8'); return {'titles.json': f}
    try: commit_origin(build, 'publish: tieu de moi'); LOG.append('Họp: đã gửi tiêu đề mới lên GitHub.')
    except LookupError: pass


MEETING = threading.Lock()


def meeting_loop():
    """moi ngay hop mot lan, tu 9 gio; loi thi mai thu lai"""
    tried = None
    while True:
        time.sleep(150)
        if tried == time.strftime('%F') or time.localtime().tm_hour < 9 or quota.until() or not meeting.due(): continue
        tried = time.strftime('%F')
        try:
            with MEETING: meeting.run(LOG.append); push_titles()
        except quota.Paused as e:
            tried = None; LOG.append(str(e))
        except Exception as e:  # noqa
            LOG.append(f'Họp hằng ngày lỗi: {e}')


AUTOPUB = WORK/'autopublish.flag'; HELD = {}; WRITING = threading.Lock(); WTRIED = {'day': None}


RERENDER = {}                      # ep -> luc yeu cau: chua render xong lai thi chua tu dang
def failed_eps():
    """tap Tay Du Ky da bi hang doi bo (hong nhieu lan) ma van chua co video"""
    return renderq.failed(renderq.TDK)


def rerender(ep):
    """xep tap vao lai hang doi; video cu giu nguyen cho toi khi ban moi ghi de"""
    if renderq.published(ep): return f'{ep} đã đăng hoặc đã hẹn lịch: không render lại (đăng lại sẽ trùng).'
    if renderq.full(ep).exists(): return f'{ep} đã có video full: giữ nguyên, không render lại.'
    if ep in queue_left(): return f'{ep} đã nằm trong hàng chờ render.'
    renderq.add(ep)
    RERENDER[ep] = time.time(); HELD.pop(ep, None)
    return f'{ep}: đã xếp vào hàng chờ render lại. ' + render_start()


def cleanable():
    """thu muc khung hinh TAM cua tap da co video va khong con trong hang cho render"""
    man = dashboard.jread(PUB/'manifest.json', {}); busy = set(queue_left())
    return [d for d in paths.WORK.glob('ep??/scene??/frames') if (ep := d.parent.parent.name) not in busy
            and (f'output/{ep}_FULL.mp4' in man or (SD/'output'/f'{ep}_FULL.mp4').exists())]


def clean_temp():
    dirs = cleanable()
    size = sum(f.stat().st_size for d in dirs for f in d.glob('*') if f.is_file())
    for d in dirs: shutil.rmtree(d, ignore_errors=True)
    return f'Đã dọn {len(dirs)} thư mục khung tạm, lấy lại {size/1e9:.1f} GB.' if dirs else 'Không có khung tạm nào dọn được.'


def publish_now():
    """bam GitHub Actions chay luot dang ngay (moi ngay van chi mot video, chi hen truoc 2 ngay)"""
    import publish
    try:
        r = publish.gh('POST', f'https://api.github.com/repos/{publish.REPO}/actions/workflows/publish.yml/dispatches', json={'ref': 'master', 'inputs': {'go': 'true'}})
        return 'Đã yêu cầu GitHub chạy lượt đăng ngay.' if r.status_code == 204 else f'GitHub không nhận yêu cầu ({r.status_code}): {r.text[:150]}'
    except (Exception, SystemExit) as e:  # noqa
        return f'Không gọi được GitHub: {e}'


AWAKE = {'on': False}; BOSS = {'busy': False, 'error': ''}; BOSS_LOCK = threading.Lock()


def boss_start(problem):
    """chi chay khi nguoi dung bam: ton token"""
    if not BOSS_LOCK.acquire(blocking=False): return 'Sếp đang xem một việc khác.'
    BOSS.update(busy=True, error='')

    def work():
        try: boss.ask(problem, state()); LOG.append('Sếp đã xem xong, mở mục Sếp để đọc.')
        except Exception as e:  # noqa
            BOSS['error'] = str(e)[:250]; LOG.append(f'Sếp: {e}')
        finally:
            BOSS['busy'] = False; BOSS_LOCK.release()
    threading.Thread(target=work, daemon=True).start()
    return 'Đã gửi vấn đề cho Sếp.'


BOSS_SEEN = WORK/'boss_seen.json'; BOSS_OFF = WORK/'boss_auto.off'


def incidents(s):
    """[(mã, mô tả)] những việc nhân viên phải báo Sếp"""
    out = [(f'held:{e}', f'Video {e} bị Kiểm duyệt giữ lại: {why}') for e, why in s.get('held', {}).items()]
    out += [(f'failed:{e}', f'Render {e} hỏng nhiều lần, đã bị bỏ khỏi hàng đợi.') for e in s.get('failed', [])]
    out += [(f'error:{t[:40]}', f'Lỗi: {t}') for t in s.get('errors', [])]
    out += [(f'late:{k}', f'Bài {k} quá giờ mà chưa công khai.') for k in s.get('late', [])]
    out += [(f'build:{e}', f'Tự dựng {e} hỏng 3 lần: {why[:200]}') for e, why in s.get('build_failed', {}).items()]
    if min((s.get('disks') or {}).values(), default=99) < 8: out.append(('disk', f'Ổ đĩa sắp đầy: {s["disks"]}'))
    return out


def boss_do(code, ep):
    if code == 'render-start': return render_start()
    if code == 'rerender': return rerender(ep)
    if code == 'clean': return clean_temp()
    if code == 'publish-now': return publish_now()
    if code == 'hold': return set_hold(ep, True)
    if code == 'approve':                              # chỉ tập đang bị giữ vì hình; file hỏng / mất tiếng thì không bao giờ đăng
        if ep not in HELD: return f'{ep}: không nằm trong diện đang giữ chờ quyết.'
        bad = autopub.problems(ep, look=False)
        bad = [x for x in bad if not x.startswith('render chưa kết thúc')]
        if bad: return f'{ep}: máy đo không đạt, không đăng – {"; ".join(bad)[:150]}'
        r = visual.review(ep)                        # sàn điểm: Sếp cũng không được cho đăng dưới mức này
        heavy = [x for x in r['loi'] if x.get('muc_do') == 'nang']
        if r['diem'] < visual.FLOOR or heavy: return f'{ep}: hình {r["diem"]}/10, {len(heavy)} lỗi nặng – dưới sàn {visual.FLOOR}, giữ lại không đăng.'
        HELD.pop(ep, None); return approve_start(ep, checked=True)
    return f'Việc "{code}" phải do người bấm.'


def boss_auto_once():
    """sự cố mới (mỗi việc hỏi một lần mỗi ngày) -> Sếp quyết và làm ngay. Tắt: tạo boss_auto.off trong tdk_work."""
    if BOSS_OFF.exists() or JOB['name'] or quota.until(): return
    s = state(); seen = dashboard.jread(BOSS_SEEN, {}); today = time.strftime('%F')
    new = [(k, t) for k, t in incidents(s) if seen.get(k) != today]
    if not new or not BOSS_LOCK.acquire(blocking=False): return
    try:
        for key, text in new:
            if JOB['name']: break                      # đang tải lên: việc còn lại để lượt sau
            BOSS.update(busy=True, error=''); LOG.append(f'Nhân viên báo Sếp: {text[:120]}')
            seen[key] = today; BOSS_SEEN.write_text(json.dumps(seen, ensure_ascii=False), 'utf-8')
            r = boss.ask(text, s, auto=True)
            LOG.append(f'Sếp: {r["chan_doan"][:200]}')
            for a in r['hanh_dong']:
                if a['ma'] in boss.AUTO: LOG.append(f'Sếp quyết "{a["nhan"]}": {boss_do(a["ma"], a["ep"])}')
    except Exception as e:  # noqa
        BOSS['error'] = str(e)[:250]; LOG.append(f'Sếp: {e}')
    finally:
        BOSS['busy'] = False; BOSS_LOCK.release()


def boss_loop():
    while True:
        time.sleep(600)
        try: boss_auto_once()
        except Exception as e:  # noqa
            LOG.append(f'Gọi Sếp lỗi: {e}')


def keeper():
    """giu may thuc khi dang render/dang tai len; o gan day thi tu don khung tam"""
    while True:
        try:
            busy = bool(JOB['name']) or rendering()
            ctypes.windll.kernel32.SetThreadExecutionState(ctypes.c_uint(0x80000001 if busy else 0x80000000)); AWAKE['on'] = busy
            if shutil.disk_usage(WORK.drive + '/').free < 10e9 and cleanable(): LOG.append(clean_temp())
        except Exception as e:  # noqa
            LOG.append(f'Giữ máy thức lỗi: {e}')
        time.sleep(60)


def autopublish_once():
    """bat tu dang: tap nho nhat dang cho duyet ma qua kiem tra may thi duyet luon; tap loi giu lai cho nguoi xem"""
    if not AUTOPUB.exists() or JOB['name']: return
    waiting = sorted(state()['waiting'])
    for ep in waiting:
        if any(x < ep and x in HELD and x not in held() for x in waiting): continue      # tap truoc ket kiem tra: khong dang vuot, keo nhay coc truyen
        if ep in HELD or ep in held() or time.time() < auto_at(ep): continue
        if ep in RERENDER:
            st = WORK/f'run_{ep}.status.txt'
            if ep in queue_left() or not st.exists() or st.stat().st_mtime < RERENDER[ep]: continue
            RERENDER.pop(ep)
        if any(x < ep and x not in held() and f'output/{x}_FULL.mp4' not in dashboard.jread(PUB/'manifest.json', {}) for x in queue_left() + failed_eps()):
            continue                      # dang truoc khong theo thu tu se nhay coc truyen
        if quota.until(): return                                  # chưa xem được hình thì chờ, đừng giữ oan
        bad = autopub.problems(ep)
        if bad and quota.until(): return
        if bad: HELD[ep] = '; '.join(bad)[:200]; LOG.append(f'{ep}: KHÔNG tự đăng – {HELD[ep]}'); continue
        LOG.append(f'{ep}: qua kiểm tra máy, tự đăng.'); approve_start(ep, checked=True); return


def autopublish_loop():
    while True:
        time.sleep(180)
        try: autopublish_once()
        except Exception as e:  # noqa
            LOG.append(f'Tự đăng lỗi: {e}')


def write_script():
    if not WRITING.acquire(blocking=False): return
    try: writer.run(LOG.append); writer.settle(LOG.append)
    except Exception as e:  # noqa
        LOG.append(f'Viết kịch bản lỗi: {e}')
    finally:
        WRITING.release()


def build_loop():
    """kịch bản đã duyệt mà chưa thành video thì tự dựng, mỗi lần một tập"""
    while True:
        time.sleep(600)
        try:
            if not quota.until() and auto_build.run(LOG.append): render_start()
        except Exception as e:  # noqa
            LOG.append(f'Tự dựng tập: {e}')


def cleanup_loop():
    while True:
        time.sleep(3600)
        try: cleanup.run(True, LOG.append)
        except Exception as e:  # noqa
            LOG.append(f'Dọn video đã đăng lỗi: {e}')


def writer_loop():
    while True:
        time.sleep(300)
        try: writer.settle(LOG.append)
        except Exception as e:  # noqa
            LOG.append(f'Tự duyệt kịch bản lỗi: {e}')
        if WTRIED['day'] != time.strftime('%F') and not quota.until() and writer.due():
            write_script()
            if not quota.until(): WTRIED['day'] = time.strftime('%F')      # hết hạn mức giữa chừng thì lát nữa viết tiếp
        time.sleep(3600)


def disks():
    return {d: round(shutil.disk_usage(d + ':/').free / 1e9, 1) for d in sorted({ROOT.drive[0], WORK.drive[0]})}


# ---------------------------------------------------------------- tinh trang may (that), de van phong phan ung
class _Mem(ctypes.Structure):
    _fields_ = [('size', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ('tp', 'ap', 'tf', 'af', 'tv', 'av', 'ae')]


class _Power(ctypes.Structure):
    _fields_ = [('ac', ctypes.c_byte), ('flag', ctypes.c_byte), ('percent', ctypes.c_byte), ('r', ctypes.c_byte), ('life', ctypes.c_ulong), ('full', ctypes.c_ulong)]


CPU_LAST = [0, 0]


def machine():
    """CPU/RAM/pin qua Windows API (khong mo tien trinh phu). Khong doc duoc thi tra ve None."""
    try:
        k = ctypes.windll.kernel32; idle, kern, user = (ctypes.c_ulonglong() for _ in range(3))
        k.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kern), ctypes.byref(user))
        total, di = kern.value + user.value, idle.value; dt_, didle = total - CPU_LAST[0], di - CPU_LAST[1]
        cpu = round(100*(1 - didle/dt_)) if CPU_LAST[0] and dt_ > 0 else None; CPU_LAST[:] = [total, di]
        m = _Mem(size=ctypes.sizeof(_Mem)); k.GlobalMemoryStatusEx(ctypes.byref(m))
        p = _Power(); k.GetSystemPowerStatus(ctypes.byref(p))
        return dict(cpu=cpu, ram=m.load, plugged=p.ac == 1, battery=p.percent if 0 <= p.percent <= 100 else None)
    except Exception:  # noqa
        return None


# ---------------------------------------------------------------- duyet & dang
def run(args, env=None, data=None):
    r = subprocess.run(args, cwd=str(ROOT), capture_output=True, text=True, encoding='utf-8', errors='replace', input=data,
                       env={**os.environ, 'PYTHONUTF8': '1', 'GIT_TERMINAL_PROMPT': '0', **(env or {})})
    if r.returncode: raise RuntimeError(f'{pathlib.Path(args[1]).name}: {(r.stderr or r.stdout).strip()[-300:]}')
    return r.stdout.strip()


def commit_origin(build, message, push=True, rel=None):
    """Commit vai file trong publish/ thang len origin/master bang index tam, khong dung toi file dang sua o may.
    build(rel, tmp) tra ve {ten file: duong dan}."""
    rel = rel or f'series/{paths.SERIES}/publish'
    run(['git', 'fetch', '-q'])
    with tempfile.TemporaryDirectory() as tmp:
        env = {'GIT_INDEX_FILE': str(pathlib.Path(tmp)/'index')}
        run(['git', 'read-tree', 'origin/master'], env)
        for name, f in build(rel, pathlib.Path(tmp)).items():
            sha = run(['git', 'hash-object', '-w', str(f)])
            run(['git', 'update-index', '--add', '--cacheinfo', f'100644,{sha},{rel}/{name}'], env)
        tree = run(['git', 'write-tree'], env)
    sha = run(['git', 'commit-tree', tree, '-p', 'origin/master', '-m', message])
    if push: run(['git', 'push', '-q', 'origin', f'{sha}:refs/heads/master'])
    return sha


def publish_commit(ep, push=True):
    """manifest/baked/thumbnail cua RIENG tap da duyet"""
    def build(rel, tmp):
        files = {}
        for name in ('manifest.json', 'baked.json'):
            merged = json.loads(run(['git', 'show', f'origin/master:{rel}/{name}']))
            loc = json.loads((PUB/name).read_text(encoding='utf-8'))
            merged.update({k: v for k, v in loc.items() if f'/{ep}_' in k})
            f = tmp/name; f.write_text(json.dumps(merged, ensure_ascii=False, indent=1), encoding='utf-8'); files[name] = f
        files.update({f'thumbs/{f.name}': f for f in (PUB/'thumbs').glob(f'{ep}-*.jpg')})
        n = str(int(ep[2:])); name = dashboard.jread(PUB/'meta.json', {}).get(n)     # GitHub không có kịch bản mới: gửi kèm tên tập
        if name:
            try: meta = json.loads(run(['git', 'show', f'origin/master:{rel}/meta.json']))
            except Exception: meta = {}  # noqa
            f = tmp/'meta.json'; f.write_text(json.dumps({**meta, n: name}, ensure_ascii=False, indent=1), encoding='utf-8'); files['meta.json'] = f
        hook = dashboard.jread(PUB/'titles.json', {}).get(ep)
        if hook:
            try: have = json.loads(run(['git', 'show', f'origin/master:{rel}/titles.json']))
            except Exception: have = {}  # noqa
            f = tmp/'titles.json'; f.write_text(json.dumps({**have, ep: hook}, ensure_ascii=False, indent=1), encoding='utf-8'); files['titles.json'] = f
        return files
    return commit_origin(build, f'publish: duyet {ep}', push)


def set_week(day, sid):
    """doi lich theo thu: ghi o may va day len GitHub, neu khong may dang bai van theo lich cu"""
    msg = catalog.set_day(day, sid)
    if msg.startswith('Lịch không'): return msg
    try:
        commit_origin(lambda rel, tmp: {'lich_dang.json': catalog.PLAN_FILE}, 'publish: doi lich thu', rel='series')
        return msg + ' Máy đăng bài sẽ theo lịch mới cho các ngày chưa hẹn.'
    except Exception as e:  # noqa
        return f'{msg} CHƯA báo được cho GitHub, máy đăng vẫn theo lịch cũ: {e}'


def held(): return dashboard.jread(PUB/'hold.json', {})


def set_hold(ep, on):
    """Giu lai / bo giu mot tap. Ghi o may va day len GitHub de may dang bai cung bo qua tap do."""
    h = held()
    if on: h[ep] = time.strftime('%F %H:%M')
    else: h.pop(ep, None)
    (PUB/'hold.json').write_text(json.dumps(h, indent=1), encoding='utf-8'); HELD.pop(ep, None)
    try:
        commit_origin(lambda rel, tmp: {'hold.json': PUB/'hold.json'}, f"publish: {'giu lai' if on else 'bo giu'} {ep}")
        return f"{ep}: {'ĐÃ GIỮ LẠI, sẽ không được đăng' if on else 'đã bỏ giữ'}."
    except Exception as e:  # noqa
        return f'{ep}: ghi ở máy xong nhưng CHƯA đẩy lên GitHub – {e}'


WAIT_HOURS = 3                      # tu dang chi sau khi render xong chung nay gio, de ban kip xem va giu lai


def auto_at(ep):
    f = WORK/f'run_{ep}.status.txt'
    if not f.exists(): f = SD/'output'/f'{ep}_FULL.mp4'
    return (f.stat().st_mtime if f.exists() else time.time()) + WAIT_HOURS*3600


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


def auto_text(ep):
    t = auto_at(ep); return 'ngay trong vài phút tới' if t <= time.time() else 'sau ' + time.strftime('%H:%M %d/%m', time.localtime(t))


WARNED = {}                        # ep -> luc kiem tra may bao loi; bam duyet lan nua trong 10 phut = van dang


def approve_checked(ep):
    """noi quy Kiem duyet: bam duyet tay cung phai qua kiem tra may"""
    LOG.append(f'{ep}: Kiểm duyệt đang kiểm tra video…')
    try: bad = autopub.problems(ep)
    except Exception as e:  # noqa
        bad = [f'không kiểm tra được: {e}']
    if not bad: return approve(ep)
    WARNED[ep] = time.time(); HELD[ep] = '; '.join(bad)[:200]; JOB['name'] = None
    LOG.append(f'{ep}: CHƯA đăng – {HELD[ep]}. Vẫn muốn đăng thì bấm duyệt lần nữa trong 10 phút.')


def approve_start(ep, checked=False):
    if ep in held(): return f'{ep} đang được giữ lại, bỏ giữ trước đã.'
    with LOCK:
        if JOB['name']: return f'Đang đăng {JOB["name"]}, đợi xong đã.'
        JOB['name'] = ep
    checked = checked or time.time() - WARNED.get(ep, 0) < 600
    threading.Thread(target=approve if checked else approve_checked, args=(ep,), daemon=True).start()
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


def hold_button(ep):
    if ep in held(): return button('unhold', 'Bỏ giữ', ep)
    return button('hold', 'Giữ lại', ep, f'Giữ {ep}: không đăng cho tới khi bạn bỏ giữ?')


def panel(waiting):
    on = AUTOPUB.exists()
    h = '<h2 id="sanxuat">Sản xuất</h2>' + render_card()
    h += (f'<div class="card" style="margin-top:12px"><div class="row"><div><b>Tự đăng đang {"BẬT" if on else "TẮT"}</b><div class="mute">'
          + (f'Tập qua kiểm tra máy được đẩy lên sau khi render xong {WAIT_HOURS} giờ' if on else 'Bạn bấm duyệt thì tập mới được đẩy lên') + '</div></div>'
          + (button('autopub-off', 'Tắt') if on else button('autopub-on', 'Bật', ask='Video qua kiểm tra máy sẽ lên kênh công khai mà bạn chưa xem. Bật?')) + '</div></div>')
    fix = ''.join(f'<div class="row"><b>Tập {int(ep[2:])} render hỏng nhiều lần</b>{button("rerender", "Render lại", ep)}</div>' for ep in failed_eps())
    h += ('<div class="card" style="margin-top:12px"><div class="row"><b>Xử lý nhanh</b><div>'
          + button('publish-now', 'Đăng lại ngay', ask='Cho GitHub chạy lượt đăng ngay bây giờ?') + button('clean', 'Dọn khung tạm') + '</div></div>' + fix + '</div>')
    queued = [ep for ep in dashboard.STATE.get('publish_queue', []) if ep not in waiting]
    if queued:
        h += '<h2>Đã đẩy lên, chờ xếp lịch</h2><div class="grid">' + ''.join(
            f'<div class="card"><div class="row"><b>Tập {int(ep[2:])}{" · đang giữ" if ep in held() else ""}</b>{hold_button(ep)}</div></div>' for ep in queued) + '</div>'
    if waiting or JOB['name']:
        h += '<h2 id="duyet">Chờ bạn duyệt</h2><div class="grid">'
        for ep in waiting:
            busy = JOB['name'] == ep
            h += f'<div class="card"><b>Tập {int(ep[2:])}</b><p>' + button('view', 'Xem full', ep) + button('view-shorts', 'Xem Shorts', ep) + '</p>'
            if busy: h += '<span class="pill run">Đang tải lên…</span></div>'; continue
            note = 'Đang giữ lại' if ep in held() else HELD.get(ep) or (f'Tự đăng {auto_text(ep)}' if on else '')
            h += (button('approve', 'Duyệt & đăng', ep, f'Đăng công khai {ep} lên YouTube, Facebook, TikTok theo lịch?', 'primary') if ep not in held() else '') + hold_button(ep)
            h += (f'<div class="mute">{html.escape(note)}</div>' if note else '') + '</div>'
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
    auto = {ep: auto_text(ep) for ep in d.get('waiting', [])}
    now = renderq.current()
    if d.get('render') and now and renderq.split(now)[0] != renderq.TDK: d['at'] = job_name(now)
    may = dashboard.jread(WORK/'may.json', {})
    if may.get('state') == 'nhuong' and may.get('external') and time.time() - may.get('time', 0) < 120: alerts.insert(0, may.get('why', ''))
    out = dict(d, jobs=jobs(), renderable=catalog.renderable(), series=catalog.load(), week=catalog.schedule(), plan=catalog.plan(), boss=dict(BOSS, report=boss.last(), used=boss.used_today()), awake=AWAKE['on'] or bool(d.get('render')), failed=failed_eps(), cleanable=len(cleanable()), machine=machine(), hold=held(), autoAt=auto, token=TOKEN, alerts=alerts, disks=free, log=list(LOG)[-6:], auto=not NOAUTO.exists(), autopub=AUTOPUB.exists(), held=dict(HELD), drafts=writer.drafts(), writing=WRITING.locked(), analyzing=ANALYZING.locked(), analysis=dashboard.jread(PUB/'analysis'/'latest.json', None), queue=queue_left(), stopping=(WORK/'queue.stop').exists())
    out['meeting_running'] = MEETING.locked()
    out['build_failed'] = auto_build.broken()
    if quota.until(): out['alerts'] = [quota.text()] + out['alerts']
    out['meeting'] = dashboard.jread(PUB/'meetings'/'latest.json', None)
    out['rules'] = rules.board(out)
    try:
        from core import office
        chill = office.snapshot(WORK)
    except Exception as e:  # noqa  – số liệu mới lỗi thì văn phòng vẫn chạy như cũ
        chill = None; out['alerts'] = out['alerts'] + [f'Không đọc được database MIN CHILL: {type(e).__name__}']
    if chill:
        out['chill'] = chill
        if chill['render']: out['at'] = chill['render']['label']
        out['alerts'] = out['alerts'] + [f"{i['level']} · {i['resource']}: {i['cause']}" for i in chill['incidents']]
    return out


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def local(self): return self.headers.get('Host', '').split(':')[0] in ('127.0.0.1', 'localhost')

    def do_GET(self):
        if not self.local(): return self.send_error(403)
        path = urllib.parse.urlparse(self.path).path
        if path == '/dashboard':
            live = dict(render=rendering(), upload=JOB['name'])
            body = dashboard.build(panel=panel, live=live).read_bytes().replace(b'href="../', b'href="/file/').replace(b'src="../', b'src="/file/')
            ctype = 'text/html; charset=utf-8'
        elif path in ('/', '/office3d'):
            body = (TOOLS/'office3d.html').read_bytes(); ctype = 'text/html; charset=utf-8'
        elif path == '/api/state':
            body = json.dumps(state(), ensure_ascii=False).encode('utf-8'); ctype = 'application/json; charset=utf-8'
        elif path == '/api/work':
            body = json.dumps(work.snapshot(WRITING.locked(), JOB['name']), ensure_ascii=False).encode('utf-8'); ctype = 'application/json; charset=utf-8'
        elif path == '/api/frame':
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query); n = q.get('n', [''])[0]
            body = work.frame(int(n) if n.isdigit() else None, 640 if not n else 320); ctype = 'image/jpeg'
            if body is None: return self.send_error(404)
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
        elif act == 'boss': LOG.append(boss_start(q.get('reason', '').strip()[:300] or 'Kiểm tra toàn hệ thống giúp tôi'))
        elif act == 'rerender' and ep: LOG.append(rerender(ep))
        elif act == 'schedule' and q.get('name', '') in '0123456' and q.get('name'): LOG.append(set_week(int(q['name']), q.get('reason', '')))
        elif act == 'job' and re.fullmatch(r'([a-z0-9_]+:)?ep\d\d', q.get('name', '')) and q.get('reason') in ('add', 'top', 'remove'): LOG.append(job(q['name'], q['reason']))
        elif act == 'clean': LOG.append(clean_temp())
        elif act == 'publish-now': LOG.append(publish_now())
        elif act in ('hold', 'unhold') and ep: LOG.append(set_hold(ep, act == 'hold'))
        elif act == 'approve' and ep: LOG.append(approve_start(ep))
        elif act in ('view', 'view-shorts') and ep:
            f = SD/'output'/(f'{ep}_FULL.mp4' if act == 'view' else f'shorts/{ep}_short_1.mp4')
            if f.exists(): os.startfile(f if act == 'view' else f.parent)
            else: LOG.append(f'{ep}: không còn file trên máy.')
        SNAP['t'] = 0
        back = '/dashboard' if self.headers.get('Referer', '').endswith('/dashboard') else '/'
        self.send_response(303); self.send_header('Location', back); self.end_headers()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--no-render', action='store_true'); ap.add_argument('--no-browser', action='store_true'); a = ap.parse_args()
    url = f'http://127.0.0.1:{PORT}/'
    try: srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    except OSError:
        webbrowser.open(url); sys.exit('Trung tâm đã chạy sẵn.')
    import guard; guard.low_priority()       # moi viec cua van phong (quet video, render) deu nhuong may
    if not a.no_render and not (WORK/'queue.stop').exists(): LOG.append(render_start())
    threading.Thread(target=watchdog, daemon=True).start()
    threading.Thread(target=keeper, daemon=True).start()
    threading.Thread(target=weekly_loop, daemon=True).start()
    threading.Thread(target=autopublish_loop, daemon=True).start()
    threading.Thread(target=boss_loop, daemon=True).start()
    threading.Thread(target=writer_loop, daemon=True).start()
    threading.Thread(target=meeting_loop, daemon=True).start()
    threading.Thread(target=build_loop, daemon=True).start()
    # cleanup_loop TẮT (29/12/2026): đặc tả 2.0 §15 cấm xoá bản duy nhất; bật lại khi có kho sao lưu và checksum
    print('Trung tâm điều khiển:', url, '- đóng cửa sổ này để tắt.')
    if not a.no_browser: webbrowser.open(url)
    srv.serve_forever()
