"""Ngắt mạch theo nhà cung cấp (đặc tả §16.1): lỗi liên tiếp thì nghỉ, không gửi dồn dập; việc vẫn nằm trong hàng đợi.
Hết giờ nghỉ cho thử một lượt: được thì đóng mạch, lỗi nữa thì nghỉ gấp đôi (tối đa 6 giờ)."""
import time
from core import db

LIMIT, BASE, MAX = 3, 600, 6*3600


def wait(con, provider, now=None):
    """số giây còn phải nghỉ; 0 = được gọi"""
    r = con.execute('SELECT open_until FROM breakers WHERE provider=?', (provider,)).fetchone()
    return max(0, int((r['open_until'] if r else 0) - (now or time.time())))


def ok(con, provider):
    with db.tx(con):
        con.execute('UPDATE breakers SET failures=0, open_until=0, updated_at=? WHERE provider=?', (db.now(), provider))
        db.resolve_incident(con, 'provider', provider, 'gọi được lại')


def fail(con, provider, error, now=None):
    now = now or time.time()
    with db.tx(con):
        con.execute('INSERT INTO breakers(provider, failures, updated_at) VALUES(?,1,?) ON CONFLICT(provider) DO UPDATE SET failures=failures+1, updated_at=excluded.updated_at', (provider, db.now()))
        n = con.execute('SELECT failures FROM breakers WHERE provider=?', (provider,)).fetchone()[0]
        if n < LIMIT: return 0
        rest = min(MAX, BASE * 2 ** (n - LIMIT))
        con.execute('UPDATE breakers SET open_until=? WHERE provider=?', (now + rest, provider))
        db.open_incident(con, 2, 'provider', provider, f'{provider} lỗi {n} lần liên tiếp, nghỉ {rest//60} phút: {str(error)[:200]}')
    return rest
