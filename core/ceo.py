"""Sếp điều hành theo luật (không tốn token): đọc trạng thái THẬT -> quyết theo policy -> ghi sổ quyết định -> làm việc được phép.
Việc nằm ngoài danh sách ACTIONS chỉ được báo, không tự làm. Họp hằng ngày và xem lại hằng tuần viết thành biên bản."""
import datetime as dt, pathlib
from core import actions as plan, agents, analytics, budget, community, config, db, decisions, followup, knowledge, queue, teamreport

SAFE_RETRY = ('qa', 'render', 'preview', 'review')       # chạy lại không tạo gì ra ngoài


def snapshot(con):
    q = lambda sql, *a: con.execute(sql, a).fetchall()
    return dict(
        episodes={r[0]: r[1] for r in q('SELECT status, count(*) FROM episodes GROUP BY status')},
        stock=q("SELECT count(*) FROM episodes WHERE status IN ('SCRIPT_APPROVED','IN_PRODUCTION','QUALITY_REVIEW','APPROVED','READY_TO_PUBLISH')")[0][0],
        ready=q("SELECT count(*) FROM episodes WHERE status='READY_TO_PUBLISH'")[0][0],
        dead=[dict(r) for r in q("SELECT task_id, type, error, side_effect FROM tasks WHERE status='DEAD_LETTER'")],
        incidents=[dict(r) for r in q('SELECT subsystem, resource, cause, severity FROM incidents WHERE resolved_at IS NULL ORDER BY severity, opened_at')],
        unknown_posts=q("SELECT count(*) FROM publish_jobs WHERE status IN ('UNKNOWN','FAILED')")[0][0],
        calls_today=budget.used(con))


def problems(con, s):
    """[(key, bằng chứng, các lựa chọn, quyết định, lý do, kỳ vọng, việc tự làm)] theo policy"""
    out = []
    target = config.get(con, 'backlog.target')
    if s['stock'] < target:
        out.append(('backlog', {'stock': s['stock'], 'target': target}, ['viết thêm kịch bản', 'giãn lịch đăng', 'chấp nhận'], 'viết thêm kịch bản',
                    f"còn {s['stock']} tập chưa hẹn đăng, mức cần {target}", 'kho đạt mức sau vài ngày', None))
    for t in s['dead']:
        retry = t['type'] in SAFE_RETRY and not t['side_effect']
        before = decisions.history(con, f"dead:{t['task_id']}", 1)
        retry = retry and not any(r['decision'] == 'chạy lại một lần' for r in before)          # đã thử lại mà vẫn hỏng thì không lặp
        out.append((f"dead:{t['task_id']}", t, ['chạy lại một lần', 'để người sửa mã xem'], 'chạy lại một lần' if retry else 'để người sửa mã xem',
                    'lỗi có thể nhất thời, việc chạy lại an toàn' if retry else 'đã thử lại hoặc việc có tác dụng ra ngoài', 'việc chạy xong' if retry else 'có bản sửa',
                    ('requeue', t['task_id']) if retry else None))
    if s['unknown_posts']:
        out.append(('posts', {'bài': s['unknown_posts']}, ['đối chiếu lại nền tảng', 'đăng lại'], 'đối chiếu lại nền tảng', 'không bao giờ đăng lại khi chưa rõ', 'trạng thái được xác minh', ('verify',)))
    for i in s['incidents']:
        if i['subsystem'] in ('queue', 'publish', 'episode'): continue                                       # đã tính ở trên
        out.append((f"incident:{i['subsystem']}:{i['resource']}", i, ['theo dõi', 'sửa'], 'sửa' if i['severity'] <= 2 else 'theo dõi', i['cause'][:200], 'sự cố đóng', None))
    return out


def step(con, actions=None, actor='ceo'):
    """một lượt điều hành. actions: {'verify': hàm} cho việc cần gọi ra ngoài. Trả về các quyết định mới"""
    agents.seed(con)
    if not agents.allowed(con, actor, 'decide'): raise PermissionError(f'{actor} không được quyết định')
    s = snapshot(con); found = problems(con, s); new = []
    decisions.review(con, {p[0] for p in found})
    still = {p[0] for p in found}
    for a in plan.open_list(con):
        if not a['key'].startswith(('weekly:', 'meeting:', 'todo:', 'release:')) and a['key'] not in still: plan.close(con, a['key'], 'vấn đề đã hết')     # chỉ đóng việc do chính Sếp mở
    for key, evidence, options, decision, reason, expected, action in found:
        if not decisions.record(con, key, actor, evidence, options, decision, reason, expected): continue
        new.append((key, decision))
        plan.add(con, key, f'{decision}: {reason}'[:200], 'writer' if key == 'backlog' else 'publisher' if key == 'posts' else 'engineer')
        if not action: continue
        try:
            if action[0] == 'requeue': queue.requeue(con, action[1], actor, 'Sếp: chạy lại một lần')
            elif (actions or {}).get(action[0]): actions[action[0]]()
        except Exception as e:  # noqa
            db.open_incident(con, 3, 'ceo', key, f'làm việc đã quyết bị lỗi: {type(e).__name__}: {e}'[:300])
    return new


def meeting(con, folder, now=None):
    """biên bản họp ngày (thứ Hai kèm xem lại tuần). Đã họp hôm nay rồi thì trả về file cũ"""
    now = now or dt.datetime.now(budget.VN); folder = pathlib.Path(folder); f = folder/f'{now.date().isoformat()}.md'
    if f.exists(): return f
    s = snapshot(con)
    lines = [f'# Họp ngày {now:%d/%m/%Y}', '', '## Tình hình', f"- Tập chưa hẹn đăng: {s['stock']} (sẵn trong kho: {s['ready']})", f"- Sự cố đang mở: {len(s['incidents'])}",
             f"- Việc hỏng hẳn: {len(s['dead'])}", f"- Bài cần đối chiếu: {s['unknown_posts']}", f"- Lượt gọi Claude hôm nay: {s['calls_today']}"]
    lines += ['', '## Việc các cuộc họp trước giao'] + followup.report(con)
    lines += ['', '## Quyết định gần đây'] + [f"- {r['decision']}: {r['reason']}" + (f" → {r['outcome']}" if r['outcome'] else '') for r in decisions.recent(con, 8)]
    lines += ['', '## Khán giả'] + [f'- {x}' for x in community.lines(con)]
    lines += [f'- {teamreport.goal_line(con, r[0])}' for r in con.execute('SELECT DISTINCT series_id FROM episodes ORDER BY 1')]
    lines += ['', '## Bài học hay lặp'] + [f"- {x['category']} ({x['times']} lần): {x['advice']}" for x in knowledge.lessons(con)[:5]]
    if now.weekday() == 0:
        w = analytics.weekly(con, now.date().isoformat()); lines += ['', '## Xem lại tuần'] + [f'- {x}' for x in w['lines']]
        for i, x in enumerate(w['actions']): plan.add(con, f'weekly:{now.date()}:{i}', x, 'analyst')
    lines += ['', '## Kế hoạch hành động'] + [f"- {a['title']} – {a['owner']}, hạn {a['due']}" + (' (QUÁ HẠN)' if a['late'] else '') for a in plan.open_list(con)]
    folder.mkdir(parents=True, exist_ok=True); f.write_text('\n'.join(lines) + '\n', 'utf-8')
    with db.tx(con): db.audit(con, 'ceo', 'meeting', f.name)
    return f
