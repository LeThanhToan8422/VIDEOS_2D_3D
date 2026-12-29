"""Watchdog chạy trên GitHub, độc lập với máy render (đặc tả §27): chỉ đọc sổ đăng trong repo, ghi series/watch.json khi tình hình đổi.
Máy tắt vẫn biết được: hết bài đã hẹn, bài lỗi, máy render im quá lâu. Không đăng gì, không quyết gì."""
import datetime as dt, json, os, pathlib, urllib.request

VN = dt.timezone(dt.timedelta(hours=7))
ROOT = pathlib.Path(__file__).resolve().parents[1]
HEARTBEAT = 'heartbeat.json'
SILENT_HOURS = 36


def silent(seen, now):
    """seen: giờ cập nhật tín hiệu (ISO) hoặc None nếu chưa từng có -> [cảnh báo]. Nội dung không đổi theo giờ chạy."""
    if not seen: return []
    at = dt.datetime.fromisoformat(seen.replace('Z', '+00:00'))
    if (now - at).total_seconds() < SILENT_HOURS*3600: return []
    return [f'Máy render không báo về từ {at.astimezone(VN):%Y-%m-%d %H:%M} (giờ VN)']


def last_seen(repo, tag, token=None, get=None):
    """giờ cập nhật file tín hiệu trên Release, None nếu chưa có"""
    def fetch(url):
        head = {'Accept': 'application/vnd.github+json', 'User-Agent': 'watch', **({'Authorization': 'Bearer ' + token} if token else {})}
        with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=60) as r: return json.load(r)
    get = get or fetch; base = f'https://api.github.com/repos/{repo}/releases'; rid = get(f'{base}/tags/{tag}')['id']; page = 1
    while True:
        items = get(f'{base}/{rid}/assets?per_page=100&page={page}')
        if not items: return None
        for x in items:
            if x['name'] == HEARTBEAT: return x['updated_at']
        page += 1


def troubles(v, now):
    """cảnh báo từ nội dung tín hiệu máy render"""
    out = [f"{v[k]} {what}" for k, what in (('dead', 'việc hỏng hẳn trên máy render'), ('stalled', 'việc kẹt không tiến triển'), ('severe', 'sự cố nặng đang mở')) if v.get(k)]
    at = v.get('backup_ok_at')
    if 'backup_ok_at' in v and (not at or (now - dt.datetime.fromisoformat(at)).days >= 30): out.append('Chưa có diễn tập khôi phục đạt trong 30 ngày')
    return out


def vitals(repo, tag, get=None):
    """nội dung file tín hiệu, {} nếu không đọc được"""
    def fetch(url):
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'watch'}), timeout=60) as r: return json.load(r)
    get = get or fetch; base = f'https://api.github.com/repos/{repo}/releases'
    try:
        rid = get(f'{base}/tags/{tag}')['id']; page = 1
        while True:
            items = get(f'{base}/{rid}/assets?per_page=100&page={page}')
            if not items: return {}
            for x in items:
                if x['name'] == HEARTBEAT: return get(x['browser_download_url'])
            page += 1
    except (OSError, ValueError, KeyError): return {}


def machine(root=ROOT, now=None, get=None):
    """chỉ kiểm khi chạy trên GitHub Actions (có GITHUB_REPOSITORY) hoặc được đưa hàm đọc"""
    repo = os.environ.get('GITHUB_REPOSITORY')
    if not repo and not get: return []
    try: seen = last_seen(repo, jread(root/'series'/'kenh.json', {})['release_tag'], os.environ.get('GH_TOKEN'), get)
    except (OSError, ValueError, KeyError) as e: return [f'Không đọc được tín hiệu máy render ({type(e).__name__})']
    now = now or dt.datetime.now(dt.timezone.utc)
    return silent(seen, now) + troubles(vitals(repo, jread(root/'series'/'kenh.json', {})['release_tag'], get), now)


def jread(f, default):
    try: return json.loads(f.read_text('utf-8'))
    except (OSError, ValueError): return default


def check(root=ROOT, today=None):
    """[cảnh báo]"""
    today = today or dt.datetime.now(VN).date().isoformat(); days = set(); out = []
    for cfg in sorted((root/'series').glob('*/series.json')):
        sid = cfg.parent.name; state = jread(cfg.parent/'publish'/'state.json', {})
        days |= set(state.get('days', {}).values())
        for key, val in state.items():
            if key == 'days' or not isinstance(val, dict): continue
            out += [f'{sid} {key} {p}: {e["state"]}' for p, e in val.items() if isinstance(e, dict) and e.get('state') in ('error', 'unknown', 'failed')]
    ahead = sum(1 for d in days if d > today)
    if not ahead: out.insert(0, 'Không còn ngày nào được hẹn đăng sau hôm nay')
    return out


def write(root=ROOT, today=None):
    """True nếu file đổi (để khỏi commit mỗi ngày)"""
    f = root/'series'/'watch.json'; alerts = check(root, today) + machine(root)
    if jread(f, {}).get('alerts') == alerts: return False
    f.write_text(json.dumps({'alerts': alerts, 'since': today or dt.datetime.now(VN).date().isoformat()}, ensure_ascii=False, indent=1) + '\n', 'utf-8')
    return True


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')  # type: ignore[union-attr]
    print('đổi' if write() else 'không đổi', jread(ROOT/'series'/'watch.json', {}).get('alerts'))
