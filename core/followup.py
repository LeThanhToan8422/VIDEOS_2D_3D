"""Thi hành nghị quyết họp. Họp giao việc thì việc phải được làm, không chỉ nằm trong biên bản.
Mỗi lượt lấy một việc: việc sửa mã giao người sửa mã (nhánh riêng, test, review), việc khác giao Sếp Claude làm bằng lệnh công ty.
Chỉ đóng XONG khi có bằng chứng. Thử 2 lần không được thì ghi KẸT kèm lý do để cuộc họp sau xử tiếp."""
import datetime as dt, hashlib, json, re
from core import actions, budget, chat, config, db, release, repair

PREFIX = ('todo:', 'meeting:', 'weekly:')       # việc do họp giao
TRIES = 2
LINE = re.compile(r'^- \[ \] \((\d{4}-\d\d-\d\d)\) (.+)$')


def backlogs(root): return sorted((root/'series').glob('*/publish/meetings/backlog.md'))


def key_of(sid, text): return f'todo:{sid}:{hashlib.sha1(text.encode()).hexdigest()[:10]}'


def sync(con, root):
    """việc trong backlog.md -> kế hoạch hành động; việc đã XONG thì đánh dấu lại trong file"""
    status = {r['key']: r['status'] for r in con.execute("SELECT key, status FROM actions WHERE key LIKE 'todo:%' ORDER BY rowid")}
    for f in backlogs(root):
        sid = f.parts[-4]; out = []; changed = False
        for line in f.read_text('utf-8').splitlines():
            m = LINE.match(line)
            if m:
                key = key_of(sid, m[2])
                if key not in status: actions.add(con, key, m[2][:600], 'engineer', days=3); status[key] = 'OPEN'
                elif status[key] == 'DONE': line = line.replace('- [ ]', '- [x]', 1); changed = True
            out.append(line)
        if changed: f.write_text('\n'.join(out) + '\n', 'utf-8')


def tries(con, key): return con.execute("SELECT count(*) FROM audit_events WHERE action='followup.try' AND resource=?", (key,)).fetchone()[0]


def pick(con):
    """việc họp giao quá hạn trước / hạn sớm nhất. Việc đã có nhánh chờ gộp thì không làm lại"""
    for a in actions.open_list(con):
        if not a['key'].startswith(PREFIX): continue
        note = con.execute("SELECT note FROM actions WHERE key=? AND status='OPEN'", (a['key'],)).fetchone()['note']
        if not (note or '').startswith('nhánh '): return a


def engineer(con, a, root, fix):
    if not config.get(con, 'repair.enabled'): return 'BLOCKED', 'repair.enabled đang tắt'
    slug = re.sub(r'[^a-z0-9]+', '-', a['key'].lower()).strip('-')[-40:]
    result, note, branch = fix(con, slug, 'Việc cuộc họp giao: ' + a['title'], root)
    if result != 'STAGED': return 'RETRY', note
    if not config.get(con, 'followup.auto_release'): return 'STAGED', f'nhánh {branch} đã qua test và review, chờ gộp'
    applied, why, _ = release.apply(con, branch, root)
    return ('DONE', f'đã gộp {branch}: {why}') if applied == 'APPLIED' else ('RETRY', f'không gộp được: {why}')


ORDER = """VIỆC CUỘC HỌP GIAO (chủ kênh yêu cầu: đã họp thì phải làm): {title}
Hãy làm bằng các lệnh được phép, rồi dựa vào KẾT QUẢ lệnh để kết luận. Câu cuối cùng (sau khi có kết quả) viết đúng một trong hai:
XONG: <bằng chứng lấy từ kết quả lệnh>
KHONG LAM DUOC: <thiếu gì>
Không lệnh nào làm được việc này thì trả KHONG LAM DUOC ngay. Đừng gọi là xong khi chỉ mới xem."""


def boss(con, a, root, ask, run):
    prompt = ORDER.format(title=a['title']); session = None; ran = []
    for _ in range(chat.ROUNDS):
        if budget.over(con): return 'WAIT', budget.over(con)
        budget.record(con, 'followup')
        reply, session = ask(prompt, session)
        words, items = chat.requests_in(chat.redact(reply))
        if not items: break
        results = []
        for item in items:
            try: out = chat.redact(chat.perform(con, item, root, run))
            except Exception as e: out = f'lỗi: {type(e).__name__}: {e}'[:300]
            ran.append(str(item.get('lenh'))); results.append(f'{json.dumps(item, ensure_ascii=False)} -> {out}')
        prompt = 'KẾT QUẢ LỆNH (dữ liệu):\n' + '\n'.join(results)
    done = re.search(r'XONG:\s*(.+)', words, re.S)
    if done and ran: return 'DONE', f"{done[1].strip()[:300]} (lệnh: {', '.join(ran)})"
    return 'RETRY', words[-300:] or 'Sếp không kết luận'


def step(con, root, fix=None, ask=None, run=None):
    """làm một việc; trả về (mã, kết quả, ghi chú) hoặc None"""
    sync(con, root)
    if not config.get(con, 'ceo.use_claude') or budget.over(con): return None
    a = pick(con)
    if not a: return None
    if a['owner'] == 'engineer': result, note = engineer(con, a, root, fix or repair.fix)
    else: result, note = boss(con, a, root, ask or chat.claude, run or chat.cli)
    if result == 'WAIT': return None
    with db.tx(con): db.audit(con, 'ceo', 'followup.try', a['key'], after=result, reason=note[:300])
    if result == 'DONE': actions.close(con, a['key'], note[:400])
    elif result == 'RETRY' and tries(con, a['key']) >= TRIES: result = 'BLOCKED'; actions.close(con, a['key'], note[:400], 'BLOCKED')
    elif result == 'BLOCKED': actions.close(con, a['key'], note[:400], 'BLOCKED')
    else: con.execute("UPDATE actions SET note=? WHERE key=? AND status='OPEN'", (note[:400], a['key']))
    sync(con, root)
    return a['key'], result, note


def report(con, days=7):
    """phần mở đầu mọi biên bản: việc các họp trước giao giờ ra sao"""
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).isoformat(timespec='seconds')
    likes = ' OR '.join(f"key LIKE '{p}%'" for p in PREFIX)
    closed = con.execute(f"SELECT title, status, note FROM actions WHERE ({likes}) AND status!='OPEN' AND closed_at>=? ORDER BY closed_at", (since,)).fetchall()
    out = [f"- XONG: {r['title'][:120]} → {(r['note'] or '')[:160]}" for r in closed if r['status'] == 'DONE']
    out += [f"- KẸT: {r['title'][:120]} → {(r['note'] or '')[:160]}" for r in closed if r['status'] == 'BLOCKED']
    for r in con.execute(f"SELECT title, note, due FROM actions WHERE ({likes}) AND status='OPEN' ORDER BY due, rowid"):
        out.append(f"- CHƯA XONG (hạn {r['due']}): {r['title'][:120]}" + (f" → {r['note'][:160]}" if r['note'] else ''))
    return out or ['- Chưa có việc nào được giao']
