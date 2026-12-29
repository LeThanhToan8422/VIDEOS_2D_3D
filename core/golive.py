"""Danh sách kiểm trước khi bật toàn bộ dây chuyền: mỗi dòng phải có bằng chứng trong database, không tin lời khai."""
import datetime as dt
from core import config, preview, qa

REVIEWER = 'qa.content'


def pilot(con):
    """tập đi xa nhất qua dây chuyền mới: (mã, {chặng: đạt?})"""
    best: tuple = (None, {})
    for r in con.execute('SELECT DISTINCT episode_id FROM qa_reports WHERE reviewer=?', (preview.REVIEWER,)).fetchall():
        eid = r[0]
        passed = lambda who: (x := con.execute('SELECT gates_passed FROM qa_reports WHERE episode_id=? AND reviewer=? ORDER BY created_at DESC, rowid DESC LIMIT 1', (eid, who)).fetchone()) is not None and bool(x[0])
        steps = {'khung mẫu': passed(preview.REVIEWER), 'kiểm kỹ thuật': passed(qa.REVIEWER), 'kiểm nội dung': passed(REVIEWER),
                 'bài đã lên lịch / đã đăng có mã nền tảng': bool(con.execute("SELECT 1 FROM publish_jobs WHERE episode_id=? AND status IN ('SCHEDULED','PUBLISHED') AND platform_post_id IS NOT NULL", (eid,)).fetchone())}
        if sum(steps.values()) > sum(best[1].values()): best = (eid, steps)
    return best


def check(con, now=None):
    """[(tên, đạt?, bằng chứng)]"""
    now = now or dt.datetime.now(dt.timezone.utc); out = []
    eid, steps = pilot(con)
    out.append(('pilot một tập đi trọn dây chuyền', bool(steps) and all(steps.values()), f'{eid}: ' + ', '.join(f"{k} {'đạt' if v else 'CHƯA'}" for k, v in steps.items()) if eid else 'chưa có tập nào'))
    r = con.execute("SELECT after, at FROM audit_events WHERE action='backup.drill' ORDER BY id DESC LIMIT 1").fetchone()
    fresh = bool(r) and '"ok": true' in r['after'] and now - dt.datetime.fromisoformat(r['at']) < dt.timedelta(days=30)
    out.append(('diễn tập khôi phục đạt trong 30 ngày', fresh, r['at'] if r else 'chưa chạy'))
    bad = con.execute('SELECT subsystem, resource FROM incidents WHERE resolved_at IS NULL AND severity<=2').fetchall()
    out.append(('không còn sự cố mức 1-2', not bad, ', '.join(f'{a}:{b}' for a, b in bad) or 'không có'))
    caps = [config.get(con, k) for k in ('budget.daily_calls', 'budget.monthly_calls', 'budget.episode_calls')]
    out.append(('đã đặt trần lượt gọi', all(caps), f'ngày {caps[0]}, tháng {caps[1]}, tập {caps[2]}'))
    dead = con.execute("SELECT count(*) FROM tasks WHERE status='DEAD_LETTER'").fetchone()[0]
    out.append(('không còn việc hỏng hẳn', not dead, f'{dead} việc'))
    return out
