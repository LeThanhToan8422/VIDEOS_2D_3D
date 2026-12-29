"""Hàng đợi render chung cho mọi series, dạng tên cũ cho các công cụ: "ep10" (series mặc định) hoặc "what_if:ep06".
Việc thật nằm trong database (core/render.py). Hàng đợi file cũ (render_queue.*) được nạp một lần rồi đổi tên thành *.cu."""
import contextlib, json, os, pathlib, subprocess, sys, time
import paths
sys.path.insert(0, str(paths.ROOT))
from core import db, queue, render

TDK = 'tay_du_ky'; W = paths.WORK.parent; ALL = paths.ROOT/'series'
OLD = ('render_queue.txt', 'render_queue.done', 'render_queue.failed', 'queue.now')


def split(e): sid, _, ep = e.rpartition(':'); return sid or TDK, ep
def entry(sid, ep): return ep if sid == TDK else f'{sid}:{ep}'
def full(e): sid, ep = split(e); return ALL/sid/'output'/f'{ep}_FULL.mp4'
def names(rows): return [entry(r['payload']['series'], r['payload']['ep']) for r in rows]


@contextlib.contextmanager
def session():
    con = db.connect(os.environ.get('CHILL_DB') or W/'chill.db')
    try:
        if (W/'render_queue.txt').exists(): import_old(con)
        yield con
    finally: con.close()


def import_old(con):
    read = lambda n: (W/n).read_text().split() if (W/n).exists() else []
    done = read('render_queue.done'); bad = read('render_queue.failed')
    with db.tx(con):
        if not (W/'render_queue.txt').exists(): return                 # tiến trình khác vừa nạp
        for e in read('render_queue.txt'):
            if e in done and (e not in bad or full(e).exists()): continue
            tid = render.add(con, *split(e), actor='importer')
            if e in done: con.execute("UPDATE tasks SET status='DEAD_LETTER', error='hỏng 3 lần ở hàng đợi cũ' WHERE task_id=?", (tid,))
        for n in OLD:
            if (W/n).exists(): os.replace(W/n, W/f'{n}.cu')


_POSTED = {}                                                    # sid -> (luc doc, tap da dang)


def _posted(sid):
    """gop ban o may va ban tren origin/master: may dang bai (GitHub Actions) ghi len do, ban o may co the cu"""
    t, eps = _POSTED.get(sid, (0, None))
    if time.time() - t < 60: return eps
    texts = []
    try: texts.append((ALL/sid/'publish'/'state.json').read_text('utf-8'))
    except OSError: pass
    try:
        r = subprocess.run(['git', '-C', str(paths.ROOT), 'show', f'origin/master:series/{sid}/publish/state.json'], capture_output=True, text=True, encoding='utf-8', timeout=30)
        if not r.returncode: texts.append(r.stdout)
    except (OSError, subprocess.SubprocessError): pass
    eps = set()
    for text in texts:
        try: st = json.loads(text)
        except ValueError: continue
        # 'submitting'/'unknown' co the da len nen tang: cung coi la da dang
        eps |= {k[:4] for k, v in st.items() if k != 'days' and any(isinstance(p, dict) and p.get('state') in ('uploaded', 'queued', 'submitting', 'unknown') for p in v.values())}
    _POSTED[sid] = (time.time(), eps); return eps


def published(e):
    """noi quy: tap da dang hoac da hen lich thi KHONG render lai (dang lai se trung)"""
    sid, ep = split(e); return ep in _posted(sid)


def pending(sid=None):
    with session() as con: rows = render.jobs(con, *render.LIVE)
    return [e for e in names(rows) if (sid is None or split(e)[0] == sid) and not published(e)]


def failed(sid=None):
    """da bi bo sau 3 lan hong ma van chua co video"""
    with session() as con: rows = render.jobs(con, 'DEAD_LETTER')
    return sorted(e for e in names(rows) if not full(e).exists() and (sid is None or split(e)[0] == sid) and not published(e))


def add(e, top=False):
    with session() as con: render.add(con, *split(e), top=top)


def remove(e):
    with session() as con: return render.remove(con, *split(e))


def current():
    with session() as con: p = render.current(con)
    return entry(p['series'], p['ep']) if p else ''
