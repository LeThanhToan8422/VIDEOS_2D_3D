"""Số liệu MIN CHILL 2.0 cho văn phòng 3D: tiến độ render, sự cố đang mở, kết quả kiểm tra sau đăng.
CHỈ ĐỌC: mở database ở chế độ chỉ đọc (không chạy migration, không khoá ghi của tiến trình đang chạy)."""
import contextlib, json, os, pathlib, re, sqlite3
from core import actions, budget, db, decisions, importer

SCENES = 8
LEVEL = {1: 'KHẨN', 2: 'KHẨN', 3: 'Cảnh báo', 4: 'Nhắc'}


def default_series():
    return json.loads((importer.ROOT/'series'/'kenh.json').read_text('utf-8'))['default_series']


def connect(path):
    con = sqlite3.connect(f'{pathlib.Path(path).resolve().as_uri()}?mode=ro', uri=True, timeout=5); con.row_factory = sqlite3.Row
    return con


def progress(work, sid, ep):
    """tiến độ của tập đang render, đọc từ file trạng thái và thư mục khung; chưa có gì thì None"""
    work = pathlib.Path(work); name = ep if sid == default_series() else f'{sid}_{ep}'
    try: lines = (work/f'run_{name}.status.txt').read_text('utf-8', 'replace').splitlines()
    except OSError: return None
    done = sum(' XONG ' in x and x.split()[1].startswith('scene') or 'da xong, bo qua' in x for x in lines)
    out = dict(ep=ep, scene=None, frames=0, total=0, scenes_done=done, percent=int(done/SCENES*100), failed=any('FAILED' in x for x in lines),
               finishing=done >= SCENES, started=lines[0][:5] if lines else '')
    for line in reversed(lines):
        if m := re.search(r'(scene(\d\d)): render lan \d+, da co \d+/(\d+)', line):
            if out['finishing'] or any(f' {m[1]}: XONG' in x for x in lines): break
            frames = sum(1 for _ in (work/sid/ep/m[1]/'frames').glob('*.png'))
            out.update(scene=int(m[2]), frames=frames, total=int(m[3]), percent=int((done + min(1, frames/int(m[3])))/SCENES*100)); break
    return out


def label(p):
    ep = f"Tập {int(p['ep'][2:])}"
    if p['finishing']: return f'{ep} · đang ghép bản full'
    if p['scene']: return f"{ep} · cảnh {p['scene']}/{SCENES} · khung {p['frames']}/{p['total']} · cả tập {p['percent']}%"
    return f"{ep} · đã xong {p['scenes_done']}/{SCENES} cảnh"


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
