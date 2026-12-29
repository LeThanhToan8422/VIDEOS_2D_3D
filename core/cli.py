"""python -m core.cli import [--checksum] | health | watchdog | status | backup <file> | qa [episode_id] | verify-assets | verify-posts | routines | ceo | meeting | weekly | cost | credentials | repair <mã> --note "mô tả lỗi" | comments | optimize | strategy | autostart on|off | plan | run | lessons | lesson-fixed <series:nhóm> --note ..."""
import argparse, json, os, subprocess, sys, time
from core import agent_bench, policy, actions, memory, release, agents, analytics, assets, autostart, ceo, community, config, credentials, db, optimize, repair, routines, health, importer, knowledge, orchestrator, qa, strategy, watchdog, worker
from core.publishing import verify


def verify_posts(con):
    subprocess.run(['git', '-C', str(importer.ROOT), 'fetch', '-q'], capture_output=True, timeout=120)     # sổ mới nhất do GitHub ghi
    importer.run(con)
    return verify.run(con)


def lock_run():
    """Khoá một bản `run` cho mỗi database. Hệ điều hành tự nhả khi tiến trình chết; file .run.lock cứ để nguyên. Trả None nếu đã có bản khác giữ."""
    path = db.default_path().resolve(); path.parent.mkdir(parents=True, exist_ok=True)
    f = open(f'{path}.run.lock', 'a')
    try:
        if os.name == 'nt':
            import msvcrt; msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl; fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close(); return None
    return f


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['import', 'health', 'watchdog', 'status', 'backup', 'qa', 'verify-assets', 'verify-posts', 'routines', 'ceo', 'meeting', 'weekly', 'cost', 'credentials', 'repair', 'comments', 'optimize', 'strategy', 'autostart', 'plan', 'run', 'lessons', 'lesson-fixed', 'actions', 'action-done', 'note', 'notes', 'release', 'rollback', 'bench', 'licenses', 'followup', 'dead', 'retry-dead', 'golive', 'restore-drill', 'review-week', 'review-month', 'manifest', 'scorecard', 'diagnose', 'study', 'discover']); ap.add_argument('dest', nargs='?'); ap.add_argument('--note', default=''); ap.add_argument('--only', help='run: chỉ lo một tập, vd ten_series:ep01; xong việc thì thoát'); ap.add_argument('--checksum', action='store_true'); ap.add_argument('--company', action='store_true', help='run: chỉ họp, thi hành, đo; không dựng không đăng')
    a = ap.parse_args(argv)
    if a.cmd == 'run' and not a.only:
        lock = lock_run()                     # giữ biến này tới khi main() thoát
        if not lock: print('đã có một bản `run` khác đang chạy trên database này; thoát'); return 0
    con = db.connect(); agents.seed(con)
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
    elif a.cmd == 'routines': print(routines.run(con))
    elif a.cmd == 'ceo':
        for key, d in ceo.step(con, {'verify': lambda: verify_posts(con)}): print(key, '->', d)
    elif a.cmd == 'meeting': print(ceo.meeting(con, routines.work_dir()/'meetings').read_text('utf-8'))
    elif a.cmd == 'weekly':
        analytics.ingest(con); analytics.evaluate(con); print('\n'.join(analytics.weekly(con)['lines']))
    elif a.cmd == 'diagnose':                     # chỉ xem số, không mở việc
        from core import diagnose
        since = (diagnose.today() - __import__('datetime').timedelta(days=diagnose.WINDOW)).isoformat()
        for r in diagnose.measure(con, importer.ROOT, routines.work_dir(), since): print(f"{r['ten']}: {r['gia_tri']} / cần {r['muc']} (n={r['n']}) điểm nghẽn {r['diem'] if r['du'] else 'chưa đủ số'}")
        print('đang đầu tư:', diagnose.opened(con))
    elif a.cmd == 'cost':
        from core import costs
        print('trần ngày:', config.get(con, 'budget.daily_calls'))
        for k, v in costs.report(con, routines.work_dir()).items(): print(f'{k}: {v}')
    elif a.cmd == 'golive':                   # điều kiện bật toàn bộ dây chuyền, theo bằng chứng
        from core import golive
        rows = golive.check(con)
        for name, ok, why in rows: print('OK ' if ok else '!! ', name, '–', why)
        return 0 if all(ok for _, ok, _ in rows) else 1
    elif a.cmd == 'restore-drill':
        from core import backup
        backup.database(con, routines.work_dir()/'db_backup'); backup.masters(con, importer.ROOT)
        ok, bad, summary = backup.drill(con, importer.ROOT); print('ĐẠT' if ok else 'KHÔNG ĐẠT', summary, *bad, sep='\n'); return 0 if ok else 1
    elif a.cmd in ('review-week', 'review-month'):
        from core import reviews
        print(reviews.run(con, routines.work_dir()/'meetings', a.cmd.split('-')[1]) or 'kỳ này đã đánh giá rồi')
    elif a.cmd == 'scorecard':                # dest = YYYY-MM, bỏ trống = tháng này tới hôm nay
        from core import budget, scorecard
        print('\n'.join(scorecard.report(con, a.dest or budget.today()[:7])[0]))
    elif a.cmd == 'study':
        from core import study
        r = study.run(con, routines.work_dir()/'nghien_cuu'); print(json.dumps(r, ensure_ascii=False, indent=1) if r else 'không có video mới đạt mức học')
    elif a.cmd == 'discover':
        from core import study
        print(study.discover(con, routines.work_dir()/'nghien_cuu'), 'kênh mới')
    elif a.cmd == 'manifest':                 # dest = series:epNN
        from core import epmanifest
        if not a.dest or ':' not in a.dest: ap.error('cần series:epNN')
        print(epmanifest.build(con, routines.work_dir()/'manifests', *a.dest.split(':', 1)))
    elif a.cmd == 'credentials':
        for k, (ok, msg) in credentials.run(con).items(): print('OK ' if ok else '!! ', k, msg)
    elif a.cmd == 'repair':
        if not a.dest or not a.note: ap.error('cần mã lỗi và --note mô tả')
        print(repair.fix(con, a.dest, a.note, importer.ROOT))
    elif a.cmd == 'comments':
        n = community.ingest(con); print('chưa có quyền đọc bình luận: chạy publish.py auth' if n is None else f'{n} bình luận mới'); print('\n'.join(community.lines(con)))
        for r in con.execute('SELECT status, reason, text FROM comment_replies ORDER BY created_at DESC LIMIT 10'): print(f"  {r['status']:6} [{r['reason']}] {r['text'] or ''}")
    elif a.cmd == 'optimize':
        analytics.ingest(con); r = optimize.report(con, routines.work_dir())
        for k, v in r.items(): print(f'{k}: {v}')
    elif a.cmd == 'strategy':
        analytics.ingest(con); r = strategy.run(con, routines.work_dir())
        print('tuần này đã làm' if r is None else r['summary'] + '\n- ' + '\n- '.join(r['recommendations']))
    elif a.cmd == 'autostart':
        if a.dest == 'on': print('đã tạo', autostart.on())
        elif a.dest == 'off': print('đã gỡ' if autostart.off() else 'không có gì để gỡ')
        else: print('đang BẬT' if autostart.status() else 'đang TẮT')
    elif a.cmd == 'plan':                     # xem điều phối sẽ làm gì, không xếp việc nào
        importer.run(con)
        for se, _, row, step, note, _t in orchestrator.plan(con): print(f"{row['episode_id']:18} {step or '-':8} {note}")
    elif a.cmd == 'run':                      # vòng điều phối (render do render_queue.py chạy riêng)
        hs = orchestrator.handlers(db.default_path()); me = f'orchestrator:{os.getpid()}'
        if a.company:
            try:
                import psutil                  # nhường máy cho render: 1 nhân, ưu tiên thấp, tiến trình con theo luôn
                me_ = psutil.Process(); me_.cpu_affinity([0]); me_.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS if os.name == 'nt' else 10)
            except Exception as err: print('không hạ được ưu tiên:', err)
        while a.company:
            table = {k: v for k, v in routines.jobs(con, importer.ROOT).items() if k in routines.COMPANY}
            for name in routines.run(con, table=table): print(time.strftime('%H:%M:%S'), 'đã làm', name, flush=True)
            while worker.run_one(db.default_path(), me, ['ai'], hs): pass
            time.sleep(60)
        while True:
            if not a.only: routines.run(con)                 # chế độ một tập chỉ lo đúng tập đó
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
    elif a.cmd == 'actions':
        for x in actions.open_list(con): print(f"{x['due']}{' QUÁ HẠN' if x['late'] else ''}  {x['owner']:9} {x['key']}  {x['title']}")
    elif a.cmd == 'action-done':
        if not a.dest or not a.note: ap.error('cần mã việc và --note')
        print('đã đóng' if actions.close(con, a.dest, a.note) else 'không có việc đang mở với mã này')
    elif a.cmd == 'note':                     # dest = nhóm:loại:độ tin cậy:nguồn, --note nội dung
        parts = (a.dest or '').split(':', 3)
        if len(parts) != 4 or not a.note: ap.error('cần nhóm:loại:tin_cậy:nguồn và --note')
        print(memory.add(con, parts[0], parts[1], a.note, parts[3], parts[2]))
    elif a.cmd == 'notes':
        for n in memory.current(con, a.dest): print(f"{n['grp']:10} {n['kind']:14} {n['confidence']:4} v{n['version']}  {n['content']}  [{n['source']}]")
    elif a.cmd == 'release':                  # dest = nhánh STAGED
        if not a.dest: ap.error('cần tên nhánh')
        result, why, base = release.apply(con, a.dest, importer.ROOT); print(result, why, '| mốc quay lui:', base); return 0 if result == 'APPLIED' else 1
    elif a.cmd == 'rollback':
        if not a.dest: ap.error('cần mốc commit')
        print(release.rollback(con, a.dest, importer.ROOT))
    elif a.cmd == 'followup':                 # làm một việc các cuộc họp đã giao
        from core import followup
        print(followup.step(con, importer.ROOT) or 'không có việc nào làm được lúc này'); print('\n'.join(followup.report(con)))
    elif a.cmd == 'dead':                     # việc hỏng hẳn: nguyên nhân, số lần thử, bước kế tiếp
        from core import failures
        for r in con.execute("SELECT * FROM tasks WHERE status='DEAD_LETTER' ORDER BY updated_at"):
            print(f"{r['task_id'][:12]} {r['type']:8} thử {r['attempts']}/{r['max_attempts']}  {(r['error'] or '')[:160]}\n     -> {failures.NEXT[failures.classify(r['error'])]}")
    elif a.cmd == 'retry-dead':               # dest = mã việc (đủ hoặc 12 ký tự đầu), --note vì sao chạy lại được
        from core import queue
        ids = [r[0] for r in con.execute("SELECT task_id FROM tasks WHERE status='DEAD_LETTER' AND task_id LIKE ?", ((a.dest or '?') + '%',))]
        if len(ids) != 1 or not a.note: ap.error('cần đúng một mã việc đang dead-letter và --note')
        queue.retry_dead(con, ids[0], 'ceo', a.note); print('đã xếp chạy lại')
    elif a.cmd == 'licenses':
        bad = policy.unlicensed(importer.ROOT); print('\n'.join(bad) or 'mọi file media đều có nguồn'); return 1 if bad else 0
    elif a.cmd == 'bench' and a.dest == 'media':   # mẫu video lỗi cố định cho cửa chặn kỹ thuật (không tốn lượt)
        from core import media_bench
        ok, out = media_bench.run(con); print('ĐẠT' if ok else 'KHÔNG ĐẠT')
        for k, v in out.items(): print(f'  {k:10} {v or "qua"}')
        return 0 if ok else 1
    elif a.cmd == 'bench':                    # dest = engineer | script | research; tốn lượt Claude
        if a.dest not in agent_bench.SETS: ap.error('cần một trong: ' + ', '.join(agent_bench.SETS))
        r = agent_bench.run(con, a.dest); print(f"đúng {r['score']*100:.0f}% | lỗi {r['errors']} | {r['verdict']}"); [print(' ', d) for d in r['detail']]
    elif a.cmd == 'backup':
        if not a.dest: ap.error('cần đường dẫn file sao lưu')
        print(db.backup(con, a.dest))
    else:
        for row in con.execute('SELECT series_id, status, count(*) n FROM episodes GROUP BY series_id, status'): print(row['series_id'], row['status'], row['n'])
        for row in con.execute('SELECT status, count(*) n FROM publish_jobs GROUP BY status'): print('bài', row['status'], row['n'])
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); sys.exit(main())  # type: ignore[union-attr]
