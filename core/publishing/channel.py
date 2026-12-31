"""Cấu hình kênh chung, series, danh sách bài đã render và lịch đăng theo ngày."""
import datetime as dt, json, os, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
SERIES_ALL = ROOT/'series'; PLAN_FILE = SERIES_ALL/'lich_dang.json'; SEC = ROOT/'secrets'
VN = dt.timezone(dt.timedelta(hours=7))


def jload(p, d=None):
    if not os.path.exists(p): return d
    with open(p, encoding='utf-8') as f: return json.load(f)


def jsave(p, d):
    """ghi qua file tạm: tiến trình chết giữa chừng không làm hỏng sổ đăng"""
    p = pathlib.Path(p); tmp = p.with_name(p.name + '.tmp')
    with open(tmp, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


CFG = jload(SERIES_ALL/'kenh.json')
MAIN = CFG['default_series']
START_DAY = dt.date.fromisoformat(CFG['start_day'])


def secret(name):
    d = jload(SEC/f'{name}.json')
    if not d: raise SystemExit(f'Chưa có secrets/{name}.json')
    return d


class Series:
    def __init__(self, sid, root=None):
        self.id = sid; self.dir = (root or SERIES_ALL)/sid; self.pub = self.dir/'publish'
        cfg = jload(self.dir/'series.json', {}); d = cfg.get('dang', {})
        self.ok = cfg.get('publish') == 'tu_dong'
        self.name = cfg.get('name', sid)
        self.tags = d.get('tags', [self.name.lower()])
        self.desc = d.get('desc', '{title}')
        self.caption = d.get('caption', '{title}')
        self.pl_full = d.get('playlist_full', f'{self.name} – Full tập')
        self.pl_short = d.get('playlist_short', f'{self.name} – Shorts')
        self.pl_desc = d.get('playlist_desc', self.name)
        self.title_fmt = d.get('title', '{series} - Tập {n}: {name}')       # tên công khai của video
        size = cfg.get('format', {}).get('size') or [0, 0]; self.vertical = size[1] > size[0]

    def state(self): return jload(self.pub/'state.json', {})

    def manifest(self): return jload(self.pub/'manifest.json', {})

    def held(self): return jload(self.pub/'hold.json', {})

    def keywords(self):
        """từ khoá tìm kiếm từng tập: {ep: {tags, hashtags, summary}}"""
        return jload(self.pub/'keywords.json', {})

    def lacks_keywords(self, ep): return '{hashtags}' in self.desc + self.caption and ep not in self.keywords()

    def save(self, name, data): self.pub.mkdir(exist_ok=True); jsave(self.pub/name, data)


def series_of(sid=None): return Series(sid or MAIN)


def all_series(): return [Series(f.parent.name) for f in sorted(SERIES_ALL.glob('*/series.json'))]


def week(): return jload(PLAN_FILE, {}).get('days') or [MAIN]*7


def choose(week_days, weekday, queues, ok):
    """series theo lịch thứ; series đó hết bài (hoặc chưa duyệt) thì series đã duyệt khác bù vào"""
    want = week_days[weekday] if weekday < len(week_days) else ''
    if want in ok and queues.get(want): return want
    return next((i for i in ok if queues.get(i)), '')


def ep_meta(n, se):
    """tên + thể loại của tập: từ kịch bản; không có kịch bản trên máy này (vd GitHub) thì lấy bản đã lưu ở publish/meta.json"""
    META = se.pub/'meta.json'; name = genre = None
    script = se.dir/f'ep{n:02d}'/'lines.py'
    if script.exists():
        txt = script.read_text(encoding='utf-8')
        value = lambda key: m[2].strip() if (m := re.search(rf'^{key}\s*=\s*([\'"])(.+)\1\s*$', txt, re.M)) else ''
        name = value('TITLE') or None; genre = value('GENRE')
    if name is None:
        x = jload(META, {}).get(str(n)) or {}
        return x.get('name') or f'Tập {n}', x.get('genre', '')
    try:
        m = jload(META, {})
        if se.ok and m.get(str(n)) != {'name': name, 'genre': genre}:
            m[str(n)] = {'name': name, 'genre': genre}; se.save('meta.json', m)
    except OSError: pass
    return name, genre


def items(se):
    """bài đã render của một series, theo thứ tự đăng: mỗi tập = full + các short"""
    man = se.manifest(); out = []
    eps = {f.name[:4] for f in (se.dir/'output').glob('ep??_FULL.mp4')} | {m[1] for k in man if (m := re.match(r'output/(ep\d\d)_FULL\.mp4$', k))}
    titles = jload(se.pub/'titles.json', {})
    for ep in sorted(eps):
        n = int(ep[2:]); name, genre = ep_meta(n, se)
        shorts = [f.relative_to(se.dir).as_posix() for f in sorted((se.dir/'output'/'shorts').glob(f'{ep}_short_*.mp4'))]
        if not shorts: shorts = [k for k in sorted(man) if f'/shorts/{ep}_short_' in k]
        base = se.title_fmt.format(series=se.name, n=n, name=se.keywords().get(ep, {}).get('title') or name)
        hook = titles.get(ep)                                     # tiêu đề câu khách do họp hằng ngày đặt
        kw = se.keywords().get(ep, {}); tags = list(dict.fromkeys(kw.get('tags', []) + se.tags))
        extra = dict(summary=kw.get('summary', ''), hashtags=' '.join(kw.get('hashtags', [])))
        desc = se.desc.format(title=base, genre=genre, **extra)
        out.append(dict(id=f'{ep}-full', series=se.id, ep=ep, n=n, kind='long', file=f'output/{ep}_FULL.mp4',
                        title=(f'{hook} | {se.name} T{n}' if hook else base)[:100], description=desc, tags=tags, **extra))
        for k, rel in enumerate(shorts, 1):
            title = f'{hook} | {se.name} T{n} (phần {k}) #Shorts' if hook else f'{se.name} T{n}: {name} (phần {k}) #Shorts'
            out.append(dict(id=f'{ep}-s{k}', series=se.id, ep=ep, n=n, kind='short', k=k, file=rel, title=title[:100],
                            description=f'{desc}\n\n#Shorts', tags=tags+['shorts'], **extra))
    return out


def caption(it, se): return se.caption.format(title=it['title'].replace(' #Shorts', ''), summary=it.get('summary', ''), hashtags=it.get('hashtags', ''))


def order(it): return (it['n'], it['kind'] != 'long', it.get('k', 0))


def when(it, day):
    clock = lambda s: int(s[:2])*60 + int(s[3:])
    mins = clock(CFG['full_at']) if it['kind'] == 'long' else clock(CFG['short_first']) + CFG['short_step_minutes']*(it['k']-1)
    return dt.datetime(day.year, day.month, day.day, *divmod(mins, 60), tzinfo=VN)


DONE = ('uploaded', 'queued')       # nền tảng đã nhận bài


def last_day(st):
    ds = list(st.get('days', {}).values()) + [v['day'] for k, v in st.items() if k != 'days' and v.get('day')]
    return dt.date.fromisoformat(max(ds)) if ds else None


def first_free(it, now=None):
    """ngày sớm nhất còn kịp hẹn giờ cho bài này (không hẹn vào quá khứ)"""
    soon = (now or dt.datetime.now(VN)) + dt.timedelta(hours=1); d = max(START_DAY, soon.date())
    return d if when(it, d) >= soon else d + dt.timedelta(days=1)


def booked_day(st, it):
    """ngày đã hẹn cho bài này (bài đang đăng dở vì lỗi), bài mới thì None"""
    s = st.get(it['id'], {})
    return s.get('day') or (st.get('days', {}).get(it['ep']) if s else None)


def pending(st, plats, se):
    held = se.held(); man = se.manifest()
    todo = [it for it in items(se) if it['ep'] not in held and not se.lacks_keywords(it['ep']) and any(st.get(it['id'], {}).get(p, {}).get('state') not in DONE for p in plats)
            and ((se.dir/it['file']).exists() or it['file'] in man)]
    return sorted(todo, key=order)


def schedule(states, queues, ok, one_day_ahead, now=None):
    """sinh ra (bài, ngày). Bài đăng dở giữ ngày cũ (nếu còn kịp); bài mới lấy lần lượt từng ngày trống, series chọn theo thứ."""
    now = now or dt.datetime.now(VN); days = []
    for sid, q in queues.items():
        for it in [i for i in q if booked_day(states[sid], i)]:
            q.remove(it); days.append((it, max(dt.date.fromisoformat(booked_day(states[sid], it)), first_free(it, now))))
    yield from sorted(days, key=lambda x: (x[1], order(x[0])))
    booked = [d for d in [last_day(st) for st in states.values()] + [d for _, d in days] if d]
    last = max(booked, default=None); limit = now.date() + dt.timedelta(days=CFG['ahead_days']); w = week()
    while any(queues.values()):
        floor = first_free({'kind': 'long'}, now); day = max(last + dt.timedelta(days=1), floor) if last else floor
        sid = choose(w, day.weekday(), queues, ok)
        day = max(day, first_free(queues[sid][0], now))
        if one_day_ahead and day > limit: return                  # đủ lịch rồi, để lượt sau
        last = day; yield queues[sid].pop(0), day
