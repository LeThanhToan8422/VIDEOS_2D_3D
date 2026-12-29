"""python -m core.cli import [--checksum] | health | watchdog | status | backup <file>"""
import argparse, sys
from core import agents, db, health, importer, watchdog


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['import', 'health', 'watchdog', 'status', 'backup']); ap.add_argument('dest', nargs='?'); ap.add_argument('--checksum', action='store_true')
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
    elif a.cmd == 'backup':
        if not a.dest: ap.error('cần đường dẫn file sao lưu')
        print(db.backup(con, a.dest))
    else:
        for row in con.execute('SELECT series_id, status, count(*) n FROM episodes GROUP BY series_id, status'): print(row['series_id'], row['status'], row['n'])
        for row in con.execute('SELECT status, count(*) n FROM publish_jobs GROUP BY status'): print('bài', row['status'], row['n'])
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); sys.exit(main())
