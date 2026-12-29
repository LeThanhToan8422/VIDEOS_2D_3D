"""Việc định kỳ của công ty, chạy trong vòng `core.cli run`. Mỗi việc nhớ lần chạy cuối trong audit; việc này lỗi không chặn việc khác."""
import datetime as dt, pathlib
from core import analytics, backup, diagnose, budget, ceo, community, config, credentials, db, followup, heartbeat, importer, meetings, orchestrator, learning, outcomes, release, replies, repair, reviews, scorecard, strategy, study, watchdog
from core.publishing import verify


def work_dir(): return pathlib.Path(db.default_path()).parent


def last(con, name):
    r = con.execute("SELECT max(at) FROM audit_events WHERE action='routine' AND resource=?", (name,)).fetchone()[0]
    return r and dt.datetime.fromisoformat(r)


def jobs(con, root):
    """{tên: (số giờ giữa hai lần, hàm)}"""
    def check_posts():
        importer.fetch(root); importer.run(con, root); verify.run(con)
    return {
        'heartbeat': (6, lambda: heartbeat.beat(heartbeat.summary(con))),
        'canary': (1/6, lambda: release.canary(con, root)),
        'drill': (168, lambda: backup.drill(con, root) if config.get(con, 'backup.master_dir') else None),
        'review_week': (12, lambda: reviews.run(con, work_dir()/'meetings', 'week')),
        'scorecard': (12, lambda: scorecard.run(con, work_dir()/'meetings')),
        'learning': (12, lambda: learning.run(con)),
        'diagnose': (12, lambda: diagnose.run(con, work_dir()/'meetings', root, **(dict(ask=reviews.claude, search=reviews.claude_web) if config.get(con, 'ceo.use_claude') else {}))),
        'review_month': (12, lambda: reviews.run(con, work_dir()/'meetings', 'month')),
        **({'replies': (12, lambda: (replies.draft(con, reviews.claude) if not budget.over(con) else None, replies.send(con, replies.youtube_post)))} if config.get(con, 'ceo.use_claude') else {}),
        **({'study': (8, lambda: None if budget.over(con) else study.run(con, work_dir()/'nghien_cuu', root)),
            'discover': (72, lambda: None if budget.over(con) else study.discover(con, work_dir()/'nghien_cuu', root))} if config.get(con, 'ceo.use_claude') else {}),
        'watchdog': (1/6, lambda: (watchdog.once(con, root), budget.warn(con))),
        'verify': (config.get(con, 'publish.verify_every_hours'), check_posts),
        'credentials': (6, lambda: credentials.run(con)),
        'metrics': (6, lambda: (analytics.ingest(con, root), analytics.evaluate(con))),
        'views_hourly': (1, lambda: analytics.hourly(con, root)),
        'community': (12, lambda: community.ingest(con)),
        'backup': (24, lambda: (backup.database(con, work_dir()/'db_backup'), backup.masters(con, root))),
        'daily': (1/6, lambda: orchestrator.daily(con, root, dt.datetime.now(budget.VN))),
        'repair': (24, lambda: repair.auto(con, root)),
        **({'strategy': (168, lambda: strategy.run(con, work_dir()))} if config.get(con, 'ceo.use_claude') else {}),
        'meetings': (1/6, lambda: meetings.step(con, work_dir()/'meetings', root=root)),
        'outcomes': (24, lambda: outcomes.review(con)),
        'followup': (1, lambda: followup.step(con, root)),
        'ceo': (1/6, lambda: ceo.step(con, {'verify': check_posts})),
    }


# việc điều hành công ty, không dựng và không đăng gì: chạy được cả khi vòng đầy đủ chưa bật
COMPANY = ('diagnose', 'scorecard', 'learning', 'canary', 'drill', 'review_week', 'review_month', 'replies', 'heartbeat', 'watchdog', 'credentials', 'metrics', 'community', 'views_hourly', 'daily', 'meetings', 'outcomes', 'followup', 'repair', 'ceo', 'study', 'discover')


def run(con, root=importer.ROOT, now=None, table=None):
    now = now or dt.datetime.now(dt.timezone.utc); table = table if table is not None else jobs(con, root); ran = []
    for name, (hours, fn) in table.items():
        before = last(con, name)
        if before and (now - before).total_seconds() < hours*3600: continue
        try: fn(); db.resolve_incident(con, 'routine', name, 'chạy được')
        except (Exception, SystemExit) as e: db.open_incident(con, 3, 'routine', name, f'{type(e).__name__}: {e}'[:300])
        with db.tx(con): con.execute("INSERT INTO audit_events(actor, action, resource, at) VALUES('routines','routine',?,?)", (name, now.isoformat(timespec='seconds')))
        ran.append(name)
    local = now.astimezone(budget.VN)
    if local.strftime('%H:%M') >= config.get(con, 'meeting.time') and not (work_dir()/'meetings'/f'{local.date()}.md').exists():
        ceo.meeting(con, work_dir()/'meetings', local); ran.append('meeting')
    return ran
