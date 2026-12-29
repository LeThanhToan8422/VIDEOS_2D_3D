"""Nối các khâu: render xong -> kiểm kỹ thuật; đẩy lên kho đăng chỉ khi bản video hiện tại đã qua hard gate."""
import json
from core import db, importer, qa, queue

LANE = 'cpu'


def queue_qa(con, sid, ep, stamp):
    """stamp phân biệt các bản render của cùng một tập (vd giờ sửa file full)"""
    return queue.enqueue(con, 'qa', {'series': sid, 'ep': ep}, f'qa:{sid}:{ep}:{stamp}', lane=LANE)


def waiting(con): return con.execute("SELECT count(*) FROM tasks WHERE type='qa' AND status IN ('QUEUED','RETRY_WAIT')").fetchone()[0]


def episode_id(sid, ep): return f'{sid}:{ep}'


def current_report(con, eid, root):
    """báo cáo kỹ thuật mới nhất NẾU nó đúng với các file đang có trên máy, không thì None"""
    row = con.execute('SELECT findings FROM qa_reports WHERE episode_id=? AND reviewer=? ORDER BY created_at DESC, rowid DESC LIMIT 1', (eid, qa.REVIEWER)).fetchone()
    if not row: return None
    files = json.loads(row['findings'])['files']
    now = [r['storage_uri'] for r in con.execute('SELECT storage_uri FROM assets WHERE episode_id=? AND local=1', (eid,))]
    same = set(now) <= set(files) and all((root/u).exists() and importer.sha256(root/u) == files[u]['sha256'] for u in now)
    return files if same else None


def gate(con, sid, ep, root=importer.ROOT, check=qa.episode, log=print):
    """danh sách lỗi chặn đăng của tập (rỗng = được đẩy). Chưa kiểm hoặc video đã đổi thì kiểm lại ngay."""
    importer.run(con, root)
    eid = episode_id(sid, ep); files = current_report(con, eid, root)
    if files is None:
        res = check(con, eid, root, log=log)
        if not res: return [f'{eid}: không có file video để kiểm']
        files = res[1]
    bad = [f'{uri}: {x}' for uri, f in files.items() for x in f['fail']]
    if bad: db.open_incident(con, 3, 'qa', eid, bad[0])
    else: db.resolve_incident(con, 'qa', eid, 'đạt hard gate kỹ thuật')
    return bad


def handle_qa(path, root=importer.ROOT, check=qa.episode):
    def handler(payload, task):
        con = db.connect(path)
        try: gate(con, payload['series'], payload['ep'], root, check, log=lambda *a, **k: None)      # video hỏng là KẾT QUẢ, không phải lỗi của việc kiểm
        finally: con.close()
    return handler
