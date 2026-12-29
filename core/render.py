"""Hàng đợi render chung cho mọi series, chạy trên core.queue (lane 'render', mỗi lúc một tập).
Tập được gọi bằng (series, ep). Một tập chỉ có một việc: idempotency key 'render:<series>:<ep>'."""
import json, os, pathlib, subprocess, sys
from core import db, queue

LANE = 'render'
LIVE = ('QUEUED', 'RETRY_WAIT', 'RUNNING')


def key(sid, ep): return f'render:{sid}:{ep}'


def jobs(con, *statuses):
    q = f"SELECT * FROM tasks WHERE type='render' AND status IN ({','.join('?'*len(statuses))}) ORDER BY priority DESC, created_at, rowid"
    return [dict(r, payload=json.loads(r['payload'])) for r in con.execute(q, statuses)]


def jobs_of(row): return [dict(row, payload=json.loads(row['payload']))]


def find(con, sid, ep): return con.execute('SELECT * FROM tasks WHERE idempotency_key=?', (key(sid, ep),)).fetchone()


def add(con, sid, ep, top=False, actor='system'):
    """thêm (hoặc đưa lại) vào hàng đợi; đang chạy thì để nguyên"""
    with db.tx(con):
        best = con.execute("SELECT coalesce(max(priority), 0) FROM tasks WHERE type='render' AND status IN ('QUEUED','RETRY_WAIT')").fetchone()[0]
        priority = best + 1 if top else 0
        tid, new = queue.enqueue(con, 'render', {'series': sid, 'ep': ep}, key(sid, ep), lane=LANE, priority=priority, actor=actor)
        if not new:
            row = queue.get(con, tid)
            if row['status'] != 'RUNNING':
                if row['status'] not in ('QUEUED', 'RETRY_WAIT'): queue.requeue(con, tid, actor, 'thêm lại vào hàng đợi')
                if top: con.execute('UPDATE tasks SET priority=? WHERE task_id=?', (priority, tid))
    return tid


def remove(con, sid, ep, actor='system', reason='bỏ khỏi hàng đợi'):
    """False nếu đang render (không bỏ giữa chừng)"""
    with db.tx(con):
        row = find(con, sid, ep)
        if not row or row['status'] in ('SUCCEEDED', 'CANCELLED'): return True
        if row['status'] == 'RUNNING': return False
        queue.cancel(con, row['task_id'], actor, reason)
        db.resolve_incident(con, 'queue', row['task_id'], reason)
    return True


def alive(owner):
    """worker tên dạng 'render:<pid>' còn sống không"""
    import psutil
    try: return psutil.pid_exists(int(owner.rsplit(':', 1)[1]))
    except (AttributeError, ValueError, IndexError): return False


def recover(con, is_alive=alive):
    """máy tắt / đóng cửa sổ giữa chừng: trả việc về hàng đợi ngay, không tính là một lần hỏng (render chạy tiếp được)"""
    with db.tx(con):
        dead = [r for r in jobs(con, 'RUNNING') if not is_alive(r['lease_owner'])]
        for r in dead: queue.release(con, r['task_id'], 'render', 'tiến trình render trước đã tắt')
    return len(dead)


def current(con, is_alive=alive):
    return next((r['payload'] for r in jobs(con, 'RUNNING') if is_alive(r['lease_owner'])), None)


class Runner:
    """handler của việc render. root = thư mục repo, work = tdk_work; mọi thứ riêng của series nằm ở series/<mã>/series.json"""

    def __init__(self, root, work, published, ready=lambda sid, ep: True):
        """ready: khung mẫu đã duyệt chưa; chưa thì việc nằm chờ, không tính là hỏng"""
        self.series = pathlib.Path(root)/'series'; self.work = pathlib.Path(work); self.published = published; self.ready = ready

    def files(self, sid, ep):
        """(video full, tên dùng cho file trạng thái/nhật ký)"""
        default = json.loads((self.series/'kenh.json').read_text('utf-8'))['default_series']
        return self.series/sid/'output'/f'{ep}_FULL.mp4', ep if sid == default else f'{sid}_{ep}', sid == default

    def finished(self, sid, ep):
        """đã có full và lượt trước kết thúc sạch thì không render lại"""
        full, name, default = self.files(sid, ep)
        status = self.work/f'run_{name}.status.txt'
        if not full.exists() or not status.exists(): return False
        lines = status.read_text('utf-8', 'replace').strip().splitlines()
        return bool(lines) and 'KET THUC - khong loi' in lines[-1]

    def __call__(self, payload, task):
        sid, ep = payload['series'], payload['ep']; full, name, default = self.files(sid, ep)
        if self.published(sid, ep) or self.finished(sid, ep): return
        if not self.ready(sid, ep): raise queue.Later(600, 'chờ duyệt khung mẫu')
        try: script = self.series/sid/json.loads((self.series/sid/'series.json').read_text('utf-8'))['render']
        except (OSError, ValueError, KeyError): script = None
        if not script or not script.exists(): raise RuntimeError(f'{sid}: series.json không có lệnh render')
        env = dict(os.environ) if default else dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
        with open(self.work/f'run_{name}.log', 'a', encoding='utf-8') as log:
            code = subprocess.run([sys.executable, '-X', 'utf8', str(script), ep], stdout=log, stderr=subprocess.STDOUT, env=env).returncode
        if code: raise RuntimeError(f'lệnh render thoát mã {code}, xem run_{name}.log')
        if not full.exists(): raise RuntimeError('render xong nhưng không có video full')
