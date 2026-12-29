"""Số liệu cho văn phòng 3D, chỉ đọc: database MIN CHILL (core/office.py), hồ sơ series/<mã>/series.json,
sổ đăng và số liệu trong series/<mã>/publish/. Không gọi Claude, không ghi gì."""
import ctypes, datetime as dt, json, shutil, subprocess, time
import paths, renderq
from core import office

ROOT = paths.ROOT; ALL = ROOT/'series'; W = renderq.W


def jread(p, default):
    try: return json.loads(p.read_text('utf-8'))
    except (OSError, ValueError): return default


SEEN = {}                       # series -> (lúc đọc, sổ đăng)


def ledger(sd):
    """sổ đăng: ưu tiên bản trên origin (nơi việc đăng chạy), không có thì file trên máy"""
    t, data = SEEN.get(sd.name, (0, None))
    if time.time() - t < 60: return data
    r = subprocess.run(['git', '-C', str(ROOT), 'show', f'origin/master:series/{sd.name}/publish/state.json'], capture_output=True, text=True, encoding='utf-8')
    try: data = json.loads(r.stdout) if not r.returncode else jread(sd/'publish'/'state.json', {})
    except ValueError: data = {}
    SEEN[sd.name] = (time.time(), data); return data


def videos(sd):
    """mã các video đã render xong trên máy"""
    return sorted({f.stem for f in sd.glob('output/ep??_FULL.mp4')} | {f.stem for f in sd.glob('ep??/*.mp4')})


def series():
    out = []
    for cfg in sorted(ALL.glob('*/series.json')):
        sd = cfg.parent; posted = {k: v for k, v in ledger(sd).items() if k != 'days'}; made = videos(sd)
        out.append(dict(jread(cfg, {}), id=sd.name, episodes=len(made), posted=len(posted), left=[], scripts=len(list(sd.glob('ep??/lines.py')))))
    return out


def numbers():
    """(tổng view, [[view, tên, mã YouTube]] cao nhất, {facebook, tiktok} | None, [[video, ngày]] đã hẹn từ hôm nay)"""
    total, top, social, booked = 0, [], {}, []
    today = dt.date.today().isoformat()
    for cfg in ALL.glob('*/series.json'):
        sd = cfg.parent; hist = jread(sd/'publish'/'stats.json', {})
        if hist:
            for k, v in hist[max(hist)].get('videos', {}).items():
                total += v.get('views') or 0; top.append([v.get('views') or 0, k, v.get('video', '')])
        for platform, items in jread(sd/'publish'/'social.json', {}).items():
            if isinstance(items, dict): social[platform] = social.get(platform, 0) + sum((x.get('views') or x.get('reach') or 0) for x in items.values() if isinstance(x, dict))
        booked += [[k, d] for k, d in ledger(sd).get('days', {}).items() if d and d >= today]
    both = dict(facebook=social.get('facebook', 0), tiktok=social.get('tiktok', 0)) if social else None
    return total, sorted(top, reverse=True)[:5], both, sorted(booked, key=lambda x: x[1])


class _Mem(ctypes.Structure):
    _fields_ = [('size', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ('tp', 'ap', 'tf', 'af', 'tv', 'av', 'ae')]


class _Power(ctypes.Structure):
    _fields_ = [('ac', ctypes.c_byte), ('flag', ctypes.c_byte), ('percent', ctypes.c_byte), ('r', ctypes.c_byte), ('life', ctypes.c_ulong), ('full', ctypes.c_ulong)]


CPU_LAST = [0, 0]


def machine():
    """CPU/RAM/pin qua Windows API. Không đọc được thì None."""
    try:
        k = ctypes.windll.kernel32; idle, kern, user = (ctypes.c_ulonglong() for _ in range(3))
        k.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kern), ctypes.byref(user))
        total, di = kern.value + user.value, idle.value; spent, didle = total - CPU_LAST[0], di - CPU_LAST[1]
        cpu = round(100*(1 - didle/spent)) if CPU_LAST[0] and spent > 0 else None; CPU_LAST[:] = [total, di]
        m = _Mem(size=ctypes.sizeof(_Mem)); k.GlobalMemoryStatusEx(ctypes.byref(m))
        p = _Power(); k.GetSystemPowerStatus(ctypes.byref(p))
        return dict(cpu=cpu, ram=m.load, plugged=p.ac == 1, battery=p.percent if 0 <= p.percent <= 100 else None)
    except Exception:  # noqa
        return None


def disks():
    return {d: round(shutil.disk_usage(d + ':/').free / 1e9, 1) for d in sorted({ROOT.drive[0], W.drive[0]}) if d}


def work():
    """bảng "Đang làm": tập đang render (nếu có)"""
    now = renderq.current()
    return dict(render=dict(ep=now) if now else None)


def state():
    free = disks(); alerts = [f'Ổ {k}: chỉ còn {v} GB trống' for k, v in free.items() if v < 8]
    try: chill = office.snapshot(W)
    except Exception as e:  # noqa  – database lỗi thì văn phòng vẫn mở được
        chill = None; alerts.append(f'Không đọc được database MIN CHILL: {type(e).__name__}')
    if chill: alerts += [f"{i['level']} · {i['resource']}: {i['cause']}" for i in chill['incidents']]
    views, top, social, booked = numbers(); queue = renderq.pending(); items = series(); now = renderq.current()
    render = (chill or {}).get('render')
    return dict(render=bool(now), at=render['label'] if render else now, queue=queue, failed=renderq.failed(), stopping=(W/'queue.stop').exists(),
                series=items, rendered=sum(s['episodes'] for s in items), views=views, top=top, social=social, schedule=booked,
                days=len({d for _, d in booked}), disks=free, machine=machine(), alerts=alerts, chill=chill,
                waiting=[], held={}, errors=[])                # trang dùng các khoá này; hiện chưa có bước chờ người duyệt
