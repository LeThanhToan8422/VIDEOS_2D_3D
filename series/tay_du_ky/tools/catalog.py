"""Ho so cac series (series/<ten>/series.json) va lich dang theo thu (series/lich_dang.json).
Chi DOC file series; thu duy nhat duoc ghi la lich. publish.py dang theo lich nay (cung quy tac chon o lich.py)."""
import datetime as dt, importlib.util, json, re, subprocess, time
import paths, lich

ALL = paths.ROOT/'series'; PLAN_FILE = ALL/'lich_dang.json'


def jread(p, default):
    try: return json.loads(p.read_text('utf-8'))
    except (OSError, ValueError): return default


SEEN = {}                       # ten series -> (luc doc, so dang); goi git 60 giay/lan la du


def ledger(sd, raw=False):
    """So dang bai: uu tien ban tren GitHub (noi chay viec dang), khong co thi doc file tren may."""
    if sd.name not in SEEN or time.time() - SEEN[sd.name][0] > 60: SEEN[sd.name] = (time.time(), fetch(sd))
    s = SEEN[sd.name][1]
    return s if raw else {k: v for k, v in s.items() if k != 'days'}


def fetch(sd):
    r = subprocess.run(['git', '-C', str(paths.ROOT), 'show', f'origin/master:series/{sd.name}/publish/state.json'], capture_output=True, text=True, encoding='utf-8')
    try: s = json.loads(r.stdout) if not r.returncode else jread(sd/'publish'/'state.json', {})
    except ValueError: return {}
    return s


CAN = {'t': 0.0, 'v': []}


def renderable():
    """nhu _renderable, nho 30 giay (trang hoi 5 giay/lan)"""
    if time.time() - CAN['t'] > 30: CAN.update(t=time.time(), v=_renderable())
    return CAN['v']


def _renderable():
    """tap cua series KHAC Tay Du Ky da du kich ban + giong doc de render (e, ten, da co video chua)"""
    out = []
    for cfg in sorted(ALL.glob('*/series.json')):
        sd = cfg.parent; mod = sd/'tools'/'wi.py'
        if not mod.exists(): continue
        spec = importlib.util.spec_from_file_location(f'wi_{sd.name}', mod); wi = importlib.util.module_from_spec(spec); spec.loader.exec_module(wi)
        for script in sorted((sd/'scripts').glob('ep??.ep')):
            ep = script.stem
            try: scenes = wi.parse(ep)[1]
            except (OSError, ValueError, IndexError, KeyError): continue
            if all({x[1] for x in sc['seq'] if x[0] == 'line'} == set(jread(sd/'episodes'/ep/f's{i:02d}'/'audio'/'dur.json', {})) for i, sc in enumerate(scenes)):
                out.append(dict(e=f'{sd.name}:{ep}', name=f"{jread(cfg, {}).get('short', sd.name)}, tập {int(ep[2:])}", done=(sd/'output'/f'{ep}_FULL.mp4').exists()))
    return out


def booked():
    """Ngay cuoi cung da hen dang cua moi series: lich ke hoach bat dau sau ngay do."""
    days = []
    for cfg in ALL.glob('*/series.json'):
        s = ledger(cfg.parent, raw=True)
        days += list(s.get('days', {}).values()) + [v.get('day') for k, v in s.items() if k != 'days']
    return max((dt.date.fromisoformat(d) for d in days if d), default=None)


def videos(sd):
    """[(ep, ma)] theo thu tu dang: ban day du roi cac Short cua tap do."""
    out = []
    for full in sorted((sd/'output').glob('ep??_FULL.mp4')):
        ep = full.name[:4]; out.append((ep, f'{ep}-full'))
        shorts = sorted((sd/'output'/'shorts').glob(f'{ep}_short_*.mp4'), key=lambda f: int(re.search(r'_(\d+)\.mp4$', f.name)[1]))
        out += [(ep, f'{ep}-s{i}') for i in range(1, len(shorts)+1)]
    return out


def load():
    res = []
    for cfg in sorted(ALL.glob('*/series.json')):
        sd = cfg.parent; p = jread(cfg, {}); posted = ledger(sd); made = videos(sd)
        left = [i for _, i in made if i not in posted]
        res.append(dict(p, id=sd.name, episodes=len({e for e, _ in made} | {i[:4] for i in posted}), shorts=sum(1 for i in {i for _, i in made} | set(posted) if '-s' in i),
                        posted=len(posted), left=left,
                        scripts=len(list((sd/'scripts').glob('*.ep'))) or len(list(sd.glob('*MUA*/TAP_*.md')))))
    return res


def schedule():
    s = jread(PLAN_FILE, {}); ids = [x['id'] for x in load()]
    days = [d if d in ids else (ids[0] if ids else '') for d in (s.get('days') or [])][:7]
    return dict(time=s.get('time', '12:00'), days=days + [ids[0] if ids else '']*(7 - len(days)))


def set_day(day, sid):
    if day not in range(7) or sid not in [x['id'] for x in load()]: return 'Lịch không hợp lệ.'
    s = schedule(); s['days'][day] = sid
    PLAN_FILE.write_text(json.dumps(s, ensure_ascii=False, indent=2) + '\n', 'utf-8')
    return f'Đã đổi lịch {"Thứ " + str(day + 2) if day < 6 else "Chủ nhật"}.'


def plan(n=14, today=None):
    """[[ngay, series theo lich, series thuc dang, ma video]] - series het video thi series khac bu vao."""
    series = load(); days = schedule()['days']
    queue = {s['id']: [i for i in s['left'] if i[:4] not in jread(ALL/s['id']/'publish'/'hold.json', {})] for s in series}
    ok = [s['id'] for s in series if s.get('publish') == 'tu_dong']           # series chua duyet thi khong xep
    today = today or dt.date.today(); today = max(today, booked() or today); out = []
    for k in range(1, n+1):
        d = today + dt.timedelta(days=k); want = days[d.weekday()]
        use = lich.choose(days, d.weekday(), queue, ok)
        out.append([d.isoformat(), want, use, queue[use].pop(0) if use else ''])
    return out
