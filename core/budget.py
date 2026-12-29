"""Ngân sách gọi Claude: đếm mỗi lượt gọi theo ngày (giờ VN) và chặn khi chạm trần `budget.daily_calls` (chỉ chủ sở hữu đặt; None = không giới hạn).
Gói thuê bao không cho biết tiền từng lượt nên đơn vị ngân sách là SỐ LƯỢT."""
import contextlib, datetime as dt
from core import config, db

VN = dt.timezone(dt.timedelta(hours=7))


def today(now=None): return (now or dt.datetime.now(VN)).astimezone(VN).date().isoformat()


def record(con, role, now=None):
    with db.tx(con): con.execute('INSERT INTO claude_calls(at, day, role) VALUES(?,?,?)', (db.now(), today(now), role))


def used(con, day=None): return con.execute('SELECT count(*) FROM claude_calls WHERE day=?', (day or today(),)).fetchone()[0]


def by_role(con, days=7):
    since = (dt.datetime.now(VN).date() - dt.timedelta(days=days - 1)).isoformat()
    return dict(con.execute('SELECT role, count(*) FROM claude_calls WHERE day>=? GROUP BY role ORDER BY 2 DESC', (since,)).fetchall())


def over(con=None):
    """câu giải thích nếu đã chạm trần, không thì None"""
    with contextlib.closing(db.connect()) if con is None else contextlib.nullcontext(con) as c:
        cap = config.get(c, 'budget.daily_calls'); n = used(c)
    return f'đã dùng {n}/{cap} lượt gọi Claude hôm nay, việc cần Claude chờ sang ngày mai' if cap and n >= cap else None


def note_call(role):
    with contextlib.closing(db.connect()) as con: record(con, role)
