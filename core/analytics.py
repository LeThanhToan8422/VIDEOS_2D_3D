"""Số liệu theo thời điểm và nguồn (metric không có thì NULL, không ghi 0), xem lại tuần, và thí nghiệm tăng trưởng (đặc tả §18, §21, §22.2).
Đọc các file GitHub Actions đã thu: stats.json (YouTube), social.json (Facebook/TikTok)."""
import datetime as dt, json, statistics
from core import db, importer

MIN_VIEWS = 100          # dưới mức này không kết luận
LIFT = 1.2               # biến thể hơn/kém nền 20% mới coi là khác


def put(con, platform, item, day, source, views=None, likes=None, comments=None, reach=None):
    con.execute('INSERT INTO metrics VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(platform, item, day) DO UPDATE SET views=excluded.views, likes=excluded.likes, comments=excluded.comments, reach=excluded.reach',
                (platform, item, day, views, likes, comments, reach, source))


def read(root, rel):
    try: local = json.loads((root/rel).read_text('utf-8'))
    except (OSError, ValueError): local = {}
    return importer.origin(root, rel, local)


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
            for k, v in social.items():
                for platform, m in v.items():
                    if not isinstance(m, dict) or m.get('status') != 'sent': continue
                    put(con, platform, f'{sid}:{k}', today, 'social.json', m.get('views'), m.get('reactions'), None, m.get('reach')); n += 1
    return n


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
    lines += retention(con)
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
    if not hypothesis.strip() or not baseline or not variant or set(baseline) & set(variant): raise ValueError('cần giả thuyết, nhóm nền và nhóm thử không trùng nhau')
    eid = db.new_id()
    with db.tx(con):
        con.execute('INSERT INTO experiments VALUES(?,?,?,?,?,?,?,?,?,?,?,?)', (eid, hypothesis, platform, db.dumps(baseline), db.dumps(variant), min_sample, age_days, 'RUNNING', None, None, db.now(), None))
        db.audit(con, 'ceo', 'experiment.new', eid, reason=hypothesis)
    return eid


def evaluate(con, today=None):
    """so view ở CÙNG tuổi bài (age_days sau lần đầu thấy). Thiếu mẫu thì để chạy tiếp; quá 30 ngày thì INCONCLUSIVE"""
    today = today or db.now()[:10]; done = []
    for x in con.execute("SELECT * FROM experiments WHERE status='RUNNING'").fetchall():
        def at_age(item):
            rows = con.execute('SELECT day, views FROM metrics WHERE platform=? AND item=? AND views IS NOT NULL ORDER BY day', (x['platform'], item)).fetchall()
            if not rows: return None
            due = (dt.date.fromisoformat(rows[0]['day']) + dt.timedelta(days=x['age_days'])).isoformat()
            return next((r['views'] for r in rows if r['day'] >= due), None)
        a, b = ([v for v in map(at_age, json.loads(x[k])) if v is not None] for k in ('baseline', 'variant'))
        enough = len(a) >= x['min_sample'] and len(b) >= x['min_sample'] and statistics.median(a + b) >= MIN_VIEWS/2
        old = (dt.date.fromisoformat(today) - dt.date.fromisoformat(x['created_at'][:10])).days >= 30
        if not enough and not old: continue
        if not enough: decision = 'INCONCLUSIVE'
        else:
            ratio = statistics.median(b)/max(1, statistics.median(a))
            decision = 'ADOPT' if ratio >= LIFT else 'REJECT' if ratio <= 1/LIFT else 'ITERATE'
        result = dict(nen=a, thu=b)
        with db.tx(con):
            con.execute("UPDATE experiments SET status='CLOSED', decision=?, result=?, closed_at=? WHERE experiment_id=?", (decision, db.dumps(result), db.now(), x['experiment_id']))
            db.audit(con, 'ceo', 'experiment.close', x['experiment_id'], after={'decision': decision, **result})
        done.append((x['hypothesis'], decision))
    return done
