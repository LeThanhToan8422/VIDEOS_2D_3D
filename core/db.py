"""SQLite (WAL) là nguồn dữ liệu. File nằm ngoài repo; đổi bằng biến CHILL_DB. Migration có version, sao lưu trước khi nâng."""
import contextlib, datetime as dt, json, os, pathlib, sqlite3, uuid

MIGRATIONS = pathlib.Path(__file__).parent/'migrations'


def default_path():
    return pathlib.Path(os.environ.get('CHILL_DB') or pathlib.Path(os.environ.get('STUDIO_WORK') or pathlib.Path.home()/'tdk_work')/'chill.db')


def now(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
def new_id(): return uuid.uuid4().hex
def dumps(v): return json.dumps(v, ensure_ascii=False, sort_keys=True)


def connect(path=None):
    path = pathlib.Path(path or default_path()); path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path, timeout=30, isolation_level=None)       # tự quản giao dịch bằng tx()
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA journal_mode=WAL'); con.execute('PRAGMA foreign_keys=ON'); con.execute('PRAGMA synchronous=FULL')
    migrate(con, path)
    return con


@contextlib.contextmanager
def tx(con):
    """BEGIN IMMEDIATE: khoá ghi ngay, hai tiến trình không thể cùng đọc rồi cùng nhận một việc. Lồng nhau thì dùng giao dịch ngoài."""
    if con.in_transaction:
        yield con; return
    con.execute('BEGIN IMMEDIATE')
    try: yield con
    except BaseException:
        con.execute('ROLLBACK'); raise
    con.execute('COMMIT')


def version(con): return con.execute('PRAGMA user_version').fetchone()[0]


def backup(con, dest):
    with contextlib.closing(sqlite3.connect(dest)) as out: con.backup(out)
    return pathlib.Path(dest)


def statements(sql):
    buf = ''
    for line in sql.splitlines(True):
        buf += line
        if sqlite3.complete_statement(buf):
            yield buf; buf = ''


def migrate(con, path):
    todo = [(int(f.name[:3]), f) for f in sorted(MIGRATIONS.glob('[0-9][0-9][0-9]_*.sql'))]
    if not todo or version(con) >= todo[-1][0]: return
    if version(con): backup(con, path.with_name(f'{path.stem}.v{version(con)}.bak'))
    for n, f in todo:
        with tx(con):
            if version(con) >= n: continue                              # tiến trình khác vừa nâng xong
            for s in statements(f.read_text('utf-8')): con.execute(s)
            con.execute(f'PRAGMA user_version={n}')


def audit(con, actor, action, resource, before=None, after=None, reason='', correlation_id=None):
    con.execute('INSERT INTO audit_events(actor, action, resource, before, after, reason, correlation_id, at) VALUES(?,?,?,?,?,?,?,?)',
                (actor, action, resource, None if before is None else dumps(before), None if after is None else dumps(after), reason, correlation_id, now()))


def open_incident(con, severity, subsystem, resource, cause):
    """mỗi (bộ phận, đối tượng) chỉ một sự cố đang mở; gặp lại thì đếm thêm, không báo lặp. Trả về (id, là_mới)"""
    with tx(con):
        row = con.execute('SELECT incident_id, severity FROM incidents WHERE subsystem=? AND resource=? AND resolved_at IS NULL', (subsystem, resource)).fetchone()
        if row:
            con.execute('UPDATE incidents SET recurrence=recurrence+1, severity=min(severity, ?), cause=? WHERE incident_id=?', (severity, cause, row['incident_id']))
            return row['incident_id'], False
        iid = new_id()
        con.execute('INSERT INTO incidents(incident_id, severity, subsystem, resource, cause, opened_at) VALUES(?,?,?,?,?,?)', (iid, severity, subsystem, resource, cause, now()))
        return iid, True


def resolve_incident(con, subsystem, resource, resolution):
    with tx(con):
        con.execute('UPDATE incidents SET resolved_at=?, resolution=? WHERE subsystem=? AND resource=? AND resolved_at IS NULL', (now(), resolution, subsystem, resource))
