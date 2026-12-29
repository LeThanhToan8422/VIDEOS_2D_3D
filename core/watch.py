"""Watchdog chạy trên GitHub, độc lập với máy render (đặc tả §27): chỉ đọc sổ đăng trong repo, ghi series/watch.json khi tình hình đổi.
Máy tắt vẫn biết được: hết bài đã hẹn, bài lỗi. Không đăng gì, không quyết gì."""
import datetime as dt, json, pathlib

VN = dt.timezone(dt.timedelta(hours=7))
ROOT = pathlib.Path(__file__).resolve().parents[1]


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
    f = root/'series'/'watch.json'; alerts = check(root, today)
    if jread(f, {}).get('alerts') == alerts: return False
    f.write_text(json.dumps({'alerts': alerts, 'since': today or dt.datetime.now(VN).date().isoformat()}, ensure_ascii=False, indent=1) + '\n', 'utf-8')
    return True


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')  # type: ignore[union-attr]
    print('đổi' if write() else 'không đổi', check())
