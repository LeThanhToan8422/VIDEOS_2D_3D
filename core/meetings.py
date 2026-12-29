"""Họp đột xuất: có chuyện mới thì họp ngay, không có thì không. Ngoài họp sáng hằng ngày.
Họp vận hành đọc trạng thái thật, không tốn lượt Claude. Chuyện liên quan người xem thì xếp thêm một lượt nghiên cứu (tốn lượt, có trần riêng).
Mỗi chuyện chỉ kéo một lần họp."""
import datetime as dt, statistics
from core import actions, budget, config, db, followup, importer, orchestrator, queue, teamreport

MIN_ITEMS, MIN_MEDIAN = 6, 50        # dưới mức này chưa đủ để gọi là bật lên hay tụt


def reasons(con, now):
    """[(mã, 'ops'|'market', nội dung, người lo hoặc None nếu không cần mở việc)]"""
    out = []
    for r in con.execute('SELECT incident_id, subsystem, resource, cause FROM incidents WHERE resolved_at IS NULL AND severity<=2 ORDER BY opened_at'):
        out.append((f"incident:{r['incident_id']}", 'ops', f"Sự cố {r['subsystem']} {r['resource']}: {r['cause'][:200]}", None if r['subsystem'] == 'episode' else 'ceo'))      # tập không đạt đã có việc sửa riêng
    for r in con.execute("SELECT task_id, type, error FROM tasks WHERE status='DEAD_LETTER' ORDER BY created_at"):
        out.append((f"task:{r['task_id']}", 'ops', f"Việc {r['type']} hỏng hẳn: {(r['error'] or '')[:200]}", 'engineer'))
    for a in actions.open_list(con):
        if a['late'] and not a['key'].startswith('meeting:'): out.append((f"late:{a['key']}", 'ops', f"Quá hạn: {a['title']} ({a['owner']})", None))
    since = (now - dt.timedelta(days=2)).astimezone(dt.timezone.utc).isoformat(timespec='seconds')
    for r in con.execute("SELECT experiment_id, hypothesis, decision FROM experiments WHERE status='CLOSED' AND closed_at>=?", (since,)):
        out.append((f"experiment:{r['experiment_id']}", 'market', f"Thí nghiệm có kết luận {r['decision']}: {r['hypothesis'][:160]}", None))
    return out + swings(con, now.date())


def swings(con, today):
    """Short YouTube đăng 2–5 ngày mà hơn hẳn hoặc kém hẳn trung vị"""
    seen = {}
    for r in con.execute("SELECT item, day, views FROM metrics WHERE platform='youtube' AND views IS NOT NULL AND item LIKE '%-s%' ORDER BY day"):
        first = seen.get(r['item'], (r['day'], 0))[0]; seen[r['item']] = (first, r['views'])
    if len(seen) < MIN_ITEMS: return []
    mid = statistics.median(v for _, v in seen.values())
    if mid < MIN_MEDIAN: return []
    out = []
    for item, (first, views) in sorted(seen.items()):
        if not 2 <= (today - dt.date.fromisoformat(first)).days <= 5: continue
        if views >= 3*mid: out.append((f'hot:{item}', 'market', f'{item} bật lên: {views} view, trung vị {mid:.0f}', None))
        elif views <= mid/4: out.append((f'cold:{item}', 'market', f'{item} tụt: {views} view, trung vị {mid:.0f}', None))
    return out


def count(con, action, day_start):
    return con.execute('SELECT count(DISTINCT reason) FROM audit_events WHERE action=? AND at>=?', (action, day_start)).fetchone()[0]


def step(con, folder, now=None, root=importer.ROOT):
    """trả về file biên bản nếu vừa họp, không thì None"""
    now = (now or dt.datetime.now(budget.VN)).astimezone(budget.VN)
    for r in con.execute("SELECT a.key FROM actions a JOIN incidents i ON a.key='meeting:incident:'||i.incident_id WHERE a.status='OPEN' AND i.resolved_at IS NOT NULL").fetchall():
        actions.close(con, r['key'], 'sự cố đã đóng')
    done = {r[0] for r in con.execute("SELECT resource FROM audit_events WHERE action='meeting.reason'")}
    new = [x for x in reasons(con, now) if x[0] not in done]
    if not new: return None
    stamp = now.astimezone(dt.timezone.utc); day = now.replace(hour=0, minute=0, second=0, microsecond=0).astimezone(dt.timezone.utc).isoformat(timespec='seconds')
    last = con.execute("SELECT max(at) FROM audit_events WHERE action='meeting.reason'").fetchone()[0]
    if count(con, 'meeting.reason', day) >= config.get(con, 'meeting.max_per_day'): return None
    hot = "SELECT 1 FROM incidents WHERE incident_id=? AND (severity=1 OR subsystem='episode')"           # không chờ gom
    urgent = any(k.startswith('incident:') and con.execute(hot, (k.split(':', 1)[1],)).fetchone() for k, *_ in new)
    if not urgent and last and (stamp - dt.datetime.fromisoformat(last)).total_seconds() < 60*config.get(con, 'meeting.min_gap_minutes'): return None      # gom lại họp một lần
    tag = f'{now:%H%M}'; meeting_id = f'{now.date()}_{tag}'
    for key, _, text, owner in new:
        if owner: actions.add(con, f'meeting:{key}', text[:200], owner, days=2)
    market = [x for x in new if x[1] == 'market']; extra = []
    if market and config.get(con, 'ceo.use_claude') and count(con, 'meeting.research', day) < config.get(con, 'meeting.research_per_day'):
        for se, pipe in orchestrator.series_with_pipeline(root):
            if 'research' not in pipe: continue
            if queue.enqueue(con, 'research', {'series': se.id, 'ep': f'{now.date()}+{tag}'}, f'research:{se.id}:{meeting_id}', lane=orchestrator.STAGE_LANE['research'], actor='ceo')[1]:
                extra.append(se.id)
    lines = [f'# Họp đột xuất {now:%H:%M ngày %d/%m/%Y}', '', '## Lý do'] + [f'- {x[2]}' for x in new]
    lines += ['', '## Người xem'] + [f'- {teamreport.goal_line(con, r[0])}' for r in con.execute('SELECT DISTINCT series_id FROM episodes ORDER BY 1')]
    lines += ['', '## Việc các cuộc họp trước giao'] + followup.report(con)
    lines += ['', '## Việc đang mở'] + [f"- {a['title']} – {a['owner']}, hạn {a['due']}" for a in actions.open_list(con)]
    if extra: lines += ['', '## Nghiên cứu thêm', f"Đã xếp một lượt nghiên cứu cho: {', '.join(extra)}"]
    folder.mkdir(parents=True, exist_ok=True); f = folder/f'{meeting_id}.md'; f.write_text('\n'.join(lines) + '\n', 'utf-8')
    with db.tx(con):
        for key, *_ in new: db.audit(con, 'ceo', 'meeting.reason', key, reason=meeting_id)
        if extra: db.audit(con, 'ceo', 'meeting.research', ','.join(extra), reason=meeting_id)
    return f
