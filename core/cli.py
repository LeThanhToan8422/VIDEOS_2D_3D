"""python -m core.cli import [--checksum] | health | watchdog | status | backup <file> | qa [episode_id] | verify-assets | verify-posts | plan | run | lessons | lesson-fixed <series:nhóm> --note ..."""
import argparse, os, subprocess, sys, time
from core import agents, assets, config, db, health, importer, knowledge, orchestrator, qa, watchdog, worker
from core.publishing import verify


def verify_posts(con):
    subprocess.run(['git', '-C', str(importer.ROOT), 'fetch', '-q'], capture_output=True, timeout=120)     # sổ mới nhất do GitHub ghi
    importer.run(con)
    return verify.run(con)


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['import', 'health', 'watchdog', 'status', 'backup', 'qa', 'verify-assets', 'verify-posts', 'plan', 'run', 'lessons', 'lesson-fixed']); ap.add_argument('dest', nargs='?'); ap.add_argument('--note', default=''); ap.add_argument('--only', help='run: chỉ lo một tập, vd tay_du_ky:ep10; xong việc thì thoát'); ap.add_argument('--checksum', action='store_true')
    a = ap.parse_args(argv); con = db.connect(); agents.seed(con)
    if a.cmd == 'import':
        r = importer.run(con, checksum=a.checksum)
        print({k: v for k, v in r.items() if k != 'warnings'}); print('\n'.join(r['warnings']))
    elif a.cmd == 'health':
        res = health.check(con, importer.ROOT)
        for c in res: print(('OK ' if c['ok'] else '!! ') + f"{c['name']}: {c['detail']}")
        return 0 if all(c['ok'] for c in res) else 1
    elif a.cmd == 'watchdog':
        n, res = watchdog.once(con, importer.ROOT); print(f'thu hồi {n} việc;', sum(not c['ok'] for c in res), 'mục chưa đạt')
    elif a.cmd == 'qa':                       # dest = một episode_id; bỏ trống = mọi tập còn file
        ids = [a.dest] if a.dest else [r[0] for r in con.execute('SELECT DISTINCT episode_id FROM assets WHERE local=1 ORDER BY 1')]
        res = {e: qa.episode(con, e) for e in ids}
        print('Đạt:', sum(bool(r and r[0]) for r in res.values()), '/', len(ids), '| Không đạt:', [e for e, r in res.items() if r and not r[0]])
    elif a.cmd == 'verify-assets':
        for k, v in assets.verify(con, assets.remote_assets()).items(): print(k, len(v), '' if k in ('khop', 'chi_tren_release') else v)
    elif a.cmd == 'verify-posts':
        r = verify_posts(con)
        print({k: v for k, v in r.items() if k not in ('problems', 'unreachable')})
        for line in r['unreachable'] + r['problems']: print('!!', line)
        return 1 if r['unreachable'] or r['problems'] else 0
    elif a.cmd == 'plan':                     # xem điều phối sẽ làm gì, không xếp việc nào
        importer.run(con)
        for se, _, row, step, note, _t in orchestrator.plan(con): print(f"{row['episode_id']:18} {step or '-':8} {note}")
    elif a.cmd == 'run':                      # vòng điều phối (render do render_queue.py chạy riêng)
        hs = orchestrator.handlers(db.default_path()); me = f'orchestrator:{os.getpid()}'
        checked = 0
        while True:
            if time.time() - checked >= config.get(con, 'publish.verify_every_hours')*3600:
                checked = time.time()
                try: print(time.strftime('%H:%M:%S'), 'kiểm tra sau đăng:', len(verify_posts(con)['problems']), 'bài có vấn đề', flush=True)
                except Exception as e: print('kiểm tra sau đăng lỗi:', type(e).__name__, e, flush=True)
            new = orchestrator.tick(con, only=a.only)
            for eid, step in new: print(time.strftime('%H:%M:%S'), 'xếp', step, eid, flush=True)
            while worker.run_one(db.default_path(), me, ['ai', 'publish', 'cpu'], hs): pass
            if a.only and not new and not orchestrator.live(con, a.only):
                note = next((n for _, _, row, _, n, _ in orchestrator.plan(con) if row['episode_id'] == a.only), 'không có tập này')
                print(time.strftime('%H:%M:%S'), 'dừng:', a.only, '–', note, flush=True); return 0
            time.sleep(60)
    elif a.cmd == 'lessons':
        knowledge.ingest(con)
        for x in knowledge.lessons(con):
            print(f"{x['series_id']}:{x['category']:11} sửa ở {x['owner']:6} {x['times']:3} lần, {x['episodes']} tập ({x['confidence']}) – {x['advice']}")
            for e in x['examples']: print('      ', e[:160])
    elif a.cmd == 'lesson-fixed':             # dest = series:nhóm, --note "đã sửa gì"
        if not a.dest or ':' not in a.dest: ap.error('cần series:nhóm')
        knowledge.resolve(con, *a.dest.split(':', 1), 'ceo', a.note); print('đã đánh dấu')
    elif a.cmd == 'backup':
        if not a.dest: ap.error('cần đường dẫn file sao lưu')
        print(db.backup(con, a.dest))
    else:
        for row in con.execute('SELECT series_id, status, count(*) n FROM episodes GROUP BY series_id, status'): print(row['series_id'], row['status'], row['n'])
        for row in con.execute('SELECT status, count(*) n FROM publish_jobs GROUP BY status'): print('bài', row['status'], row['n'])
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); sys.exit(main())
