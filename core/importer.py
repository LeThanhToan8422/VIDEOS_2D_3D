"""Nạp trạng thái file JSON cũ vào database. CHỈ ĐỌC file cũ; chạy lại nhiều lần không nhân đôi.
Trong Phase 1 file cũ vẫn là nguồn sự thật: database là bản soi để so khớp, nên nạp lại sẽ ghi đè trạng thái theo file."""
import hashlib, json, pathlib, re, subprocess
from core import db

ROOT = pathlib.Path(__file__).resolve().parents[1]
STATE = {'uploaded': 'SCHEDULED', 'queued': 'SCHEDULED', 'sent': 'PUBLISHED', 'error': 'UNKNOWN'}     # 'error' cũ có thể đã đăng rồi: phải đối chiếu


def jread(f, default):
    try: return json.loads(f.read_text('utf-8'))
    except (OSError, ValueError): return default


def origin(root, rel, default):
    """GitHub Actions ghi sổ đăng lên origin/master; bản trên máy có thể cũ"""
    try:
        r = subprocess.run(['git', '-C', str(root), 'show', f'origin/master:{rel}'], capture_output=True, text=True, encoding='utf-8', timeout=30)
        return json.loads(r.stdout) if not r.returncode else default
    except (OSError, ValueError, subprocess.SubprocessError): return default


def fetch(root):
    """sổ mới nhất do GitHub ghi; không có mạng thì dùng bản đã tải"""
    try: subprocess.run(['git', '-C', str(root), 'fetch', '-q'], capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError): pass


def sha256(f):
    h = hashlib.sha256()
    with open(f, 'rb') as fh:
        for block in iter(lambda: fh.read(1 << 20), b''): h.update(block)
    return h.hexdigest()


def checksum_of(con, eid, uri, f, size, force):
    """None = giữ checksum cũ"""
    old = con.execute('SELECT checksum, size FROM assets WHERE episode_id=? AND storage_uri=?', (eid, uri)).fetchone()
    return None if old and old['checksum'] and old['size'] == size and not force else sha256(f)


def numbers(series_dir):
    """{số tập: trạng thái suy từ file}"""
    out = {}
    for f in series_dir.glob('*MUA*/TAP_*.md'):
        if m := re.match(r'TAP_(\d+)', f.name): out[int(m[1])] = 'SCRIPT_APPROVED'
    for f in series_dir.glob('scripts/ep*.ep'): out[int(f.stem[2:])] = 'SCRIPT_APPROVED'
    for f in series_dir.glob('ep??/lines.py'): out[int(f.parent.name[2:])] = 'SCRIPT_APPROVED'
    for f in (series_dir/'output').glob('ep*_FULL.mp4'): out[int(f.name[2:4])] = 'QUALITY_REVIEW'
    return out


def run(con, root=ROOT, checksum=False, today=None):
    today = today or db.now()[:10]; report = dict(series=0, episodes=0, assets=0, publish_jobs=0, warnings=[])
    for cfg in sorted((root/'series').glob('*/series.json')):
        sd = cfg.parent; sid = sd.name; t = db.now(); pub = sd/'publish'; rel = f'series/{sid}/publish'
        state = {**jread(pub/'state.json', {}), **origin(root, f'{rel}/state.json', {})}
        man = {**jread(pub/'manifest.json', {}), **origin(root, f'{rel}/manifest.json', {})}
        meta = jread(pub/'meta.json', {}); days = state.get('days', {})
        eps = numbers(sd)
        for key in man:
            if m := re.search(r'ep(\d\d)_FULL', key): eps[int(m[1])] = 'READY_TO_PUBLISH'
        for ep, day in days.items(): eps[int(ep[2:])] = 'PUBLISHED' if day < today else 'SCHEDULED'
        with db.tx(con):
            con.execute('INSERT INTO series VALUES(?,?,?,?,?) ON CONFLICT(series_id) DO UPDATE SET name=excluded.name, updated_at=excluded.updated_at',
                        (sid, jread(cfg, {}).get('name', sid), 'ACTIVE', t, t)); report['series'] += 1
            for n, status in sorted(eps.items()):
                eid = f'{sid}:ep{n:02d}'; title = (meta.get(str(n)) or {}).get('name')
                con.execute('INSERT INTO episodes(episode_id, series_id, number, title, status, created_at, updated_at) VALUES(?,?,?,?,?,?,?) '
                            'ON CONFLICT(episode_id) DO UPDATE SET title=excluded.title, status=CASE WHEN excluded.status IN (\'SCHEDULED\',\'PUBLISHED\') THEN excluded.status ELSE episodes.status END, updated_at=excluded.updated_at',
                            (eid, sid, n, title, status, t, t)); report['episodes'] += 1
                files = {f'output/ep{n:02d}_FULL.mp4'} | {k for k in man if f'/ep{n:02d}_' in k}
                files |= {p.relative_to(sd).as_posix() for p in (sd/'output'/'shorts').glob(f'ep{n:02d}_short_*.mp4')}
                for name in sorted(files):
                    f = sd/name; local = f.exists()
                    if not local and name not in man: continue
                    part = int(m[1]) if (m := re.search(r'_short_(\d+)', name)) else 0
                    uri = f'series/{sid}/{name}'; size = f.stat().st_size if local else man[name]
                    if local and name in man and man[name] != size: report['warnings'].append(f'{uri}: trên máy {size} byte, sổ kho ghi {man[name]}')
                    if not local: report['warnings'].append(f'{uri}: không còn trên máy, chỉ còn bản trên GitHub Release')
                    con.execute('INSERT INTO assets(asset_id, episode_id, type, part, storage_uri, checksum, size, local, created_at) VALUES(?,?,?,?,?,?,?,?,?) '
                                'ON CONFLICT(episode_id, type, part, version, storage_uri) DO UPDATE SET checksum=coalesce(excluded.checksum, checksum), size=excluded.size, local=excluded.local',
                                (db.new_id(), eid, 'short' if part else 'full', part, uri, checksum_of(con, eid, uri, f, size, checksum) if local else None, size, int(local), t)); report['assets'] += 1
            for key, val in state.items():
                m = re.fullmatch(r'ep(\d\d)-(full|s(\d+))', key)
                if not m or int(m[1]) not in eps: continue
                for platform, info in val.items():
                    if not isinstance(info, dict): continue
                    status = STATE.get(info.get('state'), 'UNKNOWN'); eid = f'{sid}:ep{int(m[1]):02d}'; part = int(m[3] or 0)
                    if status == 'UNKNOWN': report['warnings'].append(f'{eid} phần {part} {platform}: {info.get("state")} – cần đối chiếu')
                    # đã hỏi nền tảng về đúng bài này thì giữ trạng thái đã xác minh, không lấy theo sổ
                    seen = 'publish_jobs.verified_at IS NOT NULL AND publish_jobs.platform_post_id IS excluded.platform_post_id'
                    con.execute('INSERT INTO publish_jobs(publish_job_id, episode_id, part, platform, status, scheduled_at, idempotency_key, platform_post_id, url, error, created_at, updated_at) '
                                'VALUES(?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(idempotency_key) DO UPDATE SET '
                                f'status=CASE WHEN {seen} THEN publish_jobs.status ELSE excluded.status END, error=CASE WHEN {seen} THEN publish_jobs.error ELSE excluded.error END, '
                                f'verified_at=CASE WHEN {seen} THEN publish_jobs.verified_at END, '
                                'platform_post_id=excluded.platform_post_id, scheduled_at=excluded.scheduled_at, updated_at=excluded.updated_at',
                                (db.new_id(), eid, part, platform, status, info.get('dueAt') or days.get(f'ep{int(m[1]):02d}'), f'{eid}:{part}:{platform}', info.get('id'), None, info.get('error'), t, t))
                    report['publish_jobs'] += 1
    with db.tx(con): db.audit(con, 'importer', 'import', 'legacy-json', after={k: v for k, v in report.items() if k != 'warnings'})
    return report
