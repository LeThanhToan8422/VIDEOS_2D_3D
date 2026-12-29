"""Bộ nhớ công ty (đặc tả §20): mỗi ghi chú có nhóm, loại (sự thật / quan sát / giả thuyết / khuyến nghị), nguồn, độ tin cậy,
ngày cần xem lại và version. Sửa là thay bằng bản mới, bản cũ giữ nguyên."""
import datetime as dt, re
from core import db

GROUPS = ('brand', 'series', 'audience', 'winning', 'failed', 'production', 'incident', 'strategy', 'policy', 'cost')
KINDS = ('fact', 'observation', 'hypothesis', 'recommendation')
CONFIDENCE = ('thấp', 'vừa', 'cao')


def add(con, grp, kind, content, source, confidence='thấp', days=30):
    if grp not in GROUPS or kind not in KINDS or confidence not in CONFIDENCE: raise ValueError('nhóm, loại hoặc độ tin cậy không hợp lệ')
    if not content.strip() or not source.strip(): raise ValueError('phải có nội dung và nguồn')
    with db.tx(con):
        same = con.execute('SELECT note_id FROM memory_notes WHERE grp=? AND content=? AND superseded_by IS NULL', (grp, content)).fetchone()
        if same: return same['note_id']
        nid = db.new_id()
        con.execute('INSERT INTO memory_notes VALUES(?,?,?,?,?,?,?,1,NULL,?)', (nid, grp, kind, content, source, confidence, (dt.date.today() + dt.timedelta(days=days)).isoformat(), db.now()))
    return nid


def supersede(con, note_id, content, source, confidence='thấp', days=30):
    with db.tx(con):
        old = con.execute('SELECT * FROM memory_notes WHERE note_id=? AND superseded_by IS NULL', (note_id,)).fetchone()
        if not old: raise ValueError('không có ghi chú này, hoặc đã được thay')
        nid = add(con, old['grp'], old['kind'], content, source, confidence, days)
        con.execute('UPDATE memory_notes SET version=? WHERE note_id=?', (old['version'] + 1, nid))
        con.execute('UPDATE memory_notes SET superseded_by=? WHERE note_id=?', (nid, note_id))
    return nid


def current(con, grp=None, today=None):
    """ghi chú còn hiệu lực (chưa bị thay, chưa quá ngày xem lại)"""
    return [dict(r) for r in con.execute('SELECT * FROM memory_notes WHERE superseded_by IS NULL AND review_after>=? AND (? IS NULL OR grp=?) ORDER BY created_at DESC, rowid DESC',
                                         (today or dt.date.today().isoformat(), grp, grp))]


def retire(con, note_id, actor, reason):
    """đánh dấu lỗi thời: không dùng nữa nhưng giữ để truy lại"""
    if not reason.strip(): raise ValueError('phải ghi lý do')
    with db.tx(con):
        if not con.execute("UPDATE memory_notes SET superseded_by=? WHERE note_id=? AND superseded_by IS NULL", (f'lỗi thời: {reason}'[:200], note_id)).rowcount: raise ValueError('không có ghi chú này')
        db.audit(con, actor, 'memory.retire', note_id, reason=reason)


def brief(con, limit=5):
    """lời dặn cho người viết / người dựng: khuyến nghị tin cậy từ 'vừa' trở lên, và kết quả các thử nghiệm đã xong"""
    notes = current(con); out = []
    good = [n for n in notes if n['kind'] == 'recommendation' and n['confidence'] != 'thấp'][:limit]
    if good: out.append('=== GỢI Ý TỪ SỐ LIỆU ===\n' + '\n'.join(f"- {n['content']} (nguồn: {n['source']}, tin cậy {n['confidence']})" for n in good))
    tried = [n for n in notes if n['source'].startswith('experiment:')][:limit]
    if tried: out.append('=== KẾT QUẢ THỬ NGHIỆM ĐÃ XONG (tin cậy thấp: cùng lúc còn nhiều thứ đổi) ===\n' + '\n'.join(f"- {n['content']}" for n in tried))
    used = [n['note_id'] for n in [*good, *tried]]                  # truy được việc nào đã dùng bài học nào
    if used:
        with db.tx(con): db.audit(con, 'knowledge', 'memory.used', ','.join(used))
    return '\n'.join(out)


def from_research(con, text, source_day):
    """giữ lại nhận định nghiên cứu có kèm nguồn: ghi là giả thuyết, kèm link và ngày. Dòng không có nguồn thì bỏ"""
    n = 0
    for line in text.splitlines():
        link = re.search(r'https?://[^\s)\]]+', line)
        claim = re.sub(r'\[[^\]]*\]\([^)]*\)|\([^()]*https?://[^()]*\)|https?://\S+', '', line).strip(' -*•:')
        if link and len(claim) > 30 and n < 6: add(con, 'audience', 'hypothesis', claim[:250], f'{link[0]} (xem ngày {source_day})', 'thấp', days=45); n += 1
    return n
