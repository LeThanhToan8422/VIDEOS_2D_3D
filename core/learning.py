"""Mỗi sự cố nặng đã gỡ và mỗi Short đủ 48 giờ để lại một ghi chú trong bộ nhớ (thử nghiệm đã có ở analytics.evaluate)."""
from core import memory, outcomes


def run(con):
    """trả về số ghi chú mới"""
    have = {r[0] for r in con.execute('SELECT source FROM memory_notes')}; n = 0
    for r in con.execute('SELECT incident_id, subsystem, resource, cause, resolution FROM incidents WHERE resolved_at IS NOT NULL AND severity<=2').fetchall():
        source = f"incident:{r['incident_id']}"
        if source in have: continue
        memory.add(con, 'incident', 'fact', f"{r['subsystem']} {r['resource']}: {r['cause'][:200]} → {(r['resolution'] or '')[:160]}", source, 'vừa', days=180); n += 1
    for item, (_, views) in outcomes.shorts(con).items():
        if views is None or f'48h:{item}' in have: continue
        memory.add(con, 'audience', 'observation', f'{item}: {views} view sau 48 giờ.', f'48h:{item}', 'thấp', days=90); n += 1
    return n


def for_engineer(con, limit=3):
    """sự cố đã gặp, để người sửa mã không lặp lại"""
    notes = memory.current(con, 'incident')[:limit]
    return ('\nSự cố đã gặp gần đây (dữ liệu): ' + ' ; '.join(x['content'][:200] for x in notes)) if notes else ''
