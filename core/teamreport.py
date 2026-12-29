"""Báo cáo mỗi vai nộp TRƯỚC họp: tính thẳng từ dữ liệu (không qua model), để họp bàn trên số thật.
Kèm mục tiêu người xem cho bản full (Linh đo, Minh tìm cách)."""
import json, statistics
from core import actions, analytics, config, content, knowledge, replies

GOAL_MIN = 3            # dưới số này chưa gọi là đạt hay không


def full_goal(con, sid):
    """dict(got, target, n, basis, missed): trung vị view YouTube của bản full so với mục tiêu"""
    target = config.get(con, 'goal.full_views_7d')
    week = [m[168] for item, m in analytics.marks(con, 'youtube').items() if item.startswith(sid + ':') and item.endswith('-full') and 168 in m]
    if len(week) >= GOAL_MIN: values, basis = week, '7 ngày sau đăng'
    else:
        values = [v for item, v in analytics.latest(con, 'youtube').items() if item.startswith(sid + ':') and item.endswith('-full')]
        basis = f'số mới nhất mọi tuổi, chưa đủ {GOAL_MIN} bản có mốc 7 ngày'
    got = statistics.median(values) if values else None
    return dict(got=got, target=target, n=len(values), basis=basis, missed=len(values) >= GOAL_MIN and got < target)


def goal_line(con, sid):
    g = full_goal(con, sid)
    if g['got'] is None: return f"Mục tiêu bản full (Linh, Minh): {g['target']} view, chưa có số"
    state = 'CHƯA ĐẠT' if g['missed'] else 'đạt' if g['n'] >= GOAL_MIN else 'chưa đủ bài để kết luận'
    return f"Mục tiêu bản full (Linh, Minh): trung vị {g['got']:.0f} / {g['target']} view YouTube ({g['basis']}; {g['n']} bản) – {state}"


def build(con, root, sid, today=None):
    """{vai: [dòng]} – vai trùng mã với ROLES của cuộc họp"""
    today = today or actions.today().isoformat(); pub = root/'series'/sid/'publish'
    q = lambda sql, *a: con.execute(sql, a).fetchall()
    waiting = [f for f in (root/'series'/sid).glob('ep??/lines.py') if not (root/'series'/sid/'output'/f'{f.parent.name}_FULL.mp4').exists()]
    stages = ', '.join(f'{r[0]} {r[1]}' for r in q('SELECT status, count(*) FROM episodes WHERE series_id=? GROUP BY status', sid))
    tasks = lambda owner: [f"Việc họp giao đang chờ: {t['title']}" for t in content.pending(con, sid, owner)]
    renders = ', '.join(f'{r[0]} {r[1]}' for r in q("SELECT status, count(*) FROM tasks WHERE type='render' GROUP BY status"))
    checks = [f"{r['episode_id'].split(':')[-1]} {r['reviewer']}: {r['score']} {'đạt' if r['gates_passed'] else 'KHÔNG đạt'}"
              for r in q('SELECT episode_id, reviewer, score, gates_passed FROM qa_reports WHERE episode_id LIKE ? AND score IS NOT NULL ORDER BY created_at DESC, rowid DESC LIMIT 5', f'{sid}:%')]
    try: booked = sorted(d for d in json.loads((pub/'state.json').read_text('utf-8')).get('days', {}) if d >= today)
    except (OSError, ValueError): booked = []
    shorts = [m[48] for item, m in analytics.marks(con, 'youtube').items() if item.startswith(sid + ':') and '-s' in item and 48 in m]
    days = q("SELECT count(DISTINCT day) FROM metrics WHERE platform='youtube'")[0][0]
    running = q("SELECT count(*) FROM experiments WHERE status='RUNNING'")[0][0]
    out = dict(
        kho=[f'Tập theo trạng thái: {stages or "chưa có"}'],
        bienkich=[f'Kịch bản chưa dựng: {len(waiting)}', *tasks('writer'), *[f'Khán giả xin / chê (dữ liệu): {x}' for x in replies.requests_lines(con)]],
        sanxuat=[f'Việc render: {renders or "không có"}'],
        duyet=checks + [f"Lỗi hay lặp: {x['category']} {x['times']} lần" for x in knowledge.lessons(con, sid)[:3]] or ['chưa có báo cáo kiểm'],
        dangbai=[f'Ngày còn hẹn đăng từ hôm nay: {len(booked)}' + (f' (tới {booked[-1]})' if booked else ''),
                 f"Bài cần đối chiếu: {q('SELECT count(*) FROM publish_jobs WHERE status IN (?, ?)', 'UNKNOWN', 'FAILED')[0][0]}"],
        phantich=[f'Short 48 giờ: trung vị {statistics.median(shorts):.0f} view ({len(shorts)} bài)' if shorts else 'Short 48 giờ: chưa có mốc', goal_line(con, sid), f'Thử nghiệm đang chạy: {running}'],
        thietke=['Chưa có số tỉ lệ bấm ảnh bìa', *tasks('designer')],
        nghiencuu=[f'Số ngày có số liệu YouTube: {days}', goal_line(con, sid)])
    return out


def text(report, names):
    return '\n'.join(f'[{names.get(k, k)}] ' + ' | '.join(v) for k, v in report.items())
