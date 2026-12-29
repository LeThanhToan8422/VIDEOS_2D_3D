"""Một lượt canh: thu hồi việc của worker đã chết, mở/đóng sự cố theo health check.
Chạy bằng tiến trình riêng (lịch hệ điều hành) để không chết theo hệ thống đang được canh."""
from core import db, health, queue


def once(con, root):
    n = queue.reclaim(con)
    result = health.check(con, root)
    for c in result:
        if c['name'] in ('dead_letter', 'incidents', 'backlog'): continue      # đã có sự cố riêng, hoặc chỉ là cảnh báo
        if c['ok']: db.resolve_incident(con, 'health', c['name'], 'watchdog: đã ổn lại')
        else: db.open_incident(con, 2 if c['name'] == 'database' else 3, 'health', c['name'], c['detail'])
    return n, result
