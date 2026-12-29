"""Duyệt khung mẫu TRƯỚC khi render cả tập: vài khung mỗi cảnh, mất vài phút thay vì phát hiện lỗi sau nhiều giờ.
Báo cáo gắn với "dấu" của mã vẽ + cảnh: sửa engine/nhân vật/cảnh thì dấu đổi, khung mẫu phải duyệt lại."""
import hashlib, json
from core import db

REVIEWER = 'qa.preview'


def stamp(root, patterns, ep):
    h = hashlib.sha256()
    for pattern in patterns:
        for f in sorted(root.glob(pattern.format(ep=ep))):
            if '__pycache__' in f.parts: continue
            h.update(f.relative_to(root).as_posix().encode()); h.update(f.read_bytes().replace(b'\r\n', b'\n'))
    return h.hexdigest()[:16]


def settings(root, sid):
    """khối pipeline của series nếu series có bước khung mẫu, không thì None"""
    try: pipe = json.loads((root/'series'/sid/'series.json').read_text('utf-8')).get('pipeline') or {}
    except (OSError, ValueError): return None
    return pipe if pipe.get('preview') else None


def latest(con, eid):
    r = con.execute('SELECT gates_passed, score, findings FROM qa_reports WHERE episode_id=? AND reviewer=? ORDER BY created_at DESC, rowid DESC LIMIT 1', (eid, REVIEWER)).fetchone()
    return r and (bool(r['gates_passed']), r['score'], json.loads(r['findings']))


def passed(con, root, sid, ep):
    """True nếu series không cần khung mẫu, hoặc khung mẫu của đúng mã hiện tại đã đạt"""
    pipe = settings(root, sid)
    if not pipe: return True
    r = latest(con, f'{sid}:{ep}')
    return bool(r and r[0] and r[2].get('stamp') == stamp(root, pipe['preview_inputs'], ep))


def record(con, eid, mark, ok, score, problems, model):
    with db.tx(con):
        con.execute('INSERT INTO qa_reports VALUES(?,?,?,?,?,?,?,?)', (db.new_id(), eid, int(ok), score, db.dumps({'stamp': mark, 'loi': problems}), REVIEWER, model, db.now()))
        db.audit(con, REVIEWER, 'qa.report', eid, after={'passed': ok, 'score': score})
