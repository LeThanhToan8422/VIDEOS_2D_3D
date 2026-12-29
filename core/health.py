"""Kiểm tra sức khoẻ: database, đĩa, việc kẹt, dead-letter, sự cố mở, kho tập dự trữ, công cụ cần có."""
import shutil, time
from core import config, db


def check(con, root):
    out = []
    def add(name, ok, detail): out.append(dict(name=name, ok=bool(ok), detail=detail))
    r = con.execute('PRAGMA quick_check').fetchone()[0]; add('database', r == 'ok', f'{r}, schema v{db.version(con)}')
    free = shutil.disk_usage(root).free/1e9; add('disk', free >= config.get(con, 'disk.min_free_gb'), f'còn {free:.1f} GB')
    n = con.execute("SELECT count(*) FROM tasks WHERE status='RUNNING' AND lease_until<?", (time.time(),)).fetchone()[0]; add('stuck_jobs', not n, f'{n} việc quá hạn lease')
    n = con.execute("SELECT count(*) FROM tasks WHERE status='DEAD_LETTER'").fetchone()[0]; add('dead_letter', not n, f'{n} việc')
    n = con.execute('SELECT count(*) FROM incidents WHERE resolved_at IS NULL').fetchone()[0]; add('incidents', not n, f'{n} đang mở')
    n = con.execute("SELECT count(*) FROM publish_jobs WHERE status='UNKNOWN'").fetchone()[0]; add('publish_unknown', not n, f'{n} bài cần đối chiếu')
    stock = con.execute("SELECT count(*) FROM episodes WHERE status IN ('SCRIPT_APPROVED','IN_PRODUCTION','QUALITY_REVIEW','APPROVED','READY_TO_PUBLISH')").fetchone()[0]
    add('backlog', stock >= config.get(con, 'backlog.target'), f'{stock}/{config.get(con, "backlog.target")} tập chưa hẹn đăng (tính cả tập mới có kịch bản, gộp mọi series)')
    for tool in ('ffmpeg', 'ffprobe', 'git'): add(tool, shutil.which(tool), 'có' if shutil.which(tool) else 'không tìm thấy')
    return out
