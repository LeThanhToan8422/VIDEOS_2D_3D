"""Bảng điểm tiến bộ hằng tháng: chứng minh bằng số đo từ database, KHÔNG do model viết hay tự chấm.
So tháng này với tháng trước. Thiếu số thì ghi "chưa đủ", không được coi là tiến bộ.
Chỉ kết luận CÓ tiến bộ khi ít nhất một số tốt hơn rõ và không số nào kém hơn rõ."""
import datetime as dt, json, statistics
from core import analytics, budget, db, outcomes

CLEAR = .10            # lệch dưới 10% coi như không đổi
MIN_N = 3              # trung vị cần ít nhất chừng này mẫu
# mã: (nhóm, tên, cao hơn là tốt)
METRICS = {
    'videos': ('hiệu quả', 'video đã lên lịch / đăng', True),
    'calls_per_video': ('chi phí', 'lượt gọi Claude cho mỗi video', False),
    'first_pass': ('chất lượng', '% tập đạt khung mẫu ngay lần đầu', True),
    'qa_score': ('chất lượng', 'điểm kiểm nội dung (trung vị)', True),
    'short_views': ('người xem', 'view Short sau 48 giờ (trung vị)', True),
    'view_percent': ('người xem', '% độ dài được xem (trung vị)', True),
    'dead_letters': ('vận hành', 'việc hỏng hẳn', False),
    'severe': ('vận hành', 'sự cố nặng', False),
    'resolve_hours': ('vận hành', 'giờ để gỡ một sự cố (trung vị)', False),
}


def median(values, need=MIN_N): return (statistics.median(values) if len(values) >= need else None, len(values))


def measure(con, month):
    """month: 'YYYY-MM' -> {mã: [giá trị hoặc None, số mẫu]}"""
    like = month + '%'
    q = lambda sql: con.execute(sql, (like,)).fetchall()
    videos = q('SELECT count(DISTINCT episode_id || part) FROM publish_jobs WHERE scheduled_at LIKE ?')[0][0]
    calls = q('SELECT count(*) FROM claude_calls WHERE day LIKE ?')[0][0]
    first: dict = {}
    for r in q("SELECT episode_id, gates_passed FROM qa_reports WHERE reviewer='qa.preview' AND created_at LIKE ? ORDER BY created_at, rowid"): first.setdefault(r[0], r[1])
    scores = [r[0] for r in q("SELECT score FROM qa_reports WHERE reviewer='qa.content' AND score IS NOT NULL AND created_at LIKE ?")]
    hours = [(dt.datetime.fromisoformat(r[1]) - dt.datetime.fromisoformat(r[0])).total_seconds()/3600
             for r in q('SELECT opened_at, resolved_at FROM incidents WHERE resolved_at LIKE ?')]
    shorts = [v for day, v in outcomes.shorts(con).values() if v is not None and day.startswith(month)]
    kept = analytics.latest_detail(con, 'avg_view_percent')
    fresh = {r[0] for r in q('SELECT item FROM metric_detail GROUP BY item HAVING min(day) LIKE ?')}
    active = bool(q('SELECT count(*) FROM audit_events WHERE at LIKE ?')[0][0])          # tháng không chạy gì thì 0 sự cố không phải thành tích
    count = lambda sql: [q(sql)[0][0], 1] if active else [None, 0]
    out = dict(videos=[videos, videos] if videos else [None, 0],
               calls_per_video=[round(calls/videos, 1), videos] if videos and calls else [None, videos],
               first_pass=[round(100*sum(first.values())/len(first)), len(first)] if len(first) >= MIN_N else [None, len(first)],
               qa_score=list(median(scores)), short_views=list(median(shorts)), view_percent=list(median([v for k, v in kept.items() if k in fresh])),
               dead_letters=count("SELECT count(*) FROM tasks WHERE status='DEAD_LETTER' AND updated_at LIKE ?"),
               severe=count('SELECT count(*) FROM incidents WHERE severity<=2 AND opened_at LIKE ?'), resolve_hours=list(median(hours)))
    return out


def capabilities(con, month):
    """năng lực lần đầu chạy thật trong tháng: loại hành động có trong nhật ký mà trước đó chưa từng có"""
    return [r[0] for r in con.execute('SELECT action FROM audit_events GROUP BY action HAVING min(at) LIKE ? ORDER BY action', (month + '%',))]


def compare(now, before, higher):
    if now is None or before is None: return 'chưa đủ số'
    if before == 0: return 'không đổi rõ' if now == 0 else 'tốt hơn' if higher else 'kém hơn'
    change = (now - before)/abs(before)
    if abs(change) < CLEAR: return 'không đổi rõ'
    return 'tốt hơn' if (change > 0) == higher else 'kém hơn'


def previous(month):
    y, m = map(int, month.split('-')); return f'{y - 1}-12' if m == 1 else f'{y}-{m - 1:02d}'


def report(con, month):
    """(dòng biên bản, kết luận, số đo)"""
    prev = previous(month); now = measure(con, month)
    saved = con.execute("SELECT after FROM audit_events WHERE action='scorecard' AND resource=? ORDER BY id DESC LIMIT 1", (prev,)).fetchone()
    before = json.loads(saved[0]) if saved else measure(con, prev)
    lines = [f'| Nhóm | Số đo | {prev} | {month} | Kết quả |', '|---|---|---|---|---|']; results = []
    for key, (group, name, higher) in METRICS.items():
        a, b = before.get(key, [None, 0]), now[key]; result = compare(b[0], a[0], higher); results.append(result)
        show = lambda x: '–' if x[0] is None else f'{x[0]:g} (n={x[1]})'
        lines.append(f'| {group} | {name} | {show(a)} | {show(b)} | {result} |')
    better, worse = results.count('tốt hơn'), results.count('kém hơn')
    verdict = f'CÓ TIẾN BỘ ĐO ĐƯỢC ({better} số tốt hơn, không số nào kém hơn)' if better and not worse else f'CHƯA CHỨNG MINH ĐƯỢC TIẾN BỘ ({better} tốt hơn, {worse} kém hơn, {results.count("chưa đủ số")} chưa đủ số)'
    new = capabilities(con, month)
    lines += ['', f'**Kết luận: {verdict}**', '', 'Năng lực lần đầu chạy thật trong tháng (theo nhật ký): ' + (', '.join(new) or 'không có')]
    return lines, verdict, now


def run(con, folder, now=None):
    """bảng điểm của tháng vừa trọn; đã lập rồi thì None"""
    now = (now or dt.datetime.now(budget.VN)).astimezone(budget.VN)
    month = previous(f'{now:%Y-%m}')
    if con.execute("SELECT 1 FROM audit_events WHERE action='scorecard' AND resource=?", (month,)).fetchone(): return None
    if not con.execute('SELECT 1 FROM audit_events WHERE at LIKE ?', (month + '%',)).fetchone(): return None
    lines, verdict, values = report(con, month)
    folder.mkdir(parents=True, exist_ok=True); f = folder/f'{now:%Y-%m-%d}_bang_diem_{month}.md'
    f.write_text('\n'.join([f'# Bảng điểm tiến bộ {month}', '', 'Số đo từ database, không do model tự đánh giá.', '', *lines]) + '\n', 'utf-8')
    with db.tx(con): db.audit(con, 'ceo', 'scorecard', month, after=values, reason=verdict)
    return f
