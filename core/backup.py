"""Sao lưu: database mỗi ngày (kèm thử mở lại), và video gốc sang thư mục chủ kênh chọn (`backup.master_dir`). Không bao giờ xoá gì ở nguồn."""
import contextlib, datetime as dt, json, pathlib, random, shutil, sqlite3, tempfile
from core import config, db, importer

KEEP = 14
MANIFEST = 'manifest.json'      # ở nơi sao lưu: {đường dẫn: {size, sha256}}
DRILL_HASH = 3                  # mỗi lần diễn tập đọc lại trọn từng này file để so checksum (mọi file đều được so cỡ)


def database(con, folder, day=None):
    folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True); f = folder/f'chill-{day or dt.date.today().isoformat()}.db'
    db.backup(con, f)
    with contextlib.closing(sqlite3.connect(f)) as c:
        if c.execute('PRAGMA quick_check').fetchone()[0] != 'ok': raise RuntimeError(f'bản sao lưu hỏng: {f.name}')
    for old in sorted(folder.glob('chill-*.db'))[:-KEEP]: old.unlink()          # chỉ xoá bản sao do chính hàm này tạo
    offsite(con, f)
    return f


def listing(dest):
    try: return json.loads((dest/MANIFEST).read_text('utf-8'))
    except (OSError, ValueError): return {}


def record(dest, paths):
    """ghi cỡ và checksum của các bản sao vào manifest ở nơi sao lưu"""
    have = listing(dest)
    for p in paths: have[p.relative_to(dest).as_posix()] = {'size': p.stat().st_size, 'sha256': importer.sha256(p)}
    tmp = dest/(MANIFEST + '.tmp'); tmp.write_text(json.dumps(have, indent=1), 'utf-8'); tmp.replace(dest/MANIFEST)


def offsite(con, f):
    """bản database ra ngoài máy (cùng nơi với video gốc). Không có nơi đó thì thôi, watchdog masters đã báo"""
    dest = config.get(con, 'backup.master_dir')
    if not dest or not pathlib.Path(dest).is_dir(): return None
    dest = pathlib.Path(dest); to = dest/'db'/f.name; to.parent.mkdir(exist_ok=True)
    if shutil.disk_usage(dest).free < f.stat().st_size + SPARE: db.open_incident(con, 3, 'backup', 'database', 'nơi sao lưu hết chỗ, database chưa có bản ngoài máy'); return None
    shutil.copy2(f, to)
    if importer.sha256(to) != importer.sha256(f): to.unlink(); raise RuntimeError(f'chép lệch: {f.name}')
    for old in sorted(to.parent.glob('chill-*.db'))[:-KEEP]: old.unlink()
    have = listing(dest)
    for name in [n for n in have if n.startswith('db/') and not (dest/n).exists()]: del have[name]
    (dest/MANIFEST).write_text(json.dumps(have, indent=1), 'utf-8'); record(dest, [to]); db.resolve_incident(con, 'backup', 'database', 'đã có bản ngoài máy')
    return to


def drill(con, root=importer.ROOT, pick=random.sample):
    """diễn tập khôi phục vào thư mục trống: manifest đủ và đúng, database mở lại đọc được, video chép ra khớp checksum.
    Trả về (đạt?, [lỗi], tóm tắt). Không đụng bản đang dùng"""
    bad = []; dest = config.get(con, 'backup.master_dir')
    if not dest or not pathlib.Path(dest).is_dir(): return finish(con, False, ['chưa có nơi sao lưu ngoài máy'], '')
    dest = pathlib.Path(dest)
    unlisted = [p for p in [*dest.rglob('*.mp4'), *dest.rglob('chill-*.db')] if p.relative_to(dest).as_posix() not in listing(dest)]
    record(dest, [p for p in unlisted if not (root/'series'/p.relative_to(dest)).exists() or importer.sha256(root/'series'/p.relative_to(dest)) == importer.sha256(p)])
    have = listing(dest)
    for name, x in have.items():
        if not (dest/name).exists(): bad.append(f'thiếu {name}')
        elif (dest/name).stat().st_size != x['size']: bad.append(f'sai cỡ {name}')
    bad += [f'bản sao khác nguồn: {p.relative_to(dest).as_posix()}' for p in unlisted if p.relative_to(dest).as_posix() not in have]
    ok_names = [n for n in have if (dest/n).exists()]
    videos = [n for n in ok_names if n.endswith('.mp4')]; dbs = sorted(n for n in ok_names if n.startswith('db/'))
    if not dbs: bad.append('không có bản database ngoài máy')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for name in [*dbs[-1:], *pick(videos, min(DRILL_HASH, len(videos)))]:
            out = pathlib.Path(tmp)/pathlib.Path(name).name; shutil.copy2(dest/name, out)
            if importer.sha256(out) != have[name]['sha256']: bad.append(f'sai checksum {name}'); continue
            if not name.startswith('db/'): continue
            try:
                with contextlib.closing(db.connect(out)) as c:
                    if c.execute('PRAGMA integrity_check').fetchone()[0] != 'ok': bad.append('database khôi phục bị hỏng')
                    elif not c.execute('SELECT count(*) FROM episodes').fetchone()[0]: bad.append('database khôi phục không có tập nào')
            except sqlite3.DatabaseError as e: bad.append(f'database khôi phục không mở được: {e}')
    return finish(con, not bad, bad, f'{len(videos)} video và {len(dbs)} bản database trong manifest')


def finish(con, ok, bad, summary):
    with db.tx(con): db.audit(con, 'keeper', 'backup.drill', 'restore', after={'ok': ok}, reason='; '.join(bad)[:400] or summary)
    if ok: db.resolve_incident(con, 'backup', 'drill', summary)
    else: db.open_incident(con, 2, 'backup', 'drill', 'diễn tập khôi phục không đạt: ' + '; '.join(bad)[:300])
    return ok, bad, summary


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
    if copied: record(dest, copied)
    if full: db.open_incident(con, 3, 'backup', 'masters', f'nơi sao lưu hết chỗ, còn {len(full)} video chưa chép: {", ".join(full[:5])}')
    else: db.resolve_incident(con, 'backup', 'masters', f'chép thêm {len(copied)} file')
    return copied
