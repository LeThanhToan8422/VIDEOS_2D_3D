"""Vòng làm việc: nhận việc, gia hạn lease trong lúc chạy, ghi kết quả. handlers = {type: hàm(payload, task)}."""
import threading
from core import config, db, failures, queue


def run_one(path, worker, lanes, handlers):
    """chạy tối đa một việc; trả về task_id hoặc None"""
    con = db.connect(path)
    try:
        task = queue.claim(con, worker, lanes)
        if not task: return None
        tid = task['task_id']; stop = threading.Event(); every = config.get(con, 'queue.lease_seconds') / 3

        def beat():
            c = db.connect(path)
            try:
                while not stop.wait(every): queue.heartbeat(c, tid, worker)
            except queue.Lost: pass
            finally: c.close()

        t = threading.Thread(target=beat, daemon=True); t.start()
        try:
            handler = handlers.get(task['type'])
            if not handler: queue.fail(con, tid, worker, f'không có handler cho {task["type"]}', permanent=True)
            else:
                handler(task['payload'], task)
                queue.complete(con, tid, worker)
        except queue.Lost: pass                                  # việc đã bị thu hồi: bỏ kết quả
        except queue.Later as e: queue.release(con, tid, worker, str(e), e.seconds)
        except Exception as e:
            kind = failures.classify(e); note = f'[{kind}] {type(e).__name__}: {e}'
            try:
                # hành động ra ngoài lỗi (kể cả timeout) thì không biết đã xảy ra chưa: không tự thử lại
                if kind == 'quota' and not task['side_effect']: queue.release(con, tid, worker, note[:300], failures.retry_after(e))
                else:
                    queue.fail(con, tid, worker, note, permanent=bool(task['side_effect']) or kind in ('auth', 'input'))
                    if kind == 'auth': db.open_incident(con, 2, 'credential', task['type'], f'{note[:200]} – {failures.NEXT[kind]}')
            except queue.Lost: pass
        finally:
            stop.set(); t.join(5)
        return tid
    finally:
        con.close()
