"""Số liệu theo thời điểm và nguồn (metric không có thì NULL, không ghi 0), xem lại tuần, và thí nghiệm tăng trưởng (đặc tả §18, §21, §22.2).
Đọc các file GitHub Actions đã thu: stats.json (YouTube), social.json (Facebook/TikTok)."""
import datetime as dt, json, statistics
from core import db, importer, memory
from core.publishing import buffer, youtube

MIN_VIEWS = 100          # dưới mức này không kết luận
LIFT = 1.2               # biến thể hơn/kém nền 20% mới coi là khác
VERDICTS = {'ADOPT': ('winning', 'NÊN GIỮ'), 'REJECT': ('failed', 'KHÔNG LÀM NỮA'), 'ITERATE': ('audience', 'chưa khác rõ'), 'INCONCLUSIVE': ('audience', 'chưa đủ số, không kết luận')}


def put(con, platform, item, day, source, views=None, likes=None, comments=None, reach=None):
    con.execute('INSERT INTO metrics VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(platform, item, day) DO UPDATE SET views=excluded.views, likes=excluded.likes, comments=excluded.comments, reach=excluded.reach',
                (platform, item, day, views, likes, comments, reach, source))


def read(root, rel):
    try: local = json.loads((root/rel).read_text('utf-8'))
    except (OSError, ValueError): local = {}
    return importer.origin(root, rel, local)


# tên trong stats.json -> tên lưu. Nền tảng không trả thì NULL; impressions / CTR API này không cấp
DETAIL = {'averageViewDuration': 'avg_view_seconds', 'averageViewPercentage': 'avg_view_percent', 'estimatedMinutesWatched': 'minutes_watched',
          'subscribersGained': 'subscribers', 'shares': 'shares'}


def detail(con, item, day, row):
    for key, name in DETAIL.items():
        con.execute('INSERT INTO metric_detail VALUES(?,?,?,?,?) ON CONFLICT(item, day, name) DO UPDATE SET value=excluded.value', (item, day, name, row.get(key), 'youtube-analytics'))


def latest_detail(con, name):
    """{item: giá trị mới nhất}; chỉ bài thật sự có số"""
    return {r['item']: r['value'] for r in con.execute('SELECT item, value FROM metric_detail WHERE name=? AND value IS NOT NULL ORDER BY day', (name,))}


def ingest(con, root=importer.ROOT, today=None):
    today = today or db.now()[:10]; n = 0
    for cfg in sorted((root/'series').glob('*/series.json')):
        sid = cfg.parent.name; pub = f'series/{sid}/publish'
        stats = read(root, f'{pub}/stats.json'); social = read(root, f'{pub}/social.json')
        with db.tx(con):
            for day, d in stats.items():
                for k, v in (d.get('videos') or {}).items():
                    if not v.get('public'): continue
                    put(con, 'youtube', f'{sid}:{k}', day, 'stats.json', v.get('views'), v.get('likes'), v.get('comments')); n += 1
                    if v.get('analytics'): detail(con, f'{sid}:{k}', day, v['analytics'])
            for k, v in social.items():
                for platform, m in v.items():
                    if not isinstance(m, dict) or m.get('status') != 'sent': continue
                    put(con, platform, f'{sid}:{k}', today, 'social.json', m.get('views'), m.get('reactions'), None, m.get('reach')); n += 1
    return n


MARKS = (48, 168)        # mốc 48 giờ và 7 ngày sau đăng
MARK_SLACK = 12          # máy tắt quá lâu qua mốc thì mốc đó bỏ trống, không lấy số muộn thay vào


def fetch_views(platform, ids):
    """{id bài: view} hỏi thẳng nền tảng; bài chưa công khai hoặc không trả số thì không có trong kết quả"""
    out = {}
    if platform == 'youtube':
        tok = youtube.token(); youtube.check_channel(tok)
        for i in range(0, len(ids), 50):
            for v in youtube.get(tok, 'videos?part=statistics,status&maxResults=50&id=' + ','.join(ids[i:i+50]))['items']:
                if v['status'].get('privacyStatus') == 'public' and 'viewCount' in v['statistics']: out[v['id']] = int(v['statistics']['viewCount'])
        return out
    for i in range(0, len(ids), 10):
        batch = ids[i:i+10]
        data = buffer.gql('query{' + ' '.join(f'a{n}: post(input: {{id: {json.dumps(x)}}}) {buffer.POST_FIELDS}' for n, x in enumerate(batch)) + '}')
        for n, pid in enumerate(batch):
            r = data.get(f'a{n}') or {}; m = {x['type']: x['value'] for x in r.get('metrics') or []}
            views = m['views'] if 'views' in m else m.get('impressions')
            if r.get('status') == 'sent' and views is not None: out[pid] = int(views)
    return out


def hourly(con, root=importer.ROOT, now=None, fetch=fetch_views):
    """lưu view theo số giờ sau đăng. Dùng bảng metrics: platform = '<nền tảng>@h', day = số giờ (4 chữ số)"""
    now = now or dt.datetime.now(dt.timezone.utc); want = {}
    for cfg in sorted((root/'series').glob('*/series.json')):
        sid = cfg.parent.name; rel = f'series/{sid}/publish/state.json'
        state = {**importer.jread(root/rel, {}), **importer.origin(root, rel, {})}
        for k, v in state.items():
            if k == 'days': continue
            posts = {p: e for p, e in v.items() if isinstance(e, dict)}
            dues = [e['dueAt'] for e in posts.values() if e.get('dueAt')]           # sổ YouTube không ghi giờ hẹn: cùng giờ với nền tảng kia
            for p, e in posts.items():
                due = e.get('dueAt') or (min(dues) if dues else None)
                if not due or not e.get('id'): continue
                age = int((now - dt.datetime.fromisoformat(due.replace('Z', '+00:00'))).total_seconds() // 3600)
                if 0 <= age < MARKS[-1] + MARK_SLACK: want.setdefault(p, {})[e['id']] = (f'{sid}:{k}', age)
    n = 0; errors = []
    for platform, posts in want.items():
        try: found = fetch(platform, list(posts))
        except (Exception, SystemExit) as e:                      # một nền tảng hỏng không làm mất số của nền tảng khác
            errors.append(f'{platform}: {type(e).__name__}'); continue
        with db.tx(con):
            for pid, views in found.items():
                item, age = posts[pid]; put(con, f'{platform}@h', item, f'{age:04d}', 'hourly', views); n += 1
    if errors: raise RuntimeError('không lấy được view: ' + ', '.join(errors))
    return n


def marks(con, platform):
    """{item: {48: view, 168: view}}: lần đo đầu tiên từ mốc trở đi, trong khoảng MARK_SLACK giờ"""
    out = {}
    for r in con.execute('SELECT item, day, views FROM metrics WHERE platform=? ORDER BY day', (f'{platform}@h',)):
        for mark in MARKS:
            if mark <= int(r['day']) < mark + MARK_SLACK: out.setdefault(r['item'], {}).setdefault(mark, r['views'])
    return out


def latest(con, platform, until=None):
    """{item: views mới nhất}; chỉ những bài thật sự có số"""
    rows = con.execute('SELECT item, views FROM metrics WHERE platform=? AND day<=? AND views IS NOT NULL ORDER BY day', (platform, until or '9999')).fetchall()
    return {r['item']: r['views'] for r in rows}


def weekly(con, today=None):
    today = today or db.now()[:10]; before = (dt.date.fromisoformat(today) - dt.timedelta(days=7)).isoformat()
    lines = []; actions = []
    for platform in ('youtube', 'facebook', 'tiktok'):
        now = latest(con, platform, today); old = latest(con, platform, before)
        if not now: lines.append(f'{platform}: chưa có số liệu'); continue
        total = sum(now.values()); best = max(now, key=now.get)
        lines.append(f'{platform}: {total} view trên {len(now)} bài' + (f', tăng {total - sum(old.values())} trong 7 ngày' if old else ', chưa đủ 7 ngày để so') + f'; cao nhất {best} ({now[best]})')
        short = [v for k, v in now.items() if '-s' in k]; full = [v for k, v in now.items() if k.endswith('-full')]
        if len(short) >= 3 and len(full) >= 3 and total >= MIN_VIEWS:
            lines.append(f'{platform}: trung vị Short {statistics.median(short):.0f}, bản full {statistics.median(full):.0f}')
        if total < MIN_VIEWS: actions.append(f'{platform}: {total} view, chưa đủ để kết luận; tiếp tục đăng đều')
    for platform in ('youtube', 'facebook', 'tiktok'):
        for mark, name in zip(MARKS, ('48 giờ', '7 ngày')):
            got = [m[mark] for m in marks(con, platform).values() if mark in m]
            if got: lines.append(f'{platform} mốc {name} sau đăng: trung vị {statistics.median(got):.0f} view ({len(got)} video)')
    lines += retention(con)
    seen = latest_detail(con, 'avg_view_percent')
    for label, mine in (('Short', [v for k, v in seen.items() if '-s' in k]), ('bản full', [v for k, v in seen.items() if k.endswith('-full')])):
        if mine: lines.append(f'YouTube {label}: trung vị xem được {statistics.median(mine):.0f}% độ dài ({len(mine)} video)')
    return dict(lines=lines + actions, actions=actions)


def retention(con, root=importer.ROOT):
    """tỉ lệ còn xem ở mốc 10% và cuối video, từ retention.json (chỉ có khi khoá được cấp quyền xem số liệu)"""
    early, end = [], []
    for cfg in sorted((root/'series').glob('*/series.json')):
        for curve in read(root, f'series/{cfg.parent.name}/publish/retention.json').values():
            if len(curve) >= 10: early.append(curve[len(curve)//10][1]); end.append(curve[-1][1])
    if not early: return ['giữ chân người xem: chưa có số liệu (cần đăng nhập lại YouTube để cấp quyền)']
    return [f'giữ chân ({len(early)} video): còn {statistics.median(early)*100:.0f}% ở mốc 10%, {statistics.median(end)*100:.0f}% ở cuối']


def add_experiment(con, hypothesis, platform, baseline, variant, min_sample=3, age_days=3):
    if not hypothesis.strip() or not baseline or not variant or baseline == variant or isinstance(baseline, list) and set(baseline) & set(variant): raise ValueError('cần giả thuyết, nhóm nền và nhóm thử không trùng nhau')
    eid = db.new_id()
    with db.tx(con):
        con.execute('INSERT INTO experiments VALUES(?,?,?,?,?,?,?,?,?,?,?,?)', (eid, hypothesis, platform, db.dumps(baseline), db.dumps(variant), min_sample, age_days, 'RUNNING', None, None, db.now(), None))
        db.audit(con, 'ceo', 'experiment.new', eid, reason=hypothesis)
    return eid


def group(con, spec, platform):
    """nhóm bài của thí nghiệm: danh sách cố định, hoặc Short theo số tập {series, ep_from | ep_below} (tính lúc đo)"""
    if isinstance(spec, list): return spec
    found = []
    for r in con.execute("SELECT DISTINCT item FROM metrics WHERE platform=? AND item LIKE ? AND day>(SELECT min(day) FROM metrics WHERE platform=?) ORDER BY item",
                         (platform, f"{spec['series']}:ep%-s%", platform)):
        n = int(r['item'].split(':ep')[1].split('-')[0])
        if n >= spec.get('ep_from', 0) and n < spec.get('ep_below', 10**6): found.append(r['item'])
    return found


def evaluate(con, today=None):
    """so view ở CÙNG tuổi bài (age_days sau lần đầu thấy). Thiếu mẫu thì để chạy tiếp; quá 30 ngày thì INCONCLUSIVE"""
    today = today or db.now()[:10]; done = []
    for x in con.execute("SELECT * FROM experiments WHERE status='RUNNING'").fetchall():
        def at_age(item):
            rows = con.execute('SELECT day, views FROM metrics WHERE platform=? AND item=? AND views IS NOT NULL ORDER BY day', (x['platform'], item)).fetchall()
            if not rows: return None
            due = (dt.date.fromisoformat(rows[0]['day']) + dt.timedelta(days=x['age_days'])).isoformat()
            return next((r['views'] for r in rows if r['day'] >= due), None)
        arms = [group(con, json.loads(x[k]), x['platform']) for k in ('baseline', 'variant')]
        a, b = ([v for v in map(at_age, items) if v is not None] for items in arms)
        enough = len(a) >= x['min_sample'] and len(b) >= x['min_sample'] and statistics.median(a + b) >= MIN_VIEWS/2
        limit = 60 if x['variant'].startswith('{') else 30          # nhóm theo tập phải chờ tập mới lên sóng
        old = (dt.date.fromisoformat(today) - dt.date.fromisoformat(x['created_at'][:10])).days >= limit
        if not enough and not old: continue
        if not enough: decision = 'INCONCLUSIVE'
        else:
            ratio = statistics.median(b)/max(1, statistics.median(a))
            decision = 'ADOPT' if ratio >= LIFT else 'REJECT' if ratio <= 1/LIFT else 'ITERATE'
        kept = latest_detail(con, 'avg_view_percent'); watch = [[kept[i] for i in items if i in kept] for items in arms]
        guard = all(watch) and statistics.median(watch[1]) < .8*statistics.median(watch[0])          # thêm view mà người xem bỏ sớm hơn: chưa nhận
        if guard and decision == 'ADOPT': decision = 'ITERATE'
        first = lambda items: sorted(r[0] for i in items if (r := con.execute('SELECT min(day) FROM metrics WHERE platform=? AND item=?', (x['platform'], i)).fetchone()) and r[0])
        result = dict(nen=a, thu=b, do_tin_cay='thấp' if min(len(a), len(b)) < 10 else 'vừa', chi_so_chan='tỉ lệ xem giảm hơn 20%' if guard else None,
                      nhieu=['khác chủ đề tập', *(['khác thời điểm đăng'] if (early := first(arms[0])) and (late := first(arms[1])) and early[-1] < late[0] else [])])
        with db.tx(con):
            con.execute("UPDATE experiments SET status='CLOSED', decision=?, result=?, closed_at=? WHERE experiment_id=?", (decision, db.dumps(result), db.now(), x['experiment_id']))
            db.audit(con, 'ceo', 'experiment.close', x['experiment_id'], after={'decision': decision, **result})
        grp, says = VERDICTS[decision]                         # mọi kết luận vào bộ nhớ, biên kịch đọc lại
        memory.add(con, grp, 'observation', f"Thử nghiệm '{x['hypothesis'][:200]}': {says}.", f"experiment:{x['experiment_id']}", 'thấp', days=90)
        done.append((x['hypothesis'], decision))
    return done
