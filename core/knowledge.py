"""Bộ nhớ bài học: lỗi mà các bước kiểm bắt được, gom theo nhóm, có bằng chứng (tập, chi tiết, báo cáo nào).
- Một tập mới chỉ là 'quan sát'; từ 2 tập là 'lặp lại' (đặc tả: không kết luận công thức từ một video).
- Bài học của khâu viết được đưa vào lời dặn biên kịch và người dựng cảnh; bài học của engine thành danh sách việc sửa.
- Đã sửa thì đánh dấu; lỗi xuất hiện lại sau đó thì mở lại."""
import json, re, unicodedata
from core import agents, db, memory

# nhóm: (ai sửa, lời dặn, từ khoá để xếp nhóm khi báo cáo không ghi nhóm)
CATEGORIES = {
    'che_mat': ('engine', 'Không để vật hay người khác che mặt nhân vật.', r'\bche\b(?! mất).{0,25}\b(mặt|đầu)\b'),
    'che_chu': ('engine', 'Không để nhân vật che chữ trên bảng hiệu, biển chỉ đường.', r'\b(bảng|biển|chữ)\b.*(bị che|che khuất|che một phần chữ)|\b(che|đè lên)\b[^.]{0,30}\b(bảng|biển|chữ)\b'),
    'bang_to': ('script', 'Chữ trên bảng hiệu phải ngắn; bảng không được chiếm khung hình.', r'bảng.*(quá to|chiếm)'),
    'dong_nguoi': ('script', 'Mỗi cảnh chỉ để ít nhân vật cùng lúc (tối đa 5); đông hơn thì chia thành nhóm nói lần lượt.', r'chen|chồng (lên|lấn)|dồn (cục|sát)|quá sát|đứng sát|đội hình'),
    'lo_lung': ('engine', 'Nhân vật phải đứng trên mặt đất, đúng tỉ lệ với nhóm.', r'lơ lửng|lạc lõng|lệch tỉ lệ'),
    'bien_dang': ('engine', 'Tay chân không được kéo dài hay rời khỏi thân.', r'kéo dài|duỗi dài|như sợi dây|rời khỏi thân'),
    'cat_khung': ('engine', 'Nhân vật không được bị mép khung cắt.', r'mép khung|bị cắt'),
    'lop_hinh': ('engine', 'Hiệu ứng biểu cảm không được vẽ đè lên mũ, tóc, đạo cụ.', r'lỗi lớp|vẽ đè|chồng vào'),
    'khac': ('engine', 'Lỗi hình khác.', r'$^'),
    'ky_thuat': ('engine', 'Video hỏng theo kiểm tra kỹ thuật.', r'$^'),
}
ADVISE_EPISODES, ADVISE_TIMES = 2, 3


def classify(item):
    """item: một mục lỗi của Claude {mo_ta, muc_do, nhom?}"""
    if item.get('nhom') in CATEGORIES: return item['nhom']
    t = unicodedata.normalize('NFC', item.get('mo_ta', '')).lower()   # giữ dấu: 'che mất' khác 'che mặt'
    return next((k for k, (_, _, pat) in CATEGORIES.items() if re.search(pat, t)), 'khac')


def findings(reviewer, data):
    """[(nhóm, chi tiết, mức độ)] từ findings của một báo cáo"""
    if reviewer == 'qa.technical':
        return [('ky_thuat', f'{uri.rsplit("/", 1)[-1]}: {x}', 'nang') for uri, f in data.get('files', {}).items() for x in f.get('fail', [])]
    items = data.get('loi') if reviewer == 'qa.preview' else data.get('visual')
    return [(classify(i), f'{i.get("khung", "")}: {i.get("mo_ta", "")}'.strip(': '), i.get('muc_do', 'nhe')) for i in items or [] if isinstance(i, dict)]


def ingest(con):
    """nạp bằng chứng từ báo cáo mới nhất của mỗi (tập, người kiểm). Chạy lại không nhân đôi. Trả về số bằng chứng mới."""
    new = 0
    with db.tx(con):
        latest = {(r['episode_id'], r['reviewer']): r for r in con.execute('SELECT * FROM qa_reports ORDER BY created_at, rowid')}
        for (eid, reviewer), r in latest.items():
            sid = eid.split(':')[0]
            for category, detail, severity in findings(reviewer, json.loads(r['findings'])):
                t = db.now()
                con.execute('INSERT OR IGNORE INTO knowledge_entries(knowledge_id, series_id, category, created_at, updated_at) VALUES(?,?,?,?,?)', (db.new_id(), sid, category, t, t))
                k = con.execute('SELECT * FROM knowledge_entries WHERE series_id=? AND category=?', (sid, category)).fetchone()
                got = con.execute('INSERT OR IGNORE INTO knowledge_evidence VALUES(?,?,?,?,?,?)', (k['knowledge_id'], eid, detail[:300], severity, r['qa_id'], r['created_at'])).rowcount
                new += got
                if got and k['status'] == 'FIXED' and r['created_at'] > k['resolved_at']:
                    con.execute("UPDATE knowledge_entries SET status='OPEN', version=version+1, updated_at=? WHERE knowledge_id=?", (t, k['knowledge_id']))
                    db.audit(con, 'knowledge', 'lesson.reopen', k['knowledge_id'], 'FIXED', 'OPEN', f'gặp lại ở {eid}')
    return new


def lessons(con, series_id=None, status='OPEN'):
    """bài học kèm số lần, số tập, mức tin cậy; lặp nhiều xếp trước"""
    q = '''SELECT k.*, count(*) times, count(DISTINCT e.episode_id) episodes, sum(e.severity='nang') heavy, group_concat(DISTINCT e.episode_id) eps
           FROM knowledge_entries k JOIN knowledge_evidence e USING(knowledge_id) WHERE k.status=? AND (? IS NULL OR k.series_id=?)
           GROUP BY k.knowledge_id ORDER BY episodes DESC, times DESC, k.category'''
    out = []
    for r in con.execute(q, (status, series_id, series_id)):
        d = dict(r); d['owner'], d['advice'] = CATEGORIES.get(d['category'], ('engine', d['category'], ''))[:2]
        d['confidence'] = 'lặp lại' if d['episodes'] >= 2 else 'quan sát'
        d['examples'] = [x['detail'] for x in con.execute('SELECT detail FROM knowledge_evidence WHERE knowledge_id=? ORDER BY seen_at DESC, rowid DESC LIMIT 2', (d['knowledge_id'],))]
        out.append(d)
    return out


def brief(con, series_id):
    """lời dặn chèn vào đề bài biên kịch / người dựng cảnh: chỉ lỗi thuộc khâu viết và đã thấy đủ nhiều"""
    good = [x for x in lessons(con, series_id) if x['owner'] == 'script' and (x['episodes'] >= ADVISE_EPISODES or x['times'] >= ADVISE_TIMES)]
    if not good: return ''
    return '=== BÀI HỌC TỪ CÁC LẦN KIỂM TRƯỚC (tránh lặp lại) ===\n' + '\n'.join(f'- {x["advice"]} (đã gặp {x["times"]} lần ở {x["episodes"]} tập)' for x in good)


def brief_for(series_id):
    """dùng trong công cụ của series: lỗi database không được làm hỏng việc viết/dựng"""
    try:
        con = db.connect()
        try: ingest(con); return '\n'.join(x for x in (brief(con, series_id), memory.brief(con)) if x)
        finally: con.close()
    except Exception as e:  # noqa
        print('không đọc được bộ nhớ bài học:', e); return ''


def resolve(con, series_id, category, actor, note):
    """đánh dấu đã sửa"""
    agents.require(con, actor, 'decide')
    with db.tx(con):
        k = con.execute('SELECT * FROM knowledge_entries WHERE series_id=? AND category=?', (series_id, category)).fetchone()
        if not k or not note.strip(): raise ValueError('không có bài học này, hoặc thiếu ghi chú đã sửa gì')
        t = db.now()
        con.execute("UPDATE knowledge_entries SET status='FIXED', note=?, resolved_at=?, version=version+1, updated_at=? WHERE knowledge_id=?", (note, t, t, k['knowledge_id']))
        db.audit(con, actor, 'lesson.fixed', k['knowledge_id'], k['status'], 'FIXED', note)
