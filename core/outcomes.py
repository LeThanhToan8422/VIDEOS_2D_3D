"""Quyết định → làm → đo → giữ hay bỏ → họp sau học.
- Việc họp giao đã XONG: sau 7 ngày so view Short 48 giờ tuổi trước và sau, ghi vào bộ nhớ; kém hẳn thì mở việc xem lại.
- Thử nghiệm của cuộc họp: đăng ký thành thí nghiệm thật, nhóm so theo số tập, analytics.evaluate kết luận.
View tăng giảm cùng thời điểm không chứng minh nguyên nhân: kết luận luôn ghi độ tin cậy thấp."""
import datetime as dt, json, re, statistics
from core import actions, analytics, db, memory

PREFIX = ('todo:', 'meeting:', 'weekly:')       # việc do họp giao
WINDOW, AGE, SETTLE, GIVE_UP, MIN, MIN_VIEWS = 7, 2, 9, 30, 3, 50


def shorts(con):
    """{bài Short YouTube: (ngày thấy đầu tiên, view lúc 48 giờ tuổi hoặc None)}. Bỏ bài đã có sẵn ở ngày đầu thu số (không rõ tuổi)"""
    rows = con.execute("SELECT item, day, views FROM metrics WHERE platform='youtube' AND views IS NOT NULL AND item LIKE '%:ep%-s%' ORDER BY day").fetchall()
    if not rows: return {}
    start = rows[0]['day']; out = {}
    for r in rows:
        first, at = out.get(r['item'], (r['day'], None))
        if at is None and (dt.date.fromisoformat(r['day']) - dt.date.fromisoformat(first)).days >= AGE: at = r['views']
        out[r['item']] = (first, at)
    return {k: v for k, v in out.items() if v[0] > start}


def verdict(before, after):
    if len(before) < MIN or len(after) < MIN or statistics.median(before + after) < MIN_VIEWS: return 'CHƯA ĐỦ DỮ LIỆU'
    ratio = statistics.median(after)/max(1, statistics.median(before))
    return 'TỐT HƠN' if ratio >= analytics.LIFT else 'KÉM HƠN' if ratio <= 1/analytics.LIFT else 'KHÔNG ĐỔI RÕ'


def review(con, today=None):
    """[(tên việc, kết luận)] cho các việc đã tới lúc đo"""
    today = today or actions.today(); done = []; data = shorts(con)
    seen = {r[0] for r in con.execute("SELECT resource FROM audit_events WHERE action='outcome.review'")}
    for r in con.execute("SELECT action_id, key, title, closed_at FROM actions WHERE status='DONE' ORDER BY closed_at").fetchall():
        if not r['key'].startswith(PREFIX) or r['key'].startswith('meeting:review:') or r['action_id'] in seen: continue
        closed = dt.date.fromisoformat(r['closed_at'][:10]); age = (today - closed).days
        if age < SETTLE: continue
        lo, mid, hi = ((closed + dt.timedelta(days=n)).isoformat() for n in (-2*WINDOW, 0, WINDOW))
        before = [v for f, v in data.values() if v is not None and lo <= f < mid]; after = [v for f, v in data.values() if v is not None and mid <= f < hi]
        result = verdict(before, after)
        if result == 'CHƯA ĐỦ DỮ LIỆU' and age < GIVE_UP: continue          # chờ thêm số
        note = f'{result}: trung vị view Short 48 giờ {statistics.median(before) if before else "?"} → {statistics.median(after) if after else "?"} ({len(before)} và {len(after)} bài)'
        with db.tx(con): db.audit(con, 'ceo', 'outcome.review', r['action_id'], after=result, reason=f"{r['title'][:120]} | {note}")
        if result in ('TỐT HƠN', 'KÉM HƠN'):
            memory.add(con, 'winning' if result == 'TỐT HƠN' else 'failed', 'observation', f"Sau khi làm '{r['title'][:100]}' view Short {result.lower()}.", note, 'thấp', days=60)
        if result == 'KÉM HƠN': actions.add(con, f"meeting:review:{r['action_id']}", f"[P1] Xem lại, có nên bỏ: {r['title'][:150]} ({note})", 'ceo', days=3)
        done.append((r['title'], result))
    return done


def register(con, sid, trial, first_free):
    """thử nghiệm trong biên bản -> thí nghiệm thật. trial: {noi_dung, cach_do, tu_tap}; first_free: tập đầu tiên còn đổi được.
    Mỗi series chỉ một thử nghiệm của họp chạy một lúc. Trả về mã hoặc None"""
    m = re.fullmatch(r'ep(\d+)', str(trial.get('tu_tap', '')).strip()); text = str(trial.get('noi_dung', '')).strip()
    if not m or not text: return None
    tag = f'Họp [{sid}]: '
    if con.execute("SELECT 1 FROM experiments WHERE status='RUNNING' AND hypothesis LIKE ?", (tag + '%',)).fetchone(): return None
    n = max(int(m[1]), first_free)
    return analytics.add_experiment(con, tag + text[:400] + f' (từ ep{n:02d})', 'youtube', {'series': sid, 'ep_below': n}, {'series': sid, 'ep_from': n}, min_sample=MIN, age_days=AGE)


def lines(con, days=14):
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).isoformat(timespec='seconds')
    out = [f"- Đã đo: {r['reason']}" for r in con.execute("SELECT reason FROM audit_events WHERE action='outcome.review' AND at>=? ORDER BY id", (since,))]
    for r in con.execute("SELECT hypothesis, status, decision, result FROM experiments WHERE status='RUNNING' OR closed_at>=? ORDER BY created_at", (since,)):
        got = json.loads(r['result']) if r['result'] else {}
        out.append(f"- Thử nghiệm {'đang chạy' if r['status'] == 'RUNNING' else 'kết luận ' + r['decision']}: {r['hypothesis'][:160]}" + (f" (nền {len(got['nen'])}, thử {len(got['thu'])} bài)" if got else ''))
    return out
