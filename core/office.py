"""Số liệu MIN CHILL 2.0 cho văn phòng 3D: tiến độ render, sự cố đang mở, kết quả kiểm tra sau đăng.
CHỈ ĐỌC: mở database ở chế độ chỉ đọc (không chạy migration, không khoá ghi của tiến trình đang chạy)."""
import contextlib, json, os, pathlib, re, sqlite3
from core import actions, budget, db, decisions, importer, render

LEVEL = {1: 'KHẨN', 2: 'KHẨN', 3: 'Cảnh báo', 4: 'Nhắc'}


def connect(path):
    con = sqlite3.connect(f'{pathlib.Path(path).resolve().as_uri()}?mode=ro', uri=True, timeout=5); con.row_factory = sqlite3.Row
    return con


def progress(work, sid, ep):
    """tiến độ của tập đang render, đọc từ lượt cuối trong nhật ký; chưa có gì thì None"""
    try: lines = (pathlib.Path(work)/render.log_name(sid, ep)).read_text('utf-8', 'replace').splitlines()
    except OSError: return None
    start = next((i for i in reversed(range(len(lines))) if lines[i].startswith(render.BEGIN)), None)
    if start is None: return None
    out = dict(ep=ep, percent=0, step='', started=lines[start][len(render.BEGIN):][11:16])
    for line in lines[start + 1:]:
        if m := re.match(r'TIEN_DO (\d+) ?(.*)', line): out.update(percent=min(100, int(m[1])), step=m[2].strip())
    return out


def label(p):
    ep = f"Tập {int(p['ep'][2:])}"
    return f"{ep} · {p['step']} · {p['percent']}%" if p['step'] else f'{ep} · đang render'


def read_watch(root=None):
    """cảnh báo do watchdog trên GitHub ghi (đọc bản origin đã fetch, không thì file trên máy)"""
    root = root or importer.ROOT
    try: local = json.loads((root/'series'/'watch.json').read_text('utf-8'))
    except (OSError, ValueError): local = {}
    return importer.origin(root, 'series/watch.json', local).get('alerts', [])


def snapshot(work, path=None):
    """{'render': ..., 'incidents': [...], 'posts': {...}}; không có database thì None"""
    path = pathlib.Path(path or db.default_path())
    if not path.exists(): return None
    with contextlib.closing(connect(path)) as con:
        running = con.execute("SELECT payload FROM tasks WHERE type='render' AND status='RUNNING' LIMIT 1").fetchone()
        job = running and json.loads(running['payload']); p = job and progress(work, job['series'], job['ep'])
        incidents = [dict(level=LEVEL.get(r['severity'], 'Nhắc'), subsystem=r['subsystem'], resource=r['resource'], cause=r['cause'], opened=r['opened_at'])
                     for r in con.execute('SELECT * FROM incidents WHERE resolved_at IS NULL ORDER BY severity, opened_at')]
        counts = {r['status']: r['n'] for r in con.execute('SELECT status, count(*) n FROM publish_jobs GROUP BY status')}
        checked = con.execute('SELECT max(verified_at) FROM publish_jobs').fetchone()[0] if db.version(con) >= 3 else None
        calls, decided, plan = 0, [], []
        if db.version(con) >= 6: plan = actions.open_list(con)[:8]
        watch = read_watch()
        incidents += [dict(level='Cảnh báo', subsystem='watch', resource='GitHub', cause=a, opened='') for a in watch]
        if db.version(con) >= 4:
            calls = budget.used(con)
            decided = [dict(decision=r['decision'], reason=r['reason'], outcome=r['outcome']) for r in decisions.recent(con, 5)]
    return dict(render=p and dict(p, label=label(p)), incidents=incidents, calls_today=calls, decisions=decided, actions=plan,
                posts=dict(published=counts.get('PUBLISHED', 0), scheduled=counts.get('SCHEDULED', 0),
                           problems=counts.get('UNKNOWN', 0) + counts.get('FAILED', 0), checked=checked))
