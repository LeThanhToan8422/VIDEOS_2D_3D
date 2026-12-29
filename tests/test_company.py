import datetime as dt, json, pathlib, subprocess, sys, tempfile, unittest
from core import analytics, backup, budget, ceo, config, contract, credentials, db, decisions, queue, repair, routines


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.root = pathlib.Path(self.tmp.name); self.con = db.connect(self.root/'c.db')

    def tearDown(self): self.con.close(); self.tmp.cleanup()

    def incidents(self): return [r[0] for r in self.con.execute('SELECT resource FROM incidents WHERE resolved_at IS NULL')]


class Money(Base):
    def test_cap_is_owner_only_and_blocks(self):
        self.assertIsNone(budget.over(self.con))
        with self.assertRaises(PermissionError): config.set(self.con, 'budget.daily_calls', 100, 'ceo', 'nới')
        config.set(self.con, 'budget.daily_calls', 2, 'owner', 'thử'); budget.record(self.con, 'qa'); self.assertIsNone(budget.over(self.con))
        budget.record(self.con, 'qa'); self.assertIn('2/2', budget.over(self.con)); self.assertEqual(budget.by_role(self.con), {'qa': 2})

    def test_contract(self):
        good = {k: t() for k, t in contract.FIELDS.items()}; good['status'] = 'COMPLETED'; contract.validate(good)
        for bad in ({**good, 'status': 'OK'}, {**good, 'extra': 1}, {k: v for k, v in good.items() if k != 'errors'}):
            with self.assertRaises(contract.Invalid): contract.validate(bad)


class Boss(Base):
    def dead(self, type='qa', side=False):
        tid, _ = queue.enqueue(self.con, type, {}, db.new_id(), side_effect=side, max_attempts=1)
        task = queue.claim(self.con, 'w', ['cpu']); queue.fail(self.con, task['task_id'], 'w', 'hỏng'); return tid

    def status(self, tid): return queue.get(self.con, tid)['status']

    def test_retries_once_then_escalates(self):
        tid = self.dead()
        self.assertIn((f'dead:{tid}', 'chạy lại một lần'), ceo.step(self.con)); self.assertEqual(self.status(tid), 'QUEUED')
        task = queue.claim(self.con, 'w', ['cpu']); queue.fail(self.con, task['task_id'], 'w', 'vẫn hỏng', permanent=True)
        decisions.review(self.con, set())
        self.assertIn((f'dead:{tid}', 'để người sửa mã xem'), ceo.step(self.con)); self.assertEqual(self.status(tid), 'DEAD_LETTER')

    def test_side_effect_never_retried(self):
        tid = self.dead('package', side=True); ceo.step(self.con); self.assertEqual(self.status(tid), 'DEAD_LETTER')

    def test_one_open_decision_and_outcome(self):
        self.assertTrue(ceo.step(self.con)); self.assertEqual(ceo.step(self.con), [])       # kho thiếu: chỉ quyết một lần
        self.assertEqual(decisions.review(self.con, set()), [('backlog', 'đã hết vấn đề')])

    def test_meeting_once_a_day(self):
        now = dt.datetime(2026, 12, 28, 10, 0, tzinfo=budget.VN)
        f = ceo.meeting(self.con, self.root/'m', now); self.assertIn('Xem lại tuần', f.read_text('utf-8'))
        f.write_text('cũ', 'utf-8'); self.assertEqual(ceo.meeting(self.con, self.root/'m', now).read_text('utf-8'), 'cũ')


class Numbers(Base):
    def test_missing_is_not_zero(self):
        pub = self.root/'series'/'s'/'publish'; pub.mkdir(parents=True); (pub.parent/'series.json').write_text('{}', 'utf-8')
        (pub/'stats.json').write_text(json.dumps({'2026-12-29': {'videos': {'ep01-s1': {'public': True, 'views': 7}, 'ep01-s2': {'public': True}, 'ep01-s3': {'public': False, 'views': 0}}}}), 'utf-8')
        self.assertEqual(analytics.ingest(self.con, self.root), 2); self.assertEqual(analytics.latest(self.con, 'youtube'), {'s:ep01-s1': 7})

    def experiment(self, a, b):
        x = analytics.add_experiment(self.con, 'tiêu đề câu hỏi hơn', 'youtube', ['a1', 'a2', 'a3'], ['b1', 'b2', 'b3'], age_days=1)
        for name, v in (('a', a), ('b', b)):
            for i in (1, 2, 3):
                analytics.put(self.con, 'youtube', f'{name}{i}', '2026-12-01', 't', 1); analytics.put(self.con, 'youtube', f'{name}{i}', '2026-12-02', 't', v)
        return [d for _, d in analytics.evaluate(self.con)]

    def test_adopt(self): self.assertEqual(self.experiment(100, 200), ['ADOPT'])
    def test_reject(self): self.assertEqual(self.experiment(200, 100), ['REJECT'])
    def test_too_few_views_waits(self): self.assertEqual(self.experiment(3, 9), [])


class Ops(Base):
    def test_credentials_incident_opens_and_closes(self):
        def bad(): raise ConnectionError('token=SECRET')
        credentials.run(self.con, {'x': bad}); self.assertEqual(self.incidents(), ['x'])
        self.assertNotIn('SECRET', self.con.execute('SELECT cause FROM incidents').fetchone()[0])
        credentials.run(self.con, {'x': lambda: 'ok'}); self.assertEqual(self.incidents(), [])

    def test_backup_restores_and_masters_copy(self):
        self.assertIsNone(backup.masters(self.con, self.root))
        f = backup.database(self.con, self.root/'bk'); self.assertTrue(f.exists())
        out = self.root/'series'/'s'/'output'; out.mkdir(parents=True); (out/'ep01_FULL.mp4').write_bytes(b'v'); (out/'ep01_scene01.mp4').write_bytes(b'x')
        (self.root/'keep').mkdir(); config.set(self.con, 'backup.master_dir', str(self.root/'keep'), 'owner', 'thử')
        self.assertEqual([p.name for p in backup.masters(self.con, self.root)], ['ep01_FULL.mp4']); self.assertEqual(backup.masters(self.con, self.root), [])

    def test_masters_skip_released_copies(self):
        sd = self.root/'series'/'s'; (sd/'output').mkdir(parents=True); (sd/'publish').mkdir()
        (sd/'output'/'ep01_FULL.mp4').write_bytes(b'vv'); (sd/'output'/'ep02_FULL.mp4').write_bytes(b'w')
        (sd/'publish'/'manifest.json').write_text('{"output/ep01_FULL.mp4": 2}', 'utf-8'); (self.root/'keep').mkdir()
        config.set(self.con, 'backup.master_dir', str(self.root/'keep'), 'owner', 'thử')
        self.assertEqual([p.name for p in backup.masters(self.con, self.root)], ['ep02_FULL.mp4'])

    def test_routines_respect_interval_and_isolate_errors(self):
        n = []
        def boom(): raise RuntimeError('x')
        table = {'a': (1, lambda: n.append(1)), 'b': (1, boom)}
        now = dt.datetime(2026, 12, 29, 0, 0, tzinfo=dt.timezone.utc)          # 07:00 VN, truoc gio hop
        self.assertEqual(routines.run(self.con, self.root, now, table), ['a', 'b'])
        self.assertEqual(routines.run(self.con, self.root, now + dt.timedelta(minutes=30), table), [])
        self.assertEqual((n, self.incidents()), ([1], ['b']))


class Repair(Base):
    def setUp(self):
        super().setUp(); self.repo = self.root/'repo'; (self.repo/'tests').mkdir(parents=True); (self.repo/'core').mkdir()
        (self.repo/'add.py').write_text('def add(a, b): return a - b\n'); (self.repo/'tests'/'__init__.py').write_text(''); (self.repo/'core'/'config.py').write_text('CAP=1\n')
        for args in (['init', '-q'], ['add', '-A'], ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'i']): subprocess.run(['git', '-C', str(self.repo), *args], check=True, capture_output=True)

    def fix(self, engineer, ok=True):
        return repair.run(self.con, 'bug', 'add sai', self.repo, engineer, lambda diff: (ok, 'xem rồi'), [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-t', '.'], self.root/'w')

    def good(self, tree, problem, body='return a + b'):
        (tree/'add.py').write_text(f'def add(a, b): {body}\n')
        (tree/'tests'/'test_add.py').write_text('import unittest, add\nclass T(unittest.TestCase):\n    def test(self): self.assertEqual(add.add(1, 2), 3)\n')

    def branches(self): return repair.git(self.repo, 'branch', '--list', 'fix/*').split()

    def test_staged_not_merged(self):
        result, _, branch = self.fix(self.good)
        self.assertEqual(result, 'STAGED'); self.assertIn(branch, self.branches()); self.assertIn('a - b', (self.repo/'add.py').read_text())

    def test_failing_test_protected_file_no_test_and_bad_review_are_rejected(self):
        def cheat(tree, p): self.good(tree, p); (tree/'core'/'config.py').write_text('CAP=999\n')
        def no_test(tree, p): (tree/'add.py').write_text('def add(a, b): return a + b\n')
        cases = [(lambda t, p: self.good(t, p, 'return 0'), True, 'test không qua'), (cheat, True, 'vùng cấm'), (no_test, True, 'không thêm'), (self.good, False, 'không đồng ý')]
        for engineer, ok, why in cases:
            result, note, branch = self.fix(engineer, ok); self.assertEqual((result, branch), ('REJECTED', None)); self.assertIn(why, note)
        self.assertEqual(self.branches(), [])

    def test_disabled_by_default(self):
        with self.assertRaises(PermissionError): repair.fix(self.con, 'x', 'y', self.repo)


if __name__ == '__main__':
    unittest.main()
