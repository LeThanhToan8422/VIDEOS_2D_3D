"""Cấu hình vận hành có version, kiểm tra kiểu/giới hạn, rollback. Khoá 'owner' chỉ chủ sở hữu đổi được (Level C):
Claude không tự nới ngân sách, ngưỡng duyệt hay quyền của chính mình."""
import json
from core import db

# khoá: (mặc định, kiểm tra, chỉ chủ sở hữu)
def num(lo, hi): return lambda v: type(v) in (int, float) and lo <= v <= hi
def integer(lo, hi): return lambda v: type(v) is int and lo <= v <= hi
def clock(v): return isinstance(v, str) and len(v) == 5 and v[2] == ':' and v[:2].isdigit() and v[3:].isdigit() and int(v[:2]) < 24 and int(v[3:]) < 60

SPEC = {
    'timezone': ('Asia/Ho_Chi_Minh', lambda v: isinstance(v, str) and '/' in v, True),
    'meeting.time': ('09:00', clock, False),
    'meeting.max_per_day': (6, integer(0, 24), False),            # họp đột xuất: trần số lần một ngày
    'meeting.min_gap_minutes': (60, integer(0, 1440), False),     # chuyện dồn trong khoảng này thì gom một lần (sự cố nặng nhất họp ngay)
    'followup.auto_release': (False, lambda v: type(v) is bool, True),      # việc họp giao: bản sửa đạt test + review thì tự gộp
    'meeting.research_per_day': (3, integer(0, 6), False),        # trong đó được kèm nghiên cứu (tốn lượt Claude)
    'goal.full_views_7d': (50, integer(1, 10_000_000), True),     # mục tiêu người xem: trung vị view YouTube bản full sau 7 ngày
    'community.auto_reply': (False, lambda v: type(v) is bool, True),     # đăng trả lời công khai thay chủ kênh: mặc định tắt
    'community.max_replies_per_day': (10, integer(0, 100), True),
    'publish.time': ('12:00', clock, True),
    'publish.ahead_days': (2, integer(0, 7), False),
    'publish.verify_grace_hours': (6, num(1, 72), False),
    'publish.verify_every_hours': (6, num(1, 72), False),
    'backlog.target': (14, integer(1, 60), False),
    'backlog.max_new_per_day': (1, integer(0, 3), False),
    'qa.limits': ({'fps': '24/1', 'long': {'size': [1920, 1080], 'seconds': [60, 1200]}, 'short': {'size': [1080, 1920], 'seconds': [10, 180]},
                   'black_seconds': 3, 'silence_warn': 4, 'silence_block': 8, 'min_mean_db': -35, 'freeze_warn': 10},
                  lambda v: isinstance(v, dict) and {'fps', 'long', 'short', 'black_seconds', 'silence_warn', 'silence_block', 'min_mean_db', 'freeze_warn'} <= v.keys(), True),
    'pipeline.auto_package': (False, lambda v: type(v) is bool, False),
    'quality.pass': (8.0, num(8.0, 10), True),
    'quality.floor': (7.0, num(7.0, 10), True),
    'quality.boss_floor': (True, lambda v: type(v) is bool, True),      # Sếp cho đăng nguyên trạng từ quality.floor nếu không lỗi nặng
    'queue.mode': ('RUN', lambda v: v in ('RUN', 'PAUSE', 'DRAIN'), False),
    'queue.lane_limits': ({'render': 1, 'ai': 2, 'publish': 1, 'cpu': 2}, lambda v: isinstance(v, dict) and all(type(n) is int and 0 <= n <= 8 for n in v.values()), False),
    'queue.lease_seconds': (900, integer(30, 86400), False),
    'queue.max_attempts': (3, integer(1, 10), False),
    'disk.min_free_gb': (5, num(1, 500), False),
    'budget.daily_calls': (None, lambda v: v is None or type(v) is int and v > 0, True),
    'budget.monthly_calls': (None, lambda v: v is None or type(v) is int and v > 0, True),
    'budget.role_daily_calls': ({}, lambda v: isinstance(v, dict) and all(type(n) is int and n >= 0 for n in v.values()), True),
    'budget.episode_calls': (None, lambda v: v is None or type(v) is int and v > 0, True),     # tổng lượt cho một tập / một việc của series
    'budget.alert_percent': (80, integer(10, 100), True),
    'retention.delete_published_local': (False, lambda v: type(v) is bool, True),
    'ceo.use_claude': (False, lambda v: type(v) is bool, True),
    'maker.auto': (False, lambda v: type(v) is bool, False),     # rảnh thì tự mở phiên làm tập tiếp theo (tốn hạn mức Claude)
    'repair.enabled': (False, lambda v: type(v) is bool, True),
    'backup.master_dir': (None, lambda v: v is None or isinstance(v, str) and len(v) > 2, True),
}


def get(con, key):
    default = SPEC[key][0]
    row = con.execute('SELECT value FROM system_config_versions WHERE key=? ORDER BY version DESC LIMIT 1', (key,)).fetchone()
    return json.loads(row['value']) if row else default


def set(con, key, value, actor, reason):
    if key not in SPEC: raise KeyError(f'không có cấu hình: {key}')
    _, valid, owner_only = SPEC[key]
    if owner_only and actor != 'owner': raise PermissionError(f'{key} chỉ chủ sở hữu được đổi')
    if not valid(value): raise ValueError(f'giá trị không hợp lệ cho {key}: {value!r}')
    if not reason.strip(): raise ValueError('phải ghi lý do')
    with db.tx(con):
        old = get(con, key)
        n = con.execute('SELECT coalesce(max(version), 0)+1 FROM system_config_versions WHERE key=?', (key,)).fetchone()[0]
        con.execute('INSERT INTO system_config_versions VALUES(?,?,?,?,?,?)', (key, n, db.dumps(value), actor, reason, db.now()))
        db.audit(con, actor, 'config.set', key, old, value, reason)
    return n


def rollback(con, key, actor, reason):
    rows = con.execute('SELECT value FROM system_config_versions WHERE key=? ORDER BY version DESC LIMIT 2', (key,)).fetchall()
    if not rows: raise ValueError(f'{key} chưa đổi lần nào')
    return set(con, key, json.loads(rows[1]['value']) if len(rows) > 1 else SPEC[key][0], actor, f'rollback: {reason}')
