"""Sao lưu: database mỗi ngày (kèm thử mở lại), và video gốc sang thư mục chủ kênh chọn (`backup.master_dir`). Không bao giờ xoá gì ở nguồn."""
import contextlib, datetime as dt, pathlib, shutil, sqlite3
from core import config, db, importer

KEEP = 14


def database(con, folder, day=None):
    folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True); f = folder/f'chill-{day or dt.date.today().isoformat()}.db'
    db.backup(con, f)
    with contextlib.closing(sqlite3.connect(f)) as c:
        if c.execute('PRAGMA quick_check').fetchone()[0] != 'ok': raise RuntimeError(f'bản sao lưu hỏng: {f.name}')
    for old in sorted(folder.glob('chill-*.db'))[:-KEEP]: old.unlink()          # chỉ xoá bản sao do chính hàm này tạo
    return f


def masters(con, root=importer.ROOT):
    """chép video gốc còn thiếu, so checksum. None nếu chủ kênh chưa chọn chỗ"""
    dest = config.get(con, 'backup.master_dir')
    if not dest: return None
    dest = pathlib.Path(dest)
    if not dest.is_dir(): db.open_incident(con, 3, 'backup', 'masters', f'không thấy thư mục sao lưu {dest}'); return None
    copied = []
    for f in sorted((root/'series').glob('*/output/**/*.mp4')):
        if f.name.startswith('_') or '_scene' in f.name: continue
        to = dest/f.relative_to(root/'series')
        if to.exists() and to.stat().st_size == f.stat().st_size: continue
        to.parent.mkdir(parents=True, exist_ok=True); tmp = to.with_suffix('.tmp'); shutil.copy2(f, tmp)
        if importer.sha256(tmp) != importer.sha256(f): tmp.unlink(); raise RuntimeError(f'chép lệch: {f.name}')
        tmp.replace(to); copied.append(to)
    db.resolve_incident(con, 'backup', 'masters', f'chép thêm {len(copied)} file')
    return copied
