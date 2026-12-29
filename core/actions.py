"""Kế hoạch hành động (đặc tả §22.2): việc gì, ai lo, hạn nào, đang ra sao. Cùng một việc chỉ mở một dòng."""
import datetime as dt
from core import db


def today(): return dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date()


def add(con, key, title, owner, days=7):
    """trả về True nếu mới mở"""
    with db.tx(con):
        return bool(con.execute('INSERT OR IGNORE INTO actions(action_id, key, title, owner, due, created_at) VALUES(?,?,?,?,?,?)',
                                (db.new_id(), key, title, owner, (today() + dt.timedelta(days=days)).isoformat(), db.now())).rowcount)


def close(con, key, note, status='DONE'):
    with db.tx(con):
        n = con.execute("UPDATE actions SET status=?, note=?, closed_at=? WHERE key=? AND status='OPEN'", (status, note, db.now(), key)).rowcount
        if n: db.audit(con, 'ceo', 'action.close', key, after=status, reason=note)
    return bool(n)


def open_list(con):
    now = today().isoformat()
    return [dict(r, late=r['due'] < now) for r in con.execute("SELECT key, title, owner, due FROM actions WHERE status='OPEN' ORDER BY due, created_at, rowid")]
