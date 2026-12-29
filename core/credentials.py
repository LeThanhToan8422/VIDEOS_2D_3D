"""Khoá đăng nhập còn dùng được không, và luồng đăng trên GitHub có đang bật không. Chỉ đọc; không in giá trị khoá."""
import datetime as dt
import requests
from core import db
from core.publishing import buffer, channel as ch, youtube

WARN_DAYS = 14


def check_youtube():
    youtube.check_channel(youtube.token()); return 'dùng được'


def check_buffer():
    buffer.gql('{account{organizations{id}}}'); return 'dùng được'


def check_github():
    s = ch.secret('github'); head = {'Authorization': 'Bearer ' + s['token'], 'Accept': 'application/vnd.github+json'}
    r = requests.get(f"https://api.github.com/repos/{ch.CFG['repo']}/actions/workflows/publish.yml" if ch.CFG.get('repo') else 'https://api.github.com/user', headers=head, timeout=60); r.raise_for_status()
    if r.json().get('state') not in (None, 'active'): raise RuntimeError(f"luồng đăng publish-tdk đang tắt ({r.json()['state']})")
    end = r.headers.get('github-authentication-token-expiration')
    if end:
        left = (dt.datetime.strptime(end[:10], '%Y-%m-%d').date() - dt.date.today()).days
        if left < WARN_DAYS: raise RuntimeError(f'khoá GitHub hết hạn sau {left} ngày')
        return f'dùng được, hết hạn sau {left} ngày'
    return 'dùng được'


CHECKS = {'youtube': check_youtube, 'buffer': check_buffer, 'github': check_github}


def run(con, checks=CHECKS):
    out = {}
    for name, check in checks.items():
        try: out[name] = (True, check()); db.resolve_incident(con, 'credential', name, out[name][1])
        except (Exception, SystemExit) as e:
            msg = str(e) if isinstance(e, RuntimeError) else f'không dùng được ({type(e).__name__})'
            out[name] = (False, msg); db.open_incident(con, 2, 'credential', name, msg[:200])
    return out
