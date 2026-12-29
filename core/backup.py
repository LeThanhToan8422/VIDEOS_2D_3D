"""Sao lưu: database mỗi ngày (kèm thử mở lại), và video gốc sang thư mục chủ kênh chọn (`backup.master_dir`). Không bao giờ xoá gì ở nguồn."""
import contextlib, datetime as dt, json, pathlib, shutil, sqlite3
from core import config, db, importer

KEEP = 14


def database(con, folder, day=None):
    folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True); f = folder/f'chill-{day or dt.date.today().isoformat()}.db'
    db.backup(con, f)
    with contextlib.closing(sqlite3.connect(f)) as c:
        if c.execute('PRAGMA quick_check').fetchone()[0] != 'ok': raise RuntimeError(f'bản sao lưu hỏng: {f.name}')
    for old in sorted(folder.glob('chill-*.db'))[:-KEEP]: old.unlink()          # chỉ xoá bản sao do chính hàm này tạo
    return f


def released(series_dir):
    """{đường dẫn trong series: số byte} đã có bản sao trên GitHub Release"""
    try: return json.loads((series_dir/'publish'/'manifest.json').read_text('utf-8'))
    except (OSError, ValueError): return {}


SPARE = 300e6          # chừa lại ở nơi sao lưu


def masters(con, root=importer.ROOT):
    """chép bản FULL chưa có bản sao nào khác, so checksum. Short cắt lại được từ full nên không chép. None nếu chủ kênh chưa chọn chỗ"""
    dest = config.get(con, 'backup.master_dir')
    if not dest: return None
    dest = pathlib.Path(dest)
    if not dest.is_dir(): db.open_incident(con, 3, 'backup', 'masters', f'không thấy thư mục sao lưu {dest}'); return None
    copied = []; full = []
    for f in sorted((root/'series').glob('*/output/*_FULL.mp4')):
        if released(f.parents[1]).get(f'output/{f.name}') == f.stat().st_size: continue
        to = dest/f.relative_to(root/'series')
        if to.exists() and to.stat().st_size == f.stat().st_size: continue
        if shutil.disk_usage(dest).free < f.stat().st_size + SPARE: full.append(f.name); continue
        to.parent.mkdir(parents=True, exist_ok=True); tmp = to.with_suffix('.tmp'); shutil.copy2(f, tmp)
        if importer.sha256(tmp) != importer.sha256(f): tmp.unlink(); raise RuntimeError(f'chép lệch: {f.name}')
        tmp.replace(to); copied.append(to)
    if full: db.open_incident(con, 3, 'backup', 'masters', f'nơi sao lưu hết chỗ, còn {len(full)} video chưa chép: {", ".join(full[:5])}')
    else: db.resolve_incident(con, 'backup', 'masters', f'chép thêm {len(copied)} file')
    return copied
