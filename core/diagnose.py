"""Chẩn đoán điểm nghẽn hằng tuần: đo các khâu, chọn ĐÚNG MỘT chỗ yếu nhất, giao một việc có mức cần đạt và hạn, rồi đo lại.

Chọn và chấm đều bằng số đo, không hỏi model. Số sau chỉ tính dữ liệu phát sinh SAU khi việc đã làm xong;
số khán giả chỉ tính tập mới hơn mọi tập đã lên lịch lúc mở việc (tập cũ không chịu ảnh hưởng của thay đổi).
Mỗi lúc chỉ một khoản đầu tư đang mở. Không cải thiện thì ghi bộ nhớ và nghỉ chỉ số đó COOLDOWN ngày."""
import datetime as dt, json, pathlib, statistics
from core import actions, budget, content, db, decisions, importer, memory, optimize

DAYS = 14              # hạn đo lại
EXTEND = 2             # thiếu dữ liệu thì gia hạn tối đa chừng này lần
CLEAR = .10            # nhích dưới 10% coi như không cải thiện
COOLDOWN = 30
WINDOW = 30            # số trước tính trên chừng này ngày gần nhất


def _published(con):
    """{(tập 'epNN', phần): ngày lên lịch sớm nhất}"""
    out = {}
    for r in con.execute('SELECT episode_id, part, min(scheduled_at) FROM publish_jobs WHERE scheduled_at IS NOT NULL GROUP BY 1, 2'):
        out[r[0].split(':')[-1], r[1]] = r[2][:10]
    return out


def number(ep): return int(ep[2:]) if ep[2:].isdigit() else 0


def _curves(con, root, since, after_ep=0):
    """đường giữ chân của các Short đăng từ ngày since, của tập sau after_ep"""
    when = _published(con); out = []
    for f in sorted((root/'series').glob('*/publish/retention.json')):
        for item, curve in json.loads(f.read_text('utf-8') or '{}').items():
            ep, _, part = item.partition('-s')
            if part.isdigit() and len(curve) >= 10 and number(ep) > after_ep and when.get((ep, int(part)), '') >= since: out.append(curve)
    return out


def retention_10(con, root, work, since, after_ep=0):
    got = [100*c[len(c)//10][1] for c in _curves(con, root, since, after_ep)]
    return (statistics.median(got) if got else None), len(got)


def retention_end(con, root, work, since, after_ep=0):
    got = [100*c[-1][1] for c in _curves(con, root, since, after_ep)]
    return (statistics.median(got) if got else None), len(got)


def render_hours(con, root, work, since, after_ep=0):
    got = [h for ep, h in optimize.render_hours(work).items()
           if dt.date.fromtimestamp((work/f'run_{ep}.status.txt').stat().st_mtime).isoformat() >= since]
    return (statistics.median(got) if got else None), len(got)


def first_pass(con, root, work, since, after_ep=0):
    first: dict = {}
    for r in con.execute("SELECT episode_id, gates_passed FROM qa_reports WHERE reviewer='qa.preview' AND created_at>=? ORDER BY created_at, rowid", (since,)): first.setdefault(r[0], r[1])
    return (100*sum(first.values())/len(first) if first else None), len(first)


def stuck(con, root, work, since, after_ep=0):
    got = [r[0] for r in con.execute("SELECT status FROM actions WHERE status!='OPEN' AND closed_at>=?", (since,))]
    return (100*sum(s != 'DONE' for s in got)/len(got) if got else None), len(got)


def full_views(con, root, work, since, after_ep=0):
    seen: dict = {}
    for r in con.execute("SELECT item, day, views FROM metrics WHERE platform='youtube@h' AND item LIKE '%:ep%-full' AND views IS NOT NULL ORDER BY day"):
        if 48 <= int(r['day']) < 60: seen.setdefault(r['item'], r['views'])
    when = _published(con)
    got = [v for item, v in seen.items() if number(item.split(':')[-1][:-5]) > after_ep and when.get((item.split(':')[-1][:-5], 0), '') >= since]
    return (statistics.median(got) if got else None), len(got)


# mã: (tên, hàm đo, mức cần đạt, cao hơn là tốt, số mẫu tối thiểu, trọng số, vai làm, hướng làm)
# Mức cần đạt là do hệ thống tự đặt, không phải chuẩn ngành. Trọng số: 3 người xem bỏ đi, 2 chặn sản xuất, 1 hiệu suất.
METRICS = {
    'retention_10': ('% người xem Short còn lại ở mốc 10%', retention_10, 80, True, 5, 3, 'kythuat', 'sửa khâu cắt Short: mở bằng khoảnh khắc xung đột, bỏ đoạn dẫn chuyện đầu Short'),
    'retention_end': ('% người xem Short còn lại ở cuối', retention_end, 30, True, 5, 3, 'kythuat', 'sửa khâu cắt Short: Short ngắn hơn, dừng ở điểm bất ngờ, không kéo dài cho đủ cảnh'),
    'full_views': ('view bản dài YouTube sau 48 giờ', full_views, 50, True, 3, 1, 'bienkich', 'đổi mở đầu và tiêu đề bản dài: nêu xung đột lớn nhất ngay đầu'),
    'first_pass': ('% tập đạt khung mẫu ngay lần đầu', first_pass, 80, True, 3, 2, 'kythuat', 'tìm lỗi khung mẫu lặp nhiều nhất và sửa ở khâu dựng để không sinh ra nữa'),
    'render_hours': ('giờ render một tập', render_hours, 3, False, 2, 2, 'kythuat', 'đo khâu chậm nhất khi render và rút ngắn mà không đổi hình'),
    'stuck': ('% việc đã đóng bị KẸT', stuck, 15, False, 5, 2, 'kythuat', 'đọc các việc KẸT, tìm nguyên nhân chung và sửa cách giao hoặc cách làm'),
}


def today(): return dt.datetime.now(budget.VN).date()


def measure(con, root, work, since):
    """[{ma, ten, gia_tri, muc, n, du, diem}] — điểm = độ hụt so với mức cần đạt (0..1) nhân trọng số"""
    out = []
    for key, (name, fn, target, higher, need, weight, *_) in METRICS.items():
        value, n = fn(con, root, work, since); enough = value is not None and n >= need
        gap = 0.0
        if enough:
            gap = (target - value)/target if higher else (value - target)/value if value else 0.0
            gap = max(0.0, min(1.0, gap))
        out.append(dict(ma=key, ten=name, gia_tri=None if value is None else round(value, 1), muc=target, n=n, du=enough, diem=round(gap*weight, 2)))
    return out


def opened(con):
    """khoản đầu tư đang mở (dict) hoặc None"""
    r = con.execute("SELECT id, resource, after FROM audit_events WHERE action='diagnose.open' ORDER BY id DESC LIMIT 1").fetchone()
    if not r or con.execute("SELECT 1 FROM audit_events WHERE action='diagnose.close' AND resource=? AND id>?", (r['resource'], r['id'])).fetchone(): return None
    later = con.execute("SELECT after FROM audit_events WHERE action='diagnose.extend' AND resource=? AND id>? ORDER BY id DESC LIMIT 1", (r['resource'], r['id'])).fetchone()
    return dict(json.loads(later['after'] if later else r['after']), ma=r['resource'])


def cooling(con, day):
    since = (day - dt.timedelta(days=COOLDOWN)).isoformat()
    return {r[0] for r in con.execute("SELECT resource FROM audit_events WHERE action='diagnose.close' AND at>=?", (since,))}


def judge(con, root, work, now_open, day):
    """đo lại khoản đang mở khi tới hạn. Trả về dòng kết luận, hoặc None nếu chưa tới hạn"""
    if day.isoformat() < now_open['han']: return None
    key = now_open['ma']; name, fn, target, higher, need, *_ = METRICS[key]
    task = con.execute('SELECT status, closed_at FROM actions WHERE key=?', (now_open['viec'],)).fetchone()
    done = task is not None and task['status'] == 'DONE'
    value, n = fn(con, root, work, task['closed_at'][:10], now_open['sau_tap']) if done else (None, 0)
    waiting = not task or task['status'] == 'OPEN' or done and (value is None or n < need)
    if waiting and now_open.get('gia_han', 0) < EXTEND:
        later = dict(now_open, han=(day + dt.timedelta(days=DAYS)).isoformat(), gia_han=now_open.get('gia_han', 0) + 1); later.pop('ma')
        why = f'mới có {n}/{need} mẫu sau khi làm xong' if done else 'việc chưa làm xong'
        with db.tx(con): db.audit(con, 'ceo', 'diagnose.extend', key, after=later, reason=why)
        return f'{name}: {why}, gia hạn tới {later["han"]}'
    if not done: verdict = 'CHƯA LÀM ĐƯỢC'; value = None
    elif value is None or n < need: verdict = 'CHƯA ĐỦ DỮ LIỆU'
    else:
        base = now_open['truoc']; change = (value - base)/abs(base) if base else (1.0 if value else 0.0)
        if not higher: change = -change
        verdict = 'TỐT HƠN' if change >= CLEAR else 'KÉM HƠN' if change <= -CLEAR else 'KHÔNG CẢI THIỆN'
    shown = '–' if value is None else f'{value:.1f}'
    line = f'{name}: trước {now_open["truoc"]:g}, sau {shown} (n={n}) → {verdict}'
    with db.tx(con): db.audit(con, 'ceo', 'diagnose.close', key, after=dict(sau=value, n=n, ket_qua=verdict), reason=line)
    actions.close(con, now_open['viec'], line, 'DONE' if verdict == 'TỐT HƠN' else 'STUCK')
    memory.add(con, 'winning' if verdict == 'TỐT HƠN' else 'failed', 'observation', f'Đầu tư vào điểm nghẽn "{line}". Cách đã thử: {now_open["cach"]}',
               f'diagnose:{key}:{now_open["mo"]}', 'thấp', days=90)
    if verdict == 'KÉM HƠN':
        actions.add(con, f'meeting:diagnose-undo:{key}:{day}', f'[P1] Số xấu đi sau thay đổi: {line}. Xem lại và quay lui thay đổi đã làm cho: {now_open["cach"]}'[:600], 'engineer', days=5)
    return line


def invest(con, root, work, chosen, day):
    """giao đúng một việc cho chỉ số được chọn; trả về mã việc hoặc None"""
    key = chosen['ma']; name, fn, target, higher, need, weight, role, how = METRICS[key]
    due = (day + dt.timedelta(days=DAYS)).isoformat()
    what = f'{name} đang {chosen["gia_tri"]:g}, cần {target} (n={chosen["n"]}). Việc: {how}. Đo lại ngày {due} chỉ trên tập mới, sau khi việc xong.'
    if role == 'kythuat':
        ref = f'meeting:diagnose:{key}:{day}'
        if not actions.add(con, ref, f'[P1] Điểm nghẽn tuần: {what}'[:600], 'engineer', days=DAYS): return None
    else:
        sid = next((r[0] for r in con.execute('SELECT series_id FROM episodes ORDER BY series_id LIMIT 1')), None)
        ref = sid and content.add(con, sid, role, what)
        if not ref: return None
    last = max((number(ep) for ep, _ in _published(con)), default=0)
    with db.tx(con): db.audit(con, 'ceo', 'diagnose.open', key, after=dict(sau_tap=last, truoc=chosen['gia_tri'], muc=target, mo=day.isoformat(), han=due, viec=ref, cach=how, gia_han=0), reason=what)
    decisions.record(con, f'diagnose:{key}:{day}', 'ceo', chosen, ['đầu tư', 'để sau'], f'đầu tư: {name}', what, f'{name} tốt hơn ít nhất 10% trước {due}', review_days=DAYS)
    return ref


def run(con, folder, root=importer.ROOT, work=None, day=None):
    """một lần mỗi tuần (hoặc khi khoản đang mở tới hạn). Trả về file biên bản, hoặc None"""
    day = day or today(); work = pathlib.Path(work or pathlib.Path(folder).parent)
    week = f'{day.isocalendar()[0]}-W{day.isocalendar()[1]:02d}'
    now_open = opened(con)
    if not (now_open and day.isoformat() >= now_open['han']) and con.execute("SELECT 1 FROM audit_events WHERE action='diagnose' AND resource=?", (week,)).fetchone(): return None
    verdict = judge(con, root, work, now_open, day) if now_open else None
    now_open = opened(con)
    rows = measure(con, root, work, (day - dt.timedelta(days=WINDOW)).isoformat())
    skip = cooling(con, day)
    ranked = sorted((r for r in rows if r['diem'] > 0 and r['ma'] not in skip), key=lambda r: (-r['diem'], r['ma']))
    lines = [f'# Chẩn đoán điểm nghẽn {week} ({day})', '', 'Số đo từ database và file, không do model tự chấm. Mức cần đạt là do hệ thống tự đặt.', '',
             '| Chỉ số | Hiện tại | Cần đạt | Số mẫu | Điểm nghẽn |', '|---|---|---|---|---|']
    lines += [f"| {r['ten']} | {'–' if r['gia_tri'] is None else f'{r['gia_tri']:g}'} | {r['muc']} | {r['n']} | {r['diem'] if r['du'] else 'chưa đủ số'} |" for r in rows]
    if verdict: lines += ['', f'**Đo lại khoản trước:** {verdict}']
    if now_open: lines += ['', f"**Đang đầu tư:** {METRICS[now_open['ma']][0]} (trước {now_open['truoc']:g}, đo lại {now_open['han']}). Chưa mở khoản mới."]
    elif not ranked: lines += ['', '**Không chọn được điểm nghẽn:** chưa có chỉ số nào đủ số mẫu mà còn hụt.']
    elif budget.over(con): lines += ['', '**Chưa mở việc:** đã chạm trần lượt gọi Claude.']
    else:
        ref = invest(con, root, work, ranked[0], day)
        lines += ['', f"**Điểm nghẽn tuần này:** {ranked[0]['ten']}. " + (f'Đã giao: {ref}' if ref else 'Chưa giao được (vai đang quá tải hoặc đã có việc trùng).')]
    folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True); f = folder/f'{day}_chan_doan.md'
    f.write_text('\n'.join(lines) + '\n', 'utf-8')
    with db.tx(con): db.audit(con, 'ceo', 'diagnose', week, reason=ranked[0]['ma'] if ranked else 'không có')
    return f
