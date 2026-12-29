import json, os, pathlib, sqlite3, subprocess, sys, tempfile, textwrap, time, unittest
from core import agents, config, db, importer, queue, state, watchdog, worker

ROOT = pathlib.Path(__file__).resolve().parents[1]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.path = pathlib.Path(self.tmp.name)/'t.db'
        self.con = db.connect(self.path)

    def tearDown(self): self.con.close(); self.tmp.cleanup()

    def status(self, tid): return queue.get(self.con, tid)['status']

    def spawn(self, code):
        head = f'import sys; sys.path.insert(0, {str(ROOT)!r})\nfrom core import db, queue, worker\nP = {str(self.path)!r}\n'
        return subprocess.Popen([sys.executable, '-c', head + textwrap.dedent(code)], stdout=subprocess.PIPE, text=True)

    def episode(self, status='QUALITY_REVIEW'):
        self.con.execute("INSERT INTO series VALUES('s','S','ACTIVE','t','t')")
        self.con.execute("INSERT INTO episodes(episode_id, series_id, number, status, created_at, updated_at) VALUES('s:ep01','s',1,?,'t','t')", (status,))
        return 's:ep01'


class Queue(Base):
    def test_idempotency(self):
        a = queue.enqueue(self.con, 'x', {}, 'k'); b = queue.enqueue(self.con, 'x', {}, 'k')
        self.assertEqual((a[0], True, False), (b[0], a[1], b[1]))

    def test_one_owner_and_stale_worker_rejected(self):
        tid, _ = queue.enqueue(self.con, 'x', {}, 'k')
        self.assertEqual(queue.claim(self.con, 'a', ['cpu'])['task_id'], tid)
        self.assertIsNone(queue.claim(self.con, 'b', ['cpu']))
        later = time.time() + 10000
        self.assertIsNone(queue.claim(self.con, 'b', ['cpu'], at=later))        # thu hồi, còn chờ lùi dần
        self.assertEqual(queue.claim(self.con, 'b', ['cpu'], at=later + 100)['task_id'], tid)
        with self.assertRaises(queue.Lost): queue.complete(self.con, tid, 'a')
        queue.complete(self.con, tid, 'b'); self.assertEqual(self.status(tid), 'SUCCEEDED')

    def test_retry_then_dead_letter_and_manual_retry(self):
        tid, _ = queue.enqueue(self.con, 'x', {}, 'k', max_attempts=2)
        queue.claim(self.con, 'a', ['cpu']); queue.fail(self.con, tid, 'a', 'lỗi')
        self.assertEqual(self.status(tid), 'RETRY_WAIT'); self.assertIsNone(queue.claim(self.con, 'a', ['cpu']))
        queue.claim(self.con, 'a', ['cpu'], at=time.time() + 100); queue.fail(self.con, tid, 'a', 'lỗi')
        self.assertEqual(self.status(tid), 'DEAD_LETTER')
        self.assertEqual(self.con.execute('SELECT count(*) FROM incidents WHERE resolved_at IS NULL').fetchone()[0], 1)
        queue.retry_dead(self.con, tid, 'ceo', 'đã sửa')
        self.assertEqual(self.status(tid), 'QUEUED')
        self.assertEqual(self.con.execute('SELECT count(*) FROM incidents WHERE resolved_at IS NULL').fetchone()[0], 0)

    def test_side_effect_is_never_blindly_rerun(self):
        a, _ = queue.enqueue(self.con, 'publish', {}, 'died', lane='publish', side_effect=True)
        queue.claim(self.con, 'a', ['publish']); queue.reclaim(self.con, time.time() + 10000)
        self.assertEqual(self.status(a), 'DEAD_LETTER')
        b, _ = queue.enqueue(self.con, 'publish', {}, 'timeout', lane='publish', side_effect=True)
        def timeout(payload, task): raise TimeoutError('mất mạng')
        worker.run_one(self.path, 'w', ['publish'], {'publish': timeout})
        self.assertEqual(self.status(b), 'DEAD_LETTER')

    def test_lane_limit_priority_pause(self):
        low, _ = queue.enqueue(self.con, 'r', {}, '1', lane='render')
        high, _ = queue.enqueue(self.con, 'r', {}, '2', lane='render', priority=5)
        config.set(self.con, 'queue.mode', 'PAUSE', 'ceo', 'thử')
        self.assertIsNone(queue.claim(self.con, 'a', ['render']))
        config.set(self.con, 'queue.mode', 'RUN', 'ceo', 'thử')
        self.assertEqual(queue.claim(self.con, 'a', ['render'])['task_id'], high)
        self.assertIsNone(queue.claim(self.con, 'b', ['render']))               # render chỉ 1

    def test_processes_never_share_a_job(self):
        config.set(self.con, 'queue.lane_limits', {'cpu': 8}, 'ceo', 'thử')
        for i in range(60): queue.enqueue(self.con, 'x', {}, str(i))
        code = '''
            con = db.connect(P); name = 'w%d'
            while (t := queue.claim(con, name, ['cpu'])):
                print(t['task_id'], flush=True); queue.complete(con, t['task_id'], name)
        '''
        procs = [self.spawn(textwrap.dedent(code) % i) for i in range(4)]
        got = [line for p in procs for line in p.communicate(timeout=120)[0].split()]
        self.assertEqual([p.returncode for p in procs], [0] * 4)
        self.assertEqual((len(got), len(set(got))), (60, 60))

    def test_killed_worker_job_survives_and_resumes(self):
        tid, _ = queue.enqueue(self.con, 'slow', {'n': 1}, 'k')
        p = self.spawn('''
            import time
            def slow(payload, task): print('running', flush=True); time.sleep(60)
            worker.run_one(P, 'doomed', ['cpu'], {'slow': slow})
        ''')
        self.assertEqual(p.stdout.readline().strip(), 'running')
        p.kill(); p.wait(); p.stdout.close()
        self.assertEqual(self.status(tid), 'RUNNING')                            # việc không mất
        self.con.close(); self.con = db.connect(self.path)                       # "khởi động lại"
        queue.reclaim(self.con, time.time() + 10000)
        self.assertEqual(self.status(tid), 'RETRY_WAIT')
        task = queue.claim(self.con, 'new', ['cpu'], at=time.time() + 20000)
        self.assertEqual((task['task_id'], task['attempts'], task['payload']), (tid, 2, {'n': 1}))


class States(Base):
    def test_approval_needs_passing_qa(self):
        e = self.episode()
        with self.assertRaises(state.Rejected): state.episode(self.con, e, 'APPROVED', 'ceo', 'ok')
        qa = 'INSERT INTO qa_reports VALUES(?,?,?,?,?,?,?,?)'
        self.con.execute(qa, ('0', e, 1, 6.9, '[]', 'qa', None, '2025-12-31'))
        with self.assertRaises(state.Rejected): state.episode(self.con, e, 'APPROVED', 'ceo', 'ok')     # dưới sàn: không ai duyệt
        self.con.execute(qa, ('1', e, 1, 7.5, '[]', 'qa', None, '2026-01-01'))
        with self.assertRaises(state.Rejected): state.episode(self.con, e, 'APPROVED', 'orchestrator', 'ok')     # 7.x chỉ Sếp
        self.con.execute(qa, ('2', e, 0, 9.5, '[]', 'qa', None, '2026-01-02'))
        with self.assertRaises(state.Rejected): state.episode(self.con, e, 'APPROVED', 'ceo', 'ok')
        self.con.execute(qa, ('3', e, 1, 8.0, '[]', 'qa', None, '2026-01-03'))
        state.episode(self.con, e, 'APPROVED', 'ceo', 'đạt', 'c1')
        row = self.con.execute("SELECT * FROM audit_events WHERE action='episodes.status'").fetchone()
        self.assertEqual((json.loads(row['before']), json.loads(row['after']), row['correlation_id']), ('QUALITY_REVIEW', 'APPROVED', 'c1'))

    def test_illegal_jump_and_published_needs_platform_id(self):
        e = self.episode('IDEA')
        with self.assertRaises(state.Rejected): state.episode(self.con, e, 'PUBLISHED', 'ceo', 'x')
        self.con.execute("INSERT INTO publish_jobs(publish_job_id, episode_id, part, platform, status, idempotency_key, created_at, updated_at) VALUES('p',?,0,'youtube','SUBMITTING','k','t','t')", (e,))
        with self.assertRaises(state.Rejected): state.publish(self.con, 'p', 'PUBLISHED', 'long', 'x')
        state.publish(self.con, 'p', 'UNKNOWN', 'long', 'timeout')
        with self.assertRaises(state.Rejected): state.publish(self.con, 'p', 'SUBMITTING', 'long', 'thử lại')
        state.publish(self.con, 'p', 'PUBLISHED', 'long', 'đối chiếu thấy bài', platform_post_id='yt123')

    def test_audit_is_append_only(self):
        db.audit(self.con, 'a', 'b', 'c')
        for sql in ('DELETE FROM audit_events', "UPDATE audit_events SET actor='x'"):
            with self.assertRaises(sqlite3.DatabaseError): self.con.execute(sql)


class Config(Base):
    def test_policy(self):
        with self.assertRaises(PermissionError): config.set(self.con, 'quality.pass', 9.0, 'ceo', 'x')
        with self.assertRaises(ValueError): config.set(self.con, 'quality.pass', 5.0, 'owner', 'x')
        with self.assertRaises(ValueError): config.set(self.con, 'backlog.target', 999, 'ceo', 'x')
        config.set(self.con, 'backlog.target', 10, 'ceo', 'x'); config.set(self.con, 'backlog.target', 12, 'ceo', 'y')
        config.rollback(self.con, 'backlog.target', 'ceo', 'z'); self.assertEqual(config.get(self.con, 'backlog.target'), 10)

    def test_agents_permissions(self):
        agents.seed(self.con); agents.seed(self.con)
        self.assertTrue(agents.allowed(self.con, 'publisher', 'publish'))
        self.assertFalse(agents.allowed(self.con, 'writer', 'publish'))


class Migration(Base):
    def test_reopen_keeps_data_and_watchdog_runs(self):
        queue.enqueue(self.con, 'x', {}, 'k'); self.con.close(); self.con = db.connect(self.path)
        self.assertEqual(self.con.execute('SELECT count(*) FROM tasks').fetchone()[0], 1)
        out = db.backup(self.con, self.path.with_name('b.db'))
        c = sqlite3.connect(out); self.assertEqual(c.execute('SELECT count(*) FROM tasks').fetchone()[0], 1); c.close()
        watchdog.once(self.con, ROOT)


class Import(Base):
    def test_legacy_import_is_idempotent_and_read_only(self):
        root = pathlib.Path(self.tmp.name)/'repo'; s = root/'series'/'demo'
        for d in ('publish', 'output', 'S_MUA_1'): (s/d).mkdir(parents=True)
        (s/'series.json').write_text('{"name": "Demo"}', 'utf-8'); (s/'S_MUA_1'/'TAP_03_x.md').write_text('x', 'utf-8')
        (s/'output'/'ep01_FULL.mp4').write_bytes(b'abc')
        (s/'publish'/'state.json').write_text(json.dumps({'days': {'ep01': '2026-01-01'}, 'ep01-full': {'day': '2026-01-01', 'youtube': {'state': 'uploaded', 'id': 'Y1'}, 'tiktok': {'state': 'error'}}}), 'utf-8')
        before = {p: p.read_bytes() for p in s.rglob('*') if p.is_file()}
        for _ in range(2): r = importer.run(self.con, root, checksum=True, today='2026-02-01')
        count = lambda t: self.con.execute(f'SELECT count(*) FROM {t}').fetchone()[0]
        self.assertEqual((count('series'), count('episodes'), count('assets'), count('publish_jobs')), (1, 2, 1, 2))
        self.assertEqual(dict(self.con.execute('SELECT platform, status FROM publish_jobs').fetchall()), {'youtube': 'SCHEDULED', 'tiktok': 'UNKNOWN'})
        self.assertEqual(len(self.con.execute('SELECT checksum FROM assets').fetchone()[0]), 64)
        self.assertEqual(before, {p: p.read_bytes() for p in s.rglob('*') if p.is_file()})


if __name__ == '__main__': unittest.main()
