"""Chi phí đo được: lượt gọi Claude theo tập và theo vai, giờ render, ước tính hàng đợi còn lại.
Gói thuê bao không cho biết tiền từng lượt nên không quy ra tiền; giọng đọc và render chạy trên máy."""
import statistics
from core import budget, optimize, render


def report(con, work):
    hours = optimize.render_hours(work)
    per = dict(con.execute('SELECT episode, count(*) FROM claude_calls WHERE episode LIKE "%:ep%" GROUP BY episode').fetchall())
    queued = len(render.jobs(con, 'QUEUED', 'RETRY_WAIT', 'RUNNING'))
    each_hours = statistics.median(hours.values()) if hours else None; each_calls = statistics.median(per.values()) if per else None
    return dict(calls_today=budget.used(con), calls_by_role_7d=budget.by_role(con), calls_per_episode=per, render_hours=hours, queued_renders=queued,
                est_render_hours=round(queued*each_hours, 1) if each_hours else None, est_calls=round(queued*each_calls) if each_calls else None, money='không rõ (gói thuê bao)')
