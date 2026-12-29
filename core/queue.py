"""Hàng đợi bền trong SQLite: một việc một chủ (lease có hạn), idempotency, retry lùi dần có nhiễu, dead-letter.
QUEUED -> RUNNING -> SUCCEEDED | RETRY_WAIT -> RUNNING | DEAD_LETTER | CANCELLED.
(RUNNING gộp luôn CLAIMED của đặc tả: nhận việc là bắt đầu chạy, không có khoảng giữa.)
Việc có side_effect (đăng bài, gửi phản hồi) mà worker chết giữa chừng thì KHÔNG tự chạy lại: vào dead-letter chờ đối chiếu."""
import json, random, time
from core import agents, config, db

READY = ('QUEUED', 'RETRY_WAIT')


class Later(Exception):
    """handler chưa làm được lúc này (vd hết hạn mức): chờ, không tính là một lần hỏng"""
    def __init__(self, seconds, reason): super().__init__(reason); self.seconds = seconds


class Lost(Exception):
    """lease đã hết hoặc thuộc về worker khác: phải bỏ kết quả"""


def enqueue(con, type, payload, key, lane='cpu', priority=0, side_effect=False, max_attempts=None, not_before=0, actor='system'):
    """trùng idempotency key thì trả về việc cũ, không tạo thêm. Trả về (task_id, mới_tạo)"""
    with db.tx(con):
        old = con.execute('SELECT task_id FROM tasks WHERE idempotency_key=?', (key,)).fetchone()
        if old: return old['task_id'], False
        tid = db.new_id(); t = db.now()
        con.execute('INSERT INTO tasks(task_id, type, lane, payload, status, priority, max_attempts, side_effect, idempotency_key, not_before, correlation_id, created_at, updated_at) '
                    'VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)', (tid, type, lane, db.dumps(payload), 'QUEUED', priority, max_attempts or config.get(con, 'queue.max_attempts'),
                                                         int(side_effect), key, not_before, tid, t, t))
        db.audit(con, actor, 'task.enqueue', tid, after={'type': type, 'key': key}, correlation_id=tid)
    return tid, True


def _finish(con, row, status, error, actor, not_before=0):
    con.execute('UPDATE tasks SET status=?, error=?, lease_owner=NULL, lease_until=NULL, not_before=?, updated_at=? WHERE task_id=?', (status, error, not_before, db.now(), row['task_id']))
    db.audit(con, actor, 'task.status', row['task_id'], row['status'], status, error or '', row['correlation_id'])
    if status == 'DEAD_LETTER': db.open_incident(con, 3, 'queue', row['task_id'], f'{row["type"]}: {error}')


def reclaim(con, at=None):
    """thu hồi việc của worker đã chết (lease quá hạn)"""
    at = at or time.time()
    with db.tx(con):
        rows = con.execute("SELECT * FROM tasks WHERE status='RUNNING' AND lease_until<?", (at,)).fetchall()
        for r in rows:
            if r['side_effect']: _finish(con, r, 'DEAD_LETTER', 'worker chết giữa hành động có tác dụng ra ngoài: đối chiếu trước khi chạy lại', 'watchdog')
            elif r['attempts'] >= r['max_attempts']: _finish(con, r, 'DEAD_LETTER', 'hết số lần thử (worker chết)', 'watchdog')
            else: _finish(con, r, 'RETRY_WAIT', 'lease hết hạn', 'watchdog', at + backoff(r['attempts']))
    return len(rows)


def claim(con, worker, lanes, at=None):
    """nhận một việc, hoặc None. Tôn trọng PAUSE/DRAIN và giới hạn chạy song song của từng lane (tính trên mọi worker)"""
    at = at or time.time()
    with db.tx(con):
        reclaim(con, at)
        if config.get(con, 'queue.mode') != 'RUN': return None
        limits = config.get(con, 'queue.lane_limits')
        busy = dict(con.execute("SELECT lane, count(*) FROM tasks WHERE status='RUNNING' GROUP BY lane").fetchall())
        free = [l for l in lanes if busy.get(l, 0) < limits.get(l, 1)]
        if not free: return None
        row = con.execute(f"SELECT * FROM tasks WHERE status IN ('QUEUED','RETRY_WAIT') AND not_before<=? AND lane IN ({','.join('?'*len(free))}) "
                          'ORDER BY priority DESC, created_at, rowid LIMIT 1', (at, *free)).fetchone()
        if not row: return None
        con.execute("UPDATE tasks SET status='RUNNING', attempts=attempts+1, lease_owner=?, lease_until=?, error=NULL, updated_at=? WHERE task_id=?",
                    (worker, at + config.get(con, 'queue.lease_seconds'), db.now(), row['task_id']))
        db.audit(con, worker, 'task.status', row['task_id'], row['status'], 'RUNNING', 'claim', row['correlation_id'])
    return dict(get(con, row['task_id']), payload=json.loads(row['payload']))


def get(con, task_id): return con.execute('SELECT * FROM tasks WHERE task_id=?', (task_id,)).fetchone()


def _owned(con, task_id, worker):
    row = get(con, task_id)
    if not row or row['status'] != 'RUNNING' or row['lease_owner'] != worker: raise Lost(f'{worker} không còn giữ việc {task_id}')
    return row


def heartbeat(con, task_id, worker, progress=None):
    with db.tx(con):
        _owned(con, task_id, worker)
        con.execute('UPDATE tasks SET lease_until=?, progress=coalesce(?, progress), updated_at=? WHERE task_id=?',
                    (time.time() + config.get(con, 'queue.lease_seconds'), progress, db.now(), task_id))


def complete(con, task_id, worker):
    with db.tx(con):
        row = _owned(con, task_id, worker)
        _finish(con, row, 'SUCCEEDED', None, worker)


def backoff(attempt): return min(3600, 30 * 2 ** (attempt - 1)) * random.uniform(.8, 1.2)


def fail(con, task_id, worker, error, permanent=False):
    with db.tx(con):
        row = _owned(con, task_id, worker)
        if permanent or row['attempts'] >= row['max_attempts']: _finish(con, row, 'DEAD_LETTER', error[:500], worker)
        else: _finish(con, row, 'RETRY_WAIT', error[:500], worker, time.time() + backoff(row['attempts']))


def release(con, task_id, actor, reason, delay=0):
    """trả việc đang chạy về hàng đợi mà không tính lần thử (chỉ khi biết chắc worker đã tắt và việc chạy lại an toàn)"""
    with db.tx(con):
        row = get(con, task_id)
        if not row or row['status'] != 'RUNNING' or row['side_effect']: raise Lost('không trả lại được việc này')
        con.execute('UPDATE tasks SET attempts=max(attempts-1, 0) WHERE task_id=?', (task_id,))
        _finish(con, row, 'QUEUED', reason, actor, time.time() + delay if delay else 0)


def requeue(con, task_id, actor, reason):
    """chạy lại việc đã kết thúc (xong, huỷ, hoặc dead-letter) theo yêu cầu rõ ràng"""
    with db.tx(con):
        row = get(con, task_id)
        if not row or row['status'] not in ('SUCCEEDED', 'CANCELLED', 'DEAD_LETTER'): raise Lost('việc chưa kết thúc')
        con.execute('UPDATE tasks SET attempts=0 WHERE task_id=?', (task_id,))
        _finish(con, row, 'QUEUED', reason, actor)
        db.resolve_incident(con, 'queue', task_id, f'{actor}: {reason}')


def cancel(con, task_id, actor, reason):
    with db.tx(con):
        row = get(con, task_id)
        if not row or row['status'] not in (*READY, 'DEAD_LETTER'): raise Lost('chỉ huỷ được việc chưa chạy')
        _finish(con, row, 'CANCELLED', reason, actor)


def retry_dead(con, task_id, actor, reason):
    """chạy lại việc trong dead-letter sau khi đã đối chiếu"""
    agents.require(con, actor, 'decide')
    with db.tx(con):
        row = get(con, task_id)
        if not row or row['status'] != 'DEAD_LETTER': raise Lost('việc không ở dead-letter')
        con.execute('UPDATE tasks SET attempts=0 WHERE task_id=?', (task_id,))
        _finish(con, row, 'QUEUED', reason, actor)
        db.resolve_incident(con, 'queue', task_id, f'{actor}: {reason}')
