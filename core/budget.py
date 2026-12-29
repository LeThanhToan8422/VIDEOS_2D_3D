"""Ngân sách gọi Claude: đếm mỗi lượt gọi theo ngày (giờ VN) và chặn khi chạm trần `budget.daily_calls` (chỉ chủ sở hữu đặt; None = không giới hạn).
Gói thuê bao không cho biết tiền từng lượt nên đơn vị ngân sách là SỐ LƯỢT."""
import contextlib, datetime as dt, os
from core import config, db

VN = dt.timezone(dt.timedelta(hours=7))


def today(now=None): return (now or dt.datetime.now(VN)).astimezone(VN).date().isoformat()


def episode():
    """tập đang làm, do điều phối đặt cho tiến trình con"""
    return os.environ.get('CHILL_EPISODE') or None


def record(con, role, now=None):
    with db.tx(con): con.execute('INSERT INTO claude_calls(at, day, role, episode) VALUES(?,?,?,?)', (db.now(), today(now), role, episode()))


def used(con, day=None): return con.execute('SELECT count(*) FROM claude_calls WHERE day=?', (day or today(),)).fetchone()[0]


def by_role(con, days=7):
    since = (dt.datetime.now(VN).date() - dt.timedelta(days=days - 1)).isoformat()
    return dict(con.execute('SELECT role, count(*) FROM claude_calls WHERE day>=? GROUP BY role ORDER BY 2 DESC', (since,)).fetchall())


def limits(con, role=None):
    """[(tên trần, đã dùng, trần)] đang đặt"""
    out = [('hôm nay', used(con), config.get(con, 'budget.daily_calls')),
           ('tháng này', con.execute('SELECT count(*) FROM claude_calls WHERE day LIKE ?', (today()[:7] + '%',)).fetchone()[0], config.get(con, 'budget.monthly_calls'))]
    if role:
        cap = config.get(con, 'budget.role_daily_calls').get(role)
        if cap is not None: out.append((f'vai {role} hôm nay', con.execute('SELECT count(*) FROM claude_calls WHERE day=? AND role=?', (today(), role)).fetchone()[0], cap))
    if episode():
        out.append((f'cho {episode()}', con.execute('SELECT count(*) FROM claude_calls WHERE episode=?', (episode(),)).fetchone()[0], config.get(con, 'budget.episode_calls')))
    return [x for x in out if x[2] is not None]


def over(con=None, role=None):
    """câu giải thích nếu đã chạm trần, không thì None"""
    with contextlib.closing(db.connect()) if con is None else contextlib.nullcontext(con) as c:
        hit = next(((w, n, cap) for w, n, cap in limits(c, role) if n >= cap), None)
    return f'đã dùng {hit[1]}/{hit[2]} lượt gọi Claude {hit[0]}, việc cần Claude chờ sang kỳ sau' if hit else None


def warn(con):
    """mở sự cố khi dùng tới ngưỡng cảnh báo, tự đóng khi sang kỳ mới"""
    pct = config.get(con, 'budget.alert_percent'); near = [f'{n}/{cap} lượt {w}' for w, n, cap in limits(con) if n*100 >= cap*pct]
    if near: db.open_incident(con, 3, 'budget', 'claude', 'sắp chạm trần: ' + ', '.join(near))
    else: db.resolve_incident(con, 'budget', 'claude', 'dưới ngưỡng cảnh báo')


def note_call(role):
    with contextlib.closing(db.connect()) as con: record(con, role)
