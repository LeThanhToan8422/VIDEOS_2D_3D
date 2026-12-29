"""Sổ quyết định (đặc tả §7). Mỗi vấn đề (key) chỉ một quyết định đang mở; đến hạn thì chấm kết quả thật."""
import datetime as dt
from core import db


def record(con, key, actor, evidence, options, decision, reason, expected, review_days=1, confidence='medium'):
    """None nếu vấn đề này đã có quyết định đang chờ đánh giá"""
    with db.tx(con):
        if con.execute('SELECT 1 FROM decision_keys WHERE key=? AND open=1', (key,)).fetchone(): return None
        did = db.new_id(); due = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=review_days)).isoformat(timespec='seconds')
        con.execute('INSERT INTO decisions VALUES(?,?,?,?,?,?,?,?,?,?,?)', (did, actor, db.dumps(evidence), db.dumps(options), decision, reason, confidence, expected, due, None, db.now()))
        con.execute('INSERT INTO decision_keys VALUES(?,?,1)', (key, did))
        db.audit(con, actor, 'decision', key, after={'decision': decision}, reason=reason)
    return did


def review(con, still_true, now=None):
    """still_true: tập các key vẫn còn vấn đề. Quyết định đến hạn hoặc vấn đề đã hết thì đóng và ghi kết quả"""
    now = now or db.now(); closed = []
    with db.tx(con):
        for r in con.execute('SELECT k.key, k.decision_id, d.review_at FROM decision_keys k JOIN decisions d USING(decision_id) WHERE k.open=1').fetchall():
            gone = r['key'] not in still_true
            if not gone and r['review_at'] > now: continue
            outcome = 'đã hết vấn đề' if gone else 'đến hạn mà vấn đề vẫn còn'
            con.execute('UPDATE decisions SET outcome=? WHERE decision_id=?', (outcome, r['decision_id']))
            con.execute('UPDATE decision_keys SET open=0 WHERE decision_id=?', (r['decision_id'],)); closed.append((r['key'], outcome))
    return closed


def history(con, key, limit=5):
    """đọc lại quyết định cũ cùng loại trước khi quyết lại"""
    return con.execute('SELECT d.* FROM decisions d JOIN decision_keys k USING(decision_id) WHERE k.key=? ORDER BY d.created_at DESC, d.rowid DESC LIMIT ?', (key, limit)).fetchall()


def recent(con, limit=10):
    return con.execute('SELECT k.key, k.open, d.decision, d.reason, d.outcome, d.created_at FROM decisions d JOIN decision_keys k USING(decision_id) ORDER BY d.created_at DESC, d.rowid DESC LIMIT ?', (limit,)).fetchall()
